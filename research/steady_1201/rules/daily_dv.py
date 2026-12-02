"""STEADY-1201 rules step 0: daily close / dollar volume per symbol from the 1-minute caches (locked block dropped at
read time, never kept). Used only for the point-in-time monthly top-150 ADV ranking. Writes WORK/daily_dv.parquet.
Educational only - not financial advice."""
import os
import sys
from multiprocessing import Pool
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HIST, FRESH, LOCK, WORK  # noqa: E402


def one(path):
    try:
        x = pd.read_parquet(path, columns=["close", "volume"])
    except Exception:
        return None
    d = x.index.strftime("%Y-%m-%d")
    keep = (d < LOCK[0]) | (d > LOCK[1])
    x = x[keep]; d = d[keep]
    if x.empty:
        return None
    g = pd.DataFrame({"date": d, "dv": x.close.to_numpy() * x.volume.to_numpy(), "close": x.close.to_numpy()})
    out = g.groupby("date").agg(dv=("dv", "sum"), close=("close", "last"), nmin=("close", "size")).reset_index()
    out["symbol"] = os.path.basename(path)[:-8]
    out["src"] = "hist" if path.startswith(HIST) else "fresh"
    return out


if __name__ == "__main__":
    paths = [os.path.join(HIST, f) for f in os.listdir(HIST) if f.endswith(".parquet")] + \
            [os.path.join(FRESH, f) for f in os.listdir(FRESH) if f.endswith(".parquet")]
    with Pool(4) as p:
        parts = [r for r in p.imap_unordered(one, paths, chunksize=8) if r is not None]
    D = pd.concat(parts, ignore_index=True)
    assert not D.date.between(*LOCK).any()
    D.to_parquet(f"{WORK}/daily_dv.parquet", index=False)
    print(D.shape, D.date.min(), D.date.max(), D.symbol.nunique())
