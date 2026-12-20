import pandas as pd, numpy as np, sys
from scipy import stats as ss
W='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/rookie1219'; O=W+'/out'
d=pd.read_pickle(W+'/work/state.pkl'); A,G,fin=d['A'],d['G'],d['fin']
sys.path.insert(0,W+'/code'); from mcf.analytics.robust import day_t
GEN6='GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short'
# metric-by-metric predictiveness (8 metrics x 4 ages = configs tried)
out=[]
for X in (5,10,15,20):
    at=A[A.age==X].set_index('setup'); rows=[]
    for s,r in at.iterrows():
        l=G[s].iloc[X:2*X]
        if len(l)<5 or l.n.sum()<10: continue
        lb=l.R.idxmax()
        rows.append(dict(r.to_dict(),later=l.R.sum()/l.n.sum(),later_dayt=day_t(list(l.R/l.n))))
    P=pd.DataFrame(rows)
    for m in ('totR','avgR','wo_best','wo_top2','day_t','shrunk','best_share','score'):
        q=P[[m,'later']].dropna(); rho,pv=ss.spearmanr(q[m],q.later)
        out.append(dict(age_X=X,metric=m,setups=len(q),spearman=round(rho,3),p=round(pv,3)))
M=pd.DataFrame(out); M.to_csv(O+'/metric_predictiveness.csv',index=False); print(M.pivot(index='metric',columns='age_X',values='spearman'))
# ---- month-ago snapshot: record through 2026-11-18 vs same-age pool
snap=[]
for s,g in G.items():
    e=g[g.date<='2026-11-18']
    if len(e)<5: continue
    a=len(e); r=A[(A.setup==s)&(A.age==a)].iloc[0]
    l=g[g.date>'2026-11-18']
    lb=l.R.idxmax() if len(l) else None
    snap.append(dict(setup=s,age_1118=a,totR_1118=round(r.totR,1),avg_1118=round(r.avgR,3),wob_1118=round(r.wo_best,3),best_share_1118=round(r.best_share,2) if r.best_share==r.best_share else np.nan,
        dayt_1118=round(r.day_t,2),pct_1118=round(r.pct,1),pool=int(r.pool),
        since_days=len(l),since_trades=int(l.n.sum()),since_totR=round(l.R.sum(),1),since_avgR=round(l.R.sum()/l.n.sum(),3) if len(l) else np.nan,
        since_wob=round((l.R.sum()-l.R[lb])/(l.n.sum()-l.n[lb]),3) if len(l)>1 else np.nan,
        now_days=int(fin.loc[s,'days']),now_totR=round(fin.loc[s,'totR'],1),now_wob=round(fin.loc[s,'wo_best'],3),status=fin.loc[s,'status']))
S=pd.DataFrame(snap).sort_values('pct_1118',ascending=False); S.to_csv(O+'/month_ago_1118_cards.csv',index=False)
top=S[S.pct_1118>=90]; print('\nmonth-ago top10%:',len(top)); print(top.head(20).to_string(index=False))
print('since 11-19, top10%-at-11-18: mean since avgR', top.since_avgR.mean().round(3),'pos share',(top.since_avgR>0).mean().round(2),'| rest:',S[S.pct_1118<90].since_avgR.mean().round(3),(S[S.pct_1118<90].since_avgR>0).mean().round(2))
# ---- GEN-06: who had as-good-or-better card at age 14 and what happened
g6=A[(A.setup==GEN6)].set_index('age'); a6=len(G[GEN6]); c6=g6.loc[a6]
print('\nGEN6 card by age'); print(g6[['date' if 'date' in g6 else 'last','trades','totR','avgR','wo_best','best_share','day_t','shrunk','pct','pool']].round(3).to_string())
at=A[A.age==a6].set_index('setup')
z=at[['avgR','wo_best','day_t','totR']].copy(); zs=(z-z.mean())/z.std()
dist=((zs-zs.loc[GEN6])**2).sum(axis=1)**.5
nb=[]
for s in at.index:
    if s==GEN6: continue
    g=G[s]; l=g.iloc[a6:]
    if not (at.loc[s,'pct']>=90 or dist[s]<=dist.drop(GEN6).nsmallest(10).max()): continue
    nb.append(dict(setup=s,first=g.date.iloc[0],pct_at_14=round(at.loc[s,'pct'],1),dist=round(dist[s],2),totR_14=round(at.loc[s,'totR'],1),avg_14=round(at.loc[s,'avgR'],3),
        wob_14=round(at.loc[s,'wo_best'],3),best_share_14=round(at.loc[s,'best_share'],2) if at.loc[s,'best_share']==at.loc[s,'best_share'] else np.nan,dayt_14=round(at.loc[s,'day_t'],2),
        after_days=len(l),after_totR=round(l.R.sum(),1),after_avgR=round(l.R.sum()/l.n.sum(),3) if len(l) else np.nan,
        final_days=int(fin.loc[s,'days']),final_totR=round(fin.loc[s,'totR'],1),final_wob=round(fin.loc[s,'wo_best'],3),status=fin.loc[s,'status']))
N=pd.DataFrame(nb).sort_values('pct_at_14',ascending=False); N.to_csv(O+'/gen261023_06_comparables.csv',index=False)
pd.set_option('display.width',300); print(N.to_string(index=False))
m=N[N.after_days>=5]; print('comparables with >=5 later days:',len(m),'after avgR mean',m.after_avgR.mean().round(3),'pos',(m.after_avgR>0).sum())
