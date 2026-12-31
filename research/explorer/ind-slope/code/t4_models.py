"""T4 of I9 slope / trend (PREREG.md), part B: per-month paired skill of PLUS over FULL and FULL over NOSLOPE, and the decay of the SAME probabilities (fitted on the
next-bar label by `t2.py fit`) against the longer labels close(b+2), close(b+3) > close(b). Source of every number: 2-year backtest bars.
usage: t4_models.py PACK_DIR T2_DIR RESULTS_DIR       after `t2.py fit` (T2_DIR = its T2OUT: {FULL,NOSLOPE,PLUS}_<month>.npy and idx_<month>.npy)
       env DRY=1 = code test on the sample pack (labels shuffled within day, made-up folds, the same as t2.py's; sl14lib.py). Never a result.
Configurations: 2 comparisons x 2 horizons (h = 2, 3) = 4 planned. The h = 1 rows are the T2 primaries again, by month: not new configurations.
Months: 16 full months when the pack ends 2026-12-30 or later (bars 12 of 16 / 10 of 16); the 15-month figure to November (I1-I7) next to it; otherwise December is shown, not counted.
Rows where a version has no prediction (no finite input row in t2.py) are left out of both sides of a pair and counted.
Writes RESULTS/t4_models_months.csv, t4_models_horizon.csv. Last line: "configs 4". Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import ielib as L, sl14lib as S
P, T2 = map(Path, sys.argv[1:3]); R = S.resdir(sys.argv[3]); pk = S.load(P); PART = S.part_month(pk); CMP = [("PLUS", "FULL"), ("FULL", "NOSLOPE")]; M, D = [], []; nopred = 0; ND, NS, ACC = len(pk.dates), len(pk.sym), {}


def two_way(q):
    """day-and-ticker t (var_day + var_ticker - var_row, the formula of sl14lib.robust) from the day x ticker sums of g = loss(b) - loss(a) and z = loss(b)"""
    g, z = q[0].reshape(ND, NS), q[1].reshape(ND, NS); s = g.sum() / z.sum(); v = 0
    for ax in (1, 0): a, b = g.sum(ax), z.sum(ax); u = b > 0; e = (a - s * b)[u]; G = int(u.sum()); v += (e ** 2).sum() * G / max(G - 1, 1) / z.sum() ** 2
    return s / max(v - (q[2][0] - 2 * s * q[2][1] + s * s * q[2][2]) / z.sum() ** 2, 1e-30) ** .5



for m, tr, te in pk.folds():
    idx = np.load(T2 / f"idx_{m}.npy"); assert np.array_equal(idx, te), f"{m}: T2_DIR was not fitted on this pack / these folds"; p = {v: np.load(T2 / f"{v}_{m}.npy").astype(np.float64) for v in ("FULL", "NOSLOPE", "PLUS")}
    ok = np.all([np.isfinite(x) for x in p.values()], 0); nopred += int((~ok).sum()); tick = pk.s(te)
    for h in (1, 2, 3):
        y = pk.up[h][te].astype(np.float64); k = np.isfinite(y) & ok; y = y[k]; d = pk.dayof(te)[k]; u, j = np.unique(d, return_inverse=True)
        for a, b in CMP:
            pa, pb = p[a][k], p[b][k]; (ba, la), (bb, lb) = L.bl(pa, y), L.bl(pb, y); s, sl = L.skill(ba, bb, d), L.skill(la, lb, d); z = L.logit(pa) - L.logit(pb)
            shift = 100 * 2 * (pa - pb).mean() * (y.mean() - (pa + pb).mean() / 2) / bb.mean()     # part of the skill that is only a level shift, not sorting
            M.append(dict(comparison=f"{a} over {b}", h=h, month=m, source=S.SRC, partial=m == PART, days=len(u), n=len(y), up_rate=y.mean(), mean_p=pb.mean(), brier_skill=s["skill"], lo=s["lo"], hi=s["hi"], t=s["t"], logloss_skill=sl["skill"], level_shift_part=shift, corr_added_vs_miss=np.corrcoef(z, y - pb)[0, 1] if z.std() > 0 else np.nan))
            D.append(pd.DataFrame(dict(comparison=f"{a} over {b}", h=h, month=m, day=u, n=np.bincount(j), ba=np.bincount(j, ba), bb=np.bincount(j, bb), la=np.bincount(j, la), lb=np.bincount(j, lb))))
            g = bb - ba; q = ACC.setdefault((f"{a} over {b}", h), [np.zeros(ND * NS), np.zeros(ND * NS), np.zeros(3)]); c = d * NS + tick[k]; q[0] += np.bincount(c, g, ND * NS); q[1] += np.bincount(c, bb, ND * NS); q[2] += [(g * g).sum(), (g * bb).sum(), (bb * bb).sum()]
M = pd.DataFrame(M); M.to_csv(R / "t4_models_months.csv", index=False, float_format="%.6g"); D = pd.concat(D); O = []
for (c, h), g in D.groupby(["comparison", "h"], sort=False):
    s = L.skill(g.ba.to_numpy(), g.bb.to_numpy(), g.day.to_numpy()); s["n"] = int(g.n.sum()); l = L.skill(g.la.to_numpy(), g.lb.to_numpy(), g.day.to_numpy()); a = M[(M.comparison == c) & (M.h == h)]; f = a[~a.partial]; f15 = a[a.month <= "2026-11"]; dec = a[a.month == "2026-12"]; nf = len(f)
    gd, zd = g.bb.to_numpy() - g.ba.to_numpy(), g.bb.to_numpy(); sk = gd.sum() / zd.sum(); w = np.argsort(-gd)[2:]
    O.append(dict(comparison=c, h=h, fitted_on="h1", source=S.SRC, configuration="the T2 primary again, not counted" if h == 1 else "planned", **s, t_day_ticker=two_way(ACC[(c, h)]), wo_top2_days=100 * gd[w].sum() / zd[w].sum() if len(w) else np.nan, logloss_skill=l["skill"], logloss_t=l["t"],
                  full_months=nf, months_pos=int((f.brier_skill > 0).sum()), share_pos=(f.brier_skill > 0).mean(), bar_strong=int(np.ceil(.75 * nf)), bar_useful=int(np.ceil(.60 * nf)), months_to_nov=len(f15), months_pos_to_nov=int((f15.brier_skill > 0).sum()),
                  months_corr_neg=int((f.corr_added_vs_miss < 0).sum()), worst_month=f.brier_skill.min(), level_shift_part=float(np.average(a.level_shift_part, weights=a.n)), dec_skill=float(dec.brier_skill.iloc[0]) if len(dec) else np.nan, dec_counted=PART is None, rows_without_a_prediction=nopred))
O = pd.DataFrame(O); O.to_csv(R / "t4_models_horizon.csv", index=False, float_format="%.6g"); pd.set_option("display.width", 260); n = int((O.h > 1).sum()); assert n == 4
if S.DRY: print("ran (DRY):", len(O), "rows in t4_models_horizon.csv,", len(M), "month rows;", S.DRYMSG)
else: print(O.round(4).to_string()); print(M.pivot_table(index="month", columns=["comparison", "h"], values="brier_skill").round(4).to_string())
print("configs", n, f"(T4 part B: PLUS over FULL and FULL over NOSLOPE at h = 2, 3, same h = 1 fits; {S.SRC} bars); rows without a prediction:", nopred)
