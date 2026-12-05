"""ADD1 A2: T3-first discovery on the post-book roster record (LIVE-L). cwd = engine root.
Educational only - not financial advice."""
import sys, json, itertools
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/pk/code")
import eval_bench as EB
from grid import FEATS
OUT = "/tmp/claude-0/s/804116598332/scratchpad/pk/out/"
FE = [f for f in FEATS if f != "sprd"]
WIN = sys.argv[1] if len(sys.argv) > 1 else "T3"
NMIN, DMIN = (300, 50) if WIN == "T3" else (200, 40)
A, L = EB.load(WIN)
b = EB.book(A.assign(_i=np.arange(len(A))))
Lb = L.iloc[b._i.to_numpy()].reset_index(drop=True)
b = b.reset_index(drop=True)
for f in FE: b["L_" + f] = Lb[f].to_numpy()
print(WIN, "base book", len(b), round(b.rl.mean(), 4), flush=True)
b.to_parquet(OUT + f"{WIN.lower()}_basebook.parquet")

def cells(keys):
    lk = ["L_" + k for k in keys]
    d = b.groupby(lk + ["date"], observed=True).rl.agg(["sum", "count"]).reset_index()
    s_ = b.groupby(lk + ["var"], observed=True).rl.agg(["sum", "count"]).reset_index()
    sg = {k if isinstance(k, tuple) else (k,): g for k, g in s_.groupby(lk, observed=True)}
    out = []
    for key, g in d.groupby(lk, observed=True):
        key = key if isinstance(key, tuple) else (key,)
        if "na" in key or "nan" in key: continue
        s = g["sum"].to_numpy(); c = g["count"].to_numpy(); n = c.sum(); nd = len(s); tot = s.sum()
        if nd < 3: continue
        bi = s.argmax(); sd = s.std(ddof=1)
        o = dict(feats=list(keys), cell=list(key), n=int(n), days=nd, avg=tot / n, wo_best=(tot - s[bi]) / max(n - c[bi], 1),
                 day_t=s.mean() / (sd / np.sqrt(nd)) if sd > 0 else 0, best_share=s[bi] / tot if tot > 0 else None)
        st = sg[key]; m = st["sum"] / st["count"]; top = st["sum"].abs().idxmax()
        o["pos_setups"] = int(((st["count"] >= 10) & (m > 0)).sum()); o["setups"] = int(len(st))
        o["wo_top_setup"] = (st["sum"].sum() - st.loc[top, "sum"]) / max(st["count"].sum() - st.loc[top, "count"], 1)
        out.append(o)
    return out
res = []
for k in FE: res += cells([k])
for a, c in itertools.combinations(FE, 2): res += cells([a, c])
print("A2 cells scored", len(res))
sv = [r for r in res if r["n"] >= NMIN and r["days"] >= DMIN and r["avg"] > 0 and r["wo_best"] > 0 and r["day_t"] >= 2.0
      and r["pos_setups"] >= 5 and r["wo_top_setup"] > 0]
sv.sort(key=lambda r: -r["day_t"])
print("A2 T3 survivors", len(sv))
for r in sv[:40]:
    print(f'{"x".join(r["feats"]):14s} {"|".join(r["cell"]):26s} n{r["n"]:6d} days{r["days"]:4d} avg{r["avg"]:+.3f} wo{r["wo_best"]:+.3f} t{r["day_t"]:+.2f} set{r["setups"]}/{r["pos_setups"]} woTop{r["wo_top_setup"]:+.3f}')
json.dump(dict(n_cells=len(res), survivors=sv, all=res), open(OUT + f"a2_{WIN.lower()}_cells.json", "w"), default=float)
