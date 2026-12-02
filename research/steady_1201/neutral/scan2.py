"""FIT-only descriptive: reversion gross (bps and R) by feature decile, variant k=3, no target, T=60 / T=90. Educational only."""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evlib as V
F = V.load(("FIT",))
CM = V.cost_matrix(F)
for T in (60, 90):
    v = V.VIX[(0, 1, 2, list(V.TS).index(T))]
    F["g"] = F[f"g{v}"]; F["c"] = CM[:, v]
    F["absdev"] = F.dev_bps.abs(); F["absz"] = F.z.abs(); F["sgn_etf"] = np.sign(F.z) * F.etf_z; F["sgn_spy"] = np.sign(F.z) * F.spy_ret_bps
    F["sgn_gap"] = np.sign(F.z) * F.gap_u; F["absgap"] = F.gap_u.abs(); F["rsi_x"] = np.where(F.z > 0, F.rsi, 100 - F.rsi)
    print("==== T", T, "overall gross", round(F.g.mean(), 2), "cost", round(F.c.mean(), 1))
    for col in ["absdev", "absz", "t", "vr", "rsi_x", "sgn_etf", "sgn_spy", "breadth", "rvpct", "absgap", "sgn_gap", "u_bps", "price", "dv", "r2", "beta"]:
        q = pd.qcut(F[col].rank(method="first"), 5, labels=False)
        print(col.ljust(9), " ".join(f"{F.loc[q == i, col].median():>8.2f}:{F.g[q == i].mean():>6.1f}" for i in range(5)))
    print(F.groupby("grp").g.mean().round(1).to_dict(), F.groupby("L").g.mean().round(1).to_dict())
