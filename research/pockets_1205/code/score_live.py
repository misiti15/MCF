"""Score the pre-registered grid on the live record (PREREG.md). Educational only - not financial advice."""
import sys, json, itertools
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/pk/code")
from grid import derive, FEATS
OUT = "/tmp/claude-0/s/804116598332/scratchpad/pk/out/"
T = pd.read_parquet(OUT + "live_feat.parquet")
T, L = derive(T)
T["half"] = np.where(T.date <= "2026-11-13", "D", np.where(T.date >= "2026-11-16", "C", "X"))
for f in FEATS: T["L_" + f] = L[f]

def daystats(g):
    """g: per (cell, half) series of day sums & counts -> stats"""
    pass

COL = sys.argv[1] if len(sys.argv) > 1 else "rl"
def cellstats(keys, col=None):
    col = col or COL
    lk = ["L_" + k for k in keys]
    d = T.groupby(lk + ["half", "date"], observed=True)[col].agg(["sum", "count"]).reset_index()
    rows = {}
    for key, g in d.groupby(lk + ["half"], observed=True):
        key = key if isinstance(key, tuple) else (key,)
        cell, h = key[:-1], key[-1]
        s = g["sum"].to_numpy(); c = g["count"].to_numpy()
        n = c.sum(); nd = len(s); tot = s.sum()
        o = dict(n=int(n), days=nd, avg=tot / n)
        if nd > 2:
            b = s.argmax(); o["wo_best"] = (tot - s[b]) / max(n - c[b], 1)
            sd = s.std(ddof=1); o["day_t"] = s.mean() / (sd / np.sqrt(nd)) if sd > 0 else 0
            o["best_share"] = s[b] / tot if tot > 0 else None
            o["green"] = float((s > 0).mean()); o["med_day"] = float(np.median(s))
        rows.setdefault(cell, {})[h] = o
    st = T.groupby(lk + ["strategy"], observed=True)[col].agg(["sum", "count"]).reset_index()
    for cell, g in st.groupby(lk, observed=True):
        cell = cell if isinstance(cell, tuple) else (cell,)
        if cell not in rows: continue
        m = g["sum"] / g["count"]
        tot, n = g["sum"].sum(), g["count"].sum()
        top = g["sum"].abs().idxmax()
        rows[cell]["setups"] = int(len(g)); rows[cell]["pos_setups"] = int(((g["count"] >= 5) & (m > 0)).sum())
        rows[cell]["wo_top_setup"] = (tot - g.loc[top, "sum"]) / max(n - g.loc[top, "count"], 1)
        rows[cell]["all"] = dict(n=int(n), avg=tot / n)
    return rows

res = []
for k in FEATS:
    for cell, r in cellstats([k]).items():
        res.append(dict(feats=[k], cell=list(cell), **r))
for a, b in itertools.combinations(FEATS, 2):
    for cell, r in cellstats([a, b]).items():
        res.append(dict(feats=[a, b], cell=list(cell), **r))
res = [r for r in res if "na" not in r["cell"] and "nan" not in r["cell"]]
print("cells scored", len(res))

def surv(r):
    D, C = r.get("D", {}), r.get("C", {})
    return (D.get("n", 0) >= 150 and C.get("n", 0) >= 100 and D.get("days", 0) >= 8 and C.get("days", 0) >= 8
            and D["avg"] > 0 and C["avg"] > 0 and D.get("wo_best", -1) > 0 and C.get("wo_best", -1) > 0
            and r.get("setups", 0) >= 10 and r.get("pos_setups", 0) >= 5 and r.get("wo_top_setup", -1) > 0)
def near(r):
    D, C = r.get("D", {}), r.get("C", {})
    return (D.get("n", 0) >= 150 and C.get("n", 0) >= 100 and D.get("days", 0) >= 8 and C.get("days", 0) >= 8
            and D["avg"] > 0 and C["avg"] > 0 and r.get("setups", 0) >= 10 and r.get("pos_setups", 0) >= 5)
for r in res:
    r["survive"] = surv(r); r["near"] = near(r)
    r["rank"] = min(r.get("D", {}).get("day_t", -9), r.get("C", {}).get("day_t", -9))
S = sorted([r for r in res if r["survive"]], key=lambda r: -r["rank"])
N = sorted([r for r in res if r["near"] and not r["survive"]], key=lambda r: -r["rank"])
print("survivors", len(S), "near", len(N), "n1way survivors", sum(len(r["feats"]) == 1 for r in S))
def fmt(r):
    D, C = r["D"], r["C"]
    return f'{"x".join(r["feats"]):14s} {"|".join(r["cell"]):28s} D n{D["n"]:5d} {D["avg"]:+.3f} wo{D.get("wo_best",0):+.3f} t{D.get("day_t",0):+.2f} | C n{C["n"]:5d} {C["avg"]:+.3f} wo{C.get("wo_best",0):+.3f} t{C.get("day_t",0):+.2f} | set {r["setups"]}/{r["pos_setups"]} woTop{r["wo_top_setup"]:+.3f}'
for r in S[:40]: print("S", fmt(r))
for r in N[:15]: print("N", fmt(r))
json.dump(res, open(OUT + f"live_cells_{COL}.json", "w"), default=float)
# 1-way overview
for r in res:
    if len(r["feats"]) == 1 and "D" in r and "C" in r:
        print("1W", fmt(r))
