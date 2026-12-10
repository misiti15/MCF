"""Ship-agent 1-min loader: cache (locked block filtered) + the 12-04..12-09 SIP fetch. Educational only."""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, "/home/user/MCF")
from mcf.hunch import data as D
CACHE = Path("/tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/cache_hist/1Min")
EXT = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/hu/holdout_LOCKED/ext1min_2026-12-04_09")
LO = pd.Timestamp("2025-03-01", tz=D.TZ)

def load_1min(symbol):
    a = D.load_1min(symbol, CACHE)
    a = a[a.index >= LO]
    e = EXT / f"{symbol}.parquet"
    if e.exists():
        b = pd.read_parquet(e)
        b.index = b.index.tz_convert(a.index.tz) if b.index.tz is not None else b.index.tz_localize(D.TZ)
        b = b[b.index > a.index.max()][a.columns]
        a = pd.concat([a, b])
    return a[~a.index.duplicated(keep="first")].sort_index()
