"""GW17 Part B POST HOC (labelled, not pre-registered; written after the B3 preview showed gating WIDENS the backtest-vs-Live
gap): variant ALL+SPREADCOST = the ALL gates plus the proxy's predicted quoted spread charged on every kept trade
(min(exp(mu), pass limit) bp x price / stop distance, full spread per round trip, as GW4 / posthoc_a), and an ETB
sanity split (shorts on names the record calls always-ETB vs sometimes / never). Educational only - not financial advice."""
import glob, json, sys
from math import erf, sqrt
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from mcf.analytics.robust import day_t
from mcf.research.gates import GEOMK
D, O = sys.argv[1], sys.argv[2]
exec(open(__file__.replace("posthoc_b.py", "score_b.py")).read().split("rows = []")[0].split("D, O = sys.argv[1], sys.argv[2]", 1)[1])
mu = X @ beta
limbp = np.minimum(30.0, 0.25 * stop / x.close * 1e4)
x["sp_r"] = np.minimum(np.exp(mu), limbp) / 1e4 * x.close / stop
x["r_sc"] = x.r - x.sp_r
T = pd.read_csv(f"{O}/b_per_setup.csv")
rows = []
for s, g in x.groupby("setup"):
    if len(g) < 30: continue
    w = g.w_all
    rows.append({"setup": s, "U": g.r.mean(), "ALL": (w * g.r).sum() / w.sum() if w.sum() > 0 else np.nan,
                 "ALL_SC": (w * g.r_sc).sum() / w.sum() if w.sum() > 0 else np.nan, "U_SC": g.r_sc.mean(), "mean_spread_r_kept": (w * g.sp_r).sum() / max(w.sum(), 1e-9)})
P = pd.DataFrame(rows).set_index("setup")
T = T.set_index("setup").join(P[["U_SC", "ALL_SC", "mean_spread_r_kept"]])
J = T.dropna(subset=["live_avg"])
out = {"mean_spread_r_kept": round(P.mean_spread_r_kept.mean(), 4),
       "mean_U": round(P.U.mean(), 4), "mean_ALL": round(P.ALL.mean(), 4), "mean_ALL_SC": round(P.ALL_SC.mean(), 4), "mean_U_SC": round(P.U_SC.mean(), 4),
       "share_ALL_SC_gt_U": round((P.ALL_SC > P.U).mean(), 3), "share_ALL_SC_gt_U_SC": round((P.ALL_SC > P.U_SC).mean(), 3),
       "live_setups": int(len(J)), "rank_corr_live_ALL_SC": round(J.live_avg.rank().corr(J.ALL_SC.rank()), 3) if len(J) > 4 else None,
       "mean_live_minus_ALL_SC": round((J.live_avg - J.ALL_SC).mean(), 4), "mean_abs_gap_live_ALL_SC": round((J.live_avg - J.ALL_SC).abs().mean(), 4)}
sh = x[x.side == "short"].copy(); cls = sh.symbol.map(share)
for nm, m in (("always_ETB", cls == 1), ("sometimes", (cls > 0) & (cls < 1)), ("never_or_absent", cls.fillna(0) == 0)):
    g = sh[m]
    out[f"shorts_{nm}"] = dict(n=int(len(g)), avg=round(g.r.mean(), 4) if len(g) else None,
                               day_t=round(day_t(g.groupby("date").r.mean().tolist()), 2) if len(g) > 30 else None)
# in-record days only (exact flag, 11-04..12-03 inside the frames)
g = sh[inrec.loc[sh.index].values]; ex = exact.loc[g.index].fillna(0).values
out["shorts_in_record_days"] = {"n": int(len(g)), "etb_ok_avg": round(g[ex == 1].r.mean(), 4) if len(g) else None,
                                "etb_blocked_avg": round(g[ex != 1].r.mean(), 4) if (ex != 1).any() else None, "blocked_n": int((ex != 1).sum())}
T[["U_SC", "ALL_SC", "mean_spread_r_kept"]].round(4).to_csv(f"{O}/posthoc_b_per_setup.csv")
json.dump(out, open(f"{O}/posthoc_b.json", "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
