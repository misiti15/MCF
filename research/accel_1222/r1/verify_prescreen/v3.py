import sys, numpy as np, pandas as pd
from scipy.stats import fisher_exact
D=pd.read_pickle('D.pkl')
def gboot(s,flag,n=5000,seed=3):
    rng=np.random.default_rng(seed); g=s.group.unique(); out=[]
    idx={k:v.index for k,v in s.groupby('group')}
    for _ in range(n):
        pick=np.concatenate([idx[x] for x in rng.choice(g,len(g))]); b=s.loc[pick]
        k,r=b.avg_r[~b[flag]],b.avg_r[b[flag]]
        if len(k) and len(r): out.append(k.mean()-r.mean())
    return np.percentile(out,[2.5,97.5]).round(3)
for part in ['test','fit']:
    s=D[(D.part==part)&(D.trades>=30)]
    print(part,'groups',s.group.nunique(),'setups',len(s),'S2 group-boot CI',gboot(s,'S2'))
    sb=s[s.bt_avg.notna()]
    print('  bt-present only: n',len(sb),'kept',(~sb.S2).sum(),round(sb.avg_r[~sb.S2].mean(),3),'ref',round(sb.avg_r[sb.S2].mean(),3),'grpCI',gboot(sb,'S2'))
    sh=s[s.side=='short'].copy(); sh['neg']=sh.bt_avg<=0
    print('  shorts: bt>0',round(sh.avg_r[sh.bt_avg>0].mean(),3),(sh.bt_avg>0).sum(),' bt<=0',round(sh.avg_r[sh.neg].mean(),3),sh.neg.sum(),' NA',round(sh.avg_r[sh.bt_avg.isna()].mean(),3),sh.bt_avg.isna().sum())
    lo=s[s.side=='long']; print('  longs',round(lo.avg_r.mean(),3),len(lo))
# within-short bt filter alone on verdicted (pooled and per part)
for part in ['fit','test']:
    d=D[D.vd&(D.side=='short')&(D.part==part)]; ref=d.bt_avg<=0
    rb=(ref&d.bad).sum(); rn=(ref&~d.bad).sum(); nb=d.bad.sum(); nn=(~d.bad).sum()
    print(part,'shorts-only bt<=0 refuse: TPR',rb,'/',nb,'FPR',rn,'/',nn,'p',round(fisher_exact([[rb,rn],[nb-rb,nn-rn]],alternative='greater')[1],3))
# Fisher on test at group level (collapse verdicted to group, majority)
d=D[D.vd&(D.part=='test')]; print('test verdicted groups',d.group.nunique(),'setups',len(d))
