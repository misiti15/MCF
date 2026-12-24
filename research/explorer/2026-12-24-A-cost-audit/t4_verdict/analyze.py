"""A5 track t4: pre-registered verdict. Live (paper) vs SIP tape; target run-ons / missed stops = Live + 1-min counterfactual.
usage: analyze.py table.parquet  -> results.json. Session bootstrap 2,000, sessions drawn jointly for all accounts. Educational only."""
import sys, os, json
import numpy as np, pandas as pd
class T:   # Student t by numeric integration (no scipy here)
    X = np.linspace(-60, 60, 240001)
    def _c(df):
        y = (1 + T.X ** 2 / df) ** (-(df + 1) / 2); c = np.cumsum(y); return (c - y / 2) / c[-1]
    def cdf(x, df): return float(np.interp(x, T.X, T._c(df)))
    def sf(x, df): return 1 - T.cdf(x, df)
    def ppf(q, df): return float(np.interp(q, T._c(df), T.X))
HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_parquet(sys.argv[1]); d = d[d.usable].copy(); u = d[d.testing].copy()
DAYS = sorted(d.date.unique()); NB = 2000; rng = np.random.default_rng(20261224)

def draws(days):
    k = len(days); return np.stack([np.bincount(rng.integers(0, k, k), minlength=k) for _ in range(NB)])
DR = draws(DAYS); CACHE = {tuple(DAYS): DR}

def stat(x, col="M", num=None, den=None, days=DAYS):
    """session-clustered mean (or ratio num/den): 90% range, one-sided p that the true value is < 0 and > 0 (larger of boot and t)"""
    n = len(x)
    if not n: return dict(n=0)
    a = x[col] if num is None else x[num]; b = pd.Series(1.0, x.index) if den is None else x[den]
    g = pd.DataFrame({"a": a, "b": b, "d": x.date}).groupby("d").sum().reindex(days).fillna(0.0)
    A, D_ = g.a.to_numpy(float), g.b.to_numpy(float); m = A.sum() / D_.sum(); G = int((D_ > 0).sum())
    if tuple(days) not in CACHE: CACHE[tuple(days)] = draws(days)
    den_ = CACHE[tuple(days)] @ D_; bm = (CACHE[tuple(days)] @ A)[den_ > 0] / den_[den_ > 0]
    o = dict(n=n, sessions=G, mean=m, lo=np.quantile(bm, .05), hi=np.quantile(bm, .95))
    if G > 2:
        se = np.sqrt(((A - m * D_) ** 2).sum() * G / (G - 1)) / D_.sum(); tt = m / se if se else 0.0
        o.update(t=tt, lo_t=m - T.ppf(.95, G - 1) * se, hi_t=m + T.ppf(.95, G - 1) * se,
                 p_neg=max((bm >= 0).mean(), T.cdf(tt, G - 1)), p_pos=max((bm <= 0).mean(), T.sf(tt, G - 1)))
    return o

def add(x, o):
    o.update(lr8=x.lr8_exfee_r.mean(), tape=(x.tape_entry_r_l025 + x.tape_exit_r_l025).mean(), median=x.M.median()); return o
def holm(ps):
    k = sorted(ps, key=ps.get); out, run = {}, 0.0
    for i, c in enumerate(k): run = max(run, min(1.0, (len(k) - i) * ps[c])); out[c] = run
    return out
CELLS = [("account", v) for v in ("H", "G", "A", "B", "C", "D", "E", "F", "Gen")] + [("size_cell", v) for v in ("1_2", "3_9", "10_49", "50p")] \
    + [("time_cell", v) for v in ("before1030", "1030_1200", "1200_1400", "1400_1545", "after1545")]
def cells(x, col="M", days=DAYS):
    c = {f"{a}:{v}": stat(x[x[a] == v], col, days=days) for a, v in CELLS}
    h = holm({k: v.get("p_neg", 1.0) for k, v in c.items()})
    for k, v in c.items():
        v["holm"] = h[k]; m, n = v.get("mean", 0), v["n"]
        v["label"] = "THIN" if n < 100 or v["sessions"] < 10 else "UNDER-CHARGED" if (m < 0 and h[k] < .05) or (m < -.01 and v["p_neg"] < .10) \
            else "WATCH" if m < -.01 else "ok"
    return c
def verdict(p, c):
    lb = min(p["lo"], p["lo_t"]); labs = [v["label"] for v in c.values()]
    return "FAIL" if lb <= 0 else "PASS" if not {"UNDER-CHARGED", "WATCH"} & set(labs) else "PROMISING"

R = {"note": "Educational only - not financial advice. Live (paper) vs SIP tape; run-ons / missed stops = Live + 1-min counterfactual. R per lot; lo/hi = 90% session bootstrap (lo = one-sided 95%)."}
R["pooled"] = add(u, stat(u)); C = cells(u)
for (a, v) in CELLS: add(u[u[a] == v], C[f"{a}:{v}"])
R["cells"] = C; R["graveyard"] = add(d[~d.testing], stat(d[~d.testing])); R["verdict_letter"] = verdict(R["pooled"], C)

# companions to the pooled number (AMENDMENTS 9)
acc = u.groupby(["date", "account"]).M.agg(["sum", "size"]).unstack().reindex(DAYS).fillna(0)
S, N = acc["sum"].to_numpy(), acc["size"].to_numpy(); eb = np.nanmean((DR @ S) / np.where(DR @ N > 0, DR @ N, np.nan), axis=1)
R["equal_account"] = dict(mean=float((S.sum(0) / N.sum(0)).mean()), lo=np.quantile(eb, .05), hi=np.quantile(eb, .95))
u["M_usd"] = u.M * u.risk_usd; R["dollar_weighted"] = stat(u, num="M_usd", den="risk_usd"); R["total_M_usd"] = u.M_usd.sum()
ds = u.groupby("date").M.agg(["sum", "size", "mean"]); best, worst = ds["sum"].idxmax(), ds["mean"].idxmin()
loo = (ds["sum"].sum() - ds["sum"]) / (ds["size"].sum() - ds["size"])
R["days"] = dict(per_day={k: dict(n=int(r["size"]), mean=r["mean"], total=r["sum"]) for k, r in ds.iterrows()}, green=int((ds["mean"] > 0).sum()), sessions=len(ds),
                 worst_day=worst, worst_mean=ds["mean"].min(), best_day=best, best_day_share=ds["sum"].max() / ds["sum"].sum(),
                 loo_min=loo.min(), loo_min_day=loo.idxmin(), loo_max=loo.max(), without_best=stat(u[u.date != best]), without_worst=stat(u[u.date != worst]))
# legs: own lots, and what each adds to the pooled mean
u["leg"] = np.where(u.exit_kind == "stop", "stop", np.where(u.exit_kind == "target", "target", "market")); R["legs"] = {"entry": stat(u, "M_entry") | dict(to_pooled=u.M_entry.mean(), lr8=u.lr8_entry_r.mean(), tape=u.tape_entry_r_l025.mean())}
for l in ("stop", "target", "market"):
    x = u[u.leg == l]; R["legs"][l] = stat(x, "M_exit") | dict(to_pooled=x.M_exit.sum() / len(u), lr8=(x.lr8_stop_r + x.lr8_target_r + x.lr8_market_r).mean(), tape=x.tape_exit_r_l025.mean())
R["legs_by_period"] = {p: {"entry": stat(u[u.period == p], "M_entry")} | {l: stat(u[(u.period == p) & (u.leg == l)], "M_exit") for l in ("stop", "target", "market")} for p in ("pre1202", "from1202")}
s = u[u.leg == "stop"]; R["stop_case"] = {c: stat(s[s.stop_case == c], "M_exit") for c in "abc"}
R["stop_case_c_split"] = {k: stat(x, "M_exit") for k, x in (("paper worse/at stop", s[(s.stop_case == "c") & (s.side * (s.exit - s.stop) <= .02 * s.risk_ps)]), ("paper beats stop >0.02R", s[(s.stop_case == "c") & (s.side * (s.exit - s.stop) > .02 * s.risk_ps)]))}
tg = u[u.leg == "target"]; nf = tg[tg.target_how == "none"]; R["target"] = dict(how=tg.target_how.value_counts().to_dict(), unfilled_M_total=nf.M_exit.sum(), M_all=stat(tg), filled_only=stat(tg[tg.target_how != "none"], "M_exit"))
# pre-registered variants and [added] ones
V = {k: k for k in ("M_atlimit", "M_l0", "M_l1", "M_l2", "M_odd", "M_paper", "M_msstop")}; R["variants"] = {}
def var(x, col):
    p = stat(x, col); c = cells(x, col); return p | dict(letter=verdict(p, c), flagged=[f"{k} {v['label']}" for k, v in c.items() if v["label"] in ("UNDER-CHARGED", "WATCH")])
for k in V: R["variants"][k] = var(u, k)
R["variants"]["no_wide_stale"] = var(u[~u.wide_stale], "M")
u["M_borrow"] = u.M - np.where(u.side < 0, 1.2e-4 * u.entry / u.risk_ps, 0); R["variants"]["borrow_1.2bp_shorts"] = var(u, "M_borrow")
fw = u.ms_first_min.where(u.date != "2026-11-27", u.ms_first_min + 180) >= 955; u["M_ms_nofl"] = u.M_msstop.where(~fw, u.M); R["variants"]["M_msstop_excl_flatten_window [added]"] = var(u, "M_ms_nofl")
ms = u[u.ms_px.notna()]; R["missed_stop"] = dict(n=len(ms), checked=int(u.ms_checked.sum()), in_flatten_window=int(fw.sum()), total_dR=ms.ms_dr.sum(), rows=ms[["account", "setup", "symbol", "date", "exit_kind", "ms_first_min", "ms_dr"]].to_dict("records"))
# secondary cuts
u["spread_cell"] = pd.cut(u.spread_stop, [-9, .02, .05, .1, .2, 99], labels=["<2%", "2-5%", "5-10%", "10-20%", ">20%"]).astype(str); u["side_"] = np.where(u.side > 0, "long", "short")
R["secondary"] = {c: {k: add(x, stat(x)) for k, x in u.groupby(c)} for c in ("price_cell", "exit_kind", "side_", "spread_cell", "period")}
R["cells_by_period"] = {p: {k: {q: v.get(q) for q in ("n", "sessions", "mean", "lo", "hi", "p_neg", "label")} for k, v in cells(u[u.period == p]).items()} for p in ("pre1202", "from1202")}
ex = u.ex_disp_size.notna(); R["size_vs_displayed"] = {}
for c, x in [("all", u)] + list(u.groupby("size_cell")):
    e = x.ex_disp_size.notna(); R["size_vs_displayed"][c] = dict(n=len(x)) | {f"entry_x{k}": (x.shares * k > x.ent_disp_size).mean() for k in (1, 10, 50)} | {f"exit_x{k}": (x.shares * k > x.ex_disp_size)[e].mean() for k in (1, 10, 50)} \
        | dict(entry_added_up=(x.ent_agg_shares > x.ent_disp_size).mean(), exit_added_up=(x.ex_agg_shares > x.ex_disp_size)[e].mean())
# setups whose average changes sign
rows = []
for k, x in u.groupby("setup"):
    if len(x) < 30: continue
    a, b = x.r_lr8.mean(), x.r_tape.mean(); r = dict(setup=k, n=len(x), sessions=x.date.nunique(), lr8=a, tape=b, accounts=",".join(sorted(x.account.unique())))
    if a * b < 0:
        for nme, c in (("lr8", "r_lr8"), ("tape", "r_tape")):
            g = x.groupby("date")[c].agg(["sum", "size", "mean"]); tot = g["sum"].sum(); bd = g["sum"].idxmax(); w2 = g["sum"].nlargest(2).index
            se = g["mean"].std(ddof=1) / np.sqrt(len(g)); r |= {f"{nme}_day_t": g["mean"].mean() / se if len(g) > 2 else None, f"{nme}_wo_best_day": x.loc[x.date != bd, c].mean(), f"{nme}_wo_top2": x.loc[~x.date.isin(w2), c].mean(), f"{nme}_best_day_share": g["sum"].max() / tot if tot > 0 else None}
    rows.append(r)
z = pd.DataFrame(rows); fl = z[z.lr8 * z.tape < 0]
R["setups"] = dict(n=len(z), flips=len(fl), lr8_pos_to_tape_neg=int((fl.lr8 > 0).sum()), lr8_neg_to_tape_pos=int((fl.lr8 < 0).sum()), lr8_positive=int((z.lr8 > 0).sum()), tape_positive=int((z.tape > 0).sum()), rows=fl.sort_values("lr8").to_dict("records"))
R["avg_r"] = dict(raw=u.r_raw.mean(), lr8=stat(u, "r_lr8"), tape=stat(u, "r_tape"))
# LR8b (AMENDMENTS 12): smallest constant >= 0 whose leg mean has a one-sided 80% lower bound >= 0 on 11-12..12-07
tr, te = u[u.date <= "2026-12-07"], u[u.date >= "2026-12-08"]; dtr, dte = sorted(tr.date.unique()), sorted(te.date.unique()); W = CACHE.setdefault(tuple(dtr), draws(dtr))
def unit(x): return dict(entry=x.entry / 1e4 / x.risk_ps, stop=x.lr8_stop_r, market=x.lr8_market_r, target=(x.exit / 1e4 / x.risk_ps).where(x.leg == "target", 0.0))
need = dict(entry=tr.tape_entry_r_l025, stop=tr.tape_exit_r_l025.where(tr.leg == "stop", 0.0), market=tr.tape_exit_r_l025.where(tr.leg == "market", 0.0), target=(tr.tape_exit_r_l025 - tr.lr8_target_r).where(tr.leg == "target", 0.0))
f = lambda s_: s_.groupby(tr.date).sum().reindex(dtr).to_numpy(); K, Z = {}, {}
for l, un in unit(tr).items(): K[l] = max(0.0, float(np.quantile((W @ f(need[l])) / (W @ f(un)), .80))); Z[l] = max(0.0, float(f(need[l]).sum() / f(un).sum()))
def mb(x): q = unit(x); return x.lr8_target_r + sum(K[l] * q[l] for l in K) - x.tape_entry_r_l025 - x.tape_exit_r_l025
d["leg"] = np.where(d.exit_kind == "stop", "stop", np.where(d.exit_kind == "target", "target", "market")); gy = d[~d.testing & (d.date >= "2026-12-08")]
R["lr8b"] = dict(const=dict(entry_bps=K["entry"], stop_mult=K["stop"], stop_cents=2 * K["stop"], stop_bps=4 * K["stop"], market_mult=K["market"], market_cents=K["market"], market_bps=K["market"], target_bps=K["target"]), break_even_const_on_train=Z)
for nme, x, dy in (("train", tr, dtr), ("test", te, dte)):
    x = x.assign(Mb=mb(x)); o = {}
    G_ = gy if nme == "test" else d[~d.testing & (d.date <= "2026-12-07")]; G_ = G_.assign(Mb=mb(G_))
    for lab, col in (("lr8", "M"), ("lr8b", "Mb")):
        c = cells(x, col, dy); gs = stat(G_, col, days=dy); vals = [v["mean"] for v in c.values()] + [gs["mean"]]
        o[lab] = dict(pooled=stat(x, col, days=dy), mean_abs_19=float(np.mean(np.abs(vals))), graveyard=gs, cells={k: (v["n"], v["mean"], v["lo"], v["hi"], v["label"]) for k, v in c.items()}, letter=verdict(stat(x, col, days=dy), c))
    R["lr8b"][nme] = o
R["lr8b"]["good"] = bool(R["lr8b"]["test"]["lr8b"]["mean_abs_19"] < R["lr8b"]["test"]["lr8"]["mean_abs_19"] and R["lr8b"]["test"]["lr8b"]["pooled"]["mean"] >= 0)
R["next_day_exits"] = int(u.next_day_exit.sum()); R["after_close"] = stat(u[u.after_close]); R["outliers"] = u.reindex(u.M.abs().nlargest(15).index)[["account", "setup", "symbol", "date", "exit_kind", "shares", "risk_ps", "M", "M_entry", "M_exit", "stop_case", "stop_lead_s", "wide_stale"]].to_dict("records")
R["tails"] = dict(n_below_m05=int((u.M < -.5).sum()), sum_below=u.M[u.M < -.5].sum(), n_above_05=int((u.M > .5).sum()), sum_above=u.M[u.M > .5].sum(), share_M_neg=(u.M < 0).mean())
# [added] how close paper is to the quote, and how much extra real-market cost per side (spread over both legs) would use up the margin
near = lambda c: dict(exact=(c.abs() < 5e-5).mean(), within_1c=(c.abs() <= .01001).mean(), paper_better=(c > 5e-5).mean(), paper_worse=(c < -5e-5).mean(), mean_ps=c.mean())
mk = u[u.leg == "market"]; R["paper_vs_quote [added]"] = dict(entry=near(u.tape_entry_ps_l025), market_exit=near(mk.tape_exit_ps_l025), stop_exit=near(s.tape_exit_ps_l025), stop_lag_s=s.stop_lead_s[s.stop_case == "a"].quantile([.1, .5, .9]).to_dict())
two = (u.entry + u.exit * (u.leg != "target")) / 1e4 / u.risk_ps; u["_t"] = two; R["breakeven_extra_bps_per_market_side [added]"] = stat(u, num="M", den="_t")
R["lr8b"]["test_legs"] = {}; te_b = te.assign(Mb=mb(te)); q_ = unit(te_b)
for l in K:
    w = te_b if l == "entry" else te_b[te_b.leg == l]; w = w.assign(Lb=K[l] * q_[l] + (te_b.lr8_target_r if l == "target" else 0) - (te_b.tape_entry_r_l025 if l == "entry" else te_b.tape_exit_r_l025)); R["lr8b"]["test_legs"][l] = stat(w, "Lb", days=dte)
R["configs"] = dict(planned=6, added_in_amendments=5, added_here=["borrow 1.2 bp on shorts (named in PREREG, not in its count)", "missed stops without the flatten window", "break-even extra cost per side"], total=14)
# final verdict with the downgrades of AMENDMENTS 8-10
down = [k for k in ("M_odd", "M_paper", "M_l1", "M_msstop") if R["variants"][k]["mean"] <= 0]
if R["equal_account"]["mean"] * R["pooled"]["mean"] < 0: down.append("equal_account")
R["downgrades"] = down; R["verdict"] = "PROMISING" if R["verdict_letter"] == "PASS" and down else R["verdict_letter"]
json.dump(R, open(HERE + "/results.json", "w"), indent=1, default=lambda o: None if pd.isna(o) else o.item() if hasattr(o, "item") else str(o))
F = lambda v: f"n {v['n']:6d} s {v['sessions']:2d} M {v['mean']:+.4f} [{v['lo']:+.4f},{v['hi']:+.4f}] t {v.get('t',0):+.2f}"
print("VERDICT", R["verdict_letter"], "->", R["verdict"], down); print("pooled", F(R["pooled"]), R["pooled"]); print("graveyard", F(R["graveyard"])); print("equal", R["equal_account"], "\n$w", F(R["dollar_weighted"]), R["total_M_usd"])
for k, v in C.items(): print(f"{k:22s}", F(v), f"lr8 {v['lr8']:.4f} tape {v['tape']:.4f} med {v['median']:+.4f} p {v['p_neg']:.3f} holm {v['holm']:.3f} {v['label']}")
for k in ("legs", "stop_case", "stop_case_c_split"): [print(k, a, F(v), {q: round(v[q], 4) for q in ("to_pooled", "lr8", "tape") if q in v}) for a, v in R[k].items()]
for p, x in R["legs_by_period"].items(): [print(p, a, F(v)) for a, v in x.items()]
print("target", R["target"]); [print(k, F(v), v["letter"], v["flagged"]) for k, v in R["variants"].items()]
for c, x in R["secondary"].items(): [print(c, k, F(v), f"lr8 {v['lr8']:.4f} tape {v['tape']:.4f}") for k, v in x.items()]
for p, x in R["cells_by_period"].items(): [print(p, k, F(v), v["label"]) for k, v in x.items()]
print(pd.DataFrame(R["size_vs_displayed"]).T.round(3).to_string()); print({k: v for k, v in R["days"].items() if k != "per_day"}); print(ds.round(4).T.to_string())
print({k: v for k, v in R["setups"].items() if k != "rows"}); print(fl.round(3).to_string()); print("avg_r", R["avg_r"]); print({k: v for k, v in R["missed_stop"].items() if k != "rows"}); print(R["tails"]); print(pd.DataFrame(R["outliers"]).round(3).to_string())
print("LR8b", R["lr8b"]["const"], Z, "good", R["lr8b"]["good"])
for w in ("train", "test"):
    for l in ("lr8", "lr8b"): o = R["lr8b"][w][l]; print(w, l, F(o["pooled"]), "mean|M| 19", round(o["mean_abs_19"], 5), o["letter"], [(k, v[0], round(v[1], 4), v[4]) for k, v in o["cells"].items()] if w == "test" else "")

for k in ("paper_vs_quote [added]", "breakeven_extra_bps_per_market_side [added]"): print(k, R[k])
print({k: F(v) for k, v in R["lr8b"]["test_legs"].items()})
if "--png" in sys.argv:
    import matplotlib  # not installed by default: PYTHONPATH to a pip --target folder
    matplotlib.use("Agg"); import matplotlib.pyplot as plt
    NM = dict(zip([f"{a}:{v}" for a, v in CELLS], ["Testing " + v for v in "HGABCDEF"] + ["Setup Generator", "1-2 shares", "3-9 shares", "10-49 shares", "50+ shares", "Before 10:30", "10:30-12:00", "12:00-14:00", "14:00-15:45", "After 15:45"]))
    rw = [("All testing accounts", R["pooled"])] + [(NM[k], v) for k, v in C.items()] + [("Graveyard (info only)", R["graveyard"])]
    gap = [0, 1.6] + [1] * 8 + [1.6] + [1] * 3 + [1.6] + [1] * 4 + [1.6]; y = np.cumsum(gap)
    fig, ax = plt.subplots(figsize=(10, 9), dpi=130)
    for (nme, v), yy in zip(rw, y):
        c = "#1b4f8a" if yy == 0 else "#8a8a8a" if "Grave" in nme else "#4a90c8"
        ax.plot([v["lo"], v["hi"]], [yy, yy], color=c, lw=2.5, solid_capstyle="round"); ax.plot(v["mean"], yy, "o", color=c, ms=9 if yy == 0 else 7)
        ax.text(.0655, yy, f"+{v['mean']:.3f}   ({v['n']:,} trades)", va="center", fontsize=9.5, color="#333")
    ax.set_yticks(y, [r[0] for r in rw], fontsize=10.5); ax.get_yticklabels()[0].set_fontweight("bold"); ax.invert_yaxis(); ax.axvline(0, color="#c0392b", lw=1.6); ax.set_xlim(-.012, .084); ax.set_xticks([-.01, 0, .01, .02, .03, .04, .05, .06])
    ax.text(-.0008, y[-1] + .2, "charged\ntoo little", ha="right", va="center", color="#c0392b", fontsize=9); ax.text(.0008, y[-1] + .2, "charged\nenough", ha="left", va="center", color="#444", fontsize=9)
    ax.set_xlabel("Cost charged by our model minus cost seen against live market quotes (R per trade)\nLine = 90% range, resampling whole sessions", fontsize=10.5)
    ax.set_title("Our cost model charged more than the market quotes implied in every account,\norder size and time of day", fontsize=13, loc="left", fontweight="bold")
    for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", length=0); ax.grid(axis="x", color="#e6e6e6"); ax.set_axisbelow(True)
    fig.text(.01, .008, "Live paper trades, Nov 12 - Dec 23 (29 sessions), compared with quotes and prints. No market impact included. Educational only, not financial advice.", fontsize=8.5, color="#555")
    fig.tight_layout(rect=(0, .025, 1, 1)); fig.savefig(HERE + "/../charts/t4_verdict_margin_by_cell.png")
