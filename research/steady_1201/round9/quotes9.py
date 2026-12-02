"""ROUND 9: NBBO at every grid time (+2 s) for each pool name (newest valid quote with timestamp <= that time).
  python quotes9.py SPLIT [pool file] -> R9DATA/quotes_SPLIT.parquet (date, sym, g, bid, ask).
Educational only - not financial advice."""
import sys, time
import numpy as np, pandas as pd
import r9lib as L
sp = sys.argv[1]
P = pd.read_parquet(L.DATA / (sys.argv[2] if len(sys.argv) > 2 else f"pool_{sp}.parquet"))
pairs = sorted(set(zip(P.date, P.sym)))
tasks = [(d, s, g) for d, s in pairs for g in L.GRID]
print(len(pairs), "name-days", len(tasks), "quotes", flush=True)
t0 = time.time(); res = []


def one(x):
    d, s, g = x
    return L.quote_at(s, L.open_ns(d) + g * L.MINUTE + L.LAT)


B = 20000
for i in range(0, len(tasks), B):
    ch = tasks[i:i + B]
    r = L.pmap(one, ch, 96)
    res += [(d, s, g, b, a) for (d, s, g), (b, a) in zip(ch, r)]
    print(i + len(ch), L.STATS, f"{time.time()-t0:.0f}s", flush=True)
Q = pd.DataFrame(res, columns=["date", "sym", "g", "bid", "ask"])
Q["g"] = Q.g.astype(np.int16)
Q.to_parquet(L.DATA / f"quotes_{sp}.parquet")
print(sp, len(Q), "missing", int(Q.bid.isna().sum()), L.STATS, f"{time.time()-t0:.0f}s")
