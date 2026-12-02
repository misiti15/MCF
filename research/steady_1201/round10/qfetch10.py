"""ROUND 10: fetch (resumable) every NBBO quote a split's rows can need: each row's entry time and every exit rule's
exit time for both sides, for the stock and for its SPY / sector hedge ETF.
  python qfetch10.py SPLIT [rows file]  (CHECK / T2: rows restricted to the frozen configs' traded names by final10).
Educational only - not financial advice."""
import sys
import pandas as pd
import r10lib as L, book10 as B
sp = sys.argv[1]
R = pd.read_parquet(L.DATA / (sys.argv[2] if len(sys.argv) > 2 else f"rows_{sp}.parquet"))
QC = L.QuoteCache(sp)
keys = B.needed_keys(R)
print(sp, len(R), "rows", len(keys), "keys", len(keys - set(QC.d)), "missing", flush=True)
QC.ensure(keys)
print("done", L.STATS)
