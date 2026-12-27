"""A15 skeptic, T3 power/bound + T4 D4. Live (paper, LR8). Educational only - not financial advice."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,"../t3_matters"); from panel import *
R={}; day=daily(trades()[0]); ses,Y,_,_=panel(day); rng=np.random.default_rng(20261227); N=len(ses)
def low(lab,Y,f,k,rho,n=20000):
    K=lab.max()+1;Z=np.eye(K)[lab];P=Z/np.sqrt(Z.sum(0));C=Y-Y.mean(1,keepdims=True);o=((C@P)**2).sum()/(C**2).sum()
    if k==1: o_=o
    L=np.eye(1) if k==1 else np.linalg.cholesky([[1,rho],[rho,1]])
    e=rng.normal(size=(n,N,k))@L.T;m=(rng.normal(size=(n,K,k))@L.T)[:,lab];m-=m.mean(1,keepdims=True);m/=m.std(1,keepdims=True);y=np.sqrt(f)*m+np.sqrt(1-f)*e;y-=y.mean(1,keepdims=True)
    s=(np.einsum('tg,ntk->ngk',P,y)**2).sum((1,2))/(y**2).sum((1,2));return o,float((s<=o+1e-12).mean())
rho=np.corrcoef(Y)[0,1]; base,div=tags(),tags(True); one=base.copy(); one["2026-12-18"]=div["2026-12-18"]; lab=lambda t:pd.factorize(t[ses])[0]
R["live_tags_changed_by_dividend"]=int((base[ses]!=div[ses]).sum())
R["bound"]={n:{f"true {f}":dict(zip(("raw","both_sides","one_side"),(*low(lab(T),Y,f,2,rho),low(lab(T),Y,f,1,rho)[1]))) for f in (0,.05,.1,.15,.2,.25)} for n,T in (("registered tags",base),("12-18 dividend tag",div))}
# how fragile is raw S to re-tagging any ONE thin-edge day?
c=pd.read_csv("../build/spy_tags.csv").set_index("date").loc[ses]
def word(gp,mv): return ("gap-up" if gp>=.3 else "gap-dn" if gp<=-.3 else "flat")+"/"+("up" if mv>=.2 else "dn" if mv<=-.2 else "flat")
l0=lab(base); C=Y-Y.mean(1,keepdims=True); tot=(C**2).sum()
def S1(l): K=l.max()+1;Z=np.eye(K)[l];n=Z.sum(0);return (((C@Z)**2)/np.maximum(n,1)).sum()/tot
wn=pd.Series([word(a,b) for a,b in zip(c.gap_pct,c.drift_pct)]); R["my_words_same_partition"]=bool(pd.crosstab(wn.to_numpy(),l0).gt(0).sum().max()==1 and pd.crosstab(wn.to_numpy(),l0).gt(0).sum(axis=1).max()==1)
o=[]
for i in range(N):
    for dg,dm in ((.03,0),(-.03,0),(0,.02),(0,-.02)):
        x=word(c.gap_pct.iloc[i]+dg,c.drift_pct.iloc[i]+dm)
        if x!=wn[i]: z=wn.copy();z[i]=x;o.append((S1(pd.factorize(z)[0]),ses[i]))
R["raw_S"]=S1(l0); R["one_thin_edge_retag"]=dict(n=len(o),lo=min(o),hi=max(o))
# jitter all cuts: gap .20-.40, move .10-.30 (description of fragility, one grid)
h=[]
for a in np.arange(.2,.41,.05):
    for b in np.arange(.1,.31,.05):
        l=pd.factorize(pd.Series([("u" if x>=a else "d" if x<=-a else "f")+("u" if y>=b else "d" if y<=-b else "f") for x,y in zip(c.gap_pct,c.drift_pct)]))[0]; sh=np.mean([S1(rng.permutation(l)) for _ in range(300)]); h.append(((S1(l)-sh)/(1-sh)))
R["cut_grid_adjusted_share"]=dict(n=len(h),lo=min(h),median=float(np.median(h)),hi=max(h))
# power with both p's and observed long/short correlation
def power(f,k,r,sims=3000,B=1500):
    Po,Ps,Pc=nulls(l0,B,rng); L=np.eye(1) if k==1 else np.linalg.cholesky([[1,r],[r,1]]); hit=0
    for _ in range(3):
        n=sims//3; e=rng.normal(size=(n,N,k))@L.T;m=(rng.normal(size=(n,9,k))@L.T)[:,l0];m-=m.mean(1,keepdims=True);m/=m.std(1,keepdims=True);y=(np.sqrt(f)*m+np.sqrt(1-f)*e).transpose(0,2,1)
        s0=S(Po,y)[:,:1];p1=(1+(S(Ps,y)>=s0-1e-6).sum(1))/(1+B);p2=(1+(S(Pc,y)>=s0-1e-6).sum(1))/N;hit+=(np.maximum(p1,p2)<.05).sum()
    return hit/sims
R["power_observed_corr"]={f:power(f,2,rho) for f in (.1,.2,.24,.26,.28,.3)}
# D4 traded-days gap, with and without 10-30; and one-date-out
d=pd.read_csv("../verify_t4/own_panel.csv"); d["ch"]=(d.y-d.a).abs()
def gap(d,med=None):
    lo=(d.na<d.na.median()).to_numpy();a=d.ch.to_numpy();k=d.clock.astype("category").cat.codes.to_numpy();w=rng.multinomial(k.max()+1,np.ones(k.max()+1)/(k.max()+1),10000)[:,k]
    with np.errstate(all="ignore"): z=w[:,lo]@a[lo]/w[:,lo].sum(1)-w[:,~lo]@a[~lo]/w[:,~lo].sum(1)
    return [float(a[lo].mean()-a[~lo].mean()),*np.nanquantile(z,[.025,.975]).tolist()]
R["D4_days"]=dict(all=gap(d),no1030=gap(d[d.clock!="2026-10-30"]),corr=float(d.a.corr(d.y)),corr_no1030=float(d[d.clock!="2026-10-30"].pipe(lambda q:q.a.corr(q.y))),corr_rank=float(d.a.corr(d.y,method="spearman")))
k=d.clock.astype("category").cat.codes.to_numpy();b=[]
for _ in range(5000):
    i=np.concatenate([np.flatnonzero(k==j) for j in rng.integers(0,k.max()+1,k.max()+1)]);b.append(np.corrcoef(d.a.to_numpy()[i],d.y.to_numpy()[i])[0,1])
R["D4_days"]["corr_ci_clock_dates"]=np.quantile(b,[.025,.975]).tolist()
json.dump(R,open("s2.json","w"),indent=1,default=float); print(json.dumps(R,indent=1,default=float))
