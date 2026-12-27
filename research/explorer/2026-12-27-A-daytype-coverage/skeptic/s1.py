"""A15 skeptic, T1/T2. Live trade counts. Educational only - not financial advice."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,"../../2026-12-25-A-verdict-clock/t2_forecast"); from forecast import load
c=pd.read_csv("../build/spy_tags.csv"); assert c.date.is_monotonic_increasing and not c.date.between("2024-11-01","2025-02-28").any()
t,nm=pd.factorize(c.tag); w=np.bincount(t)/490; hot=np.eye(9,dtype=np.int16)[t]; ix=dict(zip(c.date,range(490)))
g=load("2026-12-24").sort_values(["setup","date"]); k=g.groupby("setup"); clk=g[(k.seated.cumsum()>=15)&(k.trades.cumsum()>=30)].groupby("setup").date.min()
def starts(sp): a=np.arange(490); return a[(a+sp<33)|((a>=33)&(a+sp<490))]
def nul(p): o=p-p[0]; st=starts(o[-1]); return np.round((hot[st[:,None]+o].sum(1)>=2)@w,9)
def cov(p): return round(float((hot[p].sum(0)>=2)@w),9)
def pv(N,x): return (N<x).mean()+.5*(N==x).mean()
P={s:np.array([ix[d] for d in x.date[(x.date<=clk[s])&(x.trades>0)]]) for s,x in g[g.setup.isin(clk.index)].groupby("setup")}
Q={s:np.array([ix[d] for d in x.date[(x.date<=clk[s])&((x.seated>0)|(x.trades>0))]]) for s,x in g[g.setup.isin(clk.index)].groupby("setup")}
S=list(P); NT=[nul(P[s]) for s in S]; NS=[nul(Q[s]) for s in S]; C=np.array([cov(P[s]) for s in S]); F=np.array([pv(n,x)<.1 for n,x in zip(NT,C)]); T=np.array([.5*(n==0).mean()<.1 for n in NT])
R={"n":len(S),"flag_all":F.mean(),"flag_testable":F[T].mean(),"c50":(C>=.5).mean()}
# original PREREG B1, before the critic: strictly below the 10th percentile of own null
for m in ("linear","lower","higher"): R["original_B1_strict_"+m]=float(np.mean([x<np.quantile(n,.1,method=m)-1e-9 for n,x in zip(NT,C)]))
R["grid_share_ge50"]={"our dates, traded days":(C>=.5).mean(),"our dates, all seated days":np.mean([cov(Q[s])>=.5 for s in S]),"other dates, traded pattern":np.mean([(n>=.5).mean() for n in NT]),"other dates, seated pattern":np.mean([(n>=.5).mean() for n in NS])}
# is it the weeks, or WHICH of its seated days a setup traded? same number of days drawn at random from own seated days, 30 draws
rng=np.random.default_rng(20261227); fl=[];c5=[];D=30
for s in S:
    a=[];b=[]
    for _ in range(D):
        p=np.sort(rng.choice(Q[s],len(P[s]),replace=False)); x=cov(p); a.append(pv(nul(p),x)<.1); b.append(x>=.5)
    fl.append(a);c5.append(b)
fl=np.array(fl);c5=np.array(c5)
R["random_days_of_own_seat"]=dict(flag_mean=fl.mean(),flag_draw_range=[fl.mean(0).min(),fl.mean(0).max()],c50_mean=c5.mean(),c50_draw_range=[c5.mean(0).min(),c5.mean(0).max()])
gen=np.array([s.startswith("GEN") for s in S]); R["random_days_GEN_vs_rest"]={n:dict(actual_c50=(C[q]>=.5).mean(),random_c50=c5[q].mean(),actual_flag=F[q].mean(),random_flag=fl[q].mean(),median_days=float(np.median([len(P[s]) for s,z in zip(S,q) if z]))) for n,q in (("GEN",gen),("rest",~gen))}
# whole panel slid: how often would BOTH parts of B1 be met? (a) worst-of-three not only 'all'
L0=433; st=np.arange(33,434); fa=[];cv=[]
for s,n in zip(S,NT):
    x=np.round((hot[st[:,None]+P[s]-L0].sum(1)>=2)@w,9); u,i=np.unique(x,return_inverse=True); fa.append((np.array([pv(n,v) for v in u])<.1)[i]); cv.append(x>=.5)
fa=np.array(fa);cv=np.array(cv).mean(0); ds=pd.Series([tuple(P[s]) for s in S]); d1=~ds.duplicated().to_numpy(); worst=np.max([fa.mean(0),fa[T].mean(0),fa[d1].mean(0)],0)
nonov=st[::-1][::57]-33
R["panel"]=dict(starts=len(st),miss_a_worst=(worst>.2).mean(),miss_b=(cv<.5).mean(),miss_B1=((worst>.2)|(cv<.5)).mean(),worst_ge_ours=(worst>=worst[-1]).mean(),c50_le_ours=(cv<=cv[-1]).mean(),separate_57_windows=[dict(start=c.date[33+i],worst=round(worst[i],3),c50=round(cv[i],3)) for i in nonov])
big=t==list(nm).index("flat-open / 0950 flat"); q=(c.date>="2026-10-31").to_numpy(); R["big_tag"]=dict(cal=big.mean(),after_1031=[int(big[q].sum()),int(q.sum())],to_1030=[int(big[L0:][~q[L0:]].sum()),int((~q[L0:]).sum())])
R["tags_seen_by_flag"]=[float(np.median([len(set(t[P[s]])) for s,f in zip(S,F) if f==z])) for z in (True,False)]
# T2: number above own shuffle 95th percentile, 10,000 draws, separate shuffles, two quantile conventions
ses=sorted(g.date.unique()); run=lambda X:(lambda c:(c[...,5:]-c[...,:-5]).max(-1))(np.concatenate([np.zeros(X.shape[:-1]+(1,)),X.cumsum(-1)],-1))
A=[];sh=[];hits=[]
for s,x in g[g.setup.isin(clk.index)].groupby("setup"):
    x=x[(x.date<=clk[s])&((x.seated>0)|(x.trades>0))]; v=x.trades.to_numpy(float); pos=[ses.index(d) for d in x.date]; M=np.zeros((10000,57)); M[:,pos]=rng.permuted(np.tile(v,(10000,1)),axis=1)
    z=run(M); o0=np.zeros(57);o0[pos]=v;o=run(o0); A.append([(z>=o-1e-9).mean(),o>np.quantile(z,.95)+1e-9]); sh.append(o/v.sum()); hits.append((z>=.5*v.sum()-1e-9).mean())
A=np.array(A,float); R["T2"]=dict(ge50=int((np.array(sh)>=.5-1e-12).sum()),expected=float(np.sum(hits)),above_p95=int(A[:,1].sum()),p_lt05=int((A[:,0]<.05).sum()),p_in_045_055=int(((A[:,0]>.045)&(A[:,0]<.055)).sum()))
json.dump(R,open("s1.json","w"),indent=1,default=lambda x:x.item() if hasattr(x,"item") else str(x)); print(json.dumps(R,indent=1,default=lambda x:x.item() if hasattr(x,"item") else str(x)))
