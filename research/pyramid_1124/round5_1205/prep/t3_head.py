"""Round 4 prep: 09:35/09:40/09:45 head rows and 15:05..15:55 tail rows (5-minute h/l/c + session VWAP) for the T3 window (round 5 copy) from the rebuilt 1-minute
cache, the same aggregation as ultimate_1119/top10/bench10.head_rows_from_1min; output columns as headtail.parquet
(symbol, date, tod, h, l, c, vwap). T2 only (<= 2024-09-13). Educational only - not financial advice.
    python t2_head.py CACHE_1MIN OUT.parquet"""
import sys
from pathlib import Path
import numpy as np, pandas as pd

if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    parts = []
    for p in sorted(src.glob("*.parquet")):
        b = pd.read_parquet(p)
        b.index = pd.DatetimeIndex(b.index).tz_convert("America/New_York")
        hm = b.index.hour * 100 + b.index.minute
        x = b[((hm >= 930) & (hm < 950)) | ((hm >= 1500) & (hm < 1555))].copy()
        if not len(x):
            continue
        x["date"] = x.index.date.astype(str)
        x = x[(x.date >= "2021-01-04") & (x.date <= "2022-12-30")]
        mn = x.index.hour * 60 + x.index.minute
        t = ((mn - 570) // 5 + 1) * 5 + 570
        x["tod"] = (t // 60) * 100 + t % 60
        x["pv"] = x["close"] * x["volume"]
        g = x.groupby(["date", "tod"]).agg(h=("high", "max"), l=("low", "min"), c=("close", "last"), pv=("pv", "sum"),
                                            v=("volume", "sum")).reset_index()
        g["vwap"] = g.groupby("date").pv.cumsum() / g.groupby("date").v.cumsum().replace(0, np.nan)
        g.loc[g.tod > 1000, "vwap"] = np.nan   # session VWAP only meaningful for head rows here
        g["symbol"] = p.stem
        parts.append(g[["symbol", "date", "tod", "h", "l", "c", "vwap"]])
    h = pd.concat(parts, ignore_index=True)
    h["date"] = pd.to_datetime(h["date"])
    assert h["date"].max() <= pd.Timestamp("2022-12-30")
    h.to_parquet(out, index=False)
    print(len(h), h.symbol.nunique())
