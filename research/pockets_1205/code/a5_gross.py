import sys, json, itertools
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/pk/code")
from grid import derive, FEATS
OUT = "/tmp/claude-0/s/804116598332/scratchpad/pk/out/"
FE = [f for f in FEATS if f != "sprd"]
T = pd.read_parquet(OUT + "live_feat.parquet"); T, L = derive(T)
for f in FE: T["L_" + f] = L[f]
T["half"] = np.where(T.date <= "2026-11-13", "D", "C"); T["rg"] = T.r_raw
recs = {"D": T[T.half == "D"], "C": T[T.half == "C"]}
for w in ("t3", "t2", "t1"): recs[w.upper()] = pd.read_parquet(OUT + f"{w}_basebook.parquet")
res = []
def tab(keys):
    lk = ["L_" + k for k in keys]; out = {}
    for nm, b in recs.items():
        g = b.groupby(lk, observed=True).agg(n=("rg", "size"), g=("rg", "mean"), l=("rl", "mean"))
        for key, r in g.iterrows():
            key = key if isinstance(key, tuple) else (key,)
            if "na" in key or "nan" in key: continue
            out.setdefault(key, {})[nm] = (int(r.n), round(r.g, 3), round(r.l, 3))
    return out
for k in FE: res += [dict(feats=[k], cell=list(c), **r) for c, r in tab([k]).items()]
for a, b in itertools.combinations(FE, 2): res += [dict(feats=[a, b], cell=list(c), **r) for c, r in tab([a, b]).items()]
print("A5 cells", len(res))
for w in ("T3", "T2", "T1", "D", "C"):
    b = recs[w]; print("BASE", w, len(b), round(b.rg.mean(), 3), round(b.rl.mean(), 3))
G = [r for r in res if all(w in r and r[w][0] >= 100 and r[w][1] >= 0.15 for w in ("T3", "T2"))]
G.sort(key=lambda r: -min(r["T3"][1], r["T2"][1]))
print("gross >= 0.15 on T3 and T2:", len(G))
for r in G[:25]:
    print("x".join(r["feats"]), "|".join(r["cell"]), " ".join(f"{w}:n{r[w][0]} g{r[w][1]:+.3f} L{r[w][2]:+.3f}" for w in ("T3", "T2", "T1", "D", "C") if w in r))
json.dump(dict(n=len(res), gross=G), open(OUT + "a5_gross.json", "w"))
