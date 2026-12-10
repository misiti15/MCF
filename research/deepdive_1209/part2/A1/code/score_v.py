import json, sys, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/A1/code')
from a1lib import *
OUT = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/A1/'
fz = json.load(open(OUT + 'FROZEN.json'))
X = load(True)
fam = pd.read_csv('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/pack/setups.csv').set_index('setup').family
summ, pers = [], []
for rule, c in fz.items():
    if c is None: continue
    for sp in ('FIT', 'VALIDATE', 'LIVE'):
        G = X[(X.sim_split == sp)]; G = G[scope_mask(G, c['scope'])]
        sk = skip(G, rule, c['var'])
        mn = 10 if sp == 'LIVE' else 30
        o, P = evaluate(G, sk, min_n=mn)
        if o is None: continue
        A = G[G.setup.isin(P.setup)]; ka = ~sk.loc[A.index]
        ci = boot_ci(A, ka) if sp == 'LIVE' else [np.nan, np.nan]
        # non-GEN only (information)
        ng = P[~P.setup.str.startswith('GEN')]
        o2 = {}
        if len(ng):
            An = A[A.setup.isin(ng.setup)]; kn = ~sk.loc[An.index]; bn, gn = stats(An), stats(An[kn])
            o2 = dict(nongen_n_aff=len(ng), nongen_base_avg=bn['avg_r'], nongen_gate_avg=gn.get('avg_r'),
                      nongen_base_wob=bn['avg_r_wo_best_day'], nongen_gate_wob=gn.get('avg_r_wo_best_day'),
                      nongen_improved=int((ng.d_avg > 0).sum()))
        summ.append(dict(rule=rule, var=c['var'], scope=c['scope'], split=sp,
                         source='Live' if sp == 'LIVE' else '2-year backtest (5-min lab engine, book proxy)',
                         live_ci_lo=round(ci[0], 4), live_ci_hi=round(ci[1], 4), **o, **o2))
        P['rule'] = rule; P['split'] = sp; P['family'] = P.setup.map(fam); pers.append(P)
S = pd.DataFrame(summ); PS = pd.concat(pers)
def verdict(rule):
    v = S[(S.rule == rule) & (S.split == 'VALIDATE')]
    if v.empty:
        return dict(rule=rule, c1_pooled=False, c2_breadth=False, c3_live_ok=None, verdict='FAIL (no affected setup on VALIDATE)')
    v = v.iloc[0]; l = S[(S.rule == rule) & (S.split == 'LIVE')]
    c1 = v.gate_avg_r > v.base_avg_r and v.gate_avg_r_wo_best_day > v.base_avg_r_wo_best_day
    c2 = v.improved >= 0.6 * v.n_aff and v.worse_gt005 == 0
    c3 = True
    if len(l):
        l = l.iloc[0]; c3 = not (l.gate_avg_r < l.base_avg_r and l.live_ci_hi < 0)
    return dict(rule=rule, c1_pooled=bool(c1), c2_breadth=bool(c2), c3_live_ok=bool(c3), verdict='PASS' if c1 and c2 and c3 else 'FAIL')
V = pd.DataFrame([verdict(r) for r in S.rule.unique()])
S.to_csv(OUT + 'finalists_summary.csv', index=False); PS.to_csv(OUT + 'finalists_per_setup.csv', index=False); V.to_csv(OUT + 'verdicts.csv', index=False)
pd.set_option('display.width', 300); pd.set_option('display.max_columns', 40)
print(S[['rule','var','split','n_aff','kept_share','base_n','gate_n','base_avg_r','gate_avg_r','base_avg_r_wo_best_day','gate_avg_r_wo_best_day','gate_best_day_share','gate_avg_r_wo_top2','base_day_t','gate_day_t','improved','worse','worse_gt005','ew_d_avg','live_ci_lo','live_ci_hi']].to_string(index=False))
print(V.to_string(index=False))
