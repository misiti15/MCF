"""Dense day x minute panel (390 RTH minutes, 09:30..15:59 ET) per symbol, cached as .npz.
Missing minutes: O=H=L=C=previous close, V=0. Days a symbol did not trade at all are NaN."""
import os, numpy as np, pandas as pd
DATA = "/home/user/outsider_data"
CACHE = f"{DATA}/panel"
FIT = (pd.Timestamp("2021-01-04"), pd.Timestamp("2024-10-31"))
CHECK = (pd.Timestamp("2025-03-03"), pd.Timestamp("2026-12-21"))
LOCK = (pd.Timestamp("2024-11-01"), pd.Timestamp("2025-02-28"))
_cal = None

def calendar():
    """Trading days = days SPY has >= 300 RTH minutes (half days dropped, see PREREG)."""
    global _cal
    if _cal is None:
        df = pd.read_parquet(f"{DATA}/m1/SPY.parquet", columns=["ts", "volume"])
        day = df.ts.dt.normalize(); m = df.ts.dt.hour * 60 + df.ts.dt.minute
        c = day.value_counts()
        # v2 fix: half days (13:00 close) keep after-hours prints in the 13:00-15:59 clock window -> detect by volume:
        # SPY's mean 1-min volume 13:05-15:59 below 40% of its 09:30-12:59 mean = early close, dropped (the 9 known half days score 0.05-0.38; the lowest regular day 0.45).
        am = df[m < 780].groupby(day[m < 780]).volume.mean(); pm = df[m >= 785].groupby(day[m >= 785]).volume.mean()
        half = (pm / am.reindex(pm.index)) < 0.40
        d = c[c >= 300].index.difference(half[half].index).sort_values()
        d = d[~((d >= LOCK[0]) & (d <= LOCK[1]))]
        d = d[(d >= FIT[0]) & (d <= CHECK[1])]
        _cal = pd.DatetimeIndex(d)
    return _cal

def build(sym):
    os.makedirs(CACHE, exist_ok=True)
    f = f"{CACHE}/{sym}.npz"
    if os.path.exists(f): return
    cal = calendar(); nd = len(cal)
    df = pd.read_parquet(f"{DATA}/m1/{sym}.parquet")
    day = df.ts.dt.normalize(); m = (df.ts.dt.hour * 60 + df.ts.dt.minute - 570).values
    di = cal.get_indexer(day)
    ok = di >= 0
    arr = {k: np.full((nd, 390), np.nan, np.float32) for k in ["o", "h", "l", "c", "vw"]}
    v = np.zeros((nd, 390), np.float32)
    for k, col in zip(["o", "h", "l", "c", "vw"], ["open", "high", "low", "close", "vwap"]):
        arr[k][di[ok], m[ok]] = df[col].values[ok]
    v[di[ok], m[ok]] = df.volume.values[ok]
    traded = np.zeros(nd, bool); traded[np.unique(di[ok & (m == 0)])] = True   # v2 fix: needs a real 09:30 bar
    # forward fill within day for missing minutes; leading gaps filled with first open
    c = arr["c"]
    for d in np.where(traded)[0]:
        row = c[d]; idx = np.where(~np.isnan(row), np.arange(390), -1); idx = np.maximum.accumulate(idx)
        first = np.argmax(~np.isnan(row))
        fill = np.where(idx >= 0, row[np.maximum(idx, 0)], arr["o"][d, first])
        miss = np.isnan(row)
        for k in ["o", "h", "l", "c", "vw"]:
            arr[k][d, miss] = fill[miss]
    np.savez(f, dates=cal.values.astype("datetime64[D]"), v=v, traded=traded, **arr)

def load(sym):
    z = np.load(f"{CACHE}/{sym}.npz")
    return {k: z[k] for k in z.files}

if __name__ == "__main__":
    import sys, concurrent.futures as cf
    syms = sys.argv[1:] or sorted(x[:-8] for x in os.listdir(f"{DATA}/m1"))
    with cf.ProcessPoolExecutor(3) as ex:
        list(ex.map(build, syms))
    print("built", len(syms))
