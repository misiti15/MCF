"""Fetch Alpaca 5-minute + daily bars (GET only, market data) for the study set's live symbol-days. No secrets printed."""
import os, sys, pandas as pd
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
from alpaca.data.enums import Adjustment, DataFeed
OUT = sys.argv[1]
D = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/dd1209/data'
t = pd.read_csv(D + '/trades_live.csv.gz'); u = pd.read_csv(D + '/top20_union.csv')
x = t[t.setup.isin(u.setup)]
cl = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
feed = DataFeed(os.environ.get("ALPACA_DATA_FEED", "iex").lower())
def get(syms, tf, s, e):
    r = cl.get_stock_bars(StockBarsRequest(symbol_or_symbols=syms, timeframe=tf, start=s, end=e, adjustment=Adjustment.SPLIT, feed=feed)).df
    return r.reset_index() if len(r) else r
parts = []
for d, g in x.groupby('date'):
    syms = sorted(set(g.symbol) | {'SPY', 'QQQ'})
    s = pd.Timestamp(d + ' 09:30', tz='America/New_York'); e = pd.Timestamp(d + ' 16:00', tz='America/New_York')
    for i in range(0, len(syms), 200):
        r = get(syms[i:i+200], TimeFrame(5, TimeFrameUnit.Minute), s, e)
        if len(r): parts.append(r)
    print(d, len(syms), flush=True)
pd.concat(parts).to_parquet(OUT + '/bars5.parquet')
allsy = sorted(set(x.symbol) | {'SPY', 'QQQ'}); dp = []
for i in range(0, len(allsy), 200):
    r = get(allsy[i:i+200], TimeFrame.Day, pd.Timestamp('2026-08-01', tz='America/New_York'), pd.Timestamp('2026-12-10', tz='America/New_York'))
    if len(r): dp.append(r)
pd.concat(dp).to_parquet(OUT + '/daily.parquet'); print('done')
