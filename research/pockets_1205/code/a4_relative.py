"""ADD2 A4: relative (within-setup) pockets. Educational only - not financial advice."""
import sys, json, itertools
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/pk/code")
from grid import derive, FEATS
OUT = "/tmp/claude-0/s/804116598332/scratchpad/pk/out/"
FE = [f for f in FEATS if f != "sprd"]
T = pd.read_parquet(OUT + "live_feat.parquet"); T, L = derive(T)
T["half"] = np.where(T.date <= "2026-11-13", "D", np.where(T.date >= "2026-11-16", "C", "X"))
for f in FE: T["L_" + f] = L[f]
T["ex"] = T.rl - T.groupby(["strategy", "half"]).rl.transform("mean"); T["var"] = T.strategy
recs = {"D": T[T.half == "D"], "C": T[T.half == "C"]}
for w in ("t3", "t2", "t1"):
    b = pd.read_parquet(OUT + f"{w}_basebook.parquet"); b["ex"] = b.rl - b.groupby("var").rl.transform("mean"); recs[w.upper()] = b
def tab(keys):
    lk = ["L_" + k for k in keys]; out = {}
    for name, b in recs.items():
        g = b.groupby(lk, observed=True).agg(n=("ex", "size"), ex=("ex", "mean"), rl=("rl", "mean"), setups=("var", "nunique"))
        for key, r in g.iterrows():
            key = key if isinstance(key, tuple) else (key,)
            if "na" in key or "nan" in key: continue
            out.setdefault(key, {})[name] = dict(n=int(r.n), ex=round(r.ex, 4), rl=round(r.rl, 4), setups=int(r.setups))
    return out
res = []
for k in FE:
    for c, r in tab([k]).items(): res.append(dict(feats=[k], cell=list(c), **r))
for a, b in itertools.combinations(FE, 2):
    for c, r in tab([a, b]).items(): res.append(dict(feats=[a, b], cell=list(c), **r))
print("A4 cells", len(res))
def ok(r):
    if not all(w in r for w in ("D", "C", "T3", "T2")): return False
    if r["D"]["setups"] + 0 < 10 and r["C"]["setups"] < 10: return False
    return all(r[w]["n"] >= 100 and r[w]["ex"] > 0.05 for w in ("D", "C", "T3", "T2"))
P = sorted([r for r in res if ok(r)], key=lambda r: -min(r[w]["ex"] for w in ("D", "C", "T3", "T2")))
print("A4 relative pockets", len(P))
for r in P[:30]:
    print("x".join(r["feats"]), "|".join(r["cell"]), " ".join(f'{w}:n{r[w]["n"]} ex{r[w]["ex"]:+.3f} abs{r[w]["rl"]:+.3f}' for w in ("D", "C", "T3", "T2", "T1") if w in r))
N = sorted([r for r in res if all(w in r and r[w]["n"] >= 100 and r[w]["ex"] < -0.05 for w in ("D", "C", "T3", "T2"))], key=lambda r: max(r[w]["ex"] for w in ("D", "C", "T3", "T2")))
print("A4 relative NEGATIVE (info)", len(N))
for r in N[:15]:
    print("x".join(r["feats"]), "|".join(r["cell"]), " ".join(f'{w}:n{r[w]["n"]} ex{r[w]["ex"]:+.3f} abs{r[w]["rl"]:+.3f}' for w in ("D", "C", "T3", "T2", "T1") if w in r))
json.dump(dict(pos=P, neg=N[:50], n=len(res)), open(OUT + "a4_relative.json", "w"), default=float)
