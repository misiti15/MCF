import json, sys, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/B3/code')
from b3_stats import stats, load_sims
O = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/B3'
fz = json.load(open(O + '/FROZEN.json')); cfgs = json.load(open(O + '/configs.json'))
F = pd.read_csv(O + '/fit_all_configs.csv')
V = load_sims(O + '/work/val'); L = pd.read_csv(O + '/work/live_cf.csv.gz')
rows = []
for s in sorted(cfgs):
    fit_b = F[(F.setup == s) & (F.cfg == 'base')].iloc[0].to_dict()
    rec = dict(setup=s, levers='+'.join(cfgs[s]['levers']), gdsf=cfgs[s]['gdsf'])
    if s not in fz:
        v = F[(F.setup == s) & (F.cfg != 'base')].sort_values('avg_r', ascending=False).iloc[0]
        rec.update(cfg='-', change='-', verdict='FAIL', reason=f'no FIT finalist (best FIT config {v.cfg} {v.change}: avg R {v.avg_r:+.4f} vs base {fit_b["avg_r"]:+.4f}, w/o best {v.wob:+.4f} vs {fit_b["wob"]:+.4f})')
        for k in ('n', 'avg_r', 'wob', 'bds', 'wo2', 'day_t', 'worst_day'): rec[f'FIT_base_{k}'] = fit_b[k]
        rows.append(rec); continue
    c = fz[s][0]; fv = F[(F.setup == s) & (F.cfg == c)].iloc[0].to_dict()
    rec.update(cfg=c, change=fv['change'])
    vb = V[(V.setup == s) & (V.cfg == 'base')]; vv = V[(V.setup == s) & (V.cfg == c)]
    VB, VV = stats(vb.date.to_numpy(), vb.r.to_numpy()), stats(vv.date.to_numpy(), vv.r.to_numpy())
    l = L[L.setup == s]; LB, LV = stats(l.date.to_numpy(), l.r_lr8.to_numpy()), stats(l.date.to_numpy(), l.r_cf.to_numpy())
    for tag, d in (('FIT_base', fit_b), ('FIT_var', fv), ('VAL_base', VB), ('VAL_var', VV), ('LIVE_base', LB), ('LIVE_var', LV)):
        for k in ('n', 'avg_r', 'wob', 'bds', 'wo2', 'day_t', 'worst_day', 'total_r'): rec[f'{tag}_{k}'] = d.get(k, np.nan)
    da = VV['avg_r'] - VB['avg_r']; dw = VV['wob'] - VB['wob']; wd_ok = VV['worst_day'] >= 1.10 * VB['worst_day'] if VB['worst_day'] < 0 else True
    wd_near = VV['worst_day'] >= 1.20 * VB['worst_day'] if VB['worst_day'] < 0 else True
    dl = LV.get('avg_r', np.nan) - LB.get('avg_r', np.nan); live_ok = (LB.get('n', 0) < 20) or dl >= -0.02
    misses = [x for x, ok in (('w/o best day', dw > 0), ('worst day', wd_ok), ('Live', live_ok)) if not ok]
    if da > 0 and not misses: v = 'PASS'
    elif da > 0 and len(misses) == 1 and ((misses[0] == 'w/o best day' and dw >= -0.005) or (misses[0] == 'worst day' and wd_near) or misses[0] == 'Live'): v = 'NEAR'
    else: v = 'FAIL'
    rec.update(VAL_d_avg=round(da, 4), VAL_d_wob=round(dw, 4), VAL_worst_ok=wd_ok, LIVE_d_avg=round(dl, 4) if dl == dl else np.nan,
               VAL_d_total_equal_risk=round(VV['total_r'] - VB['total_r'], 2), verdict=v, reason=('misses: ' + ', '.join(misses)) if misses else ('VALIDATE d avg R <= 0' if da <= 0 else 'all bars met'))
    rows.append(rec)
R = pd.DataFrame(rows); R.to_csv(O + '/verdicts.csv', index=False)
pd.set_option('display.width', 300); pd.set_option('display.max_colwidth', 40)
cols = ['setup', 'cfg', 'change', 'FIT_base_avg_r', 'FIT_var_avg_r', 'VAL_base_avg_r', 'VAL_var_avg_r', 'VAL_base_wob', 'VAL_var_wob', 'VAL_base_worst_day', 'VAL_var_worst_day', 'LIVE_base_avg_r', 'LIVE_var_avg_r', 'LIVE_base_n', 'verdict', 'reason']
print(R[cols].to_string(index=False)); print(R.verdict.value_counts())
