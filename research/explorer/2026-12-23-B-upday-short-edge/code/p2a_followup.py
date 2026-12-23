"""Part 2a follow-up on saved per-trade rows (up days). Descriptive, post hoc. Educational only - not financial advice."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import mannwhitneyu
sys.path[:0] = [str(Path(__file__).parent)]
from common import Panel, stats
OUT = Path(__file__).parents[1] / "results"; P = Panel(); T = pd.read_pickle(sys.argv[1]); S = pd.read_csv(OUT / "p2a_by_setup.csv"); o = {}
f = lambda x: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()}
for g in ("six", "upctx22", "other83"):
    y = T[T.grp == g]; ds = y.groupby("d").r.sum().sort_values(ascending=False)
    o[g] = {"r": f(stats(y.r, y.d)), "ctrl": f(stats(y.c, y.d)), "excess": f(stats(y.r - y.c, y.d)), "top_days": {P.days[i]: round(v, 1) for i, v in ds.head(4).items()}}
    z = y[P.days[y.d] != "2025-04-07"]; o[g]["no_apr7"] = {"r": f(stats(z.r, z.d)), "ctrl": f(stats(z.c, z.d)), "excess": f(stats(z.r - z.c, z.d))}
    for nm, sp in (("fit", z.d.map(lambda i: P.days[i] <= "2025-12-31")), ("valid", z.d.map(lambda i: P.days[i] > "2025-12-31"))):
        w = z[sp]; o[g]["no_apr7"][nm] = {"r": f(stats(w.r, w.d)), "excess": f(stats(w.r - w.c, w.d))}
y = T[T.d == int(np.flatnonzero(P.days == "2025-04-07")[0])]
o["apr7_by_group"] = y.groupby("grp")[["r", "c", "after", "before"]].agg("mean").round(3).assign(n=y.groupby("grp").size()).to_dict("index")
# trade level: R and control vs SPY move after entry, up days, unique (date, bar) cells
for g in ("six", "upctx22", "other83"):
    z = T[(T.grp == g)].dropna(subset=["after"]); o[g]["spearman_trade_r_after"] = round(z.r.corr(z.after, "spearman"), 3); o[g]["spearman_trade_excess_after"] = round((z.r - z.c).corr(z.after, "spearman"), 3)
    o[g]["by_after_bucket"] = {str(k): [len(v), round(v.r.mean(), 3), round(v.c.mean(), 3), round((v.r - v.c).mean(), 3)] for k, v in z.groupby(pd.cut(z.after, [-9, -.25, 0, .25, .5, 1, 20]), observed=True)}
q = S[S.up_n >= 30]
for m in ("up_after", "upx_after", "upx_after_dayeq", "upx_ctrl", "upx_excess"):
    a_, b_, c_ = (q[q.grp == g][m].dropna() for g in ("six", "upctx22", "other83"))
    o[f"p_{m}"] = {"six_vs_22": float(f"{mannwhitneyu(a_, b_)[1]:.2g}"), "six_vs_83": float(f"{mannwhitneyu(a_, c_)[1]:.2g}"), "22_vs_83": float(f"{mannwhitneyu(b_, c_)[1]:.2g}")}
t = np.asarray(P.a["tod"]); h = np.isin(P.days, ["2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27"])[np.asarray(P.day)]
o["panel_rows_after_1300_on_half_days"] = int((h & (t > 1300)).sum())
o["six_all_days"] = S[S.grp == "six"][["pool_id", "all_n", "all_avg", "all_t", "all_wo_best", "all_best_share", "upx_n", "upx_avg", "upx_t", "upx_wo_best", "upx_best_share"]].to_dict("records")
(OUT / "p2a_followup.json").write_text(json.dumps(o, indent=1, default=float)); print(json.dumps(o, default=float).replace('"', "").replace("}, ", "},\n"))
