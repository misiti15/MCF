"""Part 1: Live long setups by SPY direction after 09:50 and afternoon. Educational only."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/MCF')
from mcf.analytics.robust import day_t
W = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/lc_work/'
d = pd.read_parquet(W + 'lots.parquet'); s = pd.read_csv(W + 'spy_days.csv')
d = d.merge(s[['date', 'dir', 'pmdir']], on='date', how='left')
d['pm'] = (d.et.dt.hour * 60 + d.et.dt.minute) >= 12 * 60 + 30
ah = d[d.acct != 'Gen']
short_day = ah[ah.side == -1].groupby('date').R.sum()
allsess = sorted(d.date.unique())
def rob(x):
    g = x.groupby('date').R.agg(['sum', 'mean', 'count'])
    n = len(x); tot = x.R.sum(); bd = g['sum'].idxmax()
    wob = (tot - g['sum'].max()) / max(n - g.loc[bd, 'count'], 1)
    top2 = g['sum'].nlargest(2).index; wo2 = x[~x.date.isin(top2)].R.mean() if g.shape[0] > 2 else np.nan
    return dict(lots=n, days=g.shape[0], R=round(tot, 1), avg=round(x.R.mean(), 3), wob=round(wob, 3), wo2=round(wo2, 3),
                bshare=round(g['sum'].max() / tot, 2) if tot > 0 else np.nan, dayt=round(day_t(g['mean']), 2))
rows = []
L = d[d.side == 1]
for (st, ac), x in L.groupby(['strategy', 'acct']):
    pass
for st, x in L.groupby('strategy'):
    if len(x) < 20: continue
    r = dict(setup=st, accts=''.join(sorted(x.acct.unique())), **rob(x))
    for k, col in (('UP', 'dir'), ('DOWN', 'dir'), ('PM-UP', 'pmdir'), ('PM-DOWN', 'pmdir')):
        y = x[x[col] == k]; r[k] = round(y.R.mean(), 3) if len(y) else np.nan; r['n_' + k] = len(y)
    y = x[x.pm]; r['pm_lots'] = len(y)
    r['pm_PM-UP'] = round(y[y.pmdir == 'PM-UP'].R.mean(), 3) if len(y) else np.nan
    dd = x.groupby('date').R.sum().reindex(allsess, fill_value=0.0)
    r['corr_short'] = round(np.corrcoef(dd.reindex(short_day.index, fill_value=0), short_day)[0, 1], 2)
    r['job'] = bool(r['avg'] > 0 and r['wob'] > 0 and (r['UP'] or -1) > 0 and (r['PM-UP'] or -1) > 0 and (r['DOWN'] if not np.isnan(r['DOWN']) else 0) >= -0.15)
    rows.append(r)
t = pd.DataFrame(rows).sort_values('R', ascending=False)
t.to_csv(W + 'part1_long_setups.csv', index=False)
pd.set_option('display.width', 250)
print(t.to_string(index=False))
# pooled long book
print('\nPOOLED A-H long book by day type')
for col in ('dir', 'pmdir'):
    print(ah[ah.side == 1].groupby(col, observed=True).R.agg(['count', 'sum', 'mean']).round(3).to_string())
    print(ah[ah.side == -1].groupby(col, observed=True).R.agg(['count', 'sum', 'mean']).round(3).to_string())
lb = ah[ah.side == 1].groupby('date').R.sum().reindex(short_day.index, fill_value=0)
print('corr long book vs short book daily', round(np.corrcoef(lb, short_day)[0, 1], 2))
print('job-doers:', t[t.job].setup.tolist())
