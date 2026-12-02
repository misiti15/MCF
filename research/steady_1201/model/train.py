"""STEADY_1201/model training on FIT only (PREREG.md): 8 models (bracket x direction x type), thresholds from the
internal validation months, validation context numbers, feature importance. Writes models.pkl + frozen.json.
Usage: python train.py FIT_PARQUET OUTDIR. Educational only - not financial advice."""
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
from build import FEATS  # noqa: E402
from models import HGB, LR  # noqa: E402

VAL0 = "2025-08-01"

if __name__ == "__main__":
    df = pd.read_parquet(sys.argv[1]); out = Path(sys.argv[2])
    C.no_locked(df.date.unique())
    df = C.add_net(df)
    X = df[FEATS].to_numpy(np.float32)
    tr = (df.date < VAL0).to_numpy(); va = ~tr
    print("rows", len(df), "train", tr.sum(), "val", va.sum(), "train days", df.date[tr].nunique(), "val days", df.date[va].nunique())
    models, info = {}, {"features": FEATS, "val_start": VAL0, "fit_rows": int(len(df)), "models": {}, "thresholds": {}}
    for b in C.BR:
        for d in ("L", "S"):
            y = df[f"n_{b}_{d}"].to_numpy(float); ok = np.isfinite(y)
            info["models"].setdefault("base", {})[f"{b}_{d}"] = {"train_mean_net": float(y[tr & ok].mean()),
                                                                   "val_mean_net": float(y[va & ok].mean()),
                                                                   "val_mean_gross": float(df[f"g_{b}_{d}"][va & ok].mean())}
            for tp, cls in (("HGB", HGB), ("LR", LR)):
                t0 = time.time()
                m = cls().fit(X[tr & ok], y[tr & ok])
                name = f"{b}_{tp}_{d}"; models[name] = m
                s = m.score(X[va & ok]); yv = y[va & ok]
                q = np.quantile(s, [0.9, 0.99, 0.995, 0.999])
                info["models"][name] = {"val_spearman": float(spearmanr(s, yv).correlation),
                                        **{f"val_top{p}": float(yv[s >= qq].mean()) for p, qq in zip(("10", "1", "0.5", "0.1"), q)},
                                        "secs": round(time.time() - t0, 1)}
                print(name, info["models"][name], flush=True)
    # thresholds: pooled long+short validation scores per bracket x type
    sc = {}
    for b in C.BR:
        for tp in C.TYPES:
            ok = va & np.isfinite(df[f"n_{b}_L"].to_numpy())
            sL = models[f"{b}_{tp}_L"].score(X[ok]); sS = models[f"{b}_{tp}_S"].score(X[ok])
            pooled = np.r_[sL, sS]
            for q in C.QS:
                info["thresholds"][f"{b}_{tp}_q{q}"] = float(np.quantile(pooled, 1 - q))
    pickle.dump({"models": models}, open(out / "models.pkl", "wb"))
    # validation context: the frozen rule on the validation months (in-sample for the threshold)
    dtp = C.spy_daytype("FIT")
    V = df[va].reset_index(drop=True); XV = X[va]
    info["val_rule"] = {}
    for b in C.BR:
        for tp in C.TYPES:
            sL = models[f"{b}_{tp}_L"].score(XV); sS = models[f"{b}_{tp}_S"].score(XV)
            for q in C.QS:
                cfg = f"{b}_{tp}_q{q}"
                t = C.select(V, b, sL, sS, info["thresholds"][cfg])
                s = C.stats(t, dtp, V.date.unique()); s.pop("by_month", None)
                info["val_rule"][cfg] = s
                print("VAL", cfg, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()}, flush=True)
    # feature importance: drop in validation Spearman(score, net R) when one feature is permuted (HGB), LR coefficients
    rng = np.random.default_rng(0)
    idx = np.flatnonzero(va)
    idx = rng.choice(idx, min(300000, len(idx)), replace=False)
    imp = {}
    for b in C.BR:
        for d in ("L", "S"):
            y = df[f"n_{b}_{d}"].to_numpy(float)[idx]; ok = np.isfinite(y)
            Xs = X[idx][ok]; ys = y[ok]
            m = models[f"{b}_HGB_{d}"]
            base = spearmanr(m.score(Xs), ys).correlation
            row = {}
            for j, f in enumerate(FEATS):
                Xp = Xs.copy(); Xp[:, j] = rng.permutation(Xp[:, j])
                row[f] = float(base - spearmanr(m.score(Xp), ys).correlation)
            imp[f"{b}_HGB_{d}"] = row
            lr = models[f"{b}_LR_{d}"]
            imp[f"{b}_LR_{d}_coef"] = dict(zip(FEATS, map(float, lr.m.coef_[0])))
    info["importance"] = imp
    json.dump(info, open(out / "frozen.json", "w"), indent=1, default=float)
    print("saved")
