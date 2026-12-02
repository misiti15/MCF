"""ROUND 9: full-session 1-minute bars (split-adjusted) for each day's pool + SPY/QQQ/IWM + 11 SPDR sectors.
  python bars9.py SPLIT [pool file] -> R9DATA/bars_SPLIT.parquet (long: date, sym, m, o, h, l, c, v; float32).
Educational only - not financial advice."""
import sys, time
import numpy as np, pandas as pd
import r9lib as L
sp = sys.argv[1]
P = pd.read_parquet(L.DATA / (sys.argv[2] if len(sys.argv) > 2 else f"pool_{sp}.parquet"))
out = []; t0 = time.time()
for k, (d, g) in enumerate(P.groupby("date")):
    B = L.minute_bars(d, sorted(set(g.sym) | set(L.ETFS)))
    for s, b in B.items():
        b = b[(b.m >= 0) & (b.m < 390)]
        out.append(pd.DataFrame({"date": d, "sym": s, "m": b.m.astype(np.int16).values,
                                 **{x: b[x].astype(np.float32).values for x in "ohlcv"}}))
    if k % 25 == 0:
        print(d, L.STATS, f"{time.time()-t0:.0f}s", flush=True)
X = pd.concat(out, ignore_index=True)
X.to_parquet(L.DATA / f"bars_{sp}.parquet")
print(sp, len(X), L.STATS, f"{time.time()-t0:.0f}s")
