"""R2 verdicts: FROZEN_R2 finalists, base-R unit (equal notional: variant r x k), same pass bar as R1."""
import json, sys, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/B3/code')
from b3_stats import stats, load_sims
O = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/B3'
fz = json.load(open(O + '/FROZEN_R2.json')); cfgs = json.load(open(O + '/configs.json'))
K = {(s, c['id']): c.get('k', 1.0) for s, v in cfgs.items() for c in v['configs']}
F = pd.read_csv(O + '/fit_all_configs_R2_notional.csv')
V = pd.concat([load_sims(O + '/work/val'), load_sims(O + '/work/val_r2')]).drop_duplicates(['setup', 'symbol', 'date', 'tod', 'cfg'])
L = pd.read_csv(O + '/work/live_cf_r2.csv.gz')
rows = []
for s in sorted(cfgs):
    fit_b = F[(F.setup == s) & (F.cfg == 'base')].iloc[0].to_dict()
    rec = dict(setup=s, levers='+'.join(cfgs[s]['levers']), gdsf=cfgs[s]['gdsf'])
    if s not in fz:
        v = F[(F.setup == s) & (F.cfg != 'base')].sort_values('avg_r', ascending=False).iloc[0]
        rec.update(cfg='-', change='-', verdict='FAIL', reason=f'no FIT finalist (best FIT {v.cfg} {v.change}: avg R {v.avg_r:+.4f} vs base {fit_b["avg_r"]:+.4f}; w/o best {v.wob:+.4f} vs {fit_b["wob"]:+.4f}; worst day {v.worst_day:+.2f} vs {fit_b["worst_day"]:+.2f})')
        for k in ('n', 'avg_r', 'wob', 'bds', 'wo2', 'day_t', 'worst_day'): rec[f'FIT_base_{k}'] = fit_b[k]
        rows.append(rec); continue
    c = fz[s][0]; k = K[(s, c)]; fv = F[(F.setup == s) & (F.cfg == c)].iloc[0].to_dict()
    rec.update(cfg=c, change=fv['change'], k=k)
    vb = V[(V.setup == s) & (V.cfg == 'base')]; vv = V[(V.setup == s) & (V.cfg == c)]
    VB, VV = stats(vb.date.to_numpy(), vb.r.to_numpy()), stats(vv.date.to_numpy(), vv.r.to_numpy() * k)
    l = L[L.setup == s]; LB, LV = stats(l.date.to_numpy(), l.r_lr8.to_numpy()), stats(l.date.to_numpy(), l.r_cf.to_numpy() * k)
    for tag, d in (('FIT_base', fit_b), ('FIT_var', fv), ('VAL_base', VB), ('VAL_var', VV), ('LIVE_base', LB), ('LIVE_var', LV)):
        for kk in ('n', 'sessions', 'avg_r', 'wob', 'bds', 'wo2', 'day_t', 'worst_day', 'total_r'): rec[f'{tag}_{kk}'] = d.get(kk, np.nan)
    da = VV['avg_r'] - VB['avg_r']; dw = VV['wob'] - VB['wob']
    wd_ok = VV['worst_day'] >= 1.10 * VB['worst_day'] if VB['worst_day'] < 0 else True
    wd_near = VV['worst_day'] >= 1.20 * VB['worst_day'] if VB['worst_day'] < 0 else True
    dl = LV.get('avg_r', np.nan) - LB.get('avg_r', np.nan); live_ok = (LB.get('n', 0) < 20) or dl >= -0.02
    misses = [x for x, ok in (('w/o best day', dw > 0), ('worst day', wd_ok), ('Live', live_ok)) if not ok]
    if da > 0 and not misses: v = 'PASS'
    elif da > 0 and len(misses) == 1 and ((misses[0] == 'w/o best day' and dw >= -0.005) or (misses[0] == 'worst day' and wd_near) or misses[0] == 'Live'): v = 'NEAR'
    else: v = 'FAIL'
    # per-day remedies view on VALIDATE (days improved / worse)
    db = vb.groupby('date').r.sum(); dv = (vv.assign(r=vv.r * k)).groupby('date').r.sum(); dd = (dv - db).dropna()
    rec.update(VAL_d_avg=round(da, 4), VAL_d_wob=round(dw, 4), VAL_worst_ok=wd_ok, LIVE_d_avg=round(dl, 4) if dl == dl else np.nan,
               VAL_d_total=round(VV['total_r'] - VB['total_r'], 2), VAL_days_better=int((dd > 1e-9).sum()), VAL_days_worse=int((dd < -1e-9).sum()),
               VAL_R_on_better_days=round(dd[dd > 0].sum(), 2), VAL_R_on_worse_days=round(dd[dd < 0].sum(), 2),
               verdict=v, reason=('misses: ' + ', '.join(misses)) if misses else ('VALIDATE d avg R <= 0' if da <= 0 else 'all bars met'))
    rows.append(rec)
R = pd.DataFrame(rows); R.to_csv(O + '/verdicts_R2.csv', index=False)
pd.set_option('display.width', 300)
print(R[R.cfg != '-'][['setup', 'cfg', 'change', 'VAL_base_avg_r', 'VAL_var_avg_r', 'VAL_base_wob', 'VAL_var_wob', 'VAL_base_worst_day', 'VAL_var_worst_day', 'LIVE_base_avg_r', 'LIVE_var_avg_r', 'verdict', 'reason']].to_string(index=False))
print(R.verdict.value_counts())
