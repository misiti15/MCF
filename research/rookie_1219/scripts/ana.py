import pandas as pd, numpy as np, json, sys, math
from scipy import stats as ss
W='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/rookie1219'
O=W+'/out'; import os; os.makedirs(O,exist_ok=True)
sys.path.insert(0,W+'/code')
from mcf.analytics.robust import day_t
t=pd.read_pickle(W+'/work/trades.pkl')
st=json.load(open(W+'/work/status.json'))
D=t.groupby(['strategy','date']).agg(n=('r','size'),R=('r','sum')).reset_index().sort_values(['strategy','date'])
D['age']=D.groupby('strategy').cumcount()+1
G={s:g.reset_index(drop=True) for s,g in D.groupby('strategy')}
def status(s):
    return st.get(s,'not in config')
def card(g):
    n=g.n.sum(); tot=g.R.sum(); avg=tot/n
    bi=g.R.idxmax(); best=g.R[bi]
    wob=(tot-best)/(n-g.n[bi]) if n>g.n[bi] else np.nan
    if len(g)>2:
        top=g.nlargest(2,'R'); wo2=(tot-top.R.sum())/(n-top.n.sum()) if n>top.n.sum() else np.nan
    else: wo2=np.nan
    bsh=best/tot if tot>0 else np.nan
    dt=day_t(list(g.R/g.n))
    shr=n/(n+150)*avg+150/(n+150)*(-0.10)
    return dict(days=len(g),trades=int(n),totR=tot,avgR=avg,wo_best=wob,best_share=bsh,wo_top2=wo2,day_t=dt,shrunk=shr,
                first=g.date.iloc[0],last=g.date.iloc[-1])
MAXA=int(D.age.max())
# cards at every age
rows=[]
for s,g in G.items():
    for a in range(1,len(g)+1):
        c=card(g.iloc[:a]); c['setup']=s; c['age']=a; rows.append(c)
A=pd.DataFrame(rows)
def pct(df,cols=('totR','wo_best','day_t')):
    out=df.copy()
    for c in cols: out['p_'+c]=df[c].rank(pct=True,na_option='keep')
    out['p_wo_best']=out['p_wo_best'].fillna(0)  # one-day records: no w/o-best figure -> bottom
    out['score']=out[['p_'+c for c in cols]].mean(axis=1)
    out['pct']=out['score'].rank(pct=True)*100
    return out
A=A.groupby('age',group_keys=False).apply(pct)
A['pool']=A.groupby('age').setup.transform('size')
A['status']=A.setup.map(status)
A['current']=A.status.str.startswith('testing')
fin=A.loc[A.groupby('setup').age.idxmax()].set_index('setup')
# ---------------- regression to the mean
reg=[]; regcoef={}
rng=np.random.default_rng(1219)
for X in (5,10,15,20,30):
    pts=[]
    for s,g in G.items():
        if len(g)<X+5: continue
        e=g.iloc[:X]; l=g.iloc[X:2*X]
        if l.n.sum()<10: continue
        lb=l.R.idxmax()
        pts.append(dict(setup=s,early=e.R.sum()/e.n.sum(),later=l.R.sum()/l.n.sum(),
            later_wob=(l.R.sum()-l.R[lb])/(l.n.sum()-l.n[lb]) if l.n.sum()>l.n[lb] else np.nan,ldays=len(l)))
    P=pd.DataFrame(pts)
    if len(P)<15: continue
    b=np.polyfit(P.early,P.later,1)[0]
    bs=[]
    for _ in range(2000):
        q=P.sample(len(P),replace=True,random_state=rng.integers(1e9))
        bs.append(np.polyfit(q.early,q.later,1)[0])
    # winsorised early (clip 5/95) as robustness
    e2=P.early.clip(P.early.quantile(.05),P.early.quantile(.95)); b2=np.polyfit(e2,P.later,1)[0]
    rho=ss.spearmanr(P.early,P.later)[0]
    regcoef[X]=dict(b=b,me=P.early.mean(),ml=P.later.mean())
    reg.append(dict(age_X=X,setups=len(P),slope=round(b,3),ci_lo=round(np.percentile(bs,2.5),3),ci_hi=round(np.percentile(bs,97.5),3),
        slope_winsor=round(b2,3),spearman=round(rho,3),early_mean=round(P.early.mean(),3),later_mean=round(P.later.mean(),3),
        later_pos_share=round((P.later>0).mean(),3)))
    P.to_csv(f'{O}/reg_points_X{X}.csv',index=False)
R=pd.DataFrame(reg); R.to_csv(O+'/regression_to_mean.csv',index=False); print(R.to_string(index=False))
# ---------------- faded stars
fs=[]
for X in (10,15,20):
    at=A[A.age==X]
    top=at[at.pct>=90]
    for _,r in top.iterrows():
        g=G[r.setup]; f=fin.loc[r.setup]
        reached=len(g)>=2*X
        c2=card(g.iloc[:2*X]) if reached else None
        l=g.iloc[X:2*X]
        fs.append(dict(age_X=X,setup=r.setup,pct_at_X=round(r.pct,1),pool=int(r.pool),totR_X=round(r.totR,1),avg_X=round(r.avgR,3),wob_X=round(r.wo_best,3),dayt_X=round(r.day_t,2),
            later_days=len(l),later_avgR=round(l.R.sum()/l.n.sum(),3) if len(l) else np.nan,later_totR=round(l.R.sum(),1),
            reached_2X=reached,wob_2X=round(c2['wo_best'],3) if reached else np.nan,
            final_days=int(f.days),final_totR=round(f.totR,1),final_avg=round(f.avgR,3),final_wob=round(f.wo_best,3),final_pct_at_own_age=round(f.pct,1),status=f.status))
F=pd.DataFrame(fs); F.to_csv(O+'/faded_stars.csv',index=False)
br=[]
for X,g in F.groupby('age_X'):
    done=g[g.reached_2X]; stopped=g[(~g.reached_2X)&(~g.status.str.startswith('testing'))]; cens=g[(~g.reached_2X)&(g.status.str.startswith('testing'))]
    # survivorship: stopped-before-2X counted by final record (not positive unless final wob>0)
    k=(done.wob_2X>0).sum()+(stopped.final_wob>0).sum(); m=len(done)+len(stopped)
    br.append(dict(age_X=X,top_decile=len(g),reached_2X=len(done),stopped_before_2X=len(stopped),still_running_not_yet_2X=len(cens),
        stayed_pos_wob=int(k),of=int(m),share=round(k/m,3) if m else np.nan,
        later_window_avgR_mean=round(g.later_avgR.mean(),3),later_window_pos_share=round((g.later_avgR>0).mean(),3),
        now_testing=int(g.status.str.startswith('testing').sum()),now_graveyard=int((g.status=='graveyard').sum()),now_retired_archived=int(g.status.isin(['retired','archived']).sum())))
    # base: all setups that reached 2X
    allp=[ (card(G[s].iloc[:2*X])['wo_best']>0) for s in G if len(G[s])>=2*X]
    br[-1]['all_setups_pos_wob_at_2X']=round(np.mean(allp),3) if allp else np.nan; br[-1]['all_n_at_2X']=len(allp)
B=pd.DataFrame(br); B.to_csv(O+'/faded_stars_base_rate.csv',index=False); print(B.to_string(index=False))
# ---------------- current rookies
cur=fin[fin.status.str.startswith('testing')].copy()
def radj(r):
    Xs=[X for X in regcoef if X<=r.days]
    if not Xs: return np.nan,np.nan
    X=max(Xs); c=regcoef[X]; return c['ml']+c['b']*(r.avgR-c['me']),X
cur[['exp_avgR','reg_X']]=cur.apply(lambda r: pd.Series(radj(r)),axis=1)
cur['one_big_day']=cur.best_share>=0.5
cur=cur.sort_values('pct',ascending=False)
cols=['days','pool','trades','totR','avgR','wo_best','wo_top2','best_share','day_t','shrunk','pct','exp_avgR','reg_X','one_big_day','first','status']
cur[cols].round(3).to_csv(O+'/current_rookie_cards.csv')
print(cur[cols].head(25).round(3).to_string())
A.round(4).to_csv(O+'/cards_by_age.csv.gz',index=False)
pd.to_pickle(dict(A=A,G=G,fin=fin,regcoef=regcoef,cur=cur),W+'/work/state.pkl')
