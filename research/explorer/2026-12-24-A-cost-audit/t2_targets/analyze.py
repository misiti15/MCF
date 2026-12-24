"""A5 track t2: target exits that paper filled but the tape never traded through. usage: analyze.py datadir
Source: Live (paper) vs SIP tape; run-ons = Live + 1-min counterfactual. Cost = R lost vs 'always filled at the limit'. Educational only."""
import sys, os, json, glob, math
import numpy as np, pandas as pd, yaml
HERE = os.path.dirname(os.path.abspath(__file__)); RB = os.path.abspath(HERE + "/../../../.."); D = sys.argv[1]
HALF = "2026-11-27"; rng = np.random.default_rng(5)
t = pd.read_parquet(D + "/table.parquet"); days = sorted(t.date.unique()); G = len(days)
ntest = t[t.usable & t.testing]
g = t[(t.exit_kind == "target") & ~t.multi_part].copy()
ev = {}
for f in glob.glob(D + "/ev/*.jsonl"):
    for l in open(f):
        e = json.loads(l); ev[(e["acct"], e["id"])] = e.get("best_print")
g["bp"] = pd.Series([ev.get(k) for k in zip(g.acct, g.id)], index=g.index, dtype=float)
need = set(zip(g.date, g.symbol)); BARS = {}
for dr in ("bars_extra", "bars"):
    for f in glob.glob(f"{D}/{dr}/*.parquet"):
        d = os.path.basename(f)[:10]; b = pd.read_parquet(f); b = b[b.symbol.isin({s for x, s in need if x == d})]
        if not len(b): continue
        k = pd.to_datetime(b.t, utc=True).dt.tz_convert("America/New_York"); b = b.assign(m=(k.dt.hour * 60 + k.dt.minute).to_numpy())
        b = b[(b.m >= 570) & (b.m < (775 if d == HALF else 960))].sort_values(["symbol", "m"])
        for s, x in b.groupby("symbol", sort=False): BARS[(d, s)] = tuple(x[c].to_numpy() for c in "mohlc")
# time stops, same lookup as build_table.py
CF = {"mcf-data": "default", **{"mcf-data-" + a: "account_" + a for a in "testing testing2 explore1 livelab testingd testinge testingf gen graveyard".split()}}
Ld = getattr(yaml, "CSafeLoader", yaml.SafeLoader); blk = {}
for f in sorted(set(CF.values())):
    for n, b in (yaml.load(open(f"{RB}/config/{f}.yaml"), Loader=Ld).get("strategies") or {}).items(): blk.setdefault(n, {})[f] = b or {}

def run(r, extra, exit_min_stop=False):
    """cost in R vs a fill at the limit, and how. extra = $ the tape must go beyond the limit."""
    s, L, b = r.side, r.tgt_limit, BARS.get((r.date, r.symbol)); tol = 1e-6
    def lost(p, stop): return (s * (L - p) + (max(.02, 4e-4 * p) if stop else max(.01, 1e-4 * p))) / r.risk_ps
    if b is None: return (0., "print") if s * (r.bp - L) >= extra - tol else (np.nan, "no_bars")
    m, o, h, l, c = b; bad = l if s > 0 else -h; good = h if s > 0 else -l
    if exit_min_stop and ((m == r.exit_min) & (bad <= s * r.stop + 1e-9)).any(): return lost(r.stop, True), "stop_exit_min"
    if s * (r.bp - L) >= extra - tol: return 0., "print"
    B = blk.get(r.setup, {}); B = B.get(CF[r.acct]) or next(iter(B.values()), {}); ts = B.get("time_stop_min")
    q = r.signal_time; end = 775 if r.date == HALF else 955
    tm = 720 if r.setup == "BEG-GNG-gap-and-go-long" else (q.hour * 60 + q.minute + q.second / 60 + ts if ts and s * (r.exit - r.entry) / r.risk_ps < float(B.get("time_stop_min_r") or 0) else None)
    if tm is not None and tm < end: end = int(tm) + 1
    i = np.flatnonzero((m > r.exit_min) & (m < end)); f = np.flatnonzero(good[i] >= s * L + extra - tol); k = np.flatnonzero(bad[i] <= s * r.stop + 1e-9)
    fi = f[0] if len(f) else 10**9; ki = k[0] if len(k) else 10**9
    if fi < ki: return 0., "bar"
    if ki < 10**9:
        p = min(r.stop, o[i[ki]]) if s > 0 else max(r.stop, o[i[ki]]); return lost(p, True), "stop" + ("_tie" if fi == ki else "")
    j = i if len(i) else np.flatnonzero(m <= r.exit_min)
    return (lost(c[j[-1]], False), "close") if len(j) else (np.nan, "no_bars")
R = list(g.itertuples())
for v, a in dict(tt=(None, False), upper=(None, True), wide=("w", False)).items():
    x = [run(r, .01 if a[0] is None else max(.02, 3e-4 * r.tgt_limit), a[1]) for r in R]
    g["c_" + v], g["h_" + v] = [z[0] for z in x], [z[1] for z in x]
u = g[g.usable]   # parity with the builder's columns
want = u.M_atlimit - u.M
print("parity with table: max |diff| R", float((u.c_tt - want).abs().max()), u.h_tt.value_counts().to_dict())
g["touch"] = (g.h_tt != "print").astype(float); g["never"] = (~g.h_tt.isin(["print", "bar", "no_bars"])).astype(float)

def rngs(df, col, n=2000):
    """per-lot mean; session bootstrap 5-95% range (whole days, all accounts together); mean without the costliest day"""
    d = df[["date", col]].dropna(); a = d.groupby("date")[col].agg(["sum", "size"]).reindex(days, fill_value=0).to_numpy(float)
    if not a[:, 1].sum(): return None
    w = rng.multinomial(G, [1 / G] * G, n) @ a; w = w[w[:, 1] > 0]; q = np.quantile(w[:, 0] / w[:, 1], [.05, .95])
    k = a[:, 0].argmax(); mu = a[:, 0].sum() / a[:, 1].sum(); e = a[:, 0] - mu * a[:, 1]; ok = a[:, 1] > 0; Gc = ok.sum()
    se = math.sqrt((e ** 2).sum() * Gc / max(Gc - 1, 1)) / a[:, 1].sum(); rest = a[:, 1].sum() - a[k, 1]
    return dict(n=int(a[:, 1].sum()), mean=round(mu, 5), lo=round(q[0], 5), hi=round(q[1], 5), day_t=round(mu / se, 2) if se > 0 else None,
                wo_top_day=round((a[:, 0].sum() - a[k, 0]) / rest, 5) if rest else None, top_day=days[k], top_day_share=round(a[k, 0] / a[:, 0].sum(), 3) if a[:, 0].sum() > 0 else None)
T = g[g.testing]; H = T[T.usable]; res = {"source": "Live (paper) vs SIP tape; run-ons Live + 1-min counterfactual", "ranges": "5-95% session bootstrap"}
def block(H, lots):
    o = dict(targets=len(H), touch_only_at_first=int(H.touch.sum()), never=int(H.never.sum()), all_lots=lots,
             touch_share=rngs(H, "touch"), never_share=rngs(H, "never"), cost_per_target=rngs(H, "c_tt"))
    return o
res["headline"] = block(H, len(ntest)); lo, hi = 1.62, 11.67   # exact Poisson 95% range for a count of 5
assert H.never.sum() == 5; res["headline"]["never_count_poisson95"] = [round(lo, 1), round(hi, 1)]
def perlot(cost, base):   # target cost spread over every testing lot
    x = base[["date"]].copy(); x["c"] = 0.; x = pd.concat([x[~x.index.isin(cost.index)], cost.rename("c").to_frame().join(T.date)]); return rngs(x, "c")
res["versions"] = {}
for nm, df, col in (("simple_at_limit", H, None), ("trade_through", H, "c_tt"), ("upper_added", T, "c_upper"), ("shadow_rule_added", H, "c_wide")):
    c = pd.Series(0., H.index) if col is None else df[col].dropna()
    res["versions"][nm] = dict(per_target=rngs(df.loc[c.index].assign(z=c), "z"), per_lot=perlot(c, ntest), nofill=int((c != 0).sum()),
                               how=None if col is None else df.loc[c.index, col.replace("c_", "h_")].value_counts().to_dict())
miss = T[~T.usable]; res["no_print_lots"] = dict(n=len(miss), later_bars=miss.h_tt.value_counts().to_dict(), cost_sum_r=round(miss.c_tt.sum(), 3))
# margins of the target leg: LR8 target charge minus tape, simple and trade-through
H = H.assign(m_simple=H.M_exit + H.c_tt, m_tt=H.M_exit, lr8t=H.lr8_target_r, geom=pd.cut((H.target - H.entry).abs() / H.risk_ps, [0, .5, 1, 1.5, 2, 99], labels=["<0.5R", "0.5-1R", "1-1.5R", "1.5-2R", "2R+"], right=False).astype(str),
             spr=pd.cut(H.spread_bps, [-1, 2, 5, 10, 20, 1e9], labels=["<2bp", "2-5bp", "5-10bp", "10-20bp", "20bp+"], right=False).astype(str), sidec=np.where(H.side > 0, "long", "short"))
res["target_leg"] = {k: rngs(H, c) for k, c in dict(lr8_charge="lr8t", margin_simple="m_simple", margin_trade_through="m_tt", M_whole_lot_simple="M_atlimit", M_whole_lot_trade_through="M").items()}
res["target_leg"]["M_all_testing_lots"] = dict(simple=rngs(ntest, "M_atlimit"), trade_through=rngs(ntest, "M"))
res["cells"] = {}; print("dimension/cell: targets, touch-only at first %, never, cost per target exit R [5-95%], per lot of cell, target leg margin tt [5-95%], w/o costliest day")
C2 = dict(account="account", geometry="geom", price="price_cell", spread="spr", time="time_cell", size="size_cell", period="period", side="sidec")
for nm, c in C2.items():
    for k, x in H.groupby(c):
        n_all = int((ntest[c] == k).sum()) if c in ntest else None
        r = block(x, n_all); r["cost_per_lot_of_cell"] = round(x.c_tt.sum() / n_all, 5) if n_all else None; r["target_leg_margin"] = rngs(x, "m_tt"); r["target_leg_margin_simple"] = rngs(x, "m_simple"); r["thin"] = len(x) < 100 or x.date.nunique() < 10
        res["cells"][f"{nm}:{k}"] = r; q, mm = r["cost_per_target"], r["target_leg_margin"]
        print(f"{nm:9s}{k:12s}{len(x):5d} {100*x.touch.mean():5.1f}% {int(x.never.sum()):2d} {q['mean']:+.4f} [{q['lo']:+.4f},{q['hi']:+.4f}] {r['cost_per_lot_of_cell']} | {mm['mean']:+.4f} [{mm['lo']:+.4f},{mm['hi']:+.4f}]{' THIN' if r['thin'] else ''}")
nf = H[H.never == 1]; cols = ["account", "setup", "symbol", "date", "side", "shares", "r_raw", "cf_result_r", "cf_kind", "c_tt"]
res["never_lots"] = json.loads(nf[cols].to_json(orient="records")); res["never_lots_mean_r"] = dict(paper=round(nf.r_raw.mean(), 3), run_on=round(nf.cf_result_r.mean(), 3))
late = H[H.h_tt == "bar"]; w = late.cf_exit_min - late.exit_min; res["late_fills"] = dict(n=len(late), median_min=float(w.median()), within_2=int((w <= 2).sum()), over_10=int((w > 10).sum()), max_min=float(w.max()))
res["missed_stop_targets"] = dict(checked=int(H.ms_checked.sum()), touched=int(H.ms_px.notna().sum()), dr_sum=round(float(H.ms_dr.sum()), 3))
gy = g[~g.testing & g.usable]; res["graveyard_info"] = block(gy, int((t.usable & ~t.testing).sum()))
res["price_improvement"] = dict(share_better_than_limit=round(float((H.side * (H.exit - H.tgt_limit)).gt(1e-6).mean()), 3))
rd = H.side * (H.target - H.tgt_limit) / H.risk_ps   # limit rounded to the cent toward entry; LR8 measures from the unrounded target
res["cent_rounding"] = dict(rounding_r=rngs(H.assign(z=rd), "z"), max_abs_diff_vs_simple_margin=float((rd + H.m_simple).abs().max()), share_of_lots_equal=float(((rd + H.m_simple).abs() < 1e-6).mean()))
res["configs"] = dict(prereg=2, added=2)
json.dump(res, open(HERE + "/results.json", "w"), indent=1, default=float)
for k in ("headline", "versions", "no_print_lots", "target_leg", "never_lots", "never_lots_mean_r", "late_fills", "missed_stop_targets", "graveyard_info", "price_improvement", "cent_rounding"): print(k, json.dumps(res[k], default=float))

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
V = res["versions"]; P = [(n, V[k]["per_lot"]) for n, k in (("Every target filled at its limit", "simple_at_limit"), ("Price must trade 1 cent past the limit\n(main version, 5 targets missed)", "trade_through"),
     (f"Same, plus the {len(miss)} targets with no print to check\n({V['upper_added']['nofill']} missed)", "upper_added"), (f"Stricter: 2 cents or 0.03% past the limit\n({V['shadow_rule_added']['nofill']} missed)", "shadow_rule_added"))]
P.append(("For scale: spare room in our cost model\n(all trades, main version)", res["target_leg"]["M_all_testing_lots"]["trade_through"]))
fig, ax = plt.subplots(figsize=(10, 5.2), facecolor="#fcfcfb"); ax.set_facecolor("#fcfcfb")
for i, (n, r) in enumerate(P):
    a, b, c = 1000 * r["mean"], 1000 * r["lo"], 1000 * r["hi"]; col = "#8a8984" if i == 4 else "#2a78d6"
    ax.barh(i, a, height=.45, color=col); ax.plot([b, c], [i, i], color="#0b0b0b", lw=1.5); ax.text(max(c, a) + .5, i, f"{a:.1f}", va="center", color="#0b0b0b", fontsize=11)
ax.set_yticks(range(5), [n for n, _ in P], fontsize=10.5, color="#0b0b0b"); ax.invert_yaxis(); ax.set_xlim(0, 36); ax.set_xlabel("Thousandths of R per trade, averaged over all testing trades (black line = likely range, by day)", color="#52514e")
ax.xaxis.grid(True, color="#e1e0d9", lw=.8); ax.set_axisbelow(True); [ax.spines[k].set_visible(False) for k in ("top", "right", "left")]; ax.tick_params(length=0, colors="#52514e"); ax.tick_params(axis="y", labelcolor="#0b0b0b")
fig.suptitle("Easy paper target fills look cheap, but stricter fill rules cost more", x=.02, ha="left", fontsize=15, color="#0b0b0b")
fig.text(.02, .015, f"Live paper trades vs the market tape, Nov 12 - Dec 23, {len(H):,} target exits; missed targets replayed on 1-minute bars. Educational only, not financial advice.", fontsize=8.5, color="#52514e")
fig.tight_layout(rect=(0, .04, 1, .97)); fig.savefig(HERE + "/../charts/t2_targets_cost.png", dpi=130)
