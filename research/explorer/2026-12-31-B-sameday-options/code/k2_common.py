"""B22 skeptic k2 (code and data lens) - shared loader. Own code; does not import the analysts' scoring functions.
Source label for every number: 10-year bars event study. Educational only - not financial advice."""
import glob, math, os
import numpy as np, pandas as pd
D = os.environ.get("B22_DATA", "/tmp/claude-0/-home-user-MCF/b85be902-da4e-5d39-be2d-5047d6687d01/scratchpad/b22")
HERE = os.path.dirname(os.path.abspath(__file__)); RES = HERE + "/../results"; OUT = RES + "/k2"
LOCK = ("2024-11-01", "2025-02-28")


def guard(dates):
    s = pd.Series(pd.unique(pd.Series(dates).astype(str).str[:10]))
    if ((s >= LOCK[0]) & (s <= LOCK[1])).any(): raise RuntimeError("LOCKED BLOCK date present")


def panel():
    p = pd.read_parquet(D + "/panel/panel.parquet"); guard(p.date); return p


def raw_bars(d0, d1, syms=None):
    """Raw 5-minute bars from the scratch npz files, d0..d1. Returns day, sym, x[n, ohlcv, 78]."""
    if d0 <= LOCK[1] and d1 >= LOCK[0]: raise RuntimeError("LOCKED BLOCK requested")
    dd, ss, xx = [], [], []
    for f in sorted(glob.glob(D + "/bars/*.npz")):
        z = np.load(f); day = z["day"].astype(str); k = (day >= d0) & (day <= d1)
        if syms is not None: k &= np.isin(z["sym"].astype(str), syms)
        if k.any(): dd.append(day[k]); ss.append(z["sym"].astype(str)[k]); xx.append(z["x"][k])
    day = np.concatenate(dd); guard(day); return day, np.concatenate(ss), np.concatenate(xx)


def slope_contrast(x, y, cell, w, days):
    """sum_c w[c] * OLS slope(y on x) in cell c (own intercept), day-clustered SE (sandwich, G/(G-1))."""
    est = 0.0; u = np.zeros(len(x)); b_ = {}
    for c, wc in w.items():
        k = cell == c; xc = x[k] - x[k].mean(); yc = y[k] - y[k].mean(); b = (xc @ yc) / (xc @ xc); b_[c] = b
        est += wc * b; u[k] = wc * xc * (yc - b * xc) / (xc @ xc)
    use = np.isin(cell, list(w)); g = pd.Series(u[use]).groupby(days[use]).sum().values; G = len(g)
    return est, math.sqrt(G / (G - 1) * (g @ g)), b_


DID = {"t1": 1.0, "t0": -1.0, "c1": -1.0, "c0": 1.0}


def did(d, x="m_star", y="a_star"):
    cell = (np.where(d.g.values == 1, "t", "c") + pd.Series(d.after.values.astype(int)).astype(str).values).astype(object)
    return slope_contrast(d[x].values.astype(float), d[y].values.astype(float), cell, DID, d.date.values)


def trade_line(t, col):
    """n, days, avg, avg w/o best day, w/o top 2 days, best-day share, day-clustered t (t of per-day mean)."""
    d = t.groupby("date")[col].agg(["sum", "size", "mean"]).sort_values("sum", ascending=False); tot = d["sum"].sum(); n = len(t)
    wo = lambda k: (tot - d["sum"].iloc[:k].sum()) / (n - d["size"].iloc[:k].sum()) if len(d) > k else float("nan")
    dt = d["mean"].mean() / (d["mean"].std(ddof=1) / math.sqrt(len(d))) if len(d) > 2 else float("nan")
    return dict(n=n, days=len(d), avg=t[col].mean(), wo_best=wo(1), wo_top2=wo(2), best_share=(d["sum"].iloc[0] / tot if tot > 0 else float("nan")), day_t=dt)
