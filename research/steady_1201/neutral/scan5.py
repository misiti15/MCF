"""FIT-only descriptive: gap-oriented gross. Side = against the overnight residual gap (gap reversal), entry at 09:45 /
10:00 / 10:30, exit 15:55 (k=6 stop, no target). Gross bps, stock-leg-only cost and pair cost. Educational only."""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evlib as V
F = V.load(("FIT",), fam="fx")
VA = V.variants("fx"); VI = {v: i for i, v in enumerate(VA)}
for k in (0, 1):
    vr, vc = VI[(0, k, 1, 2)], VI[(1, k, 1, 2)]
    same = np.sign(F.zg) == np.sign(F.zo)
    F["gg"] = np.where(same, F[f"g{vr}"], F[f"g{vc}"])   # trade against the gap
    F["half"] = np.where(F.date < "2025-07-01", "A", "B")
    for t in (14, 29, 59):
        G = F[F.t == t]
        q = pd.qcut(G.zg.abs().rank(method="first"), 5, labels=False)
        print("k", V.FAM["fx"][0][k], "t", t, " ".join(f"{G.zg.abs()[q == i].median():.2f}:{G.gg[q == i].mean():.1f}/{G.gg[(q == i) & (G.half == 'A')].mean():.1f}/{G.gg[(q == i) & (G.half == 'B')].mean():.1f}" for i in range(5)))
