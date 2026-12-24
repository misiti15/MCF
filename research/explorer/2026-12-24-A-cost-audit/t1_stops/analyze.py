"""t1_stops: stop exits - SIP-tape fill vs paper fill vs LR8's max(2c, 4bp). Live (paper) vs SIP tape. Educational only.
usage: analyze.py datadir  -> results.json (same folder) and ../charts/t1_stops_add_on.png
Units: add-on = how much worse than the paper fill; M_exit = LR8 stop charge - tape add-on, in R (journal stop risk)."""
import sys, os, json, glob
import numpy as np, pandas as pd
D = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(5); OUT = {}
t = pd.read_parquet(D + "/table.parquet")
s0 = t[(t.exit_kind == "stop")]; s = s0[s0.usable & s0.testing].copy(); gy = s0[s0.usable & ~s0.testing].copy()
def prep(x):
    x["tape_r"] = x.tape_exit_r_l025; x["tape_c"] = 100 * x.tape_exit_ps_l025; x["lr8_c"] = 100 * x.lr8_stop_ps
    x["m_ps"] = x.lr8_c - x.tape_c
    for v in ("l0", "l1", "l2", "odd", "paper"): x["Mx_" + v] = x.lr8_stop_r - x[f"tape_exit_ps_{v}"] / x.risk_ps
    now = x.side * (x.exit - x.tape_exit_px_paper)                 # paper fill vs the quote at the paper fill (0 s)
    x["r_at_fill"] = now / x.risk_ps; x["r_drift"] = x.tape_r - x.r_at_fill   # rest: price moved between tape trigger and paper fill
    x["paper_past_stop_r"] = -x.side * (x.exit - x.stop) / x.risk_ps; x["tape_past_stop_r"] = -x.side * (x.tape_exit_px_l025 - x.stop) / x.risk_ps
    x["ex_spread_r"] = (x.ex_ask - x.ex_bid) / x.risk_ps
    return x
s, gy = prep(s), prep(gy); SES = sorted(t.date.unique()); IDX = rng.integers(0, len(SES), (2000, len(SES)))
def st(x, c):
    """per-lot mean, 90% session-bootstrap range, session-clustered t"""
    v = x[c].to_numpy(float); ok = np.isfinite(v); v = v[ok]; d = x.date.to_numpy()[ok]; n = len(v)
    if n == 0: return dict(n=0)
    g = pd.Series(v).groupby(d).agg(["sum", "size"]).reindex(SES).fillna(0); a, b = g["sum"].to_numpy(), g["size"].to_numpy()
    den = b[IDX].sum(1); bs = (a[IDX].sum(1)[den > 0] / den[den > 0]); m = v.mean(); G = int((b > 0).sum())
    se = np.sqrt(((a - b * m) ** 2).sum() * G / max(G - 1, 1)) / n
    return dict(n=n, sessions=G, mean=round(m, 5), lo=round(np.quantile(bs, .05), 5), hi=round(np.quantile(bs, .95), 5), t=round(m / se, 2) if se > 0 else None)
def row(x):
    o = {k: st(x, c) for k, c in dict(margin_r="M_exit", tape_r="tape_r", lr8_r="lr8_stop_r", tape_cents="tape_c", lr8_cents="lr8_c").items()}
    o["median_margin_r"] = round(float(x.M_exit.median()), 5); o["share_lots_undercharged"] = round(float((x.M_exit < -1e-9).mean()), 4)
    o["usd_weighted_margin_r"] = round(float((x.M_exit * x.risk_usd).sum() / x.risk_usd.sum()), 5); return o
def show(k, o):
    f = lambda z, p=4: f"{z['mean']:+.{p}f} [{z['lo']:+.{p}f},{z['hi']:+.{p}f}]"
    print(f"{k:26s} n={o['margin_r']['n']:5d} s={o['margin_r']['sessions']:2d} M {f(o['margin_r'])} t={o['margin_r']['t']} | tape {f(o['tape_r'])} lr8 {o['lr8_r']['mean']:.4f} | c tape {f(o['tape_cents'],2)} lr8 {o['lr8_cents']['mean']:.2f} | med {o['median_margin_r']:+.4f} under {o['share_lots_undercharged']:.2f} $w {o['usd_weighted_margin_r']:+.4f}")

s["spread_stop_cell"] = pd.cut(s.spread_stop, [-1, .02, .05, .10, .20, 1e9], labels=["<2%", "2-5%", "5-10%", "10-20%", "20%+"], right=False).astype(str)
s["side_cell"] = np.where(s.side > 0, "long", "short")
lb = ["<0", "0-1s", "1-2s", "2-5s", "5-15s", "15s+"]
s["lag_cell"] = pd.cut(s.stop_lead_s.where(s.stop_case != "c"), [-9, 0, 1, 2, 5, 15, 999], labels=lb, right=False).astype(str).replace("nan", "case c")
s["risk_bps"] = s.risk_ps / s.entry * 1e4
s["stopw_cell"] = pd.cut(s.risk_bps, [0, 50, 100, 200, 1e9], labels=["<0.5%", "0.5-1%", "1-2%", "2%+"], right=False).astype(str)
OUT["counts"] = dict(testing_stops=int((s0.testing).sum()), usable=len(s), excluded=s0[s0.testing & ~s0.usable].excl.value_counts().to_dict(), graveyard_usable=len(gy))
print(OUT["counts"])
OUT["all"] = row(s); show("ALL testing stops", OUT["all"]); OUT["graveyard_info"] = row(gy); show("Graveyard (info)", OUT["graveyard_info"])
for c in ("stop_case", "account", "period", "time_cell", "price_cell", "size_cell", "spread_stop_cell", "side_cell", "lag_cell", "stopw_cell"):
    OUT[c] = {}
    print("--", c)
    for k, x in s.groupby(c): OUT[c][k] = row(x); show(k, OUT[c][k])
print("-- variants: stop-leg margin R (entry leg not included)"); OUT["variants"] = {}
for n, c in [("headline 0.25s", "M_exit"), ("latency 0s", "Mx_l0"), ("latency 1s", "Mx_l1"), ("latency 2s", "Mx_l2"), ("TRIG-ODD [added]", "Mx_odd"), ("TRIG-PAPER [added]", "Mx_paper")]:
    OUT["variants"][n] = st(s, c); print(n, OUT["variants"][n])
w = s[~s.wide_stale]; OUT["variants"]["without wide/stale [added]"] = st(w, "M_exit"); print("no wide/stale", OUT["variants"]["without wide/stale [added]"])
print("-- where the gap comes from (cases a+b), R"); ab = s[s.stop_case.isin(["a", "b"])]; OUT["parts"] = {}
for c in ("paper_past_stop_r", "tape_past_stop_r", "tape_r", "r_at_fill", "r_drift", "ex_spread_r"): OUT["parts"][c] = dict(**st(ab, c), median=round(float(ab[c].median()), 5)); print(c, OUT["parts"][c])
OUT["paper_better_than_stop_share"] = {k: round(float((x.paper_past_stop_r < -1e-9).mean()), 4) for k, x in s.groupby("stop_case")}; print("paper filled better than its stop, share", OUT["paper_better_than_stop_share"])
q = [.1, .25, .5, .75, .9, .95, .99, 1]
def qs(v): return {str(k): round(float(z), 4) for k, z in zip(q, np.nanquantile(v, q))}
OUT["lag_s"] = dict(all=qs(ab.stop_lead_s), mean=st(ab, "stop_lead_s"), by_period={k: qs(x.stop_lead_s) for k, x in ab.groupby("period")}, by_price={k: qs(x.stop_lead_s) for k, x in ab.groupby("price_cell")}, by_time={k: qs(x.stop_lead_s) for k, x in ab.groupby("time_cell")},
                    share_over_2s=round(float((ab.stop_lead_s > 2).mean()), 4), share_over_10s=round(float((ab.stop_lead_s > 10).mean()), 4))
print("lag s", json.dumps(OUT["lag_s"], indent=0))
OUT["tail"] = dict(tape_r=qs(s.tape_r), margin_r=qs(s.M_exit), tape_cents=qs(s.tape_c), lr8_r=qs(s.lr8_stop_r)); print("tail", OUT["tail"])
u = s.sort_values("M_exit"); tot = s.M_exit.sum()
OUT["tail"]["sum_margin_r"] = round(tot, 2); OUT["tail"]["sum_worst"] = {str(k): round(u.M_exit.head(k).sum(), 2) for k in (20, 55, 547)}
OUT["tail"]["sum_best"] = {str(k): round(u.M_exit.tail(k).sum(), 2) for k in (20, 55, 547)}
OUT["tail"]["margin_without_worst20_and_best20"] = round(u.M_exit.iloc[20:-20].mean(), 5); print({k: v for k, v in OUT["tail"].items() if "su" in k[:3] or "without" in k})
# worst 20: halt = 5+ whole minutes without a bar ending at/around the trigger; gap = price jumped through the stop between prints
bars = {}
def b(d, sy):
    if d not in bars:
        z = [pd.read_parquet(f) for f in (f"{D}/bars/{d}.parquet", f"{D}/bars_extra/{d}.parquet") if os.path.exists(f)]; z = pd.concat(z)
        k = pd.to_datetime(z.t, utc=True).dt.tz_convert("America/New_York"); z["m"] = k.dt.hour * 60 + k.dt.minute; bars[d] = z
    z = bars[d]; return z[z.symbol == sy].drop_duplicates("m").sort_values("m")
wl = []
for r in u.head(20).itertuples():
    z = b(r.date, r.symbol); em = r.exit_min; k = z[(z.m >= em - 30) & (z.m <= em + 15) & (z.m >= 570)]; m = k.m.to_numpy(); dm = np.diff(m); g = int(dm.max() - 1) if len(dm) else None
    gend = int(m[1:][dm.argmax()] - em) if len(dm) else None
    wl.append(dict(account=r.account, symbol=r.symbol, date=r.date, exit=r.exit_time.strftime("%H:%M:%S"), side="long" if r.side > 0 else "short", setup=r.setup, shares=r.shares, entry=r.entry, stop=round(r.stop, 4), paper_exit=r.exit,
                   tape_exit=r.tape_exit_px_l025, bid=r.ex_bid, ask=r.ex_ask, quote_age_s=r.ex_age_s, case=r.stop_case, lag_s=r.stop_lead_s, risk_bps=round(r.risk_bps, 1), tape_r=round(r.tape_r, 3), margin_r=round(r.M_exit, 3), paper_past_stop_r=round(r.paper_past_stop_r, 3),
                   tape_past_stop_r=round(r.tape_past_stop_r, 3), at_fill_r=round(r.r_at_fill, 3), drift_r=round(r.r_drift, 3), spread_r=round(r.ex_spread_r, 3), longest_gap_min=g, gap_ends_vs_exit_min=gend, bars_45min=len(k),
                   minute_range_r=round(float(((k.h - k.l)[(k.m >= em - 1) & (k.m <= em)]).max() / r.risk_ps), 2) if len(k) else None))
W20 = pd.DataFrame(wl); OUT["worst20"] = json.loads(W20.to_json(orient="records")); pd.set_option("display.width", 330); print(W20.drop(columns=["setup"]).to_string())
g = s.groupby("date").agg(n=("M_exit", "size"), mean=("M_exit", "mean"), total=("M_exit", "sum"), tape=("tape_r", "mean")).round(4); g["share_of_sum"] = (g.total / tot).round(3)
OUT["days"] = json.loads(g.reset_index().to_json(orient="records")); print(g.to_string())
bd, wd = g.total.idxmax(), g.total.idxmin(); OUT["day_check"] = dict(best=bd, worst=wd, without_best=st(s[s.date != bd], "M_exit"), without_worst=st(s[s.date != wd], "M_exit"), days_negative=int((g["mean"] < 0).sum()), days=len(g)); print(OUT["day_check"])
o = s.shares > s.ex_disp_size; OUT["order_over_displayed_share"] = {**{k: round(float(o[x.index].mean()), 4) for k, x in s.groupby("size_cell")}, "all": round(float(o.mean()), 4)}; print("order > displayed", OUT["order_over_displayed_share"])

# is the lag real? Paper price vs the tape quote at the tape trigger and at the paper stamp [added cut]
EV = {}
for f in sorted(glob.glob(D + "/ev/*.jsonl")):
    for l in open(f):
        e = json.loads(l)
        if "trig_round" in e: EV[(e["acct"], e["id"])] = e
a = s[s.stop_case == "a"].copy(); eq = lambda p, q: (p - q).abs() < 1e-4
mv = ~eq(a.tape_exit_px_l025, a.tape_exit_px_paper)
OUT["lag_real"] = dict(n=len(a), n_quote_moved=int(mv.sum()), paper_equals_quote_at_paper_time=round(eq(a.exit, a.tape_exit_px_paper)[mv].mean(), 3), paper_equals_quote_at_trigger=round(eq(a.exit, a.tape_exit_px_l025)[mv].mean(), 3))
print("lag real?", OUT["lag_real"])
hm = s.exit_time.dt.hour * 60 + s.exit_time.dt.minute; OUT["extra"] = {}
for k, x in {"exit 15:55 on (13:00 day: 12:55 on)": s[(hm >= np.where(s.date == "2026-11-27", 775, 955))], "exit 15:45-15:54": s[(hm >= 945) & (hm < 955)], "12-09 14:00-14:05": s[(s.date == "2026-12-09") & hm.between(840, 845)],
             "case c, stop moved (exit > 0.02R better)": s[(s.stop_case == "c") & (s.paper_past_stop_r < -.02)], "11-12..12-07": s[s.date <= "2026-12-07"], "12-08..12-23": s[s.date > "2026-12-07"]}.items(): OUT["extra"][k] = row(x); show(k[:26], OUT["extra"][k])
one = s.sort_values("id").drop_duplicates(["date", "symbol", "side", "stop"]); OUT["extra"]["one lot per date/symbol/side/stop"] = row(one); show("deduped copies", OUT["extra"]["one lot per date/symbol/side/stop"])
OUT["w20_summary"] = dict(gap5min=int((W20.longest_gap_min >= 5).sum()), spread_over_0p2R=int((W20.spread_r > .2).sum()), paper_exit_minute_1555=int(W20.exit.str[:5].eq("15:55").sum()), fed_1400=int(((W20.date == "2026-12-09") & W20.exit.str[:5].eq("14:00")).sum()),
    before_1202=int((W20.date < "2026-12-02").sum()), median_spread_r=round(W20.spread_r.median(), 3), jumped_over_0p5R_past_stop=int((W20.tape_past_stop_r > .5).sum()))
print(OUT["w20_summary"])
OUT["past_stop"] = dict(paper=qs(ab.paper_past_stop_r), tape=qs(ab.tape_past_stop_r), paper_plus_lr8=qs(ab.paper_past_stop_r + ab.lr8_stop_r)); print(OUT["past_stop"])

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "DejaVu Sans"
L = [("All stop exits", OUT["all"], None)]
for ti, c, ks in [("Period", "period", [("pre1202", "Before Dec 2"), ("from1202", "From Dec 2")]),
    ("Time of exit", "time_cell", [("before1030", "Before 10:30"), ("1030_1200", "10:30-12:00"), ("1200_1400", "12:00-14:00"), ("1400_1545", "14:00-15:45"), ("after1545", "After 15:45")]),
    ("Share price", "price_cell", [("<10", "Under \\$10"), ("10-25", "\\$10-25"), ("25-50", "\\$25-50"), ("50-100", "\\$50-100"), ("100+", "\\$100 and up")]),
    ("Bid-ask gap as % of stop distance", "spread_stop_cell", [("<2%", "Under 2%"), ("2-5%", "2-5%"), ("5-10%", "5-10%"), ("10-20%", "10-20%"), ("20%+", "20% and up")])]:
    L.append((ti, None, None)); L += [(n, OUT[c][k], None) for k, n in ks]
fig, ax = plt.subplots(figsize=(10, 9), facecolor="#ffffff"); ax.set_facecolor("#ffffff"); yt = []
for y, (n, o, _) in enumerate(L):
    if o is None: ax.text(-.018, y + .1, n, fontsize=10.5, weight="bold", color="#0b0b0b", va="center", ha="left"); continue
    a1, b1 = o["tape_r"], o["lr8_r"]; yt.append((y, f"{n}  ({o['margin_r']['n']:,})"))
    ax.plot([a1["lo"], a1["hi"]], [y, y], color="#257de0", lw=2); ax.plot([b1["lo"], b1["hi"]], [y, y], color="#f47230", lw=2)
    ax.plot(a1["mean"], y, "o", color="#257de0", ms=8, label="Extra loss vs the real quotes" if y == 0 else None); ax.plot(b1["mean"], y, "s", color="#f47230", ms=8, label="What our cost model charges" if y == 0 else None)
ax.axvline(0, color="#898781", lw=1); ax.set_yticks([y for y, _ in yt], [z for _, z in yt], fontsize=10); ax.set_ylim(len(L) - .4, -.7); ax.set_xlim(-.02, .12)
ax.set_xlabel("R per trade added to the paper loss (0 = paper fill was fair; lines = 90% range over 29 sessions)", fontsize=10, color="#52514e"); ax.grid(axis="x", color="#e1e0d9", lw=.8); ax.set_axisbelow(True)
for z in ("top", "right", "left"): ax.spines[z].set_visible(False)
ax.tick_params(length=0, colors="#52514e"); ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=2, frameon=False, fontsize=10)
fig.suptitle("On stop exits, our cost model charges about 0.05R more than the real quotes did", x=.02, ha="left", fontsize=13.5, weight="bold")
fig.text(.02, .935, "Nov 12 - Dec 23, 9 testing accounts, number of trades in brackets. Live paper fills vs market quotes just after each stop was touched.", fontsize=9.5, color="#52514e")
fig.text(.02, .008, "Educational only - not financial advice. Quotes ignore queue and the effect of our own orders; not proof of real-money fills.", fontsize=8.5, color="#52514e")
fig.tight_layout(rect=(0, .022, 1, .93)); fig.savefig(H + "/../charts/t1_stops_add_on.png", dpi=130)
OUT["configs"] = "headline, latency 0/1/2 s (planned); TRIG-ODD, TRIG-PAPER, wide/stale [added in AMENDMENTS]. No new variant; extra cuts only."
json.dump(OUT, open(H + "/results.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
s.to_pickle(os.environ.get("T1_SCRATCH", "/dev/null")) if os.environ.get("T1_SCRATCH") else None
