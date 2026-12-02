"""ETF minute matrices (cached), ETF breadth (share of hedge ETFs above their session open, per minute) and the SPY daily
table (prior-20-day realised-vol percentile over the prior 250 sessions; SPY day type for scoring).
Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ncommon as N
from mats import mats

E = {h: mats(h) for h in N.HEDGES}
E = {h: v for h, v in E.items() if v is not None}
alld = sorted(set().union(*[set(v[0]) for v in E.values()]))
B = np.zeros((len(alld), 390), np.float32); Nn = np.zeros((len(alld), 390), np.float32)
ai = pd.Index(alld)
for h, (d, O, C, V) in E.items():
    if h in ("SPY", "QQQ", "IWM"):
        continue
    ix = ai.get_indexer(d)
    B[ix] += (C > O[:, :1]); Nn[ix] += 1
np.savez(N.ND + "/breadth.npz", dates=np.array(alld), B=B / np.maximum(Nn, 1))
d, O, C, V = E["SPY"]
s = pd.DataFrame(dict(date=d, o=O[:, 0], c=C[:, -1]))
s["ret"] = s.c.pct_change()
s["rv20"] = s.ret.rolling(20).std().shift(1)                       # known before the session
s["rvpct"] = s.rv20.rolling(250, min_periods=60).apply(lambda x: (x[:-1] < x[-1]).mean(), raw=True)
s["day_ret"] = s.ret                                               # scoring only (SPY day type), never a signal input
s.to_parquet(N.ND + "/spy_daily.parquet", index=False)
print(len(alld), {h: len(v[0]) for h, v in E.items()})
