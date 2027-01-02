"""GW10 step 5: session-level market table + fit, Kitagawa mix decomposition (PREREG items 2-3).
python -I <this> <workdir> <outdir>. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
W, O = Path(sys.argv[1]), Path(sys.argv[2]); NY = "America/New_York"
T = pd.read_parquet(W / "lots_w.parquet")
A = T[T.book == "AH"].copy()
# two-sided range after entry, in ATR (tape size regardless of direction)
rows = []
for day in sorted(T.date.unique()):
    b = pd.read_parquet(W / "bars" / f"{day}.parquet"); b["ts"] = b.ts.dt.tz_convert(NY)
    hm = b.ts.dt.strftime("%H:%M")
    cl = "12:59" if day == "2026-12-24" else "15:59"
    for sym in ["SPY", "QQQ"]:
        x = b[(b.symbol == sym) & (hm >= "09:30") & (hm <= cl)].set_index(hm[(b.symbol == sym) & (hm >= "09:30") & (hm <= cl)])
        o = x.open.iloc[0]; a = x.loc["09:50":]; c = x.close.iloc[-1]
        c950 = x.loc[:"09:49"].close.iloc[-1]
        r = {"date": day, "sym": sym, "rth_range%": (x.high.max() - x.low.min()) / o * 100,
             "post950_range%": (a.loc[:"15:55"].high.max() - a.loc[:"15:55"].low.min()) / c950 * 100,
             "950_close%": (c / c950 - 1) * 100, "open_close%": (c / o - 1) * 100}
        if day != "2026-12-24":
            c13 = x.loc[:"12:59"].close.iloc[-1]; r["13_close%"] = (c / c13 - 1) * 100
        rows.append(r)
M = pd.DataFrame(rows)
S = M[M.sym == "SPY"].set_index("date").drop(columns="sym")
Q = M[M.sym == "QQQ"].set_index("date").drop(columns="sym").add_prefix("QQQ ")
wk = lambda d: "W1" if d <= "2026-12-04" else "W2" if d <= "2026-12-11" else "W3" if d <= "2026-12-18" else "W4" if d <= "2026-12-24" else "W5"
A["tl"] = A.has_tgt
sess = A.groupby("date").apply(lambda y: pd.Series({
    "lots": len(y), "R": y.r.sum(), "short%": (y.side == -1).mean() * 100, "tgt%": (y.exit_reason == "target").mean() * 100,
    "tgt% tgt-lots": (y[y.tl].exit_reason == "target").mean() * 100, "reach% tgt-lots": y[y.tl].reach_tgt_day.astype(float).mean() * 100,
    "win%": (y.r > 0).mean() * 100, "MFEh<0.25%": (y.mfe_h < 0.25).mean() * 100,
    "med MFEday ATR": y.mfe_day_atr.median(), "R flat": y[y.exit_reason == "flatten"].r.sum()}))
sess = sess.join(S).join(Q[["QQQ post950_range%", "QQQ rth_range%"]])
sess["wk"] = [wk(d) for d in sess.index]
sess.round(3).to_csv(O / "sessions.csv")
out = ["## Sessions (AH book; SPY / QQQ from 1-min bars)\n\n" + sess.round(2).to_markdown()]
# market fit (W1-W4 fit, W5 residual)
for xcol in ["post950_range%", "rth_range%"]:
    for ycol in ["tgt% tgt-lots", "reach% tgt-lots", "tgt%"]:
        f = sess[sess.wk != "W5"]
        lr = stats.linregress(f[xcol], f[ycol]); rho = stats.spearmanr(sess[xcol], sess[ycol])
        pri = sess[sess.wk.isin(["W3", "W4"])]; w5 = sess[sess.wk == "W5"]
        # lot-weighted fitted means
        fit = lambda d: np.average(lr.intercept + lr.slope * d[xcol], weights=d.lots)
        act = lambda d: np.average(d[ycol], weights=d.lots)
        gap = act(w5) - act(pri); pred = fit(w5) - fit(pri)
        out.append(f"- fit {ycol} ~ SPY {xcol} (W1-W4 sessions, n={len(f)}): slope {lr.slope:+.2f} pts per 1% range, r {lr.rvalue:+.2f}, p {lr.pvalue:.3f}; "
                   f"spearman all 21 {rho.correlation:+.2f}; W5 actual {act(w5):.1f} vs fitted {fit(w5):.1f}; gap vs prior {gap:+.1f}, "
                   f"predicted by range {pred:+.1f} ({pred / gap * 100:.0f}% of gap)")
for ycol in ["tgt% tgt-lots", "reach% tgt-lots"]:
    rho = stats.spearmanr(sess["13_close%"].fillna(0) * 1, sess[ycol]); out.append(f"- spearman {ycol} vs SPY 13:00->close: {rho.correlation:+.2f}")
# Kitagawa by setup: rate = target among target-lots and among all lots; flatten R per lot
def kita(df, val, cell="strategy", lab=""):
    p, c = df[df.wk.isin(["W3", "W4"])], df[df.wk == "W5"]
    sp = p.groupby(cell).size() / len(p); sc = c.groupby(cell).size() / len(c)
    rp = p.groupby(cell)[val].mean(); rc = c.groupby(cell)[val].mean()
    cells = sp.index.union(sc.index)
    sp, sc = sp.reindex(cells, fill_value=0), sc.reindex(cells, fill_value=0)
    rp_f = rp.reindex(cells); rc_f = rc.reindex(cells)
    new = rp_f.isna(); gone = rc_f.isna()
    # NEW cells: composition at their own W5 rate vs prior mean; GONE: composition at prior rate
    pm = p[val].mean()
    rp_f = rp_f.fillna(pm if False else np.nan)
    tot = c[val].mean() - p[val].mean()
    both = ~new & ~gone
    comp = ((sc - sp)[both] * ((rp_f[both] + rc_f[both]) / 2 - pm)).sum()
    within = (((sp + sc) / 2)[both] * (rc_f[both] - rp_f[both])).sum()
    newc = (sc[new] * rc_f[new]).sum() - (sc[new].sum() * pm)  # new setups vs prior average
    gonec = -(sp[gone] * rp_f[gone]).sum() + sp[gone].sum() * pm
    # re-express: remainder term absorbs the renormalisation
    rem = tot - comp - within - newc - gonec
    return (f"| {lab} | {p[val].mean():.3f} | {c[val].mean():.3f} | {tot:+.3f} | {comp:+.3f} | {within:+.3f} | {newc:+.3f} | {gonec:+.3f} | {rem:+.3f} | "
            f"{sc[new].sum()*100:.0f}% |")
A["is_tgt"] = (A.exit_reason == "target").astype(float)
A["flatR"] = np.where(A.exit_reason == "flatten", A.r, 0.0)
A["winf"] = (A.r > 0).astype(float)
A["nw"] = (A.mfe_h < 0.25).astype(float)
A["reach"] = A.reach_tgt_day.astype(float)
out.append("\n## Kitagawa shift-share by setup (prior = W3+W4 vs W5; AH; cells = strategy)\n\n"
           "| outcome | prior | W5 | gap | composition (setups in both) | within-setup | NEW setups vs prior mean | GONE setups | remainder | W5 lots in NEW setups |\n|---|---|---|---|---|---|---|---|---|---|")
out.append(kita(A, "is_tgt", lab="target rate, all lots"))
out.append(kita(A[A.has_tgt], "is_tgt", lab="target rate, target lots"))
out.append(kita(A[A.has_tgt], "reach", lab="reach_tgt_day, target lots"))
out.append(kita(A, "flatR", lab="flatten R per lot"))
out.append(kita(A, "winf", lab="win rate"))
out.append(kita(A, "nw", lab="MFEh < 0.25R share"))
out.append(kita(A, "r", lab="R per lot"))
# within-setup: setups >= 5 lots both periods
p, c = A[A.wk.isin(["W3", "W4"])], A[A.wk == "W5"]
g = pd.DataFrame({"np": p.groupby("strategy").size(), "nc": c.groupby("strategy").size(),
                  "tp": p.groupby("strategy").is_tgt.mean(), "tc": c.groupby("strategy").is_tgt.mean(),
                  "rp": p.groupby("strategy").r.mean(), "rc": c.groupby("strategy").r.mean(),
                  "gp": p[p.has_tgt].groupby("strategy").tgt_r.median(), "gc": c[c.has_tgt].groupby("strategy").tgt_r.median(),
                  "ap": p[p.has_tgt].groupby("strategy").tgt_atr.median(), "ac": c[c.has_tgt].groupby("strategy").tgt_atr.median(),
                  "sap": p.groupby("strategy").stop_atr.median(), "sac": c.groupby("strategy").stop_atr.median()}).dropna(subset=["np", "nc"])
g = g[(g.np >= 5) & (g.nc >= 5)]
out.append(f"\n## Within-setup (setups with >= 5 lots in both periods: {len(g)}; {int(g.nc.sum())} of {len(c)} W5 lots)\n")
out.append(f"- target rate: lower in W5 for {(g.tc < g.tp).sum()}, higher {(g.tc > g.tp).sum()}, equal {(g.tc == g.tp).sum()}; lot-weighted W5 {np.average(g.tc, weights=g.nc):.3f} vs same setups prior {np.average(g.tp, weights=g.nc):.3f}")
out.append(f"- R per lot: lower in W5 for {(g.rc < g.rp).sum()}, higher {(g.rc > g.rp).sum()}; lot-weighted W5 {np.average(g.rc, weights=g.nc):+.3f} vs prior {np.average(g.rp, weights=g.nc):+.3f}")
gg = g.dropna(subset=["gp", "gc"])
out.append(f"- target distance in R (median per setup, W5/prior ratio, {len(gg)} setups with targets): median {np.median(gg.gc / gg.gp):.3f}, range {np.min(gg.gc / gg.gp):.2f}..{np.max(gg.gc / gg.gp):.2f}")
out.append(f"- target distance in ATR ratio: median {np.median(gg.ac / gg.ap):.3f}; stop distance in ATR ratio (all {len(g)}): median {np.median(g.sac / g.sap):.3f}")
g.round(3).to_csv(O / "within_setup.csv")
# new / first-seen setups in W5
first = T.groupby("strategy").date.min()
c2 = c.copy(); c2["new"] = c2.strategy.map(first) >= "2026-12-28"; c2["gen_id"] = c2.strategy.str.startswith("GEN-")
out.append("\n## W5 lots by setup age / origin (AH)\n\n" + c2.groupby(["new", "gen_id", "side"]).apply(lambda y: pd.Series({
    "lots": len(y), "R": y.r.sum(), "tgt%": y.is_tgt.mean() * 100, "win%": y.winf.mean() * 100})).round(2).to_markdown())
txt = "Educational only — not financial advice\n\nSource: Live (AH = Testing A–H pooled, every lot), LR8 R; SPY/QQQ 1-min bars.\n\n" + "\n".join(out)
(O / "decomp.md").write_text(txt); print(txt)
