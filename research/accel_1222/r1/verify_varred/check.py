import numpy as np, pandas as pd
from scipy.stats import spearmanr
exec(open("analyze.py").read().split("res = {")[0])
rng2=np.random.default_rng(7)
for name in "ACD":
    cols=CFG[name]
    pre=T[T.date<CUT]; p2=fit_beta(pre[pre.setup.isin(FIT)],cols); T["rb"]=adjust(T,cols,p2)
    P=[]
    for s,g in T[T.setup.isin(TEST)].groupby("setup"):
        a,b=g[g.date<CUT],g[g.date>=CUT]
        if a.date.nunique()<5 or b.date.nunique()<5: continue
        P.append((a.r.mean(),a.rb.mean(),b.r.mean()))
    P=np.array(P); ds=[];sr=[];sa=[]
    for _ in range(2000):
        i=rng2.integers(0,len(P),len(P)); x=spearmanr(P[i,0],P[i,2])[0]; y=spearmanr(P[i,1],P[i,2])[0]; ds.append(y-x); sr.append(x); sa.append(y)
    print(name,"OOT test n",len(P),"spearman raw CI",np.percentile(sr,[2.5,97.5]).round(2),"adj CI",np.percentile(sa,[2.5,97.5]).round(2),"diff adj-raw CI",np.percentile(ds,[2.5,97.5]).round(3))
    # short-window multiplier k=5 on test setups, pooled
    pars=fit_beta(T[T.setup.isin(FIT)],cols); T["ra"]=adjust(T,cols,pars)
    for k in (5,8):
        vr=va=0
        for s,g in T[T.setup.isin(TEST)].groupby("setup"):
            d=sorted(g.date.unique())
            if len(d)<10: continue
            e=g[g.date.isin(d[:k])]; vr+=clvar(e,"r"); va+=clvar(e,"ra")
        print("  k",k,"window multiplier",round(vr/va,3))
    # market autocorrelation: correlation of setup mean X early vs late (k=5)
    Q=[]
    for s,g in T[T.setup.isin(TEST)].groupby("setup"):
        d=sorted(g.date.unique())
        if len(d)<10: continue
        e,l=g[g.date.isin(d[:5])],g[g.date.isin(d[5:])]
        Q.append((e[cols[-1]].mean(),l[cols[-1]].mean(),e.r.mean(),l.r.mean()))
    Q=np.array(Q); print("  corr meanX early vs late",round(np.corrcoef(Q[:,0],Q[:,1])[0,1],3),"corr meanX early vs late raw R",round(np.corrcoef(Q[:,0],Q[:,3])[0,1],3))
