"""ROUND 9: daily bars for every symbol of the universe for one split's segments (lookback included).
  python daily9.py SPLIT -> R9DATA/daily_SPLIT.parquet. Educational only - not financial advice."""
import sys, time
import r9lib as L
sp = sys.argv[1]
syms = L.symbols()
t = time.time()
import pandas as pd
df = pd.concat([L.daily(syms, a, b) for a, b in L.DSEG[sp]], ignore_index=True)
df.to_parquet(L.DATA / f"daily_{sp}.parquet")
print(sp, len(syms), "symbols", df.sym.nunique(), "with bars", len(df), "rows", L.STATS, f"{time.time()-t:.0f}s")
