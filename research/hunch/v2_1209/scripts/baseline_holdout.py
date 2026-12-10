"""Score the CURRENT Hunch (mcf/hunch learners, M1, 3-min bars, universe200) walk-forward over TRAIN+DEV and write
DEV predictions in the evaluate.py format. Online protocol as live/replay: at each 3-min step every learner first
updates on the previous step's answers, then predicts this step. Educational only - not financial advice.
  python baseline_current.py OUTDIR"""
import sys, time
sys.path.insert(0, "/home/user/MCF")
from pathlib import Path
import numpy as np, pandas as pd
from mcf.hunch import data as D, learners as Lr

HERE = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/hu/pack")
HO = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/hu/holdout_LOCKED")
def RP(name, columns):
    a = pd.read_parquet(HERE / name, columns=columns)
    hn = {"labels.parquet": "labels_holdout.parquet", "features_hunch.parquet": "features_hunch_holdout.parquet"}[name]
    return pd.concat([a, pd.read_parquet(HO / hn, columns=columns)], ignore_index=True)
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
t0 = time.time()
lab = RP("labels.parquet", ["symbol", "date", "b", "y", "split"])
lab["symbol"] = lab["symbol"].astype("category"); lab["date"] = lab["date"].astype("category")
chk = RP("features_hunch.parquet", ["symbol", "b"])
assert (lab["symbol"].astype(str).to_numpy() == chk["symbol"].to_numpy()).all() and (lab["b"].to_numpy() == chk["b"].to_numpy()).all()
del chk
F = D.ALL_FEATURES
syms = sorted(lab["symbol"].unique()); si = {s: i for i, s in enumerate(syms)}
steps = lab[["date", "b"]].astype({"date": str}).drop_duplicates().sort_values(["date", "b"]).reset_index(drop=True)
steps["k"] = np.arange(len(steps))
k = lab[["date", "b"]].astype({"date": str}).merge(steps, on=["date", "b"], how="left")["k"].to_numpy()
s = lab["symbol"].astype(str).map(si).to_numpy()
T, S = len(steps), len(syms)
X = np.full((T, S, len(F)), np.nan, np.float32)
for j, f in enumerate(F):
    X[k, s, j] = RP("features_hunch.parquet", [f])[f].to_numpy(np.float32)
Y = np.full((T, S), np.nan, np.float32); Y[k, s] = lab["y"].to_numpy()
M = np.zeros((T, S), bool); M[k, s] = True
sess = pd.factorize(steps["date"])[0]
tod = F.index("tod")
F21 = [F.index(f) for f in D.FEATURES]
pooled = Lr.LogReg(len(F), tod, n_groups=S)          # live headline (p_pooled), ALL_FEATURES
pooled21 = Lr.LogReg(len(F21), D.FEATURES.index("tod"), n_groups=S)  # the frozen-replay 21-input version
tick = Lr.PerTicker(S, len(F), tod)                   # live "own" (one Hunch per ticker)
warm = sess < 20
edges = Lr.bin_edges(X[warm][M[warm]].astype(float))
gbt = Lr.GBT(len(F))
names = ["pooled_logreg", "pooled_logreg21", "ticker_logreg", "pooled_gbt"]
P = np.full((T, S, 4), np.nan, np.float32)
last = -1
for t in range(T):
    if t:
        m = M[t - 1]; idx = np.flatnonzero(m)
        if len(idx):
            Xp, yp = X[t - 1][m].astype(float), Y[t - 1][m].astype(float)
            pooled.update(Xp, yp, idx); pooled21.update(Xp[:, F21], yp, idx); tick.update(Xp, yp, idx)
    if sess[t] != last:
        last = sess[t]
        if last >= 20 and (last - 20) % Lr.REFIT_SESS == 0:
            lo = np.searchsorted(sess, max(0, last - Lr.WINDOW_SESS)); mm = M[lo:t]
            gbt.fit(Lr.bin_codes(X[lo:t][mm].astype(float), edges), Y[lo:t][mm].astype(float))
            print(f"  {steps['date'].iloc[t]} gbt refit, {time.time() - t0:.0f}s", flush=True)
    m = M[t]
    if not m.any():
        continue
    idx = np.flatnonzero(m); Xk = X[t][m].astype(float)
    P[t, idx, 0] = pooled.proba(Xk, idx); P[t, idx, 1] = pooled21.proba(Xk[:, F21], idx)
    P[t, idx, 2] = tick.proba(Xk, idx); P[t, idx, 3] = gbt.proba(Lr.bin_codes(Xk, edges))
dev = (lab["split"] == "HOLDOUT").to_numpy(); print("holdout rows", dev.sum(), flush=True)
TS = RP("labels.parquet", ["ts"])["ts"].to_numpy()[dev]
SY = lab["symbol"].astype(str).to_numpy()[dev]
for j, n in enumerate(names):
    pd.DataFrame({"ts": TS, "symbol": SY, "p_up": P[k[dev], s[dev], j].round(5)}
                 ).to_csv(out / f"current_{n}_HOLDOUT.csv.gz", index=False)
# trivial reference predictors (DEV): same_last (this bar up -> up), always_up
ret1 = RP("features_hunch.parquet", ["ret1"])["ret1"].to_numpy()
pd.DataFrame({"ts": TS, "symbol": SY, "p_up": np.where(ret1[dev] > 0, 0.51, 0.49)}
             ).to_csv(out / "ref_same_last_HOLDOUT.csv.gz", index=False)
pd.DataFrame({"ts": TS, "symbol": SY, "p_up": 0.51}).to_csv(out / "ref_always_up_HOLDOUT.csv.gz", index=False)
print("done", f"{time.time() - t0:.0f}s", flush=True)
