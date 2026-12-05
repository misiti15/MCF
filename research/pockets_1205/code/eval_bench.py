"""Apply pocket filters (grid cells) to walked roster trades on T3 / T2 / T1(2024-26), then the testing book per setup
(LIVE-L R latch), then stats. cwd = engine root. python eval_bench.py feats WIN | python eval_bench.py score cells.json OUT.json
Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/pk/code")
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/pk_wt/research/pyramid_1124/round5_1205")
import features as F
from grid import derive
BD = Path("/tmp/claude-0/s/804116598332/scratchpad/pk/bench")
SC = "/tmp/claude-0/s/804116598332/scratchpad/"
DIRS = {"T3": [SC + "bench_cache/t3/cache/1Min"], "T2": [SC + "bench_cache/t2/cache/1Min"], "T1": [SC + "wbt/root/data/cache_hist/1Min"]}
LO = {"T3": "2020-10-01", "T2": "2022-10-03", "T1": "2024-09-16"}
SESS = {"T3": 503, "T2": 427}

def feats(win):
    A = pd.read_parquet(BD / f"walked_{win}.parquet")
    A["k"] = (A.em - 570).astype(int)
    X = F.features(A[["symbol", "date", "k"]], DIRS[win], lo=LO[win])
    A = pd.concat([A.drop(columns=[c for c in X.columns if c in A.columns]), X], axis=1)
    A["wbps"] = A.risk / A.entry * 1e4
    A.to_parquet(BD / f"feat_{win}.parquet"); print(win, len(A), "cov", X.stockcov.notna().mean(), X.spyret.notna().mean(), flush=True)

def load(win):
    A = pd.read_parquet(BD / f"feat_{win}.parquet"); A["date"] = A.date.astype(str)
    if "spread_bps" not in A: A["spread_bps"] = np.nan
    A, L = derive(A)
    return A, L

def book(A):
    import r5lib as R
    out = [R.B.book(g.assign(r=g.rl), R.E.RULES, R.E.ETB) for _, g in A.groupby("var", sort=False)]
    out = [o for o in out if len(o)]
    return pd.concat(out, ignore_index=True) if out else A.iloc[:0]

def st(b, sess=None):
    import r4lib as L4
    if not len(b): return dict(n=0)
    o = L4.dstats(b.rl.to_numpy(float), b.date.to_numpy())
    d = b.groupby("date").rl.sum(); o["med_day"] = round(float(d.median()), 3)
    o["lr8"] = round(float(b.r8.mean()), 4); o["gross"] = round(float(b.rg.mean()), 4); o["setups"] = int(b["var"].nunique())
    if sess: o["tps"] = round(len(b) / sess, 3)
    return o

def mask(L, feats_, cell):
    m = np.ones(len(L), bool)
    for f, c in zip(feats_, cell): m &= (L[f] == c).to_numpy()
    return m

if __name__ == "__main__":
    if sys.argv[1] == "feats":
        feats(sys.argv[2])
    else:
        cells = json.load(open(sys.argv[2])); res = {}
        W = {w: load(w) for w in ("T3", "T2", "T1") if (BD / f"feat_{w}.parquet").exists()}
        if "T1" in W: SESS["T1"] = W["T1"][0].date.nunique()
        for w, (A, L) in W.items():
            res.setdefault("BASE", {})[w] = st(book(A), SESS.get(w))
        for c in cells:
            key = "x".join(c["feats"]) + ":" + "|".join(c["cell"]); r = {}
            for w, (A, L) in W.items():
                b = book(A[mask(L, c["feats"], c["cell"])]); r[w] = st(b, SESS.get(w)); r[w + "_bt"] = b[["date", "rl"]]
            if "T3" in r and "T2" in r and r["T3"].get("n") and r["T2"].get("n"):
                import r4lib as L4
                pb = pd.concat([r["T3_bt"], r["T2_bt"]]); r["POOL"] = L4.dstats(pb.rl.to_numpy(float), pb.date.to_numpy())
                r["POOL"]["tps"] = round(len(pb) / (SESS["T3"] + SESS["T2"]), 3)
            for w in list(r):
                if w.endswith("_bt"): del r[w]
            res[key] = r; print(key, json.dumps(r, default=float), flush=True)
        json.dump(res, open(sys.argv[3], "w"), default=float, indent=1)
