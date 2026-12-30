"""I5 T4 part B (I3's t4_models.py): per-month paired skill of PLUS over FULL and FULL over NO-RS, and the decay of the SAME probabilities (fitted on
horizon 1 by t2.py) against the longer labels close(b+2), close(b+3) > close(b) [planned: 2 comparisons x 2 horizons = 4]. 2-year backtest bars.
usage: t4_models.py PACK_DIR T2_DIR RESULTS_DIR       after `t2.py fit`; env DRY=1 = code test on a sample pack.       Educational only - not financial advice.
Writes RESULTS/t4_models_months.csv, t4_models_horizon.csv. 15 full months count; December is shown, not counted."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import ielib as L, rslib as RL
P, T2, R = map(Path, sys.argv[1:4]); pk = RL.load(P); PART = "2026-12"; CMP = [("PLUS", "FULL"), ("FULL", "NO-RS")]; M, D = [], []
for m, tr, te in pk.folds():
    idx = np.load(T2 / f"idx_{m}.npy"); assert np.array_equal(idx, te); p = {v: np.load(T2 / f"{v}_{m}.npy").astype(np.float64) for v in ("FULL", "NO-RS", "PLUS")}; assert all(np.isfinite(x).all() for x in p.values())
    for h in (1, 2, 3):
        y = pk.up[h][te].astype(np.float64); k = np.isfinite(y); y = y[k]; d = pk.dayof(te)[k]; u, j = np.unique(d, return_inverse=True)
        for a, b in CMP:
            pa, pb = p[a][k], p[b][k]; (ba, la), (bb, lb) = L.bl(pa, y), L.bl(pb, y); s, sl = L.skill(ba, bb, d), L.skill(la, lb, d); z = L.logit(pa) - L.logit(pb)
            shift = 100 * 2 * (pa - pb).mean() * (y.mean() - (pa + pb).mean() / 2) / bb.mean()     # part of the skill that is only a level shift, not sorting
            M.append(dict(comparison=f"{a} over {b}", h=h, month=m, partial=m == PART, days=len(u), n=len(y), up_rate=y.mean(), mean_p=pb.mean(), brier_skill=s["skill"], lo=s["lo"], hi=s["hi"], t=s["t"], logloss_skill=sl["skill"], level_shift_part=shift, corr_added_vs_miss=np.corrcoef(z, y - pb)[0, 1] if z.std() > 0 else np.nan))
            D.append(pd.DataFrame(dict(comparison=f"{a} over {b}", h=h, month=m, day=u, n=np.bincount(j), ba=np.bincount(j, ba), bb=np.bincount(j, bb), la=np.bincount(j, la), lb=np.bincount(j, lb))))
M = pd.DataFrame(M); M.to_csv(R / "t4_models_months.csv", index=False, float_format="%.6g"); D = pd.concat(D); O = []
for (c, h), g in D.groupby(["comparison", "h"], sort=False):
    s = L.skill(g.ba.to_numpy(), g.bb.to_numpy(), g.day.to_numpy()); s["n"] = int(g.n.sum()); l = L.skill(g.la.to_numpy(), g.lb.to_numpy(), g.day.to_numpy()); f = M[(M.comparison == c) & (M.h == h) & ~M.partial]
    O.append(dict(comparison=c, h=h, fitted_on="h1", **s, logloss_skill=l["skill"], logloss_t=l["t"], full_months=len(f), months_pos=int((f.brier_skill > 0).sum()), share_pos=(f.brier_skill > 0).mean(), months_corr_neg=int((f.corr_added_vs_miss < 0).sum()), worst_month=f.brier_skill.min(), level_shift_part=float(np.average(M[(M.comparison == c) & (M.h == h)].level_shift_part, weights=M[(M.comparison == c) & (M.h == h)].n)), dec_skill=float(M[(M.comparison == c) & (M.h == h) & M.partial].brier_skill.iloc[0])))
O = pd.DataFrame(O); O.to_csv(R / "t4_models_horizon.csv", index=False, float_format="%.6g"); pd.set_option("display.width", 250)
if RL.DRY: print("ran (DRY):", len(O), "rows")
else: print(O.round(4).to_string()); print(M.pivot_table(index="month", columns=["comparison", "h"], values="brier_skill").round(4).to_string())
print("DONE")
