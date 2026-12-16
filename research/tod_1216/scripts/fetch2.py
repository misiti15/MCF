"""Read-only Alpaca 1-minute bars, per date for that date's symbols (symdays.csv) + SPY/QQQ. Writes one pkl per date."""
import os, sys, time
import pandas as pd
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
from alpaca.data.enums import Adjustment, DataFeed
W = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216work"
os.makedirs(f"{W}/bars", exist_ok=True)
sd = pd.read_csv(f"{W}/symdays.csv")
cl = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
feed = DataFeed(os.environ.get("ALPACA_DATA_FEED", "sip"))
for d, g in sd.groupby("date"):
    out = f"{W}/bars/{d}.pkl"
    if os.path.exists(out):
        continue
    syms = sorted(set(g.symbol) | {"SPY", "QQQ"})
    parts = []
    for i in range(0, len(syms), 100):
        ch = syms[i:i + 100]
        df = None
        for a in range(4):
            try:
                df = cl.get_stock_bars(StockBarsRequest(symbol_or_symbols=ch, timeframe=TimeFrame(1, TimeFrameUnit.Minute),
                     start=pd.Timestamp(d + " 09:30", tz="America/New_York").to_pydatetime(),
                     end=pd.Timestamp(d + " 16:00", tz="America/New_York").to_pydatetime(),
                     adjustment=Adjustment.SPLIT, feed=feed)).df
                break
            except Exception as e:
                print("retry", type(e).__name__, str(e)[:100], flush=True); time.sleep(10)
        if df is not None and len(df):
            df = df.reset_index()
            df["ts"] = df["timestamp"].dt.tz_convert("America/New_York").dt.tz_localize(None)
            df = df[["symbol", "ts", "open", "high", "low", "close"]]
            for c in ("open", "high", "low", "close"):
                df[c] = df[c].astype("float32")
            parts.append(df)
    pd.concat(parts, ignore_index=True).to_pickle(out)
    print(d, len(syms), flush=True)
