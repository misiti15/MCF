"""Independent check of A15 T1. Educational only - not financial advice. Written before opening t1_coverage/."""
import sys, json, os
import numpy as np, pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+"/../../2026-12-25-A-verdict-clock/t2_forecast")
import forecast
S=pd.read_csv(H+"/../build/spy_tags.csv"); assert len(S)==490 and S.tag.notna().all() and S.date.is_monotonic_increasing
g=forecast.load("2026-12-24"); live=sorted(g.date.unique()); out={}
g=g.sort_values(["setup","date"]); g["cs"]=g.groupby("setup").seated.cumsum(); g["ct"]=g.groupby("setup").trades.cumsum()
clock=g[(g.cs>=15)&(g.ct>=30)].groupby("setup").date.min()
rec=g[g.setup.isin(clock.index)].copy(); rec=rec[rec.date<=rec.setup.map(clock)]
days=lambda q:{s:tuple(x.date) for s,x in q.groupby("setup")}
T=days(rec[rec.trades>0]); D=days(rec[rec.seated==1])
def B1(T,S,name,minc=2,keep=False):
    dts=list(S.date); pos={d:i for i,d in enumerate(dts)}; tags=S.tag.to_numpy(); u,ti=np.unique(tags,return_inverse=True)
    w=np.bincount(ti)/len(ti); L=sum(d<"2024-11-01" for d in dts); N=len(dts); R=[]; cache={}; nulls={}
    for s,ds in T.items():
        ds=tuple(d for d in ds if d in pos)
        if not ds: continue
        if ds not in cache:
            p=np.array([pos[d] for d in ds]); o=p-p[0]; span=o[-1]
            st=np.array([x for x in range(N-span) if x+span<L or x>=L])
            t=ti[st[:,None]+o[None,:]]; c=np.zeros((len(st),len(u)))
            for k in range(len(u)): c[:,k]=(t==k).sum(1)
            cov=np.round((c>=minc)@w,9); ob=cov[list(st).index(p[0])]
            mid=(cov<ob).mean()+.5*(cov==ob).mean(); z=.5*(cov==0).mean()
            cache[ds]=(ob,mid,z<.10,np.median(cov),len(ds),len(st)); nulls[ds]=(p[0],st,cov)
        R.append((s,ds,*cache[ds]))
    r=pd.DataFrame(R,columns="setup ds cov mid testable nullmed nd nstarts".split()); r["flag"]=r.mid<.10
    dd=r.drop_duplicates("ds"); sh=lambda x:[int(x.flag.sum()),len(x),round(100*x.flag.mean(),2)]
    out[name]=dict(all=sh(r),testable=sh(r[r.testable]),distinct=sh(dd),cov50=[int((r['cov']>=.5).sum()),len(r),round(100*(r['cov']>=.5).mean(),2)],
      cov50_distinct=[int((dd['cov']>=.5).sum()),len(dd)],med=round(r['cov'].median(),4),q=r['cov'].quantile([.25,.75]).round(4).tolist(),zero=int((r['cov']==0).sum()),nullmed=round(r.nullmed.median(),4))
    return (r,nulls,w,u) if keep else r
r,nulls,w,u=B1(T,S,"main2",2,True); B1(T,S,"main1",1); B1(D,S,"seated2")
half=set(S.date[S.session_bars<380]); out["half"]=sorted(half)
B1(T,S[~S.date.isin(half)].reset_index(drop=True),"no_half")
B1({s:x for s,x in T.items() if clock[s]!="2026-10-30"},S,"no_1030")
S2=S.copy(); mv=S2.tag.str.split(" / ").str[1]
for d,t in {"2024-09-20":"flat-open","2026-03-20":"flat-open","2026-12-18":"flat-open","2025-06-20":"gap-up"}.items(): S2.loc[S2.date==d,"tag"]=t+" / "+mv[S2.date==d]
out["divflips"]=[[d,S.tag[S.date==d].item(),S2.tag[S2.date==d].item()] for d in S.date[S.tag!=S2.tag]]
B1(T,S2,"div")
# panel slide
i0=list(S.date).index(live[0]); assert [list(S.date).index(d) for d in live]==list(range(i0,i0+57))
fl=[];c5=[]
rk={}
for ds,(p0,st,cov) in nulls.items():
    m=np.array([(cov<c).mean()+.5*(cov==c).mean() for c in cov]); rk[ds]=(p0-i0,dict(zip(st,m)),dict(zip(st,cov)))
for a in range(33,490-57+1):
    f=[];c=[]
    for ds in r.ds: o,m,cv=rk[ds]; f.append(m[a+o]<.10); c.append(cv[a+o]>=.5)
    fl.append(np.mean(f)); c5.append(np.mean(c))
fl=np.array(fl);c5=np.array(c5)
out["slide"]=dict(n=len(fl),med=np.median(fl),above20=(fl>.2).mean(),asours=(fl>=fl[-1]).mean(),ours=fl[-1],half50=(c5>=.5).mean(),both_bars=((fl<=.2)&(c5>=.5)).mean())
r["clock"]=r.setup.map(clock); r["month"]=r.clock.str[5:7]; r["seated"]=r.setup.map({s:len(x) for s,x in D.items()}); r["fam"]=r.setup.map(g.groupby("setup").family.first())
A=set(D)
out["counts"]=dict(setups=len(clock),c1030=int((clock=="2026-10-30").sum()),clockdates=clock.nunique(),live=len(live),med_traded=r.nd.median(),med_seated=r.seated.median(),
 bins={k:[int((x['cov']>=.5).sum()),len(x)] for k,x in r.groupby(pd.cut(r.nd,[0,5,10,15,99]).astype(str))})
out["D3"]={m:dict(n=len(x),med=round(x['cov'].median(),3),ge50=int((x['cov']>=.5).sum()),nd=x.nd.median(),flag=int(x.flag.sum())) for m,x in r.groupby("month")}
sd=B1(D,S,"tmp"); out.pop("tmp"); out["seated_med_cov"]=round(sd['cov'].median(),3)
# D1
flat=S.tag.str.endswith("0950 flat").to_numpy(); isl=S.date.isin(live).to_numpy(); fr=S.tag.value_counts(normalize=True)
early=set(S.date[isl][:16]); 
W=[a for a in range(490-15) if (a+15<33 or a>=33) and flat[a:a+16].all()]; n_all=sum((a+15<33 or a>=33) for a in range(475))
prior=[a for a in range(475) if (a+15<33 or a>=33) and a+15<i0]
runs=[];k=0
for i in range(490):
    if i==33: k=0
    if flat[i]: k+=1
    if flat[i] and (i==489 or i==32 or not flat[i+1]):
        if k>=16: runs.append([S.date[i-k+1],k])
    if not flat[i]: k=0
dr=S.drift_pct.abs()[isl][:16]
out["D1"]=dict(live_flat=int(flat[isl].sum()),cal_flat=round(flat.mean(),3),first16=int(flat[isl][:16].sum()),rest=int(flat[isl][16:].sum()),windows=len(W),n_all=n_all,prior=[sum(a in W for a in prior),len(prior)],runs=runs,at18=int((dr<.18).sum()),at15=int((dr<.15).sum()),tags2=int((S.tag[isl].value_counts()>=2).sum()),mix=S.tag[isl].value_counts().to_dict(),cal=fr.round(3).to_dict())
o=[s for s in r.setup if clock[s][5:7]=="10"]; out["oct_flat_share"]=float(np.median([np.mean([flat[list(S.date).index(d)] for d in T[s]]) for s in o]))
# D2
now=g[(g.date=="2026-12-24")&(g.testing==1)].setup; rd=[s for s in now if s in clock.index]
full=days(g[(g.trades>0)&g.setup.isin(rd)]); f=B1(full,S,"tmp"); out.pop("tmp"); a=r[r.setup.isin(rd)]
out["D2"]=dict(ready=len(rd),u50=int((a['cov']<.5).sum()),med=a['cov'].median(),thr_u50=int((f['cov']<.5).sum()),thr_med=f['cov'].median())
# attacks
# leave one traded date out (calendar date's trades dropped from records)
L=[]
for d in live:
    q=B1({s:tuple(z for z in x if z!=d) for s,x in T.items()},S,"tmp"); v=out.pop("tmp"); L.append((d,max(v["all"][2],v["testable"][2],v["distinct"][2]),v["cov50"][2]))
L=pd.DataFrame(L,columns=["d","worst","c50"]); out["LOO_date"]=dict(worst_min=L.loc[L.worst.idxmin()].tolist(),worst_max=L.loc[L.worst.idxmax()].tolist(),c50_min=L.c50.min(),c50_max=L.c50.max())
out["LOO_clockdate"]=[]
for d,x in r.groupby("clock"):
    y=r[r.clock!=d]; out["LOO_clockdate"].append(max(y.flag.mean(),y[y.testable].flag.mean(),y.drop_duplicates("ds").flag.mean()))
out["LOO_clockdate"]=[min(out["LOO_clockdate"]),max(out["LOO_clockdate"])]
fm=r.groupby("fam").agg(n=("cov","size"),flag=("flag","mean"),c50=("cov",lambda x:(x>=.5).mean())); out["fam"]=dict(k=len(fm),flag=fm.flag.mean(),c50=fm.c50.mean(),top=fm.sort_values("n").tail(6).round(2).reset_index().values.tolist())
rng=np.random.default_rng(1); fs=fm.index.to_numpy(); bb=[]; cs=fm.n.to_numpy()
W2=rng.multinomial(len(fs),np.ones(len(fs))/len(fs),5000); out["famboot_c50"]=np.quantile(W2@(cs*fm.c50.to_numpy())/(W2@cs),[.025,.975]).tolist(); out["famboot_flag_all"]=np.quantile(W2@(cs*fm.flag.to_numpy())/(W2@cs),[.025,.975]).tolist()
fs2=r[r.flag].groupby("clock").size().sort_values(); out["flag_by_clock"]=fs2.tail(6).to_dict()
# seated-but-not-traded reasons for flags; traded unseated; seats inferred
out["unseated_traded_days"]=int(((rec.trades>0)&(rec.seated==0)).sum()); out["traded_days"]=int((rec.trades>0).sum())
r.drop(columns="ds").to_csv(H+"/rows.csv",index=False)
json.dump(out,open(H+"/results.json","w"),indent=1,default=lambda x:x.item() if hasattr(x,"item") else str(x)); print(json.dumps(out,indent=None,default=lambda x:x.item() if hasattr(x,"item") else str(x)).replace('}, ','},\n'))
