"""ROUND 4 frozen configs (PREREG.md). train: fit each config's model(s) on ALL FIT sessions (2024-10, 2025-03..09)
and pickle them (out/models.pkl, hash in PREREG.sha256). score: load the pickle, predict CHECK and T2 once, build the
books, the random control, and every pass-bar statistic. Usage: python final.py train FIT.parquet |
python final.py score CHECK.parquet T2.parquet. Educational only - not financial advice."""
import hashlib
import json
import pickle
import sys
import time

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

import common as C
from explore import SPECS, target, net_target

CONFIGS = {
    "R4A_hgb_all_10x5_P": dict(spec="hgb_all_pooled", K=10, mode="P", stop="10", gate=0.05, times=None),
    "R4B_hgb_all_1030_P": dict(spec="hgb_all_pooled", K=10, mode="P", stop="10", gate=0.05, times=[1]),
    "R4C_net_all_20x5_P": dict(spec="net_hgb_all", K=20, mode="P", stop="10", gate=0.05, times=None),
    "R4D_ridge_cons_1130_P": dict(spec="ridge_cons_csz_pert", K=10, mode="P", stop="10", gate=0.05, times=[2]),
    "R4E_hgb_stock_10x5_M": dict(spec="hgb_stock_pooled", K=10, mode="M", stop="10", gate=0.05, times=None),
}
MP = "out/models.pkl"


def hgb(spec):
    return HistGradientBoostingRegressor(max_iter=spec.get("iters", 200), learning_rate=0.04, max_leaf_nodes=15,
                                         min_samples_leaf=spec.get("msl", 400), l2_regularization=1.0, random_state=0)


def train_spec(d, spec):
    f = spec["feats"]
    if spec["model"] == "net":
        ms = {}
        for side in "LS":
            y = net_target(d, side); ok = y.notna()
            m = HistGradientBoostingRegressor(max_iter=spec.get("iters", 150), learning_rate=0.04, max_leaf_nodes=15,
                                              min_samples_leaf=spec.get("msl", 1000), l2_regularization=1.0, random_state=0)
            ms[side] = m.fit(d.loc[ok, f].astype(float), y[ok])
        return ms
    groups = range(5) if spec["per_t"] else [None]
    ms = {}
    for t in groups:
        tr = d if t is None else d[d.t == t]
        X = tr[f].astype(float); y = target(tr, spec["tgt"]).to_numpy(); ok = np.isfinite(y)
        if spec["model"] == "hgb":
            ms[t] = ("hgb", hgb(spec).fit(X[ok], y[ok]), None, None)
        else:
            mu, sd = X.mean(), X.std().replace(0, 1)
            Z = ((X - mu) / sd).clip(-4, 4).fillna(0.0)
            ms[t] = ("ridge", Ridge(alpha=spec.get("alpha", 100.0)).fit(Z[ok], y[ok]), mu, sd)
    return ms


def predict_spec(ms, d, spec):
    f = spec["feats"]
    if spec["model"] == "net":
        X = d[f].astype(float)
        return ms["L"].predict(X), ms["S"].predict(X)
    p = np.full(len(d), np.nan)
    for t, (kind, m, mu, sd) in ms.items():
        sel = np.ones(len(d), bool) if t is None else (d.t == t).to_numpy()
        X = d.loc[sel, f].astype(float)
        if kind == "ridge":
            X = ((X - mu) / sd).clip(-4, 4).fillna(0.0)
        p[sel] = m.predict(X)
    return p, -p


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


if __name__ == "__main__":
    if sys.argv[1] == "train":
        d = pd.read_parquet(sys.argv[2]); C.no_locked(d.date.unique())
        assert d.date.min() >= "2024-10-01" and d.date.max() <= "2025-09-30"
        M = {}
        for name in sorted({c["spec"] for c in CONFIGS.values()}):
            M[name] = train_spec(d, SPECS[name]); print("trained", name, flush=True)
        pickle.dump(M, open(MP, "wb"))
        print("models sha256", sha(MP))
        sys.exit(0)
    # ---------------------------------------------------------------- score (run ONCE, after PREREG is committed)
    M = pickle.load(open(MP, "rb"))
    res = {}
    allT = []
    for split, path in (("CHECK", sys.argv[2]), ("T2", sys.argv[3])):
        d = pd.read_parquet(path); C.no_locked(d.date.unique())
        days = sorted(d.date.unique())
        preds = {n: predict_spec(M[n], d, SPECS[n]) for n in M}
        for cname, cf in CONFIGS.items():
            t0 = time.time()
            pL, pS = preds[cf["spec"]]
            T = C.book(d, pL, cf["K"], cf["mode"], cf["stop"], cf["gate"], cf["times"], score_s=pS)
            s = C.dstats(T, days); s2 = C.dstats(T, days, col="nS")
            ctrl = C.control(d, cf["K"], cf["mode"], cf["stop"], cf["gate"], cf["times"], reps=100, seed=1)
            p95 = float(np.percentile(ctrl, 95))
            sb, sp = C.strict(s, p95); qb, qp = C.solid(s)
            res[f"{cname}|{split}"] = dict(stats=s, lr8s=s2, ctrl_mean=float(ctrl.mean()), ctrl_p95=p95, strict=sb,
                                           strict_pass=sp, solid=qb, solid_pass=qp)
            T["cfg"] = cname; T["split"] = split; allT.append(T)
            print(cname, split, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()},
                  "ctrl p95", round(p95, 3), "STRICT", sp, "SOLID", qp, f"({time.time() - t0:.0f}s)", flush=True)
    json.dump(res, open("out/results.json", "w"), indent=1, default=float)
    pd.concat(allT).drop(columns=["key", "rk"], errors="ignore").to_csv("out/trades.csv.gz", index=False)
