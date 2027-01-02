"""Per-setup effect (all 20 sessions, Live) of the family winners c_n10 and d_x0.20, and robust stats of the pm-short book."""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, '/home/user/MCF')
from mcf.analytics.robust import day_t, wo_top_days
D = sys.argv[1]
pm = pd.read_parquet(D + 'pm_feat.parquet')
def robust(p):
    d = p.groupby('date').R.agg(['size', 'sum'])
    best = d['sum'].idxmax(); tot = d['sum'].sum()
    return dict(lots=len(p), days=len(d), R=round(tot, 1), avg=round(p.R.mean(), 3),
                avg_wo_best_day=round((tot - d.loc[best, 'sum']) / (len(p) - d.loc[best, 'size']), 3),
                best_day_share=round(d.loc[best, 'sum'] / tot, 2) if tot > 0 else None,
                day_t=round(day_t((d['sum'] / d['size']).values), 2),
                avg_wo_top2=round(wo_top_days({k: [v['size'], v['sum']] for k, v in d.iterrows()}, 2), 3))
out = {'pm_short_book': robust(pm)}
masks = {'c_n10': pm.crowd_acct >= 10, 'd_x0.20': pm.spy_r30 >= .20}
for n, mk in masks.items():
    out[n + '_kept_book'] = robust(pm[~mk])
    rows = []
    for s, g in pm.groupby('strategy'):
        m = mk[g.index]
        if m.any(): rows.append(dict(setup=s[:60], lots=len(g), removed=int(m.sum()), R_before=round(g.R.sum(), 1), change=round(-g[m].R.sum(), 1)))
    t = pd.DataFrame(rows).sort_values('change')
    out[n + '_per_setup'] = t.to_dict('records')
    print('==', n, 'improve', (t.change > 0).sum(), round(t.change[t.change > 0].sum(), 1), 'worse', (t.change < 0).sum(), round(t.change[t.change < 0].sum(), 1))
    print(pd.concat([t.head(5), t.tail(5)]).to_string(index=False))
print(json.dumps({k: v for k, v in out.items() if 'per_setup' not in k}, indent=1))
json.dump(out, open('results_persetup.json', 'w'), indent=1)
