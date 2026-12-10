"""Fit features-context C5 once on the 250 sessions before 2026-11-11 (<= 1.0M rows, seed 0); predict HOLDOUT.
Educational only - not financial advice."""
import sys, time
from pathlib import Path
import numpy as np, pandas as pd
H = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/hu")
sys.path.insert(0, str(H / "features-context"))
import track as T
P2, CTX = H / "ship/pack2", H / "ship/ctx2"
cols = T.CONFIGS["C5"]["features"]
lab = pd.read_parquet(P2 / "labels.parquet", columns=["ts", "symbol", "date", "y", "split"])
fh = set(pd.read_parquet(P2 / "features_hunch.parquet", columns=["b"]).columns)
import pyarrow.parquet as pq
base = set(pq.ParquetFile(P2 / "features_hunch.parquet").schema_arrow.names)
X = np.empty((len(lab), len(cols)), np.float32)
for j, c in enumerate(cols):
    src = P2 / "features_hunch.parquet" if c in base else CTX / f"{c}.parquet"
    X[:, j] = pd.read_parquet(src, columns=[c])[c].to_numpy(np.float32)
dates = np.sort(lab["date"].unique()); di = {d: i for i, d in enumerate(dates)}
dc = lab["date"].map(di).to_numpy()
ho = (lab["split"] == "HOLDOUT").to_numpy()
s0 = dc[ho].min()
tr = np.flatnonzero((dc < s0) & (dc >= s0 - 250))
print("train sessions", dates[s0 - 250], "..", dates[s0 - 1], "rows", len(tr), flush=True)
assert not ho[tr].any()
rng = np.random.default_rng(0)
if len(tr) > 1_000_000:
    tr = np.sort(rng.choice(tr, 1_000_000, replace=False))
y = lab["y"].to_numpy().astype(np.int8)
t0 = time.time(); m = T.fit("C5", X[tr], y[tr]); print("fit", time.time() - t0, flush=True)
te = np.flatnonzero(ho)
p = T.proba("C5", m, X[te])
pd.DataFrame({"ts": lab["ts"].to_numpy()[te], "symbol": lab["symbol"].to_numpy()[te], "p_up": np.round(p, 5)}
             ).to_csv(H / "ship/C5_HOLDOUT.csv.gz", index=False)
import pickle; pickle.dump(m, open(H / "ship/c5_model.pkl", "wb"))
print("wrote", len(te), "nan", int(np.isnan(p).sum()))
