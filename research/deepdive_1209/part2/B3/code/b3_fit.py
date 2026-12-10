"""Score all 15 configs per setup on FIT (book-proxy rows), apply the pre-registered finalist rule, freeze."""
import json, hashlib, sys, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/B3/code')
from b3_stats import stats, load_sims
O = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/B3'
cfgs = json.load(open(O + '/configs.json'))
o = load_sims(O + '/work/fit')
rows = []
for (s, c), g in o.groupby(['setup', 'cfg']):
    rows.append(dict(setup=s, cfg=c, **stats(g.date.to_numpy(), g.r.to_numpy())))
F = pd.DataFrame(rows)
desc = {s: {k['id']: ', '.join(f'{a}={b}' for a, b in k.items() if a != 'id') for k in v['configs']} for s, v in cfgs.items()}
F['change'] = [desc[s].get(c, 'base') for s, c in zip(F.setup, F.cfg)]
frozen = {}; fin = []
for s, g in F.groupby('setup'):
    b = g[g.cfg == 'base'].iloc[0]; v = g[g.cfg != 'base']
    wd = b.worst_day
    ok = v[(v.avg_r >= b.avg_r + 0.01) & (v.wob > b.wob) & (v.worst_day >= 1.10 * wd if wd < 0 else v.worst_day >= wd - 0.1 * abs(wd))]
    F.loc[g.index, 'eligible'] = F.loc[g.index, 'cfg'].isin(ok.cfg)
    if len(ok):
        w = ok.sort_values('avg_r', ascending=False).iloc[0]; frozen[s] = [w.cfg]
        fin.append(dict(setup=s, cfg=w.cfg, change=w.change))
F.to_csv(O + '/fit_all_configs.csv', index=False)
txt = json.dumps(frozen, indent=1, sort_keys=True)
open(O + '/FROZEN.json', 'w').write(txt)
open(O + '/FROZEN_SHA256.txt', 'w').write(hashlib.sha256(txt.encode()).hexdigest() + '  FROZEN.json (written before any VALIDATE variant simulation)\n')
print(len(F), 'rows;', F[F.cfg != 'base'].shape[0], 'configs scored;', len(frozen), 'finalists')
print(pd.DataFrame(fin).to_string())
