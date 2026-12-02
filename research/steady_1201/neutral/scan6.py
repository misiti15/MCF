"""FIT-only: effect of book-level hedge netting for family X (unfiltered bases). Counted. Educational only."""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evlib as V
from search import evalc
F = V.load(("FIT",), fam="fx")
VA = V.variants("fx"); KS = V.FAM["fx"][0]
days = np.array(sorted(F.date.unique())); day = np.searchsorted(days, F.date.values)
sym = pd.factorize(F.sym)[0]; t = F.t.values.astype(np.int64); order = np.lexsort((t, day, sym)).astype(np.int64)
half = np.where(F.date.values < "2025-07-01", "A", "B")
rows = []
for th in (1.0, 1.5, 2.0, 2.5, 3.0):
    for tn, tm in {"t945": F.t == 14, "t1000": F.t == 29, "t1030": F.t == 59, "t1130": F.t == 119, "t1330": F.t == 239, "t_am": F.t <= 119}.items():
        base = ((F.zo.abs() >= th) & tm).values
        for v, key in enumerate(VA):
            # kept rows (one per stock at a time), via a sentinel net array
            x = F[f"x{v}"].values.astype(np.int64)
            o = order[base[order]]
            keep = np.zeros(len(F), bool); ls = ld = lx = -1
            for i in o:
                if sym[i] != ls or day[i] != ld:
                    ls, ld, lx = sym[i], day[i], -1
                if t[i] + 1 >= lx:
                    keep[i] = True; lx = x[i]
            idx = np.where(keep)[0]
            g, c = V.net_costs(F, idx, v)
            r = g - c
            for h in ("A", "B"):
                m = half[idx] == h
                s = pd.Series(r[m]).groupby(F.date.values[idx][m]).sum()
                rows.append(dict(th=th, ts=tn, key=key, half=h, n=m.sum(), gross=g[m].mean(), cost=c[m].mean(), net=r[m].mean(),
                                 t=s.mean() / (s.std() / np.sqrt(len(s))) if len(s) > 5 else np.nan, gd=(s > 0).mean()))
R = pd.DataFrame(rows)
P = R.pivot_table(index=["th", "ts", "key"], columns="half", values=["n", "gross", "cost", "net", "t", "gd"])
P.columns = [f"{a}_{b}" for a, b in P.columns]
P["mint"] = P[["t_A", "t_B"]].min(axis=1)
print(len(P), "configs")
print(P.sort_values("mint", ascending=False).head(25).round(3).to_string())
P.to_csv(os.path.dirname(os.path.abspath(__file__)) + "/out/scan6_netting_fit.csv")
