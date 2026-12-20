import pandas as pd, numpy as np, json, sys
from scipy import stats as ss
W='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/rookie1219'; O=W+'/out'
sys.path.insert(0,W+'/work'); 
d=pd.read_pickle(W+'/work/state.pkl'); A,G,fin,regcoef=d['A'],d['G'],d['fin'],d['regcoef']
R=pd.read_csv(O+'/regression_to_mean.csv').set_index('age_X')
pool=A.groupby('age').setup.size(); CAP=int(pool[pool>=30].index.max())
rng=np.random.default_rng(7)
# ---- does the rookie card (composite pct) predict the next X days?
pr=[]
for X in (5,10,15,20):
    at=A[A.age==X].set_index('setup')
    rows=[]
    for s,r in at.iterrows():
        l=G[s].iloc[X:2*X]
        if len(l)<5 or l.n.sum()<10: continue
        rows.append(dict(setup=s,pct=r.pct,later=l.R.sum()/l.n.sum()))
    P=pd.DataFrame(rows)
    rho,pv=ss.spearmanr(P.pct,P.later)
    for lo,hi,lab in ((90,101,'top 10%'),(75,90,'75-90%'),(50,75,'50-75%'),(0,50,'bottom half')):
        q=P[(P.pct>=lo)&(P.pct<hi)]
        bs=[q.later.sample(len(q),replace=True,random_state=rng.integers(1e9)).mean() for _ in range(2000)] if len(q) else [np.nan]
        pr.append(dict(age_X=X,setups=len(P),spearman_pct_vs_later=round(rho,3),p=round(pv,3),bucket=lab,n=len(q),later_avgR=round(q.later.mean(),3),
            ci_lo=round(np.nanpercentile(bs,2.5),3),ci_hi=round(np.nanpercentile(bs,97.5),3),later_pos=round((q.later>0).mean(),3)))
PR=pd.DataFrame(pr); PR.to_csv(O+'/card_predicts_next_window.csv',index=False); print(PR.to_string(index=False))
# ---- current rookie table
cur=fin[fin.status.str.startswith('testing')].copy()
cur['cmp_age']=cur.days.clip(upper=CAP)
rows=[]
for s,r in cur.iterrows():
    c=A[(A.setup==s)&(A.age==r.cmp_age)].iloc[0]
    rows.append(c)
C=pd.DataFrame(rows).set_index('setup')
C['now_days']=cur.days; C['now_totR']=cur.totR; C['now_avgR']=cur.avgR; C['now_wob']=cur.wo_best
C['veteran']=C.now_days>CAP
def exp(r,which):
    Xs=[X for X in R.index if X<=r.age]
    if not Xs: return np.nan
    X=max(Xs); c=regcoef[X]; b=max(0.0,R.loc[X,'slope']) if which=='pt' else R.loc[X,'ci_hi']
    return c['ml']+b*(r.avgR-c['me'])
C['exp_avgR_slope']=C.apply(lambda r:exp(r,'pt'),axis=1)
C['exp_avgR_optimistic']=C.apply(lambda r:exp(r,'hi'),axis=1)
C['one_big_day']=C.best_share>=0.5
C=C.sort_values('pct',ascending=False)
cols=['age','pool','trades','totR','avgR','wo_best','wo_top2','best_share','one_big_day','day_t','shrunk','pct','exp_avgR_slope','exp_avgR_optimistic','veteran','now_days','now_totR','now_wob','first','status']
C[cols].round(3).to_csv(O+'/current_cards.csv')
rook=C[(~C.veteran)&(C.age>=5)]
print('CAP',CAP); print(rook[cols].head(15).round(3).to_string())
print('rank of GEN-06 among current rookies (age>=5):', list(rook.index).index('GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short')+1, 'of', len(rook))
rook[cols].head(10).round(3).to_csv(O+'/top10_rookies.csv')
pd.to_pickle(dict(C=C,CAP=CAP),W+'/work/state2.pkl')
