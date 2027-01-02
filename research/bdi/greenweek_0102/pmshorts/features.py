"""Entry-time features for A-H Live pm shorts (no look-ahead: last complete minute before entry)."""
import sys
import numpy as np, pandas as pd
D = sys.argv[1]
lots = pd.read_parquet(D + 'lots.parquet')
AH = lots[lots.acct != 'Gen'].copy()
pm = AH[(AH.side == -1) & (AH.et.dt.hour >= 13)].copy()
m = pd.read_parquet(D + 'min.parquet')
m['ts'] = pd.to_datetime(m.timestamp, utc=True).dt.tz_convert('America/New_York')
m['date'] = m.ts.dt.strftime('%Y-%m-%d')
m = m[(m.ts.dt.time >= pd.Timestamp('09:30').time()) & (m.ts.dt.time < pd.Timestamp('16:00').time())]
m = m.drop_duplicates(['symbol', 'ts']).sort_values(['symbol', 'ts'])
m['tpv'] = (m.high + m.low + m.close) / 3 * m.volume
g = m.groupby(['symbol', 'date'])
m['vwap'] = g.tpv.cumsum() / g.volume.cumsum()
dly = pd.read_parquet(D + 'daily.parquet')
dly['date'] = pd.to_datetime(dly.timestamp, utc=True).dt.tz_convert('America/New_York').dt.strftime('%Y-%m-%d')
dly = dly.sort_values(['symbol', 'date'])
pc = dly.groupby('symbol').close.shift()
tr = np.maximum(dly.high, pc) - np.minimum(dly.low, pc)
dly['tr'] = tr.fillna(dly.high - dly.low)
dly['atr_prior'] = dly.groupby('symbol').tr.transform(lambda s: s.rolling(14).mean().shift())
atr = dly.set_index(['symbol', 'date']).atr_prior
spy = m[m.symbol == 'SPY'].set_index('ts')
pm['em'] = pm.et.dt.floor('min') - pd.Timedelta(minutes=1)   # last complete bar label
rows = []
msym = {k: v.set_index('ts') for k, v in m[m.symbol.isin(set(pm.symbol))].groupby('symbol')}
for i, r in pm.iterrows():
    d = r.date; sd = spy[spy.date == d]
    p0950 = sd.loc[:pd.Timestamp(d + ' 09:49', tz='America/New_York')].close.iloc[-1]
    after = sd.loc[pd.Timestamp(d + ' 09:50', tz='America/New_York'):r.em]
    now = after.close.iloc[-1]; low = min(after.low.min(), p0950)
    atrs = atr.get(('SPY', d), np.nan)
    dd = (p0950 - low) / atrs
    reb = (now - low) / (p0950 - low) if p0950 > low else 0.0
    r30 = now / sd.loc[:r.em - pd.Timedelta(minutes=30)].close.iloc[-1] - 1
    ms = msym.get(r.symbol); stretch = np.nan
    if ms is not None:
        x = ms[(ms.date == d) & (ms.index <= r.em)]
        if len(x):
            stretch = (x.vwap.iloc[-1] - x.close.iloc[-1]) / atr.get((r.symbol, d), np.nan)
    rows.append((i, dd, reb, r30 * 100, stretch, now / p0950 - 1))
f = pd.DataFrame(rows, columns=['i', 'spy_dd', 'spy_rebound', 'spy_r30', 'sym_stretch', 'spy_from0950']).set_index('i')
pm = pm.join(f)
# crowding
pm = pm.sort_values('et')
def crowd(df):
    t = df.et.values.astype('datetime64[ns]')
    return pd.Series([((t >= x - np.timedelta64(15, 'm')) & (t < x)).sum() for x in t], index=df.index)
pm['crowd_acct'] = pm.groupby(['acct', 'date'], group_keys=False).apply(crowd)
pm['crowd_book'] = pm.groupby('date', group_keys=False).apply(crowd)
pm.drop(columns=['em']).to_parquet(D + 'pm_feat.parquet')
print(pm[['spy_dd', 'spy_rebound', 'spy_r30', 'sym_stretch', 'crowd_acct', 'crowd_book']].describe().round(3).to_string())
print('missing stretch', pm.sym_stretch.isna().sum())
