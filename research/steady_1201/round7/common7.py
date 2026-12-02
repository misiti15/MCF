"""ROUND 7 shared helpers: load rows, features as floats, cross-sectional IC, the walk-forward folds inside FIT, the
model zoo (regularised HGB with in-fold feature selection; sparse 3-10 feature logistic / small tree), and the
round-4 book / statistics (research/steady_1201/round4/common.py, imported unchanged).
Educational only - not financial advice."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "round4"))
import common as C4  # noqa: E402

DATA = Path(os.environ.get("R7DATA", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/r7data"))
META = json.load(open(HERE / "out/features.json"))
DROP = set(json.load(open(HERE / "out/drop.json"))) if (HERE / "out/drop.json").exists() else set()   # constant on FIT
STOCK = [c for c, g in META.items() if g != "CTX" and c not in DROP]
CTX = [c for c, g in META.items() if g == "CTX" and c not in DROP]
LAB = ["sym", "date", "t", "price", "atr_pct", "y", "ret_bps", "sec", "daytype"]


def load(split, cols=None):
    df = pd.read_parquet(DATA / f"{split}_rows.parquet", columns=cols)
    C4.no_locked(df.date.unique())
    df["date"] = df.date.astype(str)
    return df.sort_values(["date", "t", "sym"]).reset_index(drop=True)


def gid(df):
    return pd.factorize(df.date.astype(str) + "_" + df.t.astype(str))[0]


def xs_center(x, g):
    """x minus its group mean (NaN ignored); NaN stays NaN."""
    ok = np.isfinite(x)
    s = np.bincount(g, np.where(ok, x, 0)); n = np.bincount(g, ok)
    m = s / np.maximum(n, 1)
    return x - m[g]


def target(df):
    g = gid(df)
    y = df.y.to_numpy(float)
    yc = np.clip(xs_center(y, g), -3, 3)
    yr = df.assign(_g=g).groupby("_g").y.rank(pct=True).to_numpy() - 0.5
    return yc, yr, g


def featmat(df, cols):
    out = np.empty((len(df), len(cols)), np.float32)
    for j, c in enumerate(cols):
        a = df[c].to_numpy()
        if a.dtype == np.uint8:
            out[:, j] = np.where(a == 255, np.nan, a.astype(np.float32) / 254.0 - 0.5)
        else:
            out[:, j] = a.astype(np.float32)
    return out


def daily_ic(x, yr, g, day):
    """Spearman IC per (date, time) group (x, yr already rank-like), then averaged per day. Returns per-day IC Series."""
    g = pd.factorize(np.asarray(g))[0]
    ok = np.isfinite(x) & np.isfinite(yr)
    xc = xs_center(np.where(ok, x, np.nan), g); yc = xs_center(np.where(ok, yr, np.nan), g)
    xc = np.where(ok, xc, 0); yc = np.where(ok, yc, 0)
    sxy = np.bincount(g, xc * yc); sxx = np.bincount(g, xc * xc); syy = np.bincount(g, yc * yc)
    with np.errstate(invalid="ignore", divide="ignore"):
        ic = sxy / np.sqrt(sxx * syy)
    gd = pd.Series(day).groupby(g).first()
    return pd.Series(ic, index=gd.to_numpy()).groupby(level=0).mean().dropna()


def tstat(s):
    s = np.asarray(s, float); s = s[np.isfinite(s)]
    return float(s.mean() / (s.std(ddof=1) / np.sqrt(len(s)))) if len(s) > 2 and s.std() > 0 else np.nan


FOLDS = ["2025-05", "2025-06", "2025-07", "2025-08", "2025-09"]   # test months; train = every FIT month before


def folds(df):
    m = df.date.str[:7].to_numpy()
    for tm in FOLDS:
        yield tm, np.flatnonzero(m < tm), np.flatnonzero(m == tm)


class HGBW:
    """HistGradientBoostingRegressor that ignores columns with < 2 distinct finite values in its training rows."""

    def __init__(self, m):
        self.m = m

    def fit(self, X, y):
        self.keep = np.array([np.unique(c[np.isfinite(c)][:200000]).size >= 2 for c in X.T])
        self.m.fit(X[:, self.keep], y)
        return self

    def predict(self, X):
        return self.m.predict(X[:, self.keep])


def hgb(seed=0, **kw):
    from sklearn.ensemble import HistGradientBoostingRegressor
    p = dict(max_depth=3, learning_rate=0.03, max_iter=200, min_samples_leaf=2000, l2_regularization=10.0,
             max_features=0.3, max_bins=64, early_stopping=False, random_state=seed)
    p.update(kw)
    return HGBW(HistGradientBoostingRegressor(**p))


def select_ic(X, yr, g, day, idx, k):
    """in-fold feature selection: |t| of the daily IC on the training rows only; returns (chosen column indices, signs,
    t-stats)."""
    ts = np.array([tstat(daily_ic(X[idx, j], yr[idx], g[idx], day[idx])) for j in range(X.shape[1])])
    o = np.argsort(-np.nan_to_num(np.abs(ts), nan=-1))[:k]
    return o, np.sign(ts[o]), ts


def books(df, score, K=10, mode="P", stop="10", gate=0.05, times=None):
    return C4.book(df, score, K, mode, stop, gate, times)
