"""Minute matrices (day x 390 slots) of open / close / volume for one symbol, from the lock-guarded loader.
Missing minutes: close forward-filled, open = previous close, volume 0. Half days (SPY session ends before 15:45) and
days with < 300 bars for the symbol are dropped. Educational only - not financial advice."""
import os
import numpy as np, pandas as pd
import ncommon as N

_CAL = {}


def calendar():
    if "d" not in _CAL:
        b = N.C.load("SPY")
        last = b.groupby("date").mn.max()
        _CAL["d"] = set(last[last >= 945].index)  # full sessions only (half days end 12:59)
    return _CAL["d"]


def mats(sym, cache=True):
    p = f"{N.ND}/m_{sym}.npz"
    if cache and os.path.exists(p):
        z = np.load(p, allow_pickle=False)
        return list(z["dates"]), z["O"], z["C"], z["V"]
    b = N.C.load(sym)
    if b is None:
        return None
    b = b[b.date.isin(calendar())]
    cnt = b.groupby("date").size(); good = cnt[cnt >= 300].index
    b = b[b.date.isin(good)]
    if not len(b):
        return None
    slot = (b.mn - 570).values
    dates = sorted(b.date.unique()); di = pd.Index(dates).get_indexer(b.date)
    D = len(dates)
    O = np.full((D, 390), np.nan, np.float32); Cc = np.full((D, 390), np.nan, np.float32); V = np.zeros((D, 390), np.float32)
    O[di, slot] = b.open.values; Cc[di, slot] = b.close.values; V[di, slot] = b.volume.values
    Cc = pd.DataFrame(Cc.T).ffill().bfill().values.T.astype(np.float32)  # per day (columns = days after transpose)
    prevc = np.concatenate([Cc[:, :1], Cc[:, :-1]], axis=1)
    O = np.where(np.isnan(O), prevc, O).astype(np.float32)
    N.assert_unlocked(dates)
    if cache:
        np.savez(p, dates=np.array(dates), O=O, C=Cc, V=V)
    return dates, O, Cc, V
