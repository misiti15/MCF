"""WB-QUEUE-1222: head rows (09:30-09:45 5-minute bars, tod 935..950) for the CWT-style modules (NM1 = CWT09 trigger),
rebuilt from this round's 1-minute cache with bench10.head_rows_from_1min's own aggregation (the research/bdi/cwt/test_b
headtail.parquet is not in this container). Columns as headtail.parquet: symbol, date, tod, c, h, l, vwap.
Usage: python headtail.py CACHE_DIR OUT.parquet [workers]. Locked block never read (it is not in the cache).
Educational only - not financial advice."""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd

C = Path(sys.argv[1])


def one(p):
    b = pd.read_parquet(p); b.index = pd.DatetimeIndex(b.index).tz_convert("America/New_York")
    hm = b.index.hour * 100 + b.index.minute
    x = b[(hm >= 930) & (hm < 950)].copy()
    if not len(x):
        return None
    x["date"] = x.index.date.astype(str)
    mn = x.index.hour * 60 + x.index.minute
    tod = ((mn - 570) // 5 + 1) * 5 + 570
    x["tod"] = (tod // 60) * 100 + tod % 60
    x["pv"] = x["close"] * x["volume"]
    g = x.groupby(["date", "tod"]).agg(h=("high", "max"), l=("low", "min"), c=("close", "last"), pv=("pv", "sum"),
                                        v=("volume", "sum")).reset_index()
    vw = g.groupby("date").pv.cumsum() / g.groupby("date").v.cumsum().replace(0, np.nan)
    return pd.DataFrame({"symbol": p.stem, "date": pd.to_datetime(g.date), "tod": g.tod.astype(int),
                         "c": g.c.astype("float32"), "h": g.h.astype("float32"), "l": g.l.astype("float32"),
                         "vwap": vw.astype("float32")})


if __name__ == "__main__":
    fs = sorted(C.glob("*.parquet"))
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 2) as pool:
        xs = [x for x in pool.imap_unordered(one, fs, chunksize=8) if x is not None]
    o = pd.concat(xs, ignore_index=True)
    d = o.date.dt.strftime("%Y-%m-%d")
    assert not ((d >= "2024-11-01") & (d <= "2025-02-28")).any()
    o.sort_values(["date", "symbol", "tod"]).to_parquet(sys.argv[2], index=False, compression="zstd")
    print("head rows", len(o), "symbols", o.symbol.nunique())
