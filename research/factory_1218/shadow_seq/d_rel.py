import pandas as pd, numpy as np
from scipy.stats import spearmanr
t=pd.read_pickle('trades.pkl'); L=t[(t.kind=='live')&~t.strategy.str.startswith('BASE1')].copy()
L['sd']=np.where(L.side>0,'L','S')
dm=L.groupby(['strategy','date']).r.agg(['mean','size','sum']).reset_index()
out=[]
for N in [3,5,8,10,15,20]:
    A=[]
    for s,g in dm.groupby('strategy'):
        if len(g)<2*N: continue
        g=g.sort_values('date').head(2*N).reset_index(drop=True)
        tr=L[L.strategy==s]
        sd=tr.sd.iloc[0]
        # per-trade avg in each half
        def avg(x): return x['sum'].sum()/x['size'].sum()
        def dt(x): return x['mean'].mean()/x['mean'].std()*np.sqrt(len(x)) if x['mean'].std()>0 else 0
        A.append(dict(s=s,sd=sd,odd=avg(g.iloc[0::2]),even=avg(g.iloc[1::2]),first=avg(g.iloc[:N]),second=avg(g.iloc[N:]),
             t_first=dt(g.iloc[:N]),t_odd=dt(g.iloc[0::2])))
    A=pd.DataFrame(A)
    if len(A)<10: continue
    for lab,B in [('all',A),('long',A[A.sd=='L']),('short',A[A.sd=='S'])]:
        if len(B)<8: continue
        out.append(dict(days_per_half=N,group=lab,setups=len(B),
          interleaved_spearman=round(spearmanr(B.odd,B.even)[0],3),interleaved_sign_agree=round(((B.odd>0)==(B.even>0)).mean(),3),
          temporal_spearman=round(spearmanr(B['first'],B.second)[0],3),temporal_sign_agree=round(((B['first']>0)==(B.second>0)).mean(),3),
          temporal_t_spearman=round(spearmanr(B.t_first,B.second)[0],3),
          second_neg_share=round((B.second<=0).mean(),3)))
R=pd.DataFrame(out); R.to_csv('d_reliability.csv',index=False); print(R.to_string(index=False))
# design effect / SE vs days for whole records
SIG=L.r.std()
rows=[]
for s,g in L.groupby('strategy'):
    nd=g.date.nunique()
    if nd<10: continue
    d=g.groupby('date').r.agg(['sum','size']); mu=g.r.mean()
    se=np.sqrt(((d['sum']-d['size']*mu)**2).sum())/len(g)
    rows.append(dict(s=s,days=nd,n=len(g),se_cl=se,se_iid=SIG/np.sqrt(len(g))))
S=pd.DataFrame(rows); S['se_x_sqrt_days']=S.se_cl*np.sqrt(S.days)
print('median clustered SE x sqrt(days) = %.3f ; median se_cl/se_iid = %.2f'%(S.se_x_sqrt_days.median(),(S.se_cl/S.se_iid).median()))
c=S.se_x_sqrt_days.median()
from scipy.stats import norm
for tau in [0.05,0.08,0.111]:
    for days in [5,10,15,20,30,45,60,90]:
        se=c/np.sqrt(days); rel=tau**2/(tau**2+se**2)
        # P(sign correct) for true mean mu~N(m,tau); approx with m=0: P = 0.5+asin(sqrt(rel))/pi
        p=0.5+np.arcsin(np.sqrt(rel))/np.pi
        print('tau %.3f days %3d SE %.3f reliability %.2f sign-acc(vs truth, centred) %.2f'%(tau,days,se,rel,p))
