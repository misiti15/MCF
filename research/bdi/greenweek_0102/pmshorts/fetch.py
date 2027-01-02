"""Fetch 1-min SIP bars for pm-short symbol-days + SPY/QQQ, and daily bars for ATR14. Alpaca GET only."""
import os, sys
import pandas as pd
from datetime import datetime, timedelta
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
from alpaca.data.enums import Adjustment, DataFeed
D = sys.argv[1]
cl = StockHistoricalDataClient(os.environ['ALPACA_API_KEY'], os.environ['ALPACA_SECRET_KEY'])
lots = pd.read_parquet(D + 'lots.parquet')
pm = lots[(lots.side == -1) & (lots.et.dt.hour >= 13) & (lots.acct != 'Gen')]
def get(syms, start, end, tf):
    r = StockBarsRequest(symbol_or_symbols=syms, timeframe=tf, start=start, end=end, adjustment=Adjustment.SPLIT, feed=DataFeed.SIP)
    df = cl.get_stock_bars(r).df
    return df.reset_index()
mins = []
for d, g in pm.groupby('date'):
    syms = sorted(set(g.symbol) | {'SPY', 'QQQ'})
    s = pd.Timestamp(d + ' 09:30', tz='America/New_York'); e = pd.Timestamp(d + ' 16:00', tz='America/New_York')
    for i in range(0, len(syms), 200):
        mins.append(get(syms[i:i+200], s.to_pydatetime(), e.to_pydatetime(), TimeFrame(1, TimeFrameUnit.Minute)))
    print(d, len(syms), flush=True)
m = pd.concat(mins); m.to_parquet(D + 'min.parquet'); print('min rows', len(m))
syms = sorted(set(pm.symbol) | {'SPY', 'QQQ'})
dl = []
for i in range(0, len(syms), 200):
    dl.append(get(syms[i:i+200], datetime(2026, 10, 1), datetime(2027, 1, 1), TimeFrame.Day))
dd = pd.concat(dl); dd.to_parquet(D + 'daily.parquet'); print('daily rows', len(dd))
