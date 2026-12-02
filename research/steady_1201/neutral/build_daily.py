"""Daily OHLCV + dollar volume + 5-min ATR (bps) for every cached symbol (lock dropped in the loader).
Used ONLY to pick the universe point-in-time (prior-60-day medians). Educational only - not financial advice."""
import os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ncommon as N

def one(s):
    try:
        b = N.C.load(s)
        if b is None or len(b) < 1000:
            return None
        g = b.groupby("date")
        d = pd.DataFrame(dict(o=g.open.first(), h=g.high.max(), l=g.low.min(), c=g.close.last(), v=g.volume.sum(), n=g.size()))
        d["dv"] = (b.close * b.volume).groupby(b.date).sum()
        b5 = b.close.groupby([b.date, b.mn // 5]).agg(["first", "last"])
        hl = (b.high.groupby([b.date, b.mn // 5]).max() - b.low.groupby([b.date, b.mn // 5]).min()) / b5["last"]
        d["r5bps"] = 1e4 * hl.groupby(level=0).mean()
        d["sym"] = s
        return d.reset_index()
    except Exception as e:
        print(s, e, flush=True); return None

if __name__ == "__main__":
    pool = sorted(set(f[:-8] for f in os.listdir(N.C.HIST)) | set(f[:-8] for f in os.listdir(N.C.FRESH)))
    with Pool(4) as p:
        out = [x for x in p.imap_unordered(one, pool, chunksize=8) if x is not None]
    D = pd.concat(out); N.assert_unlocked(D.date.unique())
    D.to_parquet(N.ND + "/daily.parquet", index=False); print(len(D), D.sym.nunique())
