"""FIT-only scan 1: unfiltered exit variants by direction / lookback / Z. Counted as configs. Educational only."""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evlib as V
F = V.load(("FIT",))
CM = V.cost_matrix(F)
print(len(F), F.date.nunique())
rows = []
for v, (di, ki, fi, ti) in enumerate(V.VAR):
    w = V.KS[ki] * F.u_bps.values
    net = (F[f"g{v}"].values - CM[:, v]) / w
    for (L, Z), g in F.groupby(["L", "Z"]).groups.items():
        g = np.asarray(g)
        rows.append(dict(dir="rev" if di == 0 else "cont", k=V.KS[ki], f=V.FS[fi], T=V.TS[ti], L=L, Z=Z, n=len(g),
                         gross_bps=F[f"g{v}"].values[g].mean(), cost_bps=CM[g, v].mean(), grossR=(F[f"g{v}"].values[g] / w[g]).mean(),
                         netR=net[g].mean()))
R = pd.DataFrame(rows).round(3)
print(R.sort_values("netR", ascending=False).head(25).to_string())
print(R.groupby(["dir", "L", "Z"]).gross_bps.mean().unstack().round(2))
