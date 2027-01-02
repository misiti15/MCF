"""Descriptive: same-day paired removed-minus-kept avg R (does the feature add information beyond the day's tape?),
and the beta of removed / kept daily avg R on SPY 13:00->close. Live A-H pm shorts."""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, '/home/user/MCF'); sys.path.insert(0, '.')
from mcf.analytics.robust import day_t
from score import CFG
D = sys.argv[1]
pm = pd.read_parquet(D + 'pm_feat.parquet')
m = pd.read_parquet(D + 'min.parquet'); m = m[m.symbol == 'SPY'].copy()
m['ts'] = pd.to_datetime(m.timestamp, utc=True).dt.tz_convert('America/New_York'); m['date'] = m.ts.dt.strftime('%Y-%m-%d')
spm = {}
for d, g in m.groupby('date'):
    g = g.set_index('ts'); p13 = g.loc[:pd.Timestamp(d + ' 12:59', tz='America/New_York')].close.iloc[-1]
    spm[d] = (g[g.index.time < pd.Timestamp('16:00').time()].close.iloc[-1] / p13 - 1) * 100
pm['spy_pm'] = pm.date.map(spm)
daily = pm.groupby('date').agg(R=('R', 'mean'), spy=('spy_pm', 'first'))
print('corr per-lot-day avgR vs SPY 13:00->close', round(daily.R.corr(daily.spy), 2), 'sessions', len(daily))
out = {}
for name, f in CFG.items():
    mk = f(pm); pm['rm'] = mk
    g = pm.groupby(['date', 'rm']).R.mean().unstack()
    if True not in g or False not in g: out[name] = None; continue
    g = g.dropna()
    diff = g[True] - g[False]
    rd = pm[mk].groupby('date').R.mean(); kd = pm[~mk].groupby('date').R.mean()
    br = np.polyfit(daily.spy.reindex(rd.index), rd, 1)[0] if len(rd) > 2 else np.nan
    bk = np.polyfit(daily.spy.reindex(kd.index), kd, 1)[0]
    out[name] = dict(days_both=len(diff), paired_removed_minus_kept=round(diff.mean(), 3), paired_t=round(day_t(diff.values), 2),
                     beta_removed_R_per_1pct_spy=round(br, 3), beta_kept=round(bk, 3))
print(pd.DataFrame(out).T.to_string())
json.dump({'corr_day_avgR_vs_spy_pm': round(daily.R.corr(daily.spy), 3), 'paired': out}, open('results_paired.json', 'w'), indent=1)
