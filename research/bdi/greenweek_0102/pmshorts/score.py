"""Score the 10 pre-registered configs on Live A-H pm shorts. Educational only."""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, '/home/user/MCF')
from mcf.analytics.robust import day_t
D = sys.argv[1]
pm = pd.read_parquet(D + 'pm_feat.parquet')
lots = pd.read_parquet(D + 'lots.parquet'); AH = lots[lots.acct != 'Gen']
book_day = AH.groupby('date').R.sum()
pmday = pm.groupby('date').R.sum()
TRAIN_END = '2026-12-15'
CFG = {
 'a_k0.5_f0.25': lambda p: (p.spy_dd >= .5) & (p.spy_rebound >= .25),
 'a_k0.5_f0.40': lambda p: (p.spy_dd >= .5) & (p.spy_rebound >= .40),
 'a_k0.75_f0.25': lambda p: (p.spy_dd >= .75) & (p.spy_rebound >= .25),
 'a_k0.75_f0.40': lambda p: (p.spy_dd >= .75) & (p.spy_rebound >= .40),
 'b_k0.5': lambda p: p.sym_stretch >= .5,
 'b_k1.0': lambda p: p.sym_stretch >= 1.0,
 'c_n5': lambda p: p.crowd_acct >= 5,
 'c_n10': lambda p: p.crowd_acct >= 10,
 'd_x0.10': lambda p: p.spy_r30 >= .10,
 'd_x0.20': lambda p: p.spy_r30 >= .20,
}
def wobd(daily):
    s = daily.sort_values(); return (daily.sum() - s.iloc[-1]) / max(len(daily) - 1, 1)
def evaluate(p, mask):
    rem = p[mask]; keep = p[~mask]
    dR = -rem.R.sum()
    saved_day = (-rem.groupby('date').R.sum()).reindex(p.date.unique(), fill_value=0)
    pmd = p.groupby('date').R.sum()
    red = pmd[pmd < 0].index; green = pmd[pmd >= 0].index
    saved_red = saved_day[red].sum(); cost_green = -saved_day[green].sum()  # positive = R given up on green afternoons
    wo_best = dR - saved_day.max() if len(saved_day) else 0
    st = []
    for s, g in p.groupby('strategy'):
        r = -g[mask[g.index]].R.sum()
        if mask[g.index].any(): st.append(r)
    st = np.array(st)
    bd = AH[AH.date.isin(p.date.unique())].groupby('date').R.sum()
    bd_new = bd.sub(-saved_day.reindex(bd.index, fill_value=0), fill_value=0)  # book day minus removed R
    bd_new = bd + saved_day.reindex(bd.index, fill_value=0)
    kd = keep.groupby('date').R.sum().reindex(pmd.index, fill_value=0)
    return dict(n_removed=int(mask.sum()), n=len(p), removed_R=round(rem.R.sum(), 1),
                removed_avg=round(rem.R.mean(), 3) if len(rem) else None, kept_avg=round(keep.R.mean(), 3),
                dR=round(dR, 1), saved_on_red=round(saved_red, 1), given_up_on_green=round(cost_green, 1),
                dR_wo_best_saving_day=round(wo_best, 1),
                setups_improve=int((st > 0).sum()), setups_worse=int((st < 0).sum()),
                setups_improve_R=round(st[st > 0].sum(), 1), setups_worse_R=round(st[st < 0].sum(), 1),
                book_green_days_before=int((bd > 0).sum()), book_green_days_after=int((bd_new > 0).sum()),
                pm_wobd_before=round(wobd(pmd), 2), pm_wobd_after=round(wobd(kd), 2),
                saved_day_t=round(day_t(saved_day.values), 2))
res = {}
for name, f in CFG.items():
    m = f(pm)
    tr = pm.date <= TRAIN_END
    res[name] = {'all': evaluate(pm, m), 'train': evaluate(pm[tr], m[tr]), 'test': evaluate(pm[~tr], m[~tr]),
                 'test_no1231': evaluate(pm[~tr & (pm.date != '2026-12-31')], m[~tr & (pm.date != '2026-12-31')])}
fam = {}
for name in CFG:
    fam.setdefault(name[0], []).append(name)
winners = {k: max(v, key=lambda n: res[n]['train']['dR']) for k, v in fam.items()}
json.dump({'configs': res, 'winners': winners}, open('results_live.json', 'w'), indent=1)
cols = ['n_removed', 'removed_avg', 'kept_avg', 'dR', 'saved_on_red', 'given_up_on_green', 'dR_wo_best_saving_day', 'setups_improve', 'setups_worse', 'book_green_days_before', 'book_green_days_after', 'pm_wobd_before', 'pm_wobd_after', 'saved_day_t']
for part in ['train', 'test', 'test_no1231', 'all']:
    print('==', part); print(pd.DataFrame({k: v[part] for k, v in res.items()}).T[cols].to_string())
print('winners', winners)
