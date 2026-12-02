"""ROUND 9: opening activity for every liquid name of every session (1-minute bars 04:00-10:00 ET):
premarket volume, volume in 09:30-09:45 / 09:30-10:00, return open->09:45 / 10:00 (first bar open to the close of the
last bar before the selection time), first-15-minute range, and the session open from the first regular bar.
  python open9.py SPLIT -> R9DATA/open_SPLIT.parquet. Educational only - not financial advice."""
import sys, time
import numpy as np, pandas as pd
import r9lib as L
sp = sys.argv[1]
F = pd.read_parquet(L.DATA / f"dfeat_{sp}.parquet")
out = []
t0 = time.time()
for k, (d, g) in enumerate(F.groupby("date")):
    B = L.minute_bars(d, list(g.sym), "04:00", "10:00")
    rec = []
    for s in g.sym:
        b = B.get(s)
        if b is None or not len(b):
            rec.append((d, s) + (np.nan,) * 9); continue
        pm = b[b.m < 0]; r = b[b.m >= 0]
        a15 = r[r.m < 15]; a30 = r[r.m < 30]
        o0 = r.o.iloc[0] if len(r) and r.m.iloc[0] == 0 else np.nan
        rec.append((d, s, pm.v.sum(), a15.v.sum(), a30.v.sum(), o0,
                    a15.c.iloc[-1] if len(a15) else np.nan, a30.c.iloc[-1] if len(a30) else np.nan,
                    a15.h.max() if len(a15) else np.nan, a15.l.min() if len(a15) else np.nan, len(a15)))
    out.append(pd.DataFrame(rec, columns=["date", "sym", "pmv", "v15", "v30", "o930", "c15", "c30", "h15", "l15", "n15"]))
    if k % 20 == 0:
        print(d, len(g), L.STATS, f"{time.time()-t0:.0f}s", flush=True)
O = pd.concat(out, ignore_index=True)
O.to_parquet(L.DATA / f"open_{sp}.parquet")
print(sp, len(O), L.STATS, f"{time.time()-t0:.0f}s")
