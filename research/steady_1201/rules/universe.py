"""STEADY-1201 rules step 1: point-in-time monthly universe. For each month: top 150 stocks by median daily dollar
volume over the last 20 available non-locked sessions before the month (>= 10 sessions present, last close >= $10),
from the pool of the cache that serves that month (cache_fresh for months <= 2024-09, cache_hist from 2024-10),
plus the 20 fixed major ETFs. Writes WORK/universe.json. Educational only - not financial advice."""
import json
import os
import sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ETFS, NOT_STOCK, N_STOCKS, PRICE_MIN, WORK, LOCK, period  # noqa: E402

D = pd.read_parquet(f"{WORK}/daily_dv.parquet")
assert not D.date.between(*LOCK).any()
D = D[D.nmin >= 200]
months = ["2023-%02d" % m for m in range(1, 13)] + ["2024-%02d" % m for m in range(1, 11)] + \
         ["2025-%02d" % m for m in range(3, 13)] + ["2026-%02d" % m for m in range(1, 12)]
U = {}
for m in months:
    pool_src = "fresh" if m <= "2024-09" else "hist"
    pool = set(D[D.src == pool_src].symbol)
    # lookback data: both caches (fresh up to 2024-09-13, hist from 2024-09-16), deduped per symbol-date
    hist = D[(D.date < m + "-01") & D.symbol.isin(pool)].sort_values("src").drop_duplicates(["symbol", "date"])
    dates = sorted(hist.date.unique())[-20:]
    h = hist[hist.date.isin(dates)]
    g = h.groupby("symbol").agg(n=("dv", "size"), mdv=("dv", "median"), last=("close", "last"))
    g = g[(g.n >= 10) & (g["last"] >= PRICE_MIN) & ~g.index.isin(NOT_STOCK)]
    stocks = g.sort_values("mdv", ascending=False).index[:N_STOCKS].tolist()
    etfs = [e for e in ETFS if e in pool]
    U[m] = {"stocks": stocks, "etfs": etfs, "rank_window": [dates[0], dates[-1]]}
    print(m, pool_src, len(stocks), len(etfs), dates[0], dates[-1], stocks[:6])
json.dump(U, open(f"{WORK}/universe.json", "w"))
allsym = sorted(set(s for v in U.values() for s in v["stocks"] + v["etfs"]))
print("union symbols", len(allsym))
