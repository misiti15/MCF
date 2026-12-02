"""FIT-only descriptive, family X: gross (bps) of the reversion side by feature quintile and decision time. Educational only."""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evlib as V
F = V.load(("FIT",), fam="fx")
VA = V.variants("fx"); VI = {v: i for i, v in enumerate(VA)}
CM = V.cost_matrix(F, fam="fx")
print(len(F))
F["azo"] = F.zo.abs(); F["azg"] = F.zg.abs(); F["sg_gap"] = np.sign(F.zo) * F.zg; F["sg_etf"] = np.sign(F.zo) * F.etf_z
F["sg_spy"] = np.sign(F.zo) * F.spy_ret_bps; F["sg_z30"] = np.sign(F.zo) * F.z30
for key in [(0, 1, 1, 2), (0, 1, 1, 1), (0, 0, 0, 2)]:
    v = VI[key]; F["g"] = F[f"g{v}"]; F["c"] = CM[:, v]
    print("=== variant", key, "rev gross", round(F.g.mean(), 2), "cost", round(F.c.mean(), 1))
    print("by t", F.groupby("t").g.mean().round(1).to_dict())
    for col in ["azo", "azg", "sg_gap", "sg_etf", "sg_spy", "sg_z30", "vr", "rvpct", "breadth", "sigD_bps", "price", "r2"]:
        q = pd.qcut(F[col].rank(method="first"), 5, labels=False)
        print(col.ljust(9), " ".join(f"{F.loc[q == i, col].median():>8.2f}:{F.g[q == i].mean():>6.1f}" for i in range(5)))
    big = F[F.azo > 1.5]
    print("azo>1.5", len(big), big.groupby("t").g.mean().round(1).to_dict())
    big = F[F.azo > 2.5]
    print("azo>2.5", len(big), big.groupby("t").g.mean().round(1).to_dict())
