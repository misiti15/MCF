"""Shared loaders for GW3 longcover (bar engine). Locked block 2024-11-01..2025-02-28 dropped at load. Educational only."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/MCF')
C = '/tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/cache_hist/1Min/'
W = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/lc_work/'
LOCK0, LOCK1 = '2024-11-01', '2025-02-28'
HALF = {'2024-11-29', '2024-12-24', '2025-07-03', '2025-11-28', '2025-12-24', '2026-11-27', '2026-12-24'}

def load_sym(s):
    parts = []
    if os.path.exists(C + s + '.parquet'):
        d = pd.read_parquet(C + s + '.parquet'); d = d[d.index < pd.Timestamp('2026-12-04', tz='America/New_York')]; parts.append(d)
    if os.path.exists(W + 'ext/' + s + '.parquet'):
        parts.append(pd.read_parquet(W + 'ext/' + s + '.parquet'))
    if not parts:
        return None
    d = pd.concat(parts)
    d.index = pd.DatetimeIndex(d.index).tz_convert('America/New_York')
    day = d.index.strftime('%Y-%m-%d')
    keep = ~((day >= LOCK0) & (day <= LOCK1))
    d = d[keep]; day = day[keep]
    m = d.index.hour * 60 + d.index.minute - 570
    ok = (m >= 0) & (m < 390)
    d = d[ok]; d = d.assign(day=day[ok], m=m[ok])
    assert not ((d.day >= LOCK0) & (d.day <= LOCK1)).any()
    return d

def grid(d):
    """-> days (array of str), O,H,L,C,V arrays (ndays, 390); missing minutes: O=H=L=C=prev close, V=0."""
    days, di = np.unique(d.day.values, return_inverse=True)
    n = len(days); shp = (n, 390)
    O = np.full(shp, np.nan); H = O.copy(); L = O.copy(); Cc = O.copy(); V = np.zeros(shp)
    mi = d.m.values
    O[di, mi] = d.open.values; H[di, mi] = d.high.values; L[di, mi] = d.low.values; Cc[di, mi] = d.close.values; V[di, mi] = d.volume.values
    # forward fill close within day
    Cf = pd.DataFrame(Cc).T.ffill().bfill().T.values
    miss = np.isnan(O)
    O[miss] = Cf[miss]; H[miss] = Cf[miss]; L[miss] = Cf[miss]
    return days, O, H, L, Cf, V
