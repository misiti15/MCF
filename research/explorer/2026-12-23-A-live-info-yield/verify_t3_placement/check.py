"""Independent check of T3 (own code from PREREG + amendments; nothing imported from t3_placement). Live signals; counterfactual, not a simulator of R.
Educational only - not financial advice."""
import json, re, numpy as np, pandas as pd
D="../data/"; SEED=1223
ss=pd.read_csv(D+"setup_sessions.csv.gz"); tr=pd.read_csv(D+"trades.csv.gz"); sg=pd.read_csv(D+"signals_arena.csv.gz",low_memory=False)
ss=ss[(ss.account!="graveyard")&(ss.seat_inferred==0)&(ss.date>="2026-12-02")]
sg=sg[sg.account!="graveyard"].copy(); tr=tr[(tr.account!="graveyard")&(tr.date>="2026-12-02")]
FIX={"lot_cap","opposite_side","already_in_symbol","twin","slots","buying_power","halted","halt","shock"}
sg["halt"]=sg.bucket.isin(["halted","halt","shock"])|(sg.reason=="daily loss limit")
sg["conf"]=sg.bucket.isin(["lot_cap","opposite_side"])
sg["sub"]=sg.status=="submitted"; sg["fix"]=sg.halt|sg.conf
out={}
A=sorted(ss[ss.date<="2026-12-11"].date.unique()); H=sorted(ss[ss.date>="2026-12-14"].date.unique())
U=["account","setup","symbol","side","date"]
u=sg.groupby(U)[["sub","fix","halt","conf"]].any().reset_index()
u["fb"]=u.fix&~u["sub"]; u["hold"]=u.date>="2026-12-14"
# fill p
nf=sg.bucket.isin(["spread","cost_filter","liquidity_cap","passed","quote","rejected"])
v=sg[(sg["sub"]|nf)&sg.date.isin(A)]
p_row=v["sub"].mean(); p_unit=v.groupby(U)["sub"].any().mean(); out["fill_p"]=dict(rows=p_row,unit=p_unit)
# seat-session join
def act(d): return d.merge(ss[["account","setup","date","active"]],how="outer",on=["account","setup","date"],indicator=True)
base=ss.set_index(["account","setup","date"]).active
for nm,ds in (("A",A),("HOLD",H)):
    b=ss[ss.date.isin(ds)]; silent=b[b.active==0].set_index(["account","setup","date"]).index
    uu=u[u.date.isin(ds)]; f=uu[uu.fix].groupby(["account","setup","date"]).agg(n=("fix","size"),h=("halt","any"),c=("conf","any"))
    f=f[f.index.isin(silent)]
    out[nm]=dict(seats=len(b),active=int(b.active.sum()),silent=len(silent),silent_fix=len(f),silent_conf=int(f.c.sum()),
      hard_max_pct=100*len(f)/b.active.sum(),hard_conf_pct=100*f.c.sum()/b.active.sum(),
      ceil_unit_p=float((1-(1-p_unit)**f.n).sum()),ceil_conf=float((1-(1-p_unit)**f[f.c].n).sum()),
      by_acct=f.reset_index().account.value_counts().to_dict(), by_date=f.reset_index().date.value_counts().to_dict(),
      fb_share=100*uu.fb.mean(), fb_conf_share=100*(uu.fb&uu.conf&~uu.halt).mean(),units=len(uu))
e=out["HOLD"]
d=ss[ss.date.isin(H)].groupby("date").active.sum()
ff=u[u.date.isin(H)&u.fix].groupby(["account","setup","date"]).size()
ff=ff[[base.get(i,0)==0 for i in ff.index]]; g=(1-(1-p_unit)**ff).groupby("date").sum().reindex(H,fill_value=0)
rng=np.random.default_rng(SEED); ix=rng.integers(0,len(H),(10000,len(H)))
def ci(x,den): x=np.asarray(x,float);den=np.asarray(den,float); return np.percentile(100*x[ix].sum(1)/den[ix].sum(1),[2.5,97.5]).round(3).tolist()
e["ceil_ci"]=ci(g,d); e["ceil_pct"]=100*g.sum()/d.sum()
# ---------- replay ----------
G=("setup","symbol","date")
sg=sg.reset_index(drop=True)
tm=lambda s: pd.to_datetime(s).astype("int64").values//10**9 if False else (pd.to_datetime(s)-pd.Timestamp("2026-01-01")).dt.total_seconds().values
sg["t"]=tm(sg.ts); tr=tr.assign(te=tm(tr.entry_time),tx=tm(tr.exit_time))
tr["hold"]=tr.tx-tr.te
S=sg[sg["sub"]].sort_values("t"); T=tr.sort_values("te")
T["k"]=T.groupby(["account","setup","symbol","date"]).cumcount(); S=S.assign(k=S.groupby(["account","setup","symbol","date"]).cumcount())
m=S.reset_index().merge(T[["account","setup","symbol","date","k","te","tx"]],how="left",on=["account","setup","symbol","date","k"])
out["match"]=dict(sub=len(S),unmatched=int(m.tx.isna().sum()),lag_med=float((m.te-m.t).median()),lag_p99=float((m.te-m.t).quantile(.99)),lag_min=float((m.te-m.t).min()))
sg.loc[m["index"].values,"tx"]=m.tx.values
tA=tr[tr.date.isin(A)]; hs=tA.groupby("setup").hold.median(); fam=tA.groupby("family").hold.median(); F=ss.drop_duplicates("setup").set_index("setup").family
allh=tA.hold.median()
hold={s:hs.get(s,fam.get(F.get(s),allh)) for s in sg.setup.unique()}
R=sg[sg["sub"]|sg.fix].copy(); R=R.sort_values(["date","t"],kind="stable")
eod=(pd.to_datetime(R.date)-pd.Timestamp("2026-01-01")).dt.total_seconds()+15*3600+55*60
R["exit"]=np.where(R["sub"]&R.tx.notna(),R.tx,np.minimum(R.t+R.setup.map(hold),eod))
R["seat"]=1
halt0=sg[sg.halt].groupby(["account","date"]).t.min().to_dict()
HR=R[R.date.isin(H)]; AR=R[R.date.isin(A)]
HR=HR[["date","t","exit","setup","symbol","side","account","sub"]]
# occupancy of freed lots weighted? Deterministic: a freed lot blocks others only with prob p; two variants
def replay(df,seat,occ=True,halts=True,conf=True):
    """seat: dict setup->account (else actual). returns expected active per date, #units blocked"""
    book={}; ok={}; blk=set(); allu=set()
    for dt,t,x,s,sym,side,a,sub in df.itertuples(index=False,name=None):
        a=seat.get(s,a); key=(dt,a,s); un=(dt,a,s,sym,side); allu.add(un)
        if halts and t>=halt0.get((a,dt),9e18): blk.add(un+("h",)); continue
        L=[l for l in book.get((dt,a,sym),()) if l[0]>t]
        if conf and L and (any(l[1]!=side for l in L) or len(L)>=3): blk.add(un+("c",)); continue
        if sub: ok.setdefault(key,[False,set()])[0]=True
        else: ok.setdefault(key,[False,set()])[1].add((sym,side))
        if sub or occ: L.append((x,side)); 
        book[(dt,a,sym)]=L
    sc=pd.Series(0.,index=sorted(df.date.unique()))
    for k,(f,n) in ok.items(): sc[k[0]]+=1. if f else 1-(1-p_unit)**len(n)
    okset={k[:3]+z for k,(f,n) in ok.items() for z in n}
    return sc,len({b[:5] for b in blk}),len(allu)
sa,ba,na=replay(HR,{})
out["sim_actual"]=dict(real=int(d.sum()),sim=float(sa.sum()),blk=ba,units=na)
# ---------- re-seating ----------
inA=set(ss[ss.date.isin(A)].setup); inH=set(ss[ss.date.isin(H)].setup); mv=sorted(inA&inH)
last=ss[ss.date.isin(A)].sort_values("date").groupby("setup").account.last()
lastH=ss[ss.date.isin(H)].sort_values("date").groupby("setup").account.last()
out["setups"]=dict(moved=len(mv),newH=len(inH-inA),newH_seats=int((ss.date.isin(H)&ss.setup.isin(inH-inA)).sum()),HOLD_moved_actual=int((last[mv]!=lastH[mv]).sum()))
q=AR[["date","setup","symbol","side"]].drop_duplicates(); q=q[q.setup.isin(mv)]
pp=q.merge(q,on=["date","symbol"]); pp=pp[pp.setup_x<pp.setup_y]
pp["w"]=np.where(pp.side_x!=pp.side_y,1,1/3); pp=pp.groupby(["setup_x","setup_y","date","symbol"]).w.max().reset_index()
i={s:n for n,s in enumerate(mv)}; N=len(mv); W=np.zeros((N,N)); np.add.at(W,(pp.setup_x.map(i),pp.setup_y.map(i)),pp.w); W+=W.T
root=[re.sub(r"-(WB\d*|FD).*$","",s) for s in mv]; acc=sorted(ss.account.unique()); a0=np.array([acc.index(last[s]) for s in mv])
rel=np.array([[root[x]==root[y] and x!=y for y in range(N)] for x in range(N)])
P=W+rel*1000.*(a0[:,None]!=a0[None,:])
cost=lambda z,M=W: M[z[:,None]==z[None,:]].sum()/2
def descend(z,M):
    z=z.copy()
    while True:
        C=np.stack([M[:,z==k].sum(1) for k in range(len(acc))],1); own=C[np.arange(N),z]
        X=C[:,z]                        # cost of x in y's account
        dl=X+X.T-own[:,None]-own[None,:]-2*M; dl[z[:,None]==z[None,:]]=0
        j=np.unravel_index(dl.argmin(),dl.shape)
        if dl[j]>-1e-9: return z
        z[j[0]],z[j[1]]=z[j[1]],z[j[0]]
rng=np.random.default_rng(SEED)
def rand():
    return descend_rel(rng.permutation(a0))
RP=rel*1.*(a0[:,None]!=a0[None,:])
def descend_rel(z): return descend(z,RP)
st=[descend(a0,P)]+[descend(rng.permutation(a0),P) for _ in range(20)]
cs=[cost(z,P) for z in st]
out["conf_cost_A"]=dict(actual=cost(a0),best=min(cs),best21=[round(c,2) for c in cs])
def ev(z,**k):
    s,b,n=replay(HR,{s:acc[z[j]] for j,s in enumerate(mv)},**k); return s,b,n
bi=int(np.argmin(cs)); 
def summ(z,nm,**k):
    b0,_,_=replay(HR,{},**k); s,b,n=ev(z,**k); x=(s-b0); 
    out[nm]=dict(diff=float(x.sum()),pct=100*x.sum()/b0.sum(),daily=x.round(2).tolist(),ci=ci(x,b0),loo=[round(100*(x.sum()-x[q])/(b0.sum()-b0[q]),2) for q in H],blk_units=b,share=100*b/n)
summ(st[bi],"best"); summ(st[bi],"best_conf_only",halts=False)
# spread over near-equal optima: are results a property of the one seating chosen?
al=[100*(ev(z)[0].sum()-sa.sum())/sa.sum() for z in st]; out["all21_pct"]=[round(x,2) for x in al]
bh=replay(HR,{},halts=False)[0].sum(); al=[100*(ev(z,halts=False)[0].sum()-bh)/bh for z in st]; out["all21_conf_only_pct"]=[round(x,2) for x in al]
rz=[rand() for _ in range(200)]; rr=np.array([100*(ev(z)[0].sum()-sa.sum())/sa.sum() for z in rz])
out["random200"]=dict(mean=rr.mean(),p5=np.percentile(rr,5),p95=np.percentile(rr,95),max=rr.max(),share_ge_best=float((rr>=out["best"]["pct"]).mean()))
c,_,_=replay(HR,{},halts=False,conf=False); out["ceil_replay"]=dict(diff=float(c.sum()-sa.sum()),pct=float(100*(c.sum()-sa.sum())/sa.sum()))
# optimistic halts: every halt-day unit in GEN etc. -> same ceiling; also relative to moved-seat denominators
# ---------- crowding slope ----------
seats=ss.groupby(["account","date"]).size().rename("seats")
def slope(lab,ex=None):
    z=u.copy(); z["y"]=z[lab]
    if ex: z=z[z.account!=ex]
    z=z.groupby(["account","setup","date"]).y.agg(["mean","size"]).reset_index().merge(seats.reset_index(),on=["account","date"])
    dts=sorted(z.date.unique())
    def fit(g):
        w=g["size"].values.astype(float); y=100*g["mean"].values; x=g.seats.values/10.
        s=pd.factorize(g.setup)[0]; dd=pd.factorize(g.d2)[0]
        for _ in range(60):
            for k in (s,dd):
                sw=np.bincount(k,w); y=y-(np.bincount(k,w*y)/sw)[k]; x=x-(np.bincount(k,w*x)/sw)[k]
        return (w*x*y).sum()/(w*x*x).sum()
    b=fit(z.assign(d2=z.date)); r=np.random.default_rng(SEED); by={q:g for q,g in z.groupby("date")}
    bs=[fit(pd.concat([by[q].assign(d2=n) for n,q in enumerate(r.choice(dts,len(dts)))])) for _ in range(300)]
    return dict(slope=b,ci=np.percentile(bs,[2.5,97.5]).tolist(),within_seat_sd=float(z.groupby("setup").seats.std().mean()))
u["cb"]=u.fb&~u.halt
u["tb"]=u.fb
out["slope_conf"]=slope("cb"); out["slope_conf_exgen"]=slope("cb","gen"); out["slope_halt"]=slope("tb"); out["slope_halt_exgen"]=slope("tb","gen")

# ---------- second pass, after reading t3_placement.py: rebuild their slope definition with own code, own-lot audit, wider bounds
lotsd={}
for r in m.itertuples(): lotsd.setdefault((r.date,r.account,r.symbol),[]).append((r.setup,r.t,r.tx,r.side))
def holders(r): return [l for l in lotsd.get((r.date,r.account,r.symbol),[]) if l[1]<=r.t<l[2]+60 and not (l[1]==r.t and l[0]==r.setup)]
cf=sg[sg.conf].copy(); hh=[holders(r) for r in cf.itertuples()]
cf["oth"]=[any(l[0]!=s for l in L) for L,s in zip(hh,cf.setup)]; cf["none"]=[len(L)==0 for L in hh]
out["conf_rows"]={b:dict(rows=len(g),other_held=int(g.oth.sum()),no_holder_found=int(g.none.sum())) for b,g in cf.groupby("bucket")}
o=cf[cf.oth].groupby(U).size().rename("o").reset_index(); u=u.merge(o,how="left",on=U); u["co"]=(u.o>0)&~u["sub"]; u["ao"]=((u.o>0)|u.halt)&~u["sub"]
def slope2(lab,exg,drop=None,w=False):
    z=u if not exg else u[u.account!="gen"]
    z=z[z.date!=drop].groupby(["account","setup","date"])[lab].agg(["mean","size"]).reset_index().merge(seats.reset_index(),on=["account","date"])
    ww=z["size"].values.astype(float) if w else np.ones(len(z)); y=100*z["mean"].values; x=z.seats.values/10.; k1=pd.factorize(z.setup)[0]; k2=pd.factorize(z.date)[0]
    for _ in range(300):
        for k in (k1,k2):
            q=np.bincount(k,ww); y=y-(np.bincount(k,ww*y)/q)[k]; x=x-(np.bincount(k,ww*x)/q)[k]
    top=pd.Series(x*y,index=z.setup).groupby(level=0).sum()/(ww*x*x).sum() if not w else None
    return float((ww*x*y).sum()/(ww*x*x).sum()),top
AL=A+H
for nm,l,e_ in (("conf","co",0),("conf_exgen","co",1),("halt","ao",0),("halt_exgen","ao",1)):
    b,top=slope2(l,e_); L=[slope2(l,e_,q)[0] for q in AL]
    out["their_slope_"+nm]=dict(slope=b,loo_date=[min(L),max(L)],loo_worst_date=AL[int(np.argmin(L))],unit_weighted=slope2(l,e_,w=True)[0],top3_setups_contrib=top.sort_values(ascending=False).head(3).round(2).to_dict())
out["halts"]={f"{a} {q}":[pd.Timestamp("2026-01-01")+pd.Timedelta(seconds=t)] and str(pd.Timestamp("2026-01-01")+pd.Timedelta(seconds=t)) for (a,q),t in halt0.items()}
# wider bound: also treat latency skips ("missed", position mismatch) as if account-dependent
sg["miss"]=sg.reason.astype(str).str.startswith(("missed","position mismatch"))
for nm,ds in (("A",A),("HOLD",H)):
    z=sg[sg.date.isin(ds)&(sg.fix|sg.miss)][["account","setup","date"]].drop_duplicates()
    n=sum(base.get(tuple(r),0)==0 for r in z.values); out["wide_bound_"+nm]=dict(n=n,pct=100*n/out[nm]["active"])
# PRE window (old rules, descriptive)
f=pd.read_csv(D+"setup_sessions.csv.gz"); f=f[(f.account!="graveyard")&(f.seat_inferred==0)&(f.date<"2026-12-02")]
c1=[c for c in f if c in ["sig_"+k for k in FIX]]; z=f[(f.active==0)&(f[c1].sum(axis=1)>0)]
out["PRE_descriptive"]=dict(active=int(f.active.sum()),silent_fix=len(z),pct=100*len(z)/f.active.sum(),cols=c1)
json.dump(out,open("results.json","w"),indent=1,default=float); print(json.dumps(out,indent=1,default=float))
