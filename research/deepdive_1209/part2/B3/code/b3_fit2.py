"""Round 2 (pre-registered 2026-12-10 after the round-1 unit artifact was found): SAME 855 FIT sims, SAME finalist rule,
but every variant measured in the BASE R unit (equal notional: r x k). Freezes FROZEN_R2.json before VALIDATE."""
import json, hashlib, sys, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/B3/code')
from b3_stats import stats, load_sims
O = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/B3'
cfgs = json.load(open(O + '/configs.json'))
K = {(s, c['id']): c.get('k', 1.0) for s, v in cfgs.items() for c in v['configs']}
o = load_sims(O + '/work/fit')
o['rN'] = o.r * np.array([K.get((s, c), 1.0) for s, c in zip(o.setup, o.cfg)])
rows = [dict(setup=s, cfg=c, **stats(g.date.to_numpy(), g.rN.to_numpy())) for (s, c), g in o.groupby(['setup', 'cfg'])]
F = pd.DataFrame(rows)
desc = {s: {k['id']: ', '.join(f'{a}={b}' for a, b in k.items() if a != 'id') for k in v['configs']} for s, v in cfgs.items()}
F['change'] = [desc[s].get(c, 'base') for s, c in zip(F.setup, F.cfg)]
frozen = {}
for s, g in F.groupby('setup'):
    b = g[g.cfg == 'base'].iloc[0]; v = g[g.cfg != 'base']; wd = b.worst_day
    ok = v[(v.avg_r >= b.avg_r + 0.01) & (v.wob > b.wob) & (v.worst_day >= 1.10 * wd if wd < 0 else v.worst_day >= wd - 0.1 * abs(wd))]
    F.loc[g.index, 'eligible'] = F.loc[g.index, 'cfg'].isin(ok.cfg)
    if len(ok): frozen[s] = [ok.sort_values('avg_r', ascending=False).iloc[0].cfg]
F.to_csv(O + '/fit_all_configs_R2_notional.csv', index=False)
txt = json.dumps(frozen, indent=1, sort_keys=True); open(O + '/FROZEN_R2.json', 'w').write(txt)
open(O + '/FROZEN_R2_SHA256.txt', 'w').write(hashlib.sha256(txt.encode()).hexdigest() + '  FROZEN_R2.json (before any R2 VALIDATE simulation)\n')
r1 = json.load(open(O + '/FROZEN.json'))
new = {s: c for s, c in frozen.items() if r1.get(s) != c}
print(len(frozen), 'R2 finalists;', len(new), 'differ from R1 (need VALIDATE sims)')
for s, c in frozen.items(): print(s[:60], c[0], desc[s][c[0]], '(same as R1)' if r1.get(s) == c else '')
json.dump(new, open(O + '/FROZEN_R2_new.json', 'w'), indent=1)
