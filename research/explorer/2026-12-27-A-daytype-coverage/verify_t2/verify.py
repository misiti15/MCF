"""Independent check of t2_stretch. Educational only - not financial advice. Live (paper) trade counts."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,"../../2026-12-25-A-verdict-clock/t2_forecast"); import forecast as F
g=F.load("2026-12-24"); ses=sorted(g.date.unique()); N=len(ses); ix={d:i for i,d in enumerate(ses)}
T=g.pivot(index="setup",columns="date",values="trades").reindex(columns=ses).fillna(0).to_numpy()
A=g.pivot(index="setup",columns="date",values="seated").reindex(columns=ses).fillna(0).to_numpy()
S=np.array(sorted(g.setup.unique())); fam=g.groupby("setup").family.first().reindex(S).to_numpy()
ok=(A.cumsum(1)>=15)&(T.cumsum(1)>=30); m=ok.any(1); clk=ok.argmax(1)
tr=pd.read_csv(F.DATA+"/trades.csv.gz"); tr["r"]=tr.r.astype(float); tr=tr[tr.date<="2026-12-24"]
now=g[(g.date=="2026-12-24")&(g.testing==1)].setup; ready_=np.isin(S,now)&ok[:,-1]
# doubles: same setup/date/symbol/side, other account, within 120 s of the kept trade
tr["t"]=pd.to_datetime(tr.entry_time); tr=tr.sort_values(["setup","date","symbol","side","t","account"]).reset_index(drop=True)
keep=np.ones(len(tr),bool)
for _,i in tr.groupby(["setup","date","symbol","side"]).indices.items():
    k=i[0]
    for j in i[1:]:
        if tr.account[j]!=tr.account[k] and (tr.t[j]-tr.t[k]).total_seconds()<=120: keep[j]=False
        else: k=j
def mat(d,v=None):
    x=d.assign(v=1. if v is None else v).pivot_table(index="setup",columns="date",values="v",aggfunc="sum")
    return x.reindex(index=S,columns=ses).fillna(0).to_numpy()
Td=mat(tr[keep]); P=mat(tr,tr.r.clip(lower=0)); assert np.abs(mat(tr)-T).max()==0
cut=(np.arange(N)[None]<=clk[:,None])
def run(X): # best 5-column run share
    c=np.concatenate([np.zeros(X.shape[:-1]+(1,)),X.cumsum(-1)],-1); s=c[...,-1]
    with np.errstate(all="ignore"): return (c[...,5:]-c[...,:-5]).max(-1)/s
sh=run((T*cut)[m]); ids=S[m]; R=ready_[m]; M=(T*cut)[m]; Se=((A>0)|(T>0))[m]&cut[m]; f=fam[m]; ck=clk[m]
td=(M>0).sum(1); n=len(ids); hit=sh>=.5
pc=lambda x:f"{int(np.nansum(x))}/{len(x)} {100*np.nanmean(x):.1f}%"
print("sessions",N,"clock",n,"10-30",(ck==ix["2026-10-30"]).sum(),"ready",R.sum())
print("B2",pc(hit),"median",np.median(sh),"READY",pc(hit[R]),"exact50",(sh==.5).sum())
h=[ix["2026-11-27"],ix["2026-12-24"]]; Mh=np.delete(M,h,1); z=Mh.sum(1)>0; print("no half days",pc(run(Mh[z])>=.5)); nc=ck!=ix["2026-10-30"]; print("no 10-30",pc(hit[nc]))
p=run((P*cut)[m]); print("posR",pc(p>=.5),"med",np.median(p),"READY",pc(p[R]>=.5))
sp=np.array([np.ptp(np.flatnonzero(r))+1 for r in M]); print("span<=10",(sp<=10).sum(),"hit",hit[sp<=10].sum(),"top day>=50",(M.max(1)/M.sum(1)>=.5).sum())
for a,b in((1,5),(6,10),(11,14),(15,99)): q=(td>=a)&(td<=b); print("days",a,b,pc(hit[q]))
E=(M>0)*1.; e=run(E)>=.5; print("equal days",e.sum(),"both",(e&hit).sum())
# refute: doubles, families, same date sets, one date / one week out
x=(Td*cut)[m]; print("doubles gone",(~keep).sum(),"of",len(tr),"B2 without them",pc(run(x)>=.5))
print("one vote per family",f"{pd.Series(hit*1.).groupby(f).mean().mean():.3f}",len(set(f)),"families; GEN",pc(hit[pd.Series(f).str.startswith('GEN').to_numpy()]),"other",pc(hit[~pd.Series(f).str.startswith('GEN').to_numpy()]))
base=pd.Series(ids).str.replace(r"-(FD|WB\d+|p\d+.*)(?=-|$)","",regex=True); print("one vote per stripped base name",base.nunique(),f"{pd.Series(hit*1.).groupby(base.to_numpy()).mean().mean():.3f}")
ds=pd.Series([tuple(np.flatnonzero(r)) for r in M]); print("one vote per date set",ds.nunique(),f"{pd.Series(hit*1.).groupby(ds).mean().mean():.3f}")
def lo(c):
    Y=M.copy(); Y[:,c]=0; k=Y.sum(1)>=1; return np.mean(run(Y[k])>=.5)
o=[lo(i) for i in range(N)]; print("one date's trades removed: range",min(o),ses[int(np.argmin(o))],max(o))
wk=pd.to_datetime(ses).to_period("W-SUN").start_time.strftime("%m-%d").to_numpy(); W=np.unique(wk); o=[lo(np.flatnonzero(wk==w)) for w in W]; print("one week removed: range",min(o),W[int(np.argmin(o))],max(o))
wt=np.stack([M[:,wk==w].sum(1) for w in W],1); print("busiest week of hits",pd.Series(W[wt[hit].argmax(1)]).value_counts().to_dict(),"ties",((wt==wt.max(1,keepdims=True)).sum(1)>1)[hit].sum())
wa=pd.Series(W[wt.argmax(1)]).value_counts(); print("busiest week all",wa.to_dict())
mo=np.array([d[:7] for d in ses]); mt=np.stack([M[:,mo==q].sum(1) for q in ("2026-10","2026-11","2026-12")],1).argmax(1); print("Nov busiest hits",np.mean(mt[hit]==1),"all",np.mean(mt==1),"clock month",[pc(hit[np.array([ses[c][5:7]==q for c in ck])]) for q in("10","11","12")])
# shuffle nulls: joint order (one session order for all) and independent
rng=np.random.default_rng(7); D=2000
def shuf(joint,X=M):
    out=np.empty((D,n),np.float32); L=np.argsort(~Se,1,kind="stable"); k=Se.sum(1)
    for d in range(D):
        u=np.where(Se,rng.random(N) if joint else rng.random((n,N)),9); o=np.argsort(u,1); Y=np.zeros_like(X)
        v=np.take_along_axis(X,o,1); q=np.arange(N)[None]<k[:,None]; r,c=np.nonzero(q); Y[r,L[r,c]]=v[r,c]; out[d]=run(Y)
    return out
obs=sh.astype(np.float32)
for J in (True,False):
    Z=shuf(J); c=(Z>=.5-1e-6).sum(1); q=np.quantile(Z,.95,axis=0,method="inverted_cdf"); fl=obs>q+1e-6
    mid=(Z>obs+1e-6).mean(0)+.5*(np.abs(Z-obs)<=1e-6).mean(0); can=(Z>q+1e-6).mean(0)
    print("joint" if J else "indep","null count",c.mean(),np.quantile(c,[.025,.975]),"p",(1+(c>=hit.sum()).sum())/(D+1),"above95",pc(fl),"READY",fl[R].sum(),"no1030",pc(fl[nc]),"luck",can.mean(),"mean sh",obs.mean(),Z.mean(),"p",np.mean(Z.mean(1)>=obs.mean()),"midp<.05",(mid<.05).sum(),"mean midp",mid.mean(),"READY null",(Z[:,R]>=.5-1e-6).sum(1).mean())
    print("  by days null",[round((Z[:,(td>=a)&(td<=b)]>=.5-1e-6).sum(1).mean(),1) for a,b in((1,5),(6,10),(11,14),(15,99))],"15+ p",np.mean((Z[:,td>=15]>=.5-1e-6).sum(1)>=hit[td>=15].sum()),"possible to flag",np.sum(can>0),"names",list(ids[fl]))
Q=shuf(False,E); print("equal trades, shuffled dates >=50%",(Q>=.5-1e-6).sum(1).mean())
rows=M.sum(1); print("median trades in record",np.median(rows),"seated-or-traded days",np.median(Se.sum(1)),"one-day record",list(ids[td==1]))
pd.DataFrame(dict(setup=ids,share=sh,pos=p,days=td)).to_csv("own_stretch.csv",index=False)
