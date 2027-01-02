# Educational only — not financial advice
"""KH-08 scoring library (WK-05 weekend resume, 2027-01-02). Research only; counts built from bars, no trade R.

Implements PREREG sections 6-8: walk-forward monthly refits (5-session purge, expanding window from 2025-04-08),
baselines B0..B5, ridge x3, Poisson, boosted tree, shock check, C1-C5 views and the per-session statistics.
Seed 808 everywhere. `dev.py` runs it on DEV only (HOLDOUT targets NaN); `holdout.py` runs it once after FROZEN.md.
"""
from __future__ import annotations
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
from sklearn.linear_model import Ridge, PoissonRegressor, LinearRegression
from sklearn.ensemble import GradientBoostingRegressor
from load_kh08 import model_inputs

SEED = 808
K = {"T1": "1", "T2": "2", "T3": "3", "T4": "4"}
FIT_START = "2025-04-08"
SHOCK = ("2025-04-07", "2025-04-11")


def refit_rows(d):
    """index of the first good session of each calendar month"""
    m = d.session.str[:7]
    return d.index[m != m.shift(1)].tolist()


def walk_forward(d, target, kind, inputs=None, alpha=None, drop_shock=False):
    """One-step-ahead forecasts of y (ln(1+N)) for every row that has a usable model. Returns array (NaN = none)."""
    k = K[target]; ycol, ncol = f"y{k}", f"N{k}"
    X = d[inputs].to_numpy(float); y = d[ycol].to_numpy(float); N = d[ncol].to_numpy(float)
    out = np.full(len(d), np.nan)
    refits = refit_rows(d)
    for j, r in enumerate(refits):
        end = refits[j + 1] if j + 1 < len(refits) else len(d)
        tr = (d.session >= FIT_START) & (d.index <= r - 6) & ~np.isnan(y)
        if drop_shock:
            tr &= ~((d.session >= SHOCK[0]) & (d.session <= SHOCK[1]))
        tr = tr.to_numpy()
        if tr.sum() < 60:
            continue
        mu = X[tr].mean(0); sd = X[tr].std(0); sd[sd == 0] = 1.0
        Xt = (X[tr] - mu) / sd; Xs = (X[r:end] - mu) / sd
        if np.isnan(Xs).any():
            ok = ~np.isnan(Xs).any(1)
        else:
            ok = np.ones(end - r, bool)
        if not ok.any():
            continue
        if kind == "ols":
            m = LinearRegression().fit(Xt, y[tr]); p = m.predict(Xs[ok])
        elif kind == "ridge":
            m = Ridge(alpha=alpha).fit(Xt, y[tr]); p = m.predict(Xs[ok])
        elif kind == "poisson":
            m = PoissonRegressor(alpha=1.0, max_iter=2000).fit(Xt, N[tr]); p = np.log1p(m.predict(Xs[ok]))
        elif kind == "tree":
            m = GradientBoostingRegressor(n_estimators=200, max_depth=2, learning_rate=0.05, subsample=0.8,
                                          min_samples_leaf=10, random_state=SEED).fit(Xt, y[tr])
            p = m.predict(Xs[ok])
        else:
            raise ValueError(kind)
        seg = np.full(end - r, np.nan); seg[ok] = p; out[r:end] = seg
    return out


def baselines(d, target):
    k = K[target]; c = "_c" if target == "T2" else ""
    y = d[f"y{k}"].to_numpy(float)
    out = {"B0": d[f"y{k}_med60"].to_numpy(float), "B1": d[f"y{k}_l1"].to_numpy(float),
           "B2": d[f"y{k}_m5"].to_numpy(float)}
    out["B3"] = walk_forward(d, target, "ols", [f"y{k}_l1", f"y{k}_m5", f"y{k}_m20"])
    a = d["a20" + c].to_numpy(float)
    # B4: a20 + trailing-60 median of (y - a20) over PREVIOUS good sessions (>= 20, else all so far).
    # yesterday's y = y_l1 column (known for HOLDOUT rows too), so the gap series is rebuilt from lags.
    gap_prev = d[f"y{k}_l1"].to_numpy(float) - np.r_[np.nan, a[:-1]]      # (y - a20) of the previous row
    b4 = np.full(len(d), np.nan)
    for i in range(len(d)):
        h = gap_prev[max(1, i - 59):i + 1]; h = h[~np.isnan(h)]
        if len(h) >= 1:
            b4[i] = a[i] + np.median(h)
    out["B4"] = b4
    out["B5"] = walk_forward(d, target, "ols", [f"y{k}_l1", f"y{k}_m5", f"y{k}_m20", "a20" + c, "spy_tr_prev",
                                                 "spy_ret_prev", "ln_nelig"])
    return out


def nw_t(x, lag=5):
    x = np.asarray(x, float); n = len(x); m = x.mean(); e = x - m
    v = (e @ e) / n
    for L in range(1, lag + 1):
        v += 2 * (1 - L / (lag + 1)) * (e[L:] @ e[:-L]) / n
    return m / np.sqrt(v / n) if v > 0 else np.nan


def block_boot(x, b=5, draws=2000, seed=SEED):
    x = np.asarray(x, float); n = len(x); rng = np.random.default_rng(seed); nb = int(np.ceil(n / b))
    starts = rng.integers(0, n - b + 1, size=(draws, nb))
    idx = (starts[:, :, None] + np.arange(b)[None, None, :]).reshape(draws, -1)[:, :n]
    ms = x[idx].mean(1)
    return float(np.percentile(ms, 2.5)), float(np.percentile(ms, 97.5))


def paired(err_ref, err_f):
    """d = |err ref| - |err F|; positive = F better."""
    dd = np.abs(err_ref) - np.abs(err_f); n = len(dd); s = dd.sum(); o = np.sort(dd)[::-1]
    lo, hi = block_boot(dd)
    return dict(n=n, mean_d=float(dd.mean()), day_t_nw5=float(nw_t(dd, 5)), t_nw0=float(nw_t(dd, 0)),
                t_nw10=float(nw_t(dd, 10)), boot95=[lo, hi], mean_wo_best=float(o[1:].mean()),
                mean_wo_top2=float(o[2:].mean()), best_day_share=float(o[0] / s) if s > 0 else None,
                mae_ratio=float(np.abs(err_f).mean() / np.abs(err_ref).mean()))


def spear(f, y):
    r = spearmanr(f, y)[0]; n = len(y)
    def drop(idx):
        m = np.ones(n, bool); m[idx] = False; return spearmanr(f[m], y[m])[0]
    r1 = [drop([i]) for i in range(n)]; i1 = int(np.argmin(r1))
    r2 = min(drop([i1, j]) for j in range(n) if j != i1)
    return dict(rho=float(r), rho_drop1=float(r1[i1]), rho_drop2=float(r2))


def partial_spear(f, y, Z):
    rf, ry = rankdata(f), rankdata(y); Zr = np.column_stack([np.ones(len(y))] + [rankdata(z) for z in Z])
    ef = rf - Zr @ np.linalg.lstsq(Zr, rf, rcond=None)[0]; ey = ry - Zr @ np.linalg.lstsq(Zr, ry, rcond=None)[0]
    return float(np.corrcoef(ef, ey)[0, 1])


def pois_dev(y_hat, N):
    mu = np.maximum(np.expm1(y_hat), 0.5); N = np.asarray(N, float)
    t = np.where(N > 0, N * np.log(N / mu), 0.0)
    return float(2 * np.mean(t - (N - mu)))


def tercile_hits(f, y_all, rows):
    """C1: cut-offs = thirds of the previous 60 good sessions' ACTUAL y. Returns hit array for `rows`."""
    hit = []
    for i in rows:
        h = y_all[max(0, i - 60):i]; h = h[~np.isnan(h)]
        lo, hi = np.percentile(h, [100 / 3, 200 / 3])
        b = lambda v: 0 if v <= lo else (2 if v > hi else 1)
        hit.append(b(f[i]) == b(y_all[i]))
    return np.array(hit, float)


def top_fifth(f, y_all, rows):
    """C2: F in the top fifth of its own previous 60 forecasts (>= 20 available) -> actual in top fifth of previous 60 actuals."""
    flag, act = [], []
    for i in rows:
        hf = f[max(0, i - 60):i]; hf = hf[~np.isnan(hf)]
        if len(hf) < 20:
            continue
        hy = y_all[max(0, i - 60):i]; hy = hy[~np.isnan(hy)]
        flag.append(f[i] > np.percentile(hf, 80)); act.append(y_all[i] > np.percentile(hy, 80))
    flag, act = np.array(flag), np.array(act)
    return dict(n_flagged=int(flag.sum()), n_eval=int(len(flag)),
                precision=float(act[flag].mean()) if flag.sum() else None, base_rate=float(act.mean()))


def row_stats(f, y, N):
    e = y - f
    return dict(mae=float(np.abs(e).mean()), rho=float(spearmanr(f, y)[0]), pois_dev=pois_dev(f, N),
                bias=float(e.mean()))
