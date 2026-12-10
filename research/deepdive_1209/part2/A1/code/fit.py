import json, sys, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/A1/code')
from a1lib import *
OUT = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/A1/'
X = load(True); F = X[X.sim_split == 'FIT']
rows = []
for scope in ('ALL', 'LONG', 'SHORT'):
    G = F[scope_mask(F, scope)]
    for rule, var in configs():
        sk = skip(G, rule, var)
        o, P = evaluate(G, sk)
        if o is None:
            rows.append(dict(rule=rule, var=var, scope=scope, n_aff=0, eligible=False)); continue
        el = (o['kept_share'] >= 0.5 and o['gate_avg_r'] > o['base_avg_r'] and o['gate_avg_r_wo_best_day'] > o['base_avg_r_wo_best_day']
              and o['improved'] >= 0.5 * o['n_aff'])
        rows.append(dict(rule=rule, var=var, scope=scope, eligible=el, d_pooled=round(o['gate_avg_r'] - o['base_avg_r'], 4), **o))
R = pd.DataFrame(rows); R.to_csv(OUT + 'fit_all_configs.csv', index=False)
print('configs tried', len(R))
fz = {}
for rule, g in R.groupby('rule', sort=False):
    e = g[g.eligible == True]
    if e.empty:
        fz[rule] = None; continue
    b = e.sort_values('d_pooled', ascending=False).iloc[0]
    fz[rule] = dict(var=b['var'], scope=b['scope'])
json.dump(fz, open(OUT + 'FROZEN.json', 'w'), indent=1)
pd.set_option('display.width', 250)
print(R[['rule','var','scope','eligible','n_aff','kept_share','base_avg_r','gate_avg_r','base_avg_r_wo_best_day','gate_avg_r_wo_best_day','improved','worse','d_pooled']].sort_values(['rule','d_pooled'],ascending=[True,False]).groupby('rule').head(4).to_string(index=False))
print(json.dumps(fz, indent=1))
