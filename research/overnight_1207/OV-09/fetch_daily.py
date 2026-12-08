"""OV-09: daily SIP bars (split-adjusted) for every symbol in the universe snapshots, 2026-10-05..2026-12-07.
Read-only Alpaca market-data GET (keys from the environment, never printed). Output: $OV_SCRATCH/daily.parquet.
Educational only - not financial advice."""
import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from alpaca.data.enums import Adjustment, DataFeed
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame

OUT = Path(os.environ["OV_SCRATCH"])
u = pd.read_parquet(OUT / "universe_hist.parquet")
syms = sorted(u["symbol"].dropna().astype(str).unique())
dc = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
parts = []
for i in range(0, len(syms), 200):
    req = StockBarsRequest(symbol_or_symbols=syms[i:i + 200], timeframe=TimeFrame.Day,
                           start=datetime(2026, 10, 5, tzinfo=timezone.utc), end=datetime(2026, 12, 8, tzinfo=timezone.utc),
                           adjustment=Adjustment.SPLIT, feed=DataFeed.SIP)
    df = dc.get_stock_bars(req).df
    if len(df):
        parts.append(df.reset_index()[["symbol", "timestamp", "open", "high", "low", "close", "volume"]])
d = pd.concat(parts, ignore_index=True)
d["day"] = pd.to_datetime(d["timestamp"]).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
d = d.drop(columns="timestamp")
assert not ((d.day >= "2024-11-01") & (d.day <= "2025-02-28")).any()
d.to_parquet(OUT / "daily.parquet")
print(len(d), d.symbol.nunique(), d.day.min(), d.day.max())
