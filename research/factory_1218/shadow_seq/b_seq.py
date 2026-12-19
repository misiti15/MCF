import pandas as pd, numpy as np, re
from scipy.stats import spearmanr
t=pd.read_pickle('trades.pkl')
L=t[(t.kind=='live')&~t.strategy.str.startswith('BASE1')].copy()
def family_of(s):
    return s.split('-',1)[0] if '-' in s else re.sub(r'_[a-z]$','',s)
L['fam']=L.strategy.map(family_of)
L['sd']=np.where(L.side>0,'L','S')
L=L.sort_values(['strategy','date','m','entry_time']).reset_index(drop=True)
L['ord']=L.groupby('strategy').cumcount()
L['dord']=L.groupby('strategy').date.rank(method='dense').astype(int)-1
L['tb']=pd.cut(L.m,[0,630,780,2000],labels=['open','mid','late']).astype(str)
SIG2=L.r.var()
# global between-setup true variance tau^2 (method of moments on setups with >=30 trades, day-clustered SE)
def cl_se2(r,d):
    n=len(r); mu=r.mean()
    S=pd.Series(r-mu).groupby(np.asarray(d)).sum()
    return max((S**2).sum()/n**2, SIG2/n)
st=[]
for s,g in L.groupby('strategy'):
    if len(g)>=30: st.append((g.r.mean(),cl_se2(g.r.values,g.date.values),SIG2/len(g)))
st=np.array(st); TAU2=max(st[:,0].var()-st[:,1].mean(),1e-4); TAU2_iid=max(st[:,0].var()-st[:,2].mean(),1e-4)
print('tau (sd of true setup avg R) day-cl %.3f iid %.3f ; between-setup sd raw %.3f'%(np.sqrt(TAU2),np.sqrt(TAU2_iid),st[:,0].std()))
# ICC rho within day for design effect
def prior(cut, fam, sd, tb, excl):
    P=L[(L.date<cut)&(L.strategy!=excl)]
    out={}
    gm=P.groupby('strategy').r.agg(['size','mean']); gm=gm[gm['size']>=10]
    glob=gm['mean'].mean() if len(gm) else -0.14
    meta=P.groupby('strategy').agg(fam=('fam','first'),sd=('sd','first'))
    gm=gm.join(meta)
    f=gm[(gm.fam==fam)&(gm.sd==sd)]
    if len(f)>=2: return f['mean'].mean()*len(f)/(len(f)+2)+glob*2/(len(f)+2), glob
    f=gm[gm.sd==sd]
    return (f['mean'].mean() if len(f) else glob), glob
pcache={}
def preds(g_early, s):
    r=g_early.r.values; n=len(r); a=r.mean(); cut=g_early.date.max()
    fam=g_early.fam.iloc[0]; sd=g_early.sd.iloc[0]
    key=(s,cut)
    if key not in pcache: pcache[key]=prior(cut,fam,sd,None,s)
    pm,glob=pcache[key]
    se2=cl_se2(r,g_early.date.values); se2i=SIG2/n
    days=g_early.date.values; dm=pd.Series(r).groupby(days).mean()
    d_t=dm.mean()/dm.std()*np.sqrt(len(dm)) if len(dm)>=3 and dm.std()>0 else np.nan
    tot=r.sum(); best=pd.Series(r).groupby(days).sum().max()
    exbest=(tot-best)/max(1,n-(pd.Series(days)==pd.Series(r).groupby(days).sum().idxmax()).sum()) if len(dm)>=2 else np.nan
    return dict(n=n,days=len(dm),simple=a, c3=n/(n+150)*a+150/(n+150)*(-0.10),
        eb_iid=pm+TAU2_iid/(TAU2_iid+se2i)*(a-pm), eb_cl=pm+TAU2/(TAU2+se2)*(a-pm), fam_prior=pm, glob_prior=glob,
        day_mean=dm.mean(), day_t=d_t, ex_best=exbest)
rows=[]
# trade-based
for s,g in L.groupby('strategy'):
    for k in [5,10,20,30,50,100]:
        for H in [50,100]:
            if len(g)<k+H: continue
            e=g[g.ord<k]; f=g[(g.ord>=k)&(g.ord<k+H)]
            # avoid same-day leakage: future starts on the day after the k-th trade's day
            f=g[(g.date>e.date.max())].head(H)
            if len(f)<H: continue
            d=preds(e,s); d.update(setup=s,mode='trades',k=k,H=H,fut=f.r.mean(),
                fut_a=f.r.values[:H//2].mean(),fut_b=f.r.values[H//2:].mean(),fut_days=f.date.nunique(),fam=e.fam.iloc[0],sd=e.sd.iloc[0])
            rows.append(d)
    # day-based: first k active days -> next H active days
    for k in [1,2,3,5,8,10]:
        for H in [10]:
            if g.dord.max()+1<k+H: continue
            e=g[g.dord<k]; f=g[(g.dord>=k)&(g.dord<k+H)]
            fd=f.groupby('date').r.mean()
            d=preds(e,s); d.update(setup=s,mode='days',k=k,H=H,fut=f.r.mean(),fut_daymean=fd.mean(),
                fut_a=f[f.dord<k+H//2].r.mean(),fut_b=f[f.dord>=k+H//2].r.mean(),fut_days=H,fam=e.fam.iloc[0],sd=e.sd.iloc[0])
            rows.append(d)
D=pd.DataFrame(rows); D.to_csv('b_sequential_rows.csv',index=False)
print(len(D))
