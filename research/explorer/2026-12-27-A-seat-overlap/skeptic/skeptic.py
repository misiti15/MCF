"""A14 overall skeptic. Educational only - not financial advice. Outcomes = Live (paper, LR8 costs, Graveyard out); forecasts = T1 saved predictions (2-year screen + rule text)."""
import os,re,json
os.environ["OPENBLAS_NUM_THREADS"]="2"
import numpy as np,pandas as pd
B="/tmp/claude-0/-home-user-MCF/630e0a8d-4458-5d31-b89a-f7bbba9fb157/scratchpad"; W=B+"/w"; H=os.path.dirname(os.path.abspath(__file__)); T1=H+"/../t1_predict/"
rng=np.random.default_rng(99); NB=1000; out={}; nconf=0
M=pd.read_csv(W+"/meta.csv").set_index("setup"); P=pd.read_parquet(W+"/pairs.parquet"); P=P[(P.n_a>=30)&(P.n_b>=30)]
base=lambda s: re.sub(r"-WB\d+|-FD(?=-|$)","",re.sub(r"-RQ.*$","",s))
S=sorted(set(P.a)|set(P.b)); par={s:s for s in S}
def find(x):
    while par[x]!=x:x=par[x]
    return x
bb={}
for s in S: par[find(s)]=find(bb.setdefault(base(s),s))
for a,b in P.loc[P.x1>.6,["a","b"]].itertuples(index=False): par[find(a)]=find(b)
CL={s:find(s) for s in S}; copy=lambda s: bool(re.search(r"-WB\d+|-FD(-|$)|-RQ",s))
t=pd.read_csv(W+"/trades.csv.gz",low_memory=False,usecols=["account","setup","side","date","symbol","r"]); t=t[t.account!="graveyard"]
def daily(x,lo,hi): x=x[(x.date>=lo)&(x.date<=hi)]; return x.pivot_table(index="date",columns="setup",values="r",aggfunc="mean")
def resid(D):
    """subtract that day's mean of same-side setups OUTSIDE the setup's own cluster"""
    R=D.copy(); sd=M.side.reindex(D.columns); cl=pd.Series({s:CL.get(s,s) for s in D.columns})
    for s in D.columns:
        k=(sd==sd[s])&(cl!=cl[s]); R[s]=D[s]-D.loc[:,k].mean(axis=1)
    return R
def wc(X,Y,m,g):
    f=lambda A:g@A.T; s=f(m); a,b=f(X)/s,f(Y)/s
    return np.clip((f(X*Y)/s-a*b)/np.sqrt(np.maximum((f(X*X)/s-a*a)*(f(Y*Y)/s-b*b),1e-18)),-.95,.95)
def corr(p,z,w):
    s=w.sum(-1,keepdims=True); p=p-(w*p).sum(-1,keepdims=True)/s; z=z-(w*z).sum(-1,keepdims=True)/s
    return (w*p*z).sum(-1)/np.sqrt(np.maximum((w*p*p).sum(-1)*(w*z*z).sum(-1),1e-30))
def dm(v,w,g):
    v,w=np.broadcast_arrays(v,w); o=np.array(v,float)
    for k in np.unique(g): k=g==k; o[...,k]-=(w[...,k]*v[...,k]).sum(-1,keepdims=True)/w[...,k].sum(-1,keepdims=True)
    return o
def run(name,p,D,col="f",sides=True,nmin=5):
    """raw score, side-adjusted, side-only, Both-minus-side-only; ranges = lowest/highest end of cluster and session bootstraps"""
    global nconf; nconf+=1
    X=D.reindex(columns=p.a).to_numpy().T; Y=D.reindex(columns=p.b).to_numpy().T; m=np.isfinite(X)&np.isfinite(Y); k=m.sum(1)>=nmin
    p,m=p[k],m[k]; X=np.where(m,X[k],0.); Y=np.where(m,Y[k],0.); m=m.astype(float); n=m.sum(1)
    z=np.arctanh(wc(X,Y,m,np.ones((1,m.shape[1])))[0]); w=n-3; f=p[col].to_numpy(float); sd=p.same_side.to_numpy(float)
    c=sorted({CL[s] for s in set(p.a)|set(p.b)}); ix={s:i for i,s in enumerate(c)}; e=rng.exponential(size=(NB,len(c)))
    wb=e[:,[ix[CL[s]] for s in p.a]]*e[:,[ix[CL[s]] for s in p.b]]*w; g=rng.exponential(size=(NB,m.shape[1]))
    def st(z,w):
        a=corr(f,z,w); s=corr(sd,z,w); return np.array([a,corr(dm(f,w,sd),dm(z,w,sd),w),s,a-s])
    pt=st(z,w); L=[np.concatenate([st(z,wb[i:i+100]) for i in range(0,NB,100)],1), np.concatenate([st(np.arctanh(wc(X,Y,m,g[i:i+100])),w) for i in range(0,NB,100)],1)]
    q=[np.nanpercentile(b,[2.5,97.5],axis=1) for b in L]; lo=np.minimum(q[0][0],q[1][0]); hi=np.maximum(q[0][1],q[1][1])
    r=np.tanh(z); av=lambda k: round(float(np.average(r[k],weights=w[k])),3) if k.any() else None
    o=dict(pairs=len(p),clusters=len(c),new=int(len({s for s in set(p.a)|set(p.b) if M["first"][s]>="2026-12-07"})),mean_same=av(sd>0),mean_opp=av(sd<0),
      **{nm:[round(float(x),3) for x in (pt[i],lo[i],hi[i])] for i,nm in enumerate(("forecast","side_adjusted","side_only","forecast_minus_side"))})
    out[name]=o; print(name,json.dumps(o),flush=True); return p.assign(z=z,w=w)
p1=pd.read_csv(T1+"p1_pairs.csv").rename(columns={"p_Both":"f"}); p2=pd.read_csv(T1+"p2_pairs.csv").rename(columns={"pred_z":"f"})
same=lambda p: (p.a.map(CL)==p.b.map(CL)).to_numpy(); cp=lambda p:(p.a.map(copy)|p.b.map(copy)).to_numpy()
D1=daily(t,"2026-10-06","2026-12-04"); D2=daily(t,"2026-12-07","2026-12-24")
run("P1 reproduce",p1,D1); run("P2 reproduce",p2,D2)
run("P1 no twins",p1[~same(p1)],D1); run("P1 no copies, no twins",p1[~same(p1)&~cp(p1)],D1)
run("P2 no copies",p2[~cp(p2)],D2)
# busiest day (most Live trades)
tt=t[t.date>="2026-12-07"].groupby("date").size(); bd=tt.idxmax(); out["busiest_P2_day"]=[bd,int(tt.max())]
run("P2 drop busiest day",p2,D2.drop(index=bd)); run("P2 drop 12-24 half day",p2,D2.drop(index="2026-12-24"))
run("P2 drop 12-18",p2,D2.drop(index="2026-12-18"))
# one old setup per cluster (twins repeated on the old side count once): keep the member with most days
nd=D2.notna().sum(); olds=[s for s in set(p2.a)|set(p2.b) if M["first"][s]<"2026-12-07"]; keep={}
for s in sorted(olds,key=lambda s:(-nd[s],s)): keep.setdefault(CL[s],s)
kk=set(keep.values())|{s for s in S if M["first"][s]>="2026-12-07"}
run("P2 one old setup per cluster",p2[p2.a.isin(kk)&p2.b.isin(kk)],D2)
# is it just both-long / both-short: remove day x side mean
R1,R2=resid(D1),resid(D2)
run("P1 day-side mean removed",p1,R1); run("P1 no twins, day-side mean removed",p1[~same(p1)],R1); run("P2 day-side mean removed",p2,R2)
# most powerful untouched test: OLD pairs, cross-fit P1 predictions, NEW days
run("Old pairs on Dec days",p1,D2); q=run("Old pairs on Dec days, no twins",p1[~same(p1)],D2)
run("Old pairs on Dec days, no twins, day-side mean removed",p1[~same(p1)],R2)
run("Old pairs on Dec days, no twins, n>=8",p1[~same(p1)],D2,nmin=8)
# placebo: b's calendar shifted (trading days kept in order) so days do not match
def shifted(D,p,k,nm):
    Dn=D.copy(); Z=D.copy(); Z.index=np.roll(D.index,k); Z=Z.sort_index(); Z.columns=["@"+c for c in Z.columns]
    J=pd.concat([Dn,Z],axis=1); X=J[p.a].to_numpy().T; Y=J["@"+p.b].to_numpy().T; m=np.isfinite(X)&np.isfinite(Y); g=m.sum(1)>=5
    X,Y,m=np.where(m,X,0)[g],np.where(m,Y,0)[g],m[g].astype(float); z=np.arctanh(wc(X,Y,m,np.ones((1,m.shape[1])))[0]); return float(corr(p.f.to_numpy()[g],z,m.sum(1)-3))
v=[shifted(D1,p1,k,"") for k in range(3,41)]; out["placebo_P1_shifted_days"]=dict(mean=float(np.mean(v)),lo=float(np.min(v)),hi=float(np.max(v)),share_ge_real=float(np.mean(np.array(v)>=out["P1 reproduce"]["forecast"][0]))); nconf+=1
v=[shifted(D2,p2,k,"") for k in range(1,len(D2))]; out["placebo_P2_shifted_days"]=dict(mean=float(np.mean(v)),lo=float(np.min(v)),hi=float(np.max(v)),n=len(v),n_ge_real=int(np.sum(np.array(v)>=out["P2 reproduce"]["forecast"][0]))); nconf+=1
# remove stock-days shared by the two: is it the same stocks, or the same market? (same-side >60% old pairs and rest)
sdm=t[(t.date<="2026-12-04")].groupby(["setup","date","symbol"]).r.mean().reset_index(); G={s:x.set_index(["date","symbol"]).r for s,x in sdm.groupby("setup")}
rows=[]
for a,b,ov in p1.merge(P[["a","b","overlap"]],on=["a","b"]).query("same_side==1 and overlap>0.2")[["a","b","overlap"]].itertuples(index=False):
    A,Bb=G[a],G[b]; I=A.index.intersection(Bb.index); x=A.drop(I).groupby(level=0).mean(); y=Bb.drop(I).groupby(level=0).mean(); J=pd.concat([x,y],axis=1,join="inner"); full=pd.concat([A.groupby(level=0).mean(),Bb.groupby(level=0).mean()],axis=1,join="inner")
    if len(J)>=5: rows.append((ov,np.clip(full.corr().iloc[0,1],-.95,.95),np.clip(J.corr().iloc[0,1],-.95,.95),len(full)-3,len(J)-3))
R=pd.DataFrame(rows,columns="ov full rest wf wr".split()); o={}
for nm,k in (("20-60%",R.ov<=.6),("60%+",R.ov>.6)):
    x=R[k].dropna(); o[nm]=dict(pairs=len(x),full=round(float(np.average(x.full,weights=x.wf)),3),without_shared_stock_days=round(float(np.average(x.rest,weights=x.wr)),3))
out["shared_stock_days_removed_P1_same_side"]=o; nconf+=2
# old same-side pairs, by window: Dec vs before, SAME pairs -> did the market move strengthen for everyone?
j=p1.merge(q[["a","b","z","w"]].rename(columns={"z":"z2","w":"w2"}),on=["a","b"]); o={}
for nm,s in (("same",1),("opp",-1)): x=j[j.same_side==s]; o[nm]=dict(pairs=len(x),before=round(float(np.average(np.tanh(x.z),weights=x.w2)),3),dec=round(float(np.average(np.tanh(x.z2),weights=x.w2)),3))
out["same_old_pairs_before_vs_Dec"]=o; nconf+=1
# 12-18: same surviving pairs with the day kept (separates "one day" from "fewer pairs")
D=D2.drop(index="2026-12-18"); nn=np.array([(D[a].notna()&D[b].notna()).sum() for a,b in zip(p2.a,p2.b)]); run("P2 pairs surviving without 12-18, day kept",p2[nn>=5],D2)
# positive control: twins must still show after the day-side mean is removed
run("Old pairs on Dec days, day-side mean removed (twins in)",p1,R2)
# new vs old: is the wider long/short split in P2 there for every setup, or these pairs? old pairs only, all with 5+ Dec days = q above
# D3: stock overlap left after same trading window is allowed for
d=pd.read_csv(H+"/../t3_stocks/d3_pairs.csv.gz"); 
d=d.merge(P[["a","b","window_jac","label"]],on=["a","b"],how="left"); assert d.window_jac.notna().all(); d=d[d.a.map(CL)!=d.b.map(CL)]; o={}
for g,x in d.groupby("set"):
    def rs(Z,y): Z=np.c_[np.ones(len(x)),Z]; return y-Z@np.linalg.lstsq(Z,y,rcond=None)[0]
    def part(w):
        sw=np.sqrt(w); Z=np.c_[np.ones(len(x)),x.window_jac,x.label]*sw[:,None]; f=lambda y:(lambda y:y-Z@np.linalg.lstsq(Z,y,rcond=None)[0])(y*sw); a,b=f(x.screen.to_numpy()),f(x.live.to_numpy()); return float(a@b/np.sqrt((a@a)*(b@b)))
    cs=sorted({CL[s] for s in set(x.a)|set(x.b)}); ix={s:i for i,s in enumerate(cs)}; ia,ib=[ix[CL[s]] for s in x.a],[ix[CL[s]] for s in x.b]; v=[]
    for _ in range(NB): e=rng.exponential(size=len(cs)); v.append(part(e[ia]*e[ib]))
    o[g]=dict(pairs=len(x),plain=round(float(x.screen.corr(x.live)),3),after_window_and_family=round(part(np.ones(len(x))),3),ci=[round(float(q),3) for q in np.percentile(v,[2.5,97.5])]); nconf+=1
out["D3_no_twins_partial"]=o
out["configs_added"]=nconf-2; out["note"]="Educational only - not financial advice"
json.dump(out,open(H+"/results.json","w"),indent=1)
for k in list(out)[-8:]: print(k,out[k])
