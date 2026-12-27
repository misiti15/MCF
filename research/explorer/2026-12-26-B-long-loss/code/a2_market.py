"""B15 S2 MARKET: how much of the Live long loss is the tape (market + group), by day, by kind of name, by beta choice, against the average liquid stock, long vs short.
Source: Live. Diagnosis only. Default leaves out the two sessions with cut-off bars (12-02, 12-15); argument "all" keeps them (as pre-registered, writes a2_*_all17.csv). Writes results/a2_*.csv; every stat() call is one counted cell.
Educational only - not financial advice."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
from lib15 import load, stat, flip_p, RES, EXCL
from a2_defs import INV, LEV, CUT
S = Path(os.environ["B15"]); N = [0]
def cell(tab, x, **k):
    N[0] += 1; o = dict(tab=tab, **k); s = stat(x.v, x.date) if len(x) else {}; return {**o, **s}
def cells(tab, x, cols, **k): return [cell(tab, x.assign(v=x[c]), part=c, **k) for c in cols]
ALL = "all" in sys.argv[1:]; TAG = "_all17" if ALL else ""
def out(rows, name): d = pd.DataFrame(rows).round(4); d.to_csv(RES / f"a2_{name}{TAG}.csv", index=False); return d
x = load(); x = x if ALL else x[~x.date.isin(CUT)].copy(); x["sd"] = np.where(x.side == 1, "long", "short"); x["per"] = np.where(x.arena, "ARENA", "PRE"); x["mg"] = x.market + x.group
x["kind"] = np.where(x.symbol.isin(INV), "inverse/vol ETF", np.where(x.symbol.isin(LEV), "leveraged long ETF", "stock + plain ETF"))
x["spy_bp"], x["avg_bp"], x["own_bp"] = x.ret_spy * 1e4, x.ret_avg * 1e4, x.ret_own * 1e4; x["hold"] = (x["xs"] - x.es) / 60
x["spy60_bp"], x["spyeod_bp"] = x.spy_60 * x.atrp * 1e4, x.spy_eod * x.atrp * 1e4
P = ["r", "market", "group", "mg", "pick", "trading", "avg_stock"]; G = lambda q, *c: q.groupby(list(c), sort=True)
# 1 headline by side x period, with sensitivities
R = []
for (p, s), g in G(x, "per", "sd"):
    R += cells("all", g, P, per=p, side=s)
    R += cells("without 11-25" if p == "PRE" else "without fault/half days", g[g.date != "2026-11-25"] if p == "PRE" else g[~g.date.isin(EXCL)], P, per=p, side=s)
    for c in ("market", "group", "mg", "avg_stock"): w = g.groupby("date")[c].sum().idxmin(); R += cells(f"without its worst day", g[g.date != w], [c], per=p, side=s, note=w)
    R += [cell("each part clipped +-3R", g.assign(v=g[c].clip(-3, 3)), part=c, per=p, side=s) for c in ("market", "group", "mg", "avg_stock")]
H = out(R, "headline"); print(H[["tab", "per", "side", "part", "n", "days", "avg", "t", "day_t", "wo_best", "best_share", "note"]].to_string())
for p in ("PRE", "ARENA"):
    for s in ("long", "short"):
        g = x[(x.per == p) & (x.sd == s)]; print("flip p", p, s, {c: round(flip_p(g[c], g.date), 4) for c in ("market", "group", "mg", "avg_stock")})
# 2 raw drift in basis points (not signed by side); benchmark = SPY over the same length of hold from every minute of the same day (09:50 on)
M = {}
for d in sorted(x.date.unique()):
    b = pd.read_parquet(S / f"bars/1min-{d}.parquet", columns=["symbol", "ts", "open", "close"], filters=[("symbol", "==", "SPY")]); t = b.ts.dt.tz_convert("America/New_York"); b["m"] = t.dt.hour * 60 + t.dt.minute - 570; b = b[(b.m >= 0) & (b.m < 390)].sort_values("m")
    M[d] = np.r_[b.open.iloc[0], b.set_index("m").close.reindex(range(390)).ffill()]
end = {d: 390 if d not in ("2026-11-27", "2026-12-24") else 210 for d in M}
def bench(d, h):                     # mean SPY move over h minutes from all start minutes 20..end-h
    a, e = M[d], end[d]; h = int(min(max(h, 0), e - 25)); i = np.arange(20, e - h); return (a[i + h] / a[i] - 1).mean() * 1e4
hh = ((x["xs"] // 60) - (x.es // 60)).clip(0); x["bench_bp"] = [bench(d, h) for d, h in zip(x.date, hh)]; x["timing_bp"] = x.spy_bp - x.bench_bp
c60 = {d: bench(d, 60) for d in M}; x["bench60_bp"] = x.date.map(c60); x["timing60_bp"] = x.spy60_bp - x.bench60_bp
R = []
for (p, s), g in G(x, "per", "sd"): R += cells("drift bp", g, ["spy_bp", "bench_bp", "timing_bp", "spy60_bp", "bench60_bp", "timing60_bp", "spyeod_bp", "avg_bp", "own_bp"], per=p, side=s, med_hold=g.hold.median())
D = out(R, "drift"); print(D[["per", "side", "part", "n", "avg", "t", "day_t", "wo_best", "med_hold"]].to_string())
# market R in the window of the day tape vs of when we bought
x["mk_day"] = x.w * x.beta * x.bench_bp / 1e4; x["mk_timing"] = x.market - x.mk_day; R = []
for (p, s), g in G(x, "per", "sd"): R += cells("market R split", g, ["mk_day", "mk_timing"], per=p, side=s)
T = out(R, "market_timing"); print(T[["per", "side", "part", "n", "avg", "t", "day_t", "wo_best"]].to_string())
# 3 beta choice moves the border only
R = []
for (p, s), g in G(x, "per", "sd"):
    for nm, be in (("raw 40-day", g.beta), ("half to 1", .5 * g.beta + .5), ("1.0", 1.)):
        q = g.assign(market=g.w * be * g.ret_spy); q["group"] = q.mg - q.market; R += cells("beta " + nm, q, ["market", "group"], per=p, side=s)
B = out(R, "beta"); print(B[["tab", "per", "side", "part", "n", "avg", "t", "day_t", "wo_best", "best_share"]].to_string())
# 4 kind of name
R = []
for (p, s, k), g in G(x, "per", "sd", "kind"): R += cells("kind", g, P, per=p, side=s, kind=k, med_beta=g.beta.median(), med_hold=g.hold.median(), symbols=g.symbol.nunique())
E = out(R, "kind"); print(E[["per", "side", "kind", "part", "n", "days", "avg", "t", "day_t", "wo_best", "best_share", "total", "med_beta", "symbols"]].to_string())
# 5 which way the lot really leaned, and tape after entry (mechanical, known only afterwards)
x["tape"] = pd.cut(x.spy_bp, [-1e9, -10, 10, 1e9], labels=["SPY fell >10bp in window", "flat", "SPY rose >10bp"]).astype(str); R = []
for (p, s, k), g in G(x, "per", "sd", "tape"): R += cells("tape", g, ["r", "market", "mg", "pick", "trading"], per=p, side=s, kind=k)
x["lean"] = np.where(x.side * x.beta > 0, "leans long", "leans short")
for (p, k), g in G(x, "per", "lean"): R += cells("lean", g, ["r", "market", "mg", "pick", "trading"], per=p, side="both", kind=k)
Q = out(R, "tape"); print(Q[["tab", "per", "side", "kind", "part", "n", "days", "avg", "day_t", "wo_best"]].to_string())
# 6 by day
R = []
for d, g in x.groupby("date"):
    a = M[d]; e = end[d]; o = dict(date=d, per=g.per.iloc[0], spy_day_bp=(a[e] / a[0] - 1) * 1e4, spy_after950_bp=(a[e] / a[20] - 1) * 1e4)
    for s, q in g.groupby("sd"): o[s + "_n"] = len(q); o.update({f"{s}_{c}": q[c].sum() for c in P}); o[s + "_spy_bp"] = q.spy_bp.mean(); N[0] += 8
    R.append(o)
Y = pd.DataFrame(R).round(2); Y.to_csv(RES / f"a2_by_day{TAG}.csv", index=False); print(Y[Y.per == "ARENA"].drop(columns="per").to_string())
for p, y in Y.groupby("per"):
    print(p, "days", len(y), "SPY after 9:50 mean bp", round(y.spy_after950_bp.mean(), 1), "t", round(y.spy_after950_bp.mean() / y.spy_after950_bp.std() * len(y) ** .5, 2), "up days", int((y.spy_after950_bp > 0).sum()), "| long net<0 days", int((y.long_r < 0).sum()), "long market<0 days", int((y.long_market < 0).sum()), "long mg<0 days", int((y.long_mg < 0).sum()), "| days long net<0 though mg>=0:", int(((y.long_r < 0) & (y.long_mg >= 0)).sum()))
    print("   corr day avg: long net ~ long mg", round(np.corrcoef(y.long_r / y.long_n, y.long_mg / y.long_n)[0, 1], 2), "| long mg ~ short mg", round(np.corrcoef(y.long_mg / y.long_n, y.short_mg / y.short_n)[0, 1], 2), "| long mg ~ SPY after 9:50", round(np.corrcoef(y.long_mg / y.long_n, y.spy_after950_bp)[0, 1], 2), "| long net ~ short net", round(np.corrcoef(y.long_r / y.long_n, y.short_r / y.short_n)[0, 1], 2)); N[0] += 10
# 7 symmetry: long + short on the same days (equal weight day means); a pure tape effect cancels, a standing cost doubles
R = []
for p, g in x.groupby("per"):
    for c in P:
        m = g.pivot_table(index="date", columns="sd", values=c, aggfunc="mean").dropna()
        for nm, v in (("half (long+short): both lose", (m.long + m.short) / 2), ("half (long-short): the side", (m.long - m.short) / 2)): R.append(cell(nm, pd.DataFrame(dict(date=v.index, v=v.values)), per=p, part=c))
Z = out(R, "symmetry"); print(Z[["tab", "per", "part", "n", "avg", "day_t", "wo_best"]].to_string())
# 8 ARENA minus PRE per part, longs and shorts (clustered)
R = []
for s, g in x.groupby("sd"):
    for c in P + ["spy_bp", "avg_bp"]: a, b = [stat(q[c], q.date) for q in (g[g.arena], g[~g.arena])]; N[0] += 1; R.append(dict(side=s, part=c, pre=b["avg"], arena=a["avg"], diff=a["avg"] - b["avg"], t=(a["avg"] - b["avg"]) / np.hypot(a["se"], b["se"])))
print(out(R, "change").to_string()); print("CELLS", N[0])
