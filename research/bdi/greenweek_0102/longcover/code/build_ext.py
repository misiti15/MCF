"""Extend the 1,226-symbol cache past 2026-12-03 with daily packs (12-04..12-29) + Alpaca GET (12-30/31),
written per symbol as ext/<SYM>.parquet (ET index, OHLCV). Educational only."""
import glob, os, pandas as pd
C = '/tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/cache_hist/1Min/'
P = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/rstore/packs/'
W = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/lc_work/'
syms = sorted(os.path.basename(f)[:-8] for f in glob.glob(C + '*.parquet'))
fs = [f for f in sorted(glob.glob(P + '1min-*.parquet')) if f[-18:-8] > '2026-12-03'] + sorted(glob.glob(W + 'late_*.parquet'))
parts = []
for f in fs:
    d = pd.read_parquet(f, filters=[('symbol', 'in', syms)])
    d['ts'] = pd.to_datetime(d.ts, utc=True).dt.tz_convert('America/New_York'); parts.append(d)
    print(f[-18:-8], len(d), d.symbol.nunique())
d = pd.concat(parts); os.makedirs(W + 'ext', exist_ok=True)
for s, x in d.groupby('symbol'):
    x.set_index('ts')[['open', 'high', 'low', 'close', 'volume']].sort_index().to_parquet(W + f'ext/{s}.parquet')
print('written', d.symbol.nunique())
