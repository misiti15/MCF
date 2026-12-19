import pandas as pd, numpy as np
t=pd.read_pickle('trades.pkl')
t=t[~t.strategy.str.startswith('BASE1')]
L=t[(t.kind=='live')&(t.date>='2026-11-17')].copy(); Sh=t[(t.kind=='shadow')&(t['mode']=='of_live')].copy()
print('live since 11-17', len(L), L.r.mean(), 'shadow of_live', len(Sh), Sh.r.mean())
# 1. matched pairs: same account, setup, symbol, side, date, minute +-1
pairs=[]
Sh_idx=Sh.groupby(['account','strategy','symbol','side','date'])
shd={k:g for k,g in Sh_idx}
used=set()
for i,row in L.iterrows():
    g=shd.get((row.account,row.strategy,row.symbol,row.side,row.date))
    if g is None: continue
    d=(g.m-row.m).abs(); d=d[(d<=1)&(~d.index.isin(used))]
    if len(d)==0: continue
    j=d.idxmin(); used.add(j); pairs.append((i,j,row.r,g.loc[j,'r'],row.strategy,row.date,row.account))
P=pd.DataFrame(pairs,columns=['i','j','live_r','sh_r','setup','date','account'])
# live per-account count for match rate
Lacct=L[L.set_index(['account','strategy','date']).index.isin(Sh.set_index(['account','strategy','date']).index)]
diff=P.sh_r-P.live_r
dd=P.assign(d=diff).groupby('date').d.mean()
print('pairs',len(P),'of live in shadowed setup-days',len(Lacct),'match',len(P)/len(Lacct),'shadow extra',1-len(P)/max(1,len(Sh)))
print('pair bias sh-live mean %.4f median %.4f day-clustered t %.2f corr %.3f'%(diff.mean(),diff.median(),dd.mean()/dd.std()*np.sqrt(len(dd)),np.corrcoef(P.live_r,P.sh_r)[0,1]))
# 2. per-setup: shadow avg vs live avg, same period
gl=L.groupby('strategy').r.agg(['size','mean']); gs=Sh.groupby('strategy').r.agg(['size','mean'])
m=gl.join(gs,lsuffix='_live',rsuffix='_sh',how='inner'); m=m[(m.size_live>=10)&(m.size_sh>=10)]
from scipy.stats import spearmanr
print('setups both >=10:',len(m),'pearson %.3f spearman %.3f'%(m.mean_live.corr(m.mean_sh),spearmanr(m.mean_live,m.mean_sh)[0]),'mean sh-live %.4f'%(m.mean_sh-m.mean_live).mean(),'sign agree %.2f'%((m.mean_live>0)==(m.mean_sh>0)).mean())
m.to_csv('a_setup_shadow_vs_live.csv')
# 3. extra (unmatched) shadow trades R vs matched
Sh['matched']=Sh.index.isin(P.j)
print(Sh.groupby('matched').r.agg(['size','mean']))
# 4. predictive: window1 (11-17..12-03) -> live window2 (12-04..12-18)
c='2026-12-04'
def agg(df): return df.groupby('strategy').r.agg(['size','mean'])
l1=agg(L[L.date<c]); s1=agg(Sh[Sh.date<c]); l2=agg(L[L.date>=c])
X=l2.join(l1,rsuffix='_l1',how='inner').join(s1,rsuffix='_s1',how='inner')
X=X[(X['size']>=20)]
rows=[]
for lab,cond in [('all',X.size_l1>=1),('live1 n<20',X.size_l1<20),('live1 n>=20',X.size_l1>=20)]:
    Y=X[cond&(X.size_s1>=5)]
    if len(Y)<5: continue
    shr=lambda n,a,k=150: n/(n+k)*a+k/(n+k)*(-0.10)
    rows.append(dict(group=lab,setups=len(Y),
        sp_live1=spearmanr(Y.mean_l1,Y['mean'])[0], sp_sh1=spearmanr(Y.mean_s1,Y['mean'])[0],
        sp_pooled=spearmanr(shr(Y.size_l1,Y.mean_l1)+0*Y.mean_s1 if False else (Y.size_l1*Y.mean_l1+Y.size_s1*Y.mean_s1)/(Y.size_l1+Y.size_s1),Y['mean'])[0],
        sign_live1=((Y.mean_l1>0)==(Y['mean']>0)).mean(), sign_sh1=((Y.mean_s1>0)==(Y['mean']>0)).mean(),
        mae_live1=(Y.mean_l1-Y['mean']).abs().mean(), mae_sh1=(Y.mean_s1-Y['mean']).abs().mean(),
        med_n_live1=Y.size_l1.median(), med_n_sh1=Y.size_s1.median()))
R=pd.DataFrame(rows); print(R.round(3).to_string()); R.to_csv('a_predict_window2.csv',index=False)
P.to_csv('a_pairs.csv',index=False)
# shadow-only setups later live?
O=t[(t.kind=='shadow')&(t['mode']=='only')]
for s,g in O.groupby('strategy'):
    lv=t[(t.kind=='live')&(t.strategy==s)&(t.date>g.date.max())]
    lb=t[(t.kind=='live')&(t.strategy==s)&(t.date<g.date.min())]
    if len(lv)>=5: print('only->live',s,len(g),round(g.r.mean(),3),'live after',len(lv),round(lv.r.mean(),3))
