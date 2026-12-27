"""B18 shared definitions (PREREG.md). Educational only - not financial advice."""
import os
import numpy as np, pandas as pd
D = os.environ.get("SW_DATA", ".")
HALF = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
def spy():
    d = pd.read_parquet(D + "/spy_daily.parquet")[["date", "o", "h", "l", "c"]]; O = []
    for _, x in d.groupby(d.date >= "2025-01-01"):
        x = x.reset_index(drop=True); pc = x.c.shift(1); x["tr"] = (np.maximum(x.h, pc) - np.minimum(x.l, pc)) / pc * 100; O.append(x)
    return O
def shock(k=2.0, floor=1.5, n=3, ext=5):
    """one row per session: shock flag (evening-before data only), episode number, distance in sessions to the nearest shock day"""
    T = []; e0 = 0
    for x in spy():
        a = x.tr.rolling(n).mean(); b = x.tr.shift(n).rolling(60, min_periods=15).median(); s = ((a >= k * b) & (a >= floor)).shift(1, fill_value=False).rolling(ext, min_periods=1).max() > 0
        i = np.flatnonzero(s); ep = np.zeros(len(x), int); ep[i] = e0 + np.cumsum(np.r_[1, np.diff(i) > 10]); e0 = ep.max(); near = np.abs(np.arange(len(x))[:, None] - i[None]).min(1)
        T.append(pd.DataFrame(dict(date=x.date, shock=s, ep=ep, near=near, n=np.arange(len(x)))))
    return pd.concat(T, ignore_index=True)
def sample():
    t = shock(); t = t[~t.date.isin(HALF) & (t.n >= 22)]; t["y"] = t.date.str[:4]; g = np.random.default_rng(18); C = []
    for y, q in t.groupby("y"):
        p = q[q.near > 10].date.to_numpy(); C += sorted(g.choice(p, min(len(p), max(20, int(q.shock.sum()))), replace=False))
    t["use"] = np.where(t.shock, "shock", np.where(t.date.isin(C), "calm", "")); return t[t.use != ""].reset_index(drop=True)
def period(d): return np.where((d >= "2025-04-07") & (d <= "2025-04-21"), "APR25", np.where(d < "2021", "FIT", "HOLD"))
