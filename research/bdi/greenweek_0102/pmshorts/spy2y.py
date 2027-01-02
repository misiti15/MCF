"""2-year SPY bar study (NOT a backtest of the setups): at 13:00-14:55 minutes (every 5 min) where a tape state
holds, is SPY's return to the close higher than where it doesn't? Locked block 2024-11-01..2025-02-28 never fetched."""
import os, sys, json
import numpy as np, pandas as pd
from datetime import datetime
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
from alpaca.data.enums import Adjustment, DataFeed
sys.path.insert(0, '/home/user/MCF')
from mcf.analytics.robust import day_t
D = sys.argv[1]; P = D + 'spy2y.parquet'
WIN = [(datetime(2022, 12, 1), datetime(2024, 10, 31, 23)), (datetime(2025, 3, 3, 13), datetime(2026, 12, 1))]
if not os.path.exists(P):
    cl = StockHistoricalDataClient(os.environ['ALPACA_API_KEY'], os.environ['ALPACA_SECRET_KEY'])
    parts = []
    for s, e in WIN:
        for tf, nm in [(TimeFrame(1, TimeFrameUnit.Minute), 'm'), (TimeFrame.Day, 'd')]:
            df = cl.get_stock_bars(StockBarsRequest(symbol_or_symbols='SPY', timeframe=tf, start=s, end=e, adjustment=Adjustment.SPLIT, feed=DataFeed.SIP)).df.reset_index()
            df['kind'] = nm; parts.append(df)
    pd.concat(parts).to_parquet(P)
a = pd.read_parquet(P)
a['ts'] = pd.to_datetime(a.timestamp, utc=True).dt.tz_convert('America/New_York'); a['date'] = a.ts.dt.strftime('%Y-%m-%d')
assert not ((a.date >= '2024-11-01') & (a.date <= '2025-02-28')).any()
d = a[a.kind == 'd'].sort_values('date').set_index('date')
pc = d.close.shift(); tr = np.maximum(d.high, pc) - np.minimum(d.low, pc)
atr = tr.rolling(14).mean().shift()
m = a[(a.kind == 'm')]
m = m[(m.ts.dt.time >= pd.Timestamp('09:30').time()) & (m.ts.dt.time < pd.Timestamp('16:00').time())]
rows = []
for day, g in m.groupby('date'):
    if day < '2023-01-03' or day not in atr.index or np.isnan(atr[day]): continue
    g = g.set_index('ts').sort_index()
    if len(g) < 300: continue   # skip half days
    t0950 = pd.Timestamp(day + ' 09:49', tz='America/New_York')
    p0950 = g.loc[:t0950].close.iloc[-1]; close = g.close.iloc[-1]
    for hhmm in pd.date_range(day + ' 13:00', day + ' 14:55', freq='5min', tz='America/New_York'):
        em = hhmm - pd.Timedelta(minutes=1)
        aft = g.loc[pd.Timestamp(day + ' 09:50', tz='America/New_York'):em]
        now = aft.close.iloc[-1]; low = min(aft.low.min(), p0950)
        dd = (p0950 - low) / atr[day]; reb = (now - low) / (p0950 - low) if p0950 > low else 0.0
        r30 = (now / g.loc[:em - pd.Timedelta(minutes=30)].close.iloc[-1] - 1) * 100
        rows.append((day, hhmm, dd, reb, r30, (close / now - 1) * 1e4))
x = pd.DataFrame(rows, columns=['date', 't', 'spy_dd', 'spy_rebound', 'spy_r30', 'fwd_bp'])
x['period'] = np.where(x.date < '2024-11-01', '2023-24', '2025-26')
CF = {'a_k0.5_f0.25': (x.spy_dd >= .5) & (x.spy_rebound >= .25), 'a_k0.5_f0.40': (x.spy_dd >= .5) & (x.spy_rebound >= .40),
      'a_k0.75_f0.25': (x.spy_dd >= .75) & (x.spy_rebound >= .25), 'a_k0.75_f0.40': (x.spy_dd >= .75) & (x.spy_rebound >= .40),
      'd_x0.10': x.spy_r30 >= .10, 'd_x0.20': x.spy_r30 >= .20}
x['clock'] = x.t.dt.strftime('%H:%M')
x['ex_bp'] = x.fwd_bp - x.groupby(['period', 'clock']).fwd_bp.transform('mean')   # excess over same clock minute, same period
out = {}
for n, mk in CF.items():
    for per in ['2023-24', '2025-26', 'all']:
        sel = (x.period == per).values if per != 'all' else np.ones(len(x), bool)
        xx = x[sel].assign(s=mk[sel].values)
        st = xx[xx.s]
        dm = st.groupby('date').ex_bp.mean()    # one number per state day (day-clustered)
        out[f'{n}|{per}'] = dict(days=int(xx.date.nunique()), days_state=int(len(dm)), share_minutes=round(xx.s.mean(), 3),
                                 fwd_bp_state=round(st.fwd_bp.mean(), 2), fwd_bp_other=round(xx[~xx.s].fwd_bp.mean(), 2),
                                 excess_vs_clock_bp_daymean=round(dm.mean(), 2), day_t=round(day_t(dm.values), 2))
r = pd.DataFrame(out).T; print(r.to_string())
print('unconditional fwd bp', x.groupby('period').fwd_bp.mean().round(2).to_dict())
def clustered(st):
    g = st.groupby('date').ex_bp.agg(['sum', 'size'])
    est = g['sum'].sum() / g['size'].sum(); u = g['sum'] - est * g['size']; G = len(g)
    se = np.sqrt(G / (G - 1) * (u ** 2).sum()) / g['size'].sum()
    return round(est, 2), round(est / se, 2)
for n, mk in CF.items():
    for per in ['2023-24', '2025-26', 'all']:
        sel = (x.period == per).values if per != 'all' else np.ones(len(x), bool)
        st = x[sel & mk.values]
        e, t = clustered(st); out[f'{n}|{per}'].update(excess_bp_minute_weighted=e, clustered_t_minute_weighted=t)
r = pd.DataFrame(out).T; print(r[['days_state', 'excess_vs_clock_bp_daymean', 'day_t', 'excess_bp_minute_weighted', 'clustered_t_minute_weighted']].to_string())
json.dump(out, open('results_spy2y.json', 'w'), indent=1)
