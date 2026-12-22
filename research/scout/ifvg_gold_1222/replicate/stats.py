import pandas as pd,numpy as np,sys
def st(R):
    R=np.asarray(R,float); R=R[~np.isnan(R)]; n=len(R)
    if n==0: return dict(n=0)
    s=np.sort(R)[::-1]; tot=R.sum()
    eq=np.cumsum(R); dd=(np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max()
    ls=cur=0
    for r in R:
        cur=cur+1 if r<0 else 0; ls=max(ls,cur)
    pf=R[R>0].sum()/max(1e-9,-R[R<0].sum())
    return dict(n=n,avgR=R.mean(),wo1=(tot-s[0])/(n-1) if n>1 else np.nan,wo2=(tot-s[:2].sum())/(n-2) if n>2 else np.nan,
                t=R.mean()/(R.std(ddof=1)/np.sqrt(n)) if n>2 else np.nan,best_share=s[0]/tot if tot>0 else np.nan,
                win=(R>0).mean(),pf=pf,totR=tot,maxDD=dd,lstreak=ls)
def tab(df,key,name):
    out=[]
    for k,g in df.groupby(key,observed=True):
        d=st(g.R); d[name]=k; out.append(d)
    return pd.DataFrame(out).set_index(name)
