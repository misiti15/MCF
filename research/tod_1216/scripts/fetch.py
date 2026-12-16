"""Read-only Alpaca 1-minute bar GETs (market data only). usage: fetch.py <symbols.txt> <start> <end> <out.pkl>"""
import os, sys, time
import pandas as pd
from datetime import datetime
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
from alpaca.data.enums import Adjustment, DataFeed
syms = [s.strip() for s in open(sys.argv[1]) if s.strip()]
start, end, out = sys.argv[2], sys.argv[3], sys.argv[4]
cl = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
feed = DataFeed(os.environ.get("ALPACA_DATA_FEED", "sip"))
parts = []
for i in range(0, len(syms), 50):
    ch = syms[i:i + 50]
    for a in range(3):
        try:
            df = cl.get_stock_bars(StockBarsRequest(symbol_or_symbols=ch, timeframe=TimeFrame(1, TimeFrameUnit.Minute),
                                   start=pd.Timestamp(start, tz="America/New_York").to_pydatetime(),
                                   end=pd.Timestamp(end, tz="America/New_York").to_pydatetime(),
                                   adjustment=Adjustment.SPLIT, feed=feed)).df
            break
        except Exception as e:
            print("retry", type(e).__name__, str(e)[:100]); time.sleep(5)
    if len(df):
        df = df.reset_index()
        df["ts"] = df["timestamp"].dt.tz_convert("America/New_York").dt.tz_localize(None)
        hm = df["ts"].dt.hour * 60 + df["ts"].dt.minute
        df = df[(hm >= 570) & (hm < 960)][["symbol", "ts", "open", "high", "low", "close", "volume"]]
        for c in ("open", "high", "low", "close"):
            df[c] = df[c].astype("float32")
        parts.append(df)
    print(i, len(syms), flush=True)
pd.concat(parts, ignore_index=True).to_pickle(out)
