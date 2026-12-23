import sys, numpy as np, pandas as pd
from scipy.stats import fisher_exact
A='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel'
sys.path.insert(0,A+'/truth'); import truth
v=truth.verdicts(); sp=truth.split()['by_setup']
print({k:len(x) if isinstance(x,list) else x for k,x in sp.items()})
bt=pd.read_csv(A+'/r1/prescreen/_prior/bt_per_setup.csv')
D=v.merge(bt[['setup','bt_n','bt_avg','bt_cost']],on='setup',how='left')
# part sanity vs split.json
assert set(D[D.part=='test'].setup)==set(sp['test'])
D['vd']=D.verdict.isin(['BAD','GOOD','UNDECIDED']); D['bad']=D.verdict=='BAD'
D['S2']=(D.side=='long')|((D.side=='short')&(D.bt_avg<=0))
for part in ['fit','test']:
    d=D[(D.part==part)&D.vd]
    print(part,'n',len(d),'bt coverage',d.bt_avg.notna().sum(),'by side',d.groupby('side').bt_avg.apply(lambda x:x.notna().mean()).to_dict())
    print(pd.crosstab([d.side,d.bt_avg>0],d.verdict))
    rb=(d.S2&d.bad).sum(); rn=(d.S2&~d.bad).sum(); nb=d.bad.sum(); nn=(~d.bad).sum()
    print(' S2 TPR',rb,nb,' FPR',rn,nn,' p',fisher_exact([[rb,rn],[nb-rb,nn-rn]],alternative='greater')[1])
    print(' notBAD refused:',d[d.S2&~d.bad][['setup','side','bt_avg','verdict','avg_r','avg_r_wo_best']].to_string())
d=D[D.vd]; rb=(d.S2&d.bad).sum(); rn=(d.S2&~d.bad).sum(); nb=d.bad.sum(); nn=(~d.bad).sum()
print('pooled',rb,nb,rn,nn,fisher_exact([[rb,rn],[nb-rb,nn-rn]],alternative='greater')[1])
D.to_pickle('D.pkl')
