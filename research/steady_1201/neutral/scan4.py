"""FIT-only: family X continuation (with the residual since open) by |zo| threshold x decision time; gross, cost, net R.
FIT-A = 2024-10 + 2025-03..06, FIT-B = 2025-07..09 shown separately. Educational only."""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evlib as V
F = V.load(("FIT",), fam="fx")
VA = V.variants("fx"); VI = {v: i for i, v in enumerate(VA)}; KS = V.FAM["fx"][0]
CM = V.cost_matrix(F, fam="fx")
F["half"] = np.where(F.date < "2025-07-01", "A", "B")
F["azo"] = F.zo.abs()
rows = []
for key, v in VI.items():
    if key[0] != 1:
        continue
    g = F[f"g{v}"].values; c = CM[:, v]; w = KS[key[1]] * F.u_bps.values
    net = (g - c) / w
    for th in (1.0, 1.5, 2.0, 2.5, 3.0):
        for tt in (14, 29, 59, 119, 179, 239, 299, -1):
            m = (F.azo.values >= th) & ((F.t.values == tt) if tt >= 0 else True)
            for h in ("A", "B"):
                mm = m & (F.half.values == h)
                rows.append(dict(key=key, th=th, t=tt, half=h, n=mm.sum(), gross=g[mm].mean(), cost=c[mm].mean(), netR=net[mm].mean()))
R = pd.DataFrame(rows)
P = R.pivot_table(index=["key", "th", "t"], columns="half", values=["n", "gross", "cost", "netR"])
P.columns = [f"{a}_{b}" for a, b in P.columns]
P = P.round(3)
print(P[(P.n_A >= 100)].sort_values("netR_A", ascending=False).head(30).to_string())
print(P.xs(-1, level="t").to_string())
