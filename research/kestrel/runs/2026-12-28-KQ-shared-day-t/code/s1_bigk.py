"""KQ-02 SKEPTIC 1 - post hoc, not pre-registered: large-K (200,000 worlds) size of the day t (c) and the
session-clustered lot t (CR1), both vs t(D-1), for the arena book. No inner bootstrap. Seed 70122899.
Source: Live, resampled sessions; R after LR8 costs. Rule-change note: ARENA rulebook from 12-02; LR8 on one basis.
Usage: python code/s1_bigk.py <run folder>.  Educational only - not financial advice."""
import sys
import numpy as np
import pandas as pd
RUN = sys.argv[1]
L = pd.read_csv(f"{RUN}/data/lots.csv.gz", low_memory=False)
L = L[(L.dup == 0) & (L.graveyard == 0)]
rng = np.random.default_rng(70122899)
rows = []
for w, (lo, hi, tc) in {"ALL": ("2026-10-06", "2026-12-24", 2.00324), "PRE": ("2026-10-06", "2026-12-01", 2.02269)}.items():
    g = L[(L.date >= lo) & (L.date <= hi)].groupby("date").r.agg(["size", "sum"])
    n, T = g["size"].to_numpy(float), g["sum"].to_numpy()
    D, K = len(n), 200000
    th0, md0 = T.sum() / n.sum(), (T / n).mean()

    def tt(nn, TT, tl, td):
        mm = TT / nn
        t_c = (mm.mean(1) - td) / (mm.std(1, ddof=1) / np.sqrt(D))
        th = TT.sum(1) / nn.sum(1)
        se = np.sqrt(D / (D - 1) * ((TT - th[:, None] * nn) ** 2).sum(1)) / nn.sum(1)
        return t_c, (th - tl) / se
    sg = rng.choice([-1.0, 1.0], size=(K, D))
    c1, f1 = tt(np.broadcast_to(n, (K, D)), sg * T, 0, 0)
    i = rng.integers(0, D, size=(K, D))
    c2, f2 = tt(n[i], T[i], th0, md0)
    rows.append(dict(window=w, K=K, c_PL1=(abs(c1) > tc).mean(), c_PL2=(abs(c2) > tc).mean(), cr1_PL1=(abs(f1) > tc).mean(),
                     cr1_PL2=(abs(f2) > tc).mean(), cr1_PL2_too_high=(f2 > tc).mean(), cr1_PL2_too_low=(f2 < -tc).mean(),
                     label="post hoc, not pre-registered", source="Live, resampled sessions; R after LR8 costs",
                     rule_note="ARENA rulebook from 12-02 (W-ALL = two regimes pooled); LR8 re-costed on one basis"))
pd.DataFrame(rows).round(5).to_csv(f"{RUN}/results/s1_bigk_size.csv", index=False)
print(pd.DataFrame(rows).to_string())
