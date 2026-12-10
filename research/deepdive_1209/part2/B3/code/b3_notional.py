"""Artifact check for stop-scaled finalists: re-express the variant in the BASE R unit (equal notional: r x k) so a
wider stop cannot 'improve' a negative-expectancy setup just by shrinking its R unit. Same sims, no new runs."""
import json, sys, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/B3/code')
from b3_stats import stats, load_sims
O = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/B3'
fz = json.load(open(O + '/FROZEN.json')); cfgs = json.load(open(O + '/configs.json'))
Fs = load_sims(O + '/work/fit'); V = load_sims(O + '/work/val'); L = pd.read_csv(O + '/work/live_cf.csv.gz')
rows = []
for s, (c,) in fz.items():
    k = [x for x in cfgs[s]['configs'] if x['id'] == c][0].get('k', 1.0)
    if k == 1.0: continue
    rec = dict(setup=s, cfg=c, k=k)
    for tag, D, col in (('FIT', Fs, None), ('VAL', V, None)):
        b = D[(D.setup == s) & (D.cfg == 'base')]; v = D[(D.setup == s) & (D.cfg == c)]
        B, Vv = stats(b.date.to_numpy(), b.r.to_numpy()), stats(v.date.to_numpy(), v.r.to_numpy() * k)
        for kk in ('avg_r', 'wob', 'worst_day', 'day_t', 'bds'): rec[f'{tag}_base_{kk}'] = B[kk]; rec[f'{tag}_varN_{kk}'] = Vv[kk]
    l = L[L.setup == s]; B, Vv = stats(l.date.to_numpy(), l.r_lr8.to_numpy()), stats(l.date.to_numpy(), l.r_cf.to_numpy() * k)
    for kk in ('avg_r', 'wob', 'worst_day', 'day_t', 'n'): rec[f'LIVE_base_{kk}'] = B[kk]; rec[f'LIVE_varN_{kk}'] = Vv[kk]
    da = rec['VAL_varN_avg_r'] - rec['VAL_base_avg_r']; dw = rec['VAL_varN_wob'] - rec['VAL_base_wob']
    wd = rec['VAL_varN_worst_day'] >= 1.1 * rec['VAL_base_worst_day']
    rec['notional_check'] = 'holds' if (da > 0 and dw > 0 and wd) else 'fails'
    rows.append(rec)
N = pd.DataFrame(rows); N.to_csv(O + '/notional_check.csv', index=False)
pd.set_option('display.width', 300)
print(N[['setup', 'cfg', 'k', 'FIT_base_avg_r', 'FIT_varN_avg_r', 'VAL_base_avg_r', 'VAL_varN_avg_r', 'VAL_base_wob', 'VAL_varN_wob', 'VAL_base_worst_day', 'VAL_varN_worst_day', 'LIVE_base_avg_r', 'LIVE_varN_avg_r', 'notional_check']].to_string(index=False))
