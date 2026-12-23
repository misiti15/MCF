"""Independent check of T4 (own code from PREREG). Live, LR8. Research only. Educational only - not financial advice."""
import re, json, glob, itertools, yaml, numpy as np, pandas as pd
import os; B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O={}
raw=pd.read_csv(B+"/data/setup_sessions.csv.gz"); T0=pd.read_csv(B+"/data/trades.csv.gz"); S=pd.read_csv(B+"/data/signals_arena.csv.gz",low_memory=False)
b=raw[(raw.account!="graveyard")&(raw.seat_inferred==0)].copy()
O["dups"]=dict(setup_date_account=int(b.duplicated(["setup","date","account"]).sum()),setup_date_arena=int(b[b.arena==1].duplicated(["setup","date"]).sum()))
m={}
for d in (T0[["setup","side"]],S[["setup","side"]]):
    for s,x in d.drop_duplicates().itertuples(index=False):
        m.setdefault(s,set()).add("long" if str(x) in("1","1.0","long","buy") else "short" if str(x) in("-1","-1.0","short","sell") else str(x))
def side(s):
    t=[p for p in re.split(r"[-_]",s) if p in("long","short")]
    if t:return t[-1]
    v=m.get(s,set()); return "both" if len(v)>1 else next(iter(v),"unknown")
def fam(s,f):
    if f!="GEN":return f
    w=[p for p in s.split("-")[1:-1] if p in("OPEN","AM","LAM","MID","LUNCH","PM","LATE")]
    return f"GEN {w[0] if w else 'NA'} {side(s)}"
fm={s:fam(s,f) for s,f in b[["setup","family"]].drop_duplicates().itertuples(index=False)}
b["fam"]=b.setup.map(fm)
P=b[b.date<"2026-12-02"];A=b[(b.date>="2026-12-02")&(b.date<="2026-12-11")];H=b[b.date>="2026-12-14"];AR=b[b.date>="2026-12-02"]
O["windows"]={k:(g.date.nunique(),len(g),int(g.active.sum()),g.active.mean()) for k,g in dict(PRE=P,A=A,H=H).items()}
def rt(g):return g.groupby("fam").agg(r=("active","mean"),n=("active","size"),a=("active","sum"),k=("setup","nunique"))
def pred(e,l):
    j=rt(e).join(rt(l),lsuffix="0",rsuffix="1",how="inner");j=j[(j.n0>=10)&(j.n1>=10)]
    w=j.n1;x=j.r0-np.average(j.r0,weights=w);y=j.r1-np.average(j.r1,weights=w)
    g=j.index.str.startswith("GEN")
    return dict(n=len(j),rho=j.r0.corr(j.r1,method="spearman"),gen=j[g].r0.corr(j[g].r1,method="spearman"),non=j[~g].r0.corr(j[~g].r1,method="spearman"),mae=np.average(abs(j.r1-j.r0),weights=w),mae_g=np.average(abs(j.r1-e.active.mean()),weights=w),slope=(w*x*y).sum()/(w*x*x).sum())
O["PRE_AR"]=pred(P,AR);O["A_H"]=pred(A,H)
ra=rt(A);E=ra[(ra.n>=10)&(ra.k>=3)].sort_values("r",ascending=False)
top=list(E.index[:3]);gen3=[f for f in E.index if f.startswith("GEN")][:3];rh=rt(H)
O["eligible"]=E.join(rh,rsuffix="_H").round(3).reset_index().values.tolist()
def gain(g,fs):
    x=g[g.fam.isin(fs)];return 100*40*(x.active.mean()-g.active.mean())/(g.active.sum()/g.date.nunique())
rng=np.random.default_rng(1223)
def cis(g,fs,ND=10000):
    out={}
    for key in("date","setup"):
        z=g.assign(t=g.fam.isin(fs)).groupby([key,"t"]).active.agg(["sum","size"]).unstack(fill_value=0)
        z=z.reindex(columns=pd.MultiIndex.from_product([["sum","size"],[False,True]]),fill_value=0).to_numpy(float)
        w=rng.multinomial(len(z),np.ones(len(z))/len(z),ND)@z; a=w[:,0]+w[:,1];n=w[:,2]+w[:,3]
        v=4000*(w[:,1]/w[:,3]-a/n)/(a/g.date.nunique());out[key]=np.nanpercentile(v,[2.5,97.5]).tolist()
    return out
def ev(fs):
    d=sorted(H.date.unique());a=A[A.fam.isin(fs)];h=H[H.fam.isin(fs)]
    return dict(f=fs,A=a.active.mean(),H=h.active.mean(),liftA=a.active.mean()-A.active.mean(),liftH=h.active.mean()-H.active.mean(),n=len(h),setups=h.setup.nunique(),gain=gain(H,fs),ci=cis(H,fs),loo=[gain(H[H.date!=x],fs) for x in d],
      daily=[40*(h[h.date==x].active.mean()-H[H.date==x].active.mean()) for x in d],per_wk=200*(h.active.mean()-H.active.mean()))
O["best3"]=ev(top);O["gen3"]=ev(gen3)
# choice re-done inside a session bootstrap of ARENA-A and HOLD (choice uncertainty)
def cube(g):
    fs=sorted(b.fam.unique());z=lambda f:g.pivot_table(index="date",columns="fam",values="active",aggfunc=f,fill_value=0).reindex(columns=fs,fill_value=0).to_numpy(float)
    return fs,z("sum"),z("size")
fs,aA,nA=cube(A);_,aH,nH=cube(H);el=np.array([f in E.index for f in fs]);ge=el&np.array([f.startswith("GEN") for f in fs])
for nm,mask in(("all",el),("gen",ge)):
    v=[];pick={}
    for _ in range(4000):
        wa=rng.multinomial(8,np.ones(8)/8);wh=rng.multinomial(7,np.ones(7)/7);n0=wa@nA
        r=np.where(mask&(n0>0),(wa@aA)/np.maximum(n0,1),-1);ix=np.argsort(-r)[:3]
        n1,a1=wh@nH,wh@aH
        if n1[ix].sum()==0:continue
        v.append(4000*(a1[ix].sum()/n1[ix].sum()-a1.sum()/n1.sum())/(a1.sum()/7))
        k=" | ".join(sorted(fs[i] for i in ix));pick[k]=pick.get(k,0)+1
    O["rechoose_"+nm]=dict(ci=np.percentile(v,[2.5,50,97.5]).tolist(),top=sorted(pick.items(),key=lambda x:-x[1])[:3])
# survivorship / composition
sH=set(H.setup);x=A[A.fam.isin(top)]
O["leavers"]={k:(g.setup.nunique(),len(g),g.active.mean()) for k,g in x.groupby(x.setup.isin(sH))}
O["leavers_all"]={k:(g.setup.nunique(),len(g),g.active.mean()) for k,g in A.groupby(A.setup.isin(sH))}
O["top3_seats_by_day"]=AR[AR.fam.isin(top)].groupby("date").active.agg(["size","sum"]).values.tolist()
lastd=raw[raw.date=="2026-12-21"];l2=raw[raw.date=="2026-12-22"]
O["gone_to_gy"]={d:int(raw[(raw.date==d)&(raw.account=="graveyard")&raw.setup.isin(set(x.setup))].setup.nunique()) for d in("2026-12-21","2026-12-22")}
# best families excluding the barred ones
tst=T0[T0.account!="graveyard"];tst=tst.assign(fam=tst.setup.map(fm))
def rec(q):
    d=q.groupby("date").r.agg(["sum","size"]);i=d["sum"].idxmax();o=d.drop(i);mm=q.groupby("date").r.mean()
    return dict(n=len(q),days=len(d),tot=q.r.sum(),avg=q.r.mean(),wo=o["sum"].sum()/o["size"].sum(),share=d["sum"].max()/q.r.sum(),t=mm.mean()/mm.std()*len(mm)**.5)
O["rec"]={f:rec(tst[tst.fam==f]) for f in top}
O["rec_arena"]={f:rec(tst[(tst.fam==f)&(tst.date>="2026-12-02")]) for f in top}
al=T0.assign(fam=T0.setup.map(fm))
per=tst[tst.fam.isin(top)].groupby(["fam","setup"]).r.agg(["size","mean","sum"]).round(3);O["top_setups_rec"]=per.reset_index().values.tolist()
O["noL3"]=ev([f for f in E.index if f!="L3"][:3]);O["noL3RW3"]=ev([f for f in E.index if f not in("L3","RW3")][:3])
# new information: active seat-days with >=1 symbol+side+day that no other testing setup took; and overlap
Hts=tst[tst.date>="2026-12-14"].sort_values("entry_time");u=Hts.drop_duplicates(["setup","symbol","side","date"]).copy()
u["k"]=u.groupby(["symbol","side","date"]).setup.transform("size");u["t3"]=u.fam.isin(top)
u["k3"]=u[u.t3].groupby(["symbol","side","date"]).setup.transform("size")
O["overlap"]=dict(top3_in_group=(u[u.t3].k3>1).mean(),top3_any=(u[u.t3].k>1).mean(),book=(u.k>1).mean(),rest_any=(u[~u.t3].k>1).mean(),syms_day=u[u.t3].groupby("date").symbol.nunique().mean())
u["uniq"]=u.k==1;q=u.groupby(["setup","date"]).uniq.any().reset_index();h=H.merge(q,how="left",on=["setup","date"]);h["uq"]=h.uniq.eq(True).astype(int)
t=h.fam.isin(top);O["active_with_unique_symbol"]=dict(top3=h[t].uq.mean(),book=h.uq.mean(),top3_of_active=h[t].uq.sum()/h[t].active.sum(),book_of_active=h.uq.sum()/h.active.sum(),gain_pct=4000*(h[t].uq.mean()-h.uq.mean())/(h.uq.sum()/7))
# mix of units: 1/k credit per symbol-side-day
u["c"]=1/u.k;cr=u.groupby(["setup","date"]).c.sum().reset_index();h=h.merge(cr,how="left",on=["setup","date"]).fillna({"c":0});O["distinct_symbolday_credit_per_seat"]=dict(top3=h[t].c.mean(),book=h.c.mean())
# marginal new symbol-days if the group's own members were dropped one at a time
# age: testing-only age vs age incl. graveyard
def young(g,agecol,cens):
    g=g[~g[cens]];y=g[agecol]<=5
    c=g.assign(y=y).pivot_table(index=["date","fam"],columns="y",values="active",aggfunc=["sum","size"],fill_value=0);c=c[(c["size"][True]>0)&(c["size"][False]>0)]
    n=c["size"][True];d=n*(c["sum"][True]/n-c["sum"][False]/c["size"][False]);D=pd.DataFrame(dict(d=d,n=n)).groupby("date").sum().to_numpy(float)
    w=rng.multinomial(len(D),np.ones(len(D))/len(D),10000)@D;return D[:,0].sum()/D[:,1].sum(),np.percentile(w[:,0]/w[:,1],[2.5,97.5]).tolist(),int(D[:,1].sum())
for nm,src in(("test",b),("any",raw[raw.seat_inferred==0])):
    z=src[["setup","date"]].drop_duplicates().sort_values("date");z["age_"+nm]=z.groupby("setup").cumcount()+1
    b=b.merge(z,on=["setup","date"],how="left");b["c_"+nm]=b.setup.map(z.groupby("setup").date.min())<="2026-10-13"
ar=b[b.date>="2026-12-02"]
O["young"]={k:young(g,"age_"+n,"c_"+n) for k,g,n in(("arena_testage",ar,"test"),("all_testage",b,"test"),("arena_trueage",ar,"any"),("all_trueage",b,"any"))}
yy=ar[(ar.age_any<=5)&~ar.c_any];O["young_true"]=dict(n=len(yy),raw=yy.active.mean(),share_of_testyoung_truly_new=((ar.age_test<=5)&(ar.age_any<=5)&~ar.c_test).sum()/((ar.age_test<=5)&~ar.c_test).sum())
j=b[b.fam.isin(top)&~b.c_test&(b.age_test<=5)];jt=b[b.fam.isin(top)&~b.c_any&(b.age_any<=5)]
O["early_top3"]=dict(test=(len(j),j.setup.nunique(),j.active.mean(),j.date.min(),j.date.max()),true=(len(jt),jt.setup.nunique(),jt.active.mean()),setups=j.groupby(["fam","setup"]).active.agg(["size","mean"]).round(2).reset_index().values.tolist())
nw=H[~H.setup.isin(set(A.setup))];base=rt(H[H.setup.isin(set(A.setup))]).r;O["new_in_H"]=(nw.setup.nunique(),len(nw),nw.active.mean(),nw.fam.map(base).mean(),int(nw.fam.isin(top).sum()),int(nw.family.eq("GEN").sum()),int((~nw.setup.isin(set(raw[raw.date<"2026-12-14"].setup))).sum()))
# day gates (own reading of the config)
cf={}
for f in glob.glob("/home/user/MCF/config/*.yaml"):
    for k,v in((yaml.safe_load(open(f)) or {}).get("strategies") or {}).items():
        if isinstance(v,dict):cf.setdefault(k,{}).update(v)
MK=("breadth","breadth_open","spy_fo","qqq_fo","spy_vwap","qqq_vwap")
def gt(s):
    v=cf.get(s)
    if v is None:return "noconfig"
    c=[k for k in((v.get("gen")or{}).get("spec")or{}).get("conds")or[] if k[0] in MK]
    g={"up" if k[1][0]==">" else "down" for k in c}
    if g:return "mixed" if len(g)>1 else g.pop()
    return "other" if v.get("context")or v.get("signal_symbol") else "none"
gg={s:gt(s) for s in ar.setup.unique()};ar=ar.assign(g=ar.setup.map(gg));y=ar.pivot_table(index="date",columns="g",values="active",aggfunc="mean")
O["gates"]=dict(counts=ar.g.value_counts().to_dict(),corr=y["up"].corr(y["down"]),sd=y.std().to_dict(),mean=ar.groupby("g").active.mean().to_dict(),down=y["down"].round(3).to_dict())
O["famgate_top"]=ar[ar.fam.isin(top)].groupby(["fam","g"]).size().reset_index().values.tolist();O["genfam_gate"]=ar[ar.family=="GEN"].groupby(["fam","g"]).size().unstack(fill_value=0).reset_index().values.tolist()
# regression to mean: GEN gate-balanced, excluding top3
def slope(e,l,ex):return pred(e[~e.fam.isin(ex)],l[~l.fam.isin(ex)])
O["A_H_without_top3"]=slope(A,H,top)
O["reverse_choice"]={}
r2=rh[(rh.n>=10)&(rh.k>=3)].sort_values("r",ascending=False);f2=list(r2.index[:3]);O["reverse_choice"]=dict(f=f2,H=H[H.fam.isin(f2)].active.mean(),A=A[A.fam.isin(f2)].active.mean())
rp=rt(P);rp=rp[(rp.n>=10)&(rp.k>=3)&rp.index.isin(rh.index)].sort_values("r",ascending=False);O["PRE_choice"]=dict(f=list(rp.index[:3]),PRE=P[P.fam.isin(rp.index[:3])].active.mean(),H=H[H.fam.isin(rp.index[:3])].active.mean(),gain=gain(H,list(rp.index[:3])),pre_top=P[P.fam.isin(top)].groupby("fam").active.mean().to_dict())
# setup persistence
z=A.groupby("setup").active.agg(["mean","size"]).join(H.groupby("setup").active.agg(["mean","size"]),lsuffix="0",rsuffix="1",how="inner");z=z[(z.size0>=5)&(z.size1>=5)] if False else z[(z["size0"]>=5)&(z["size1"]>=5)]
z["f"]=z.index.map(fm);w=z[["mean0","mean1"]]-z.groupby("f")[["mean0","mean1"]].transform("mean");k=z.groupby("f").mean0.transform("size")>=3;O["persist"]=(len(z),z.mean0.corr(z.mean1,method="spearman"),w[k].mean0.corr(w[k].mean1),int(k.sum()))
# reps gate arrivals
def arr(g,seats):
    r=g.active.mean();s=g.groupby("setup").agg(a=("active","sum"),t=("trades","sum"),n=("active","size"));tp=(s.t/s.a.where(s.a>0)).fillna(s.t.sum()/s.a.sum());N=np.maximum(15,30/tp)/r;return 5*seats*r/15,5*seats*np.average(1/N,weights=s.n),15/r
O["arr"]=dict(mix=arr(H,40),best=arr(H[H.fam.isin(top)],40),book=arr(H,len(H)/7))
# setup-level own-rate version of the mix (rate heterogeneity)
s=H.groupby("setup").agg(a=("active","sum"),t=("trades","sum"),n=("active","size"));O["mix_setup_level_arrivals_40"]=5*40*np.average([min(a/n/15,t/n/30) for a,t,n in s.values],weights=s.n)
# crowding capacity: lots per symbol per account needed
O["blocked_top3"]=S[(S.account!="graveyard")&(S.date>="2026-12-14")&S.setup.map(fm).isin(top)].bucket.value_counts().to_dict()
json.dump(O,open(B+"/verify_t4_mix/results.json","w"),indent=1,default=lambda x:x.item() if hasattr(x,"item") else str(x))
for k,v in O.items():print(k,json.dumps(v,default=lambda x:round(float(x),4)))

# ---- round 2: attacks
Q={}
def boot_nov(col,fs,ND=10000):
    out={}
    for key in("date","setup"):
        z=h.assign(t=h.fam.isin(fs)).groupby([key,"t"])[col].agg(["sum","size"]).unstack(fill_value=0).reindex(columns=pd.MultiIndex.from_product([["sum","size"],[False,True]]),fill_value=0).to_numpy(float)
        w=rng.multinomial(len(z),np.ones(len(z))/len(z),ND)@z;a=w[:,0]+w[:,1];n=w[:,2]+w[:,3]
        with np.errstate(all="ignore"):v=4000*(w[:,1]/w[:,3]-a/n)/(a/7)
        out[key]=np.nanpercentile(v,[2.5,97.5]).tolist()
    return out
def nov(col,fs):
    g=lambda k:4000*(k[k.fam.isin(fs)][col].mean()-k[col].mean())/(k[col].sum()/k.date.nunique())
    return dict(rate3=h[h.fam.isin(fs)][col].mean(),book=h[col].mean(),gain=g(h),ci=boot_nov(col,fs),loo=[g(h[h.date!=d]) for d in sorted(h.date.unique())])
Q["novel_strict_same_day"]=nov("uq",top);Q["novel_strict_gen3"]=nov("uq",gen3)
# T5-style: trade is a duplicate if another testing setup entered same symbol+side 0-10 min earlier; active-novel day = has >=1 non-duplicate trade
x=tst[tst.date>="2026-12-14"].copy();x["ts"]=pd.to_datetime(x.entry_time);x=x.sort_values(["symbol","side","ts","setup"]).reset_index(drop=True)
dup=np.zeros(len(x),bool)
for _,g in x.groupby(["date","symbol","side"]):
    t_=g.ts.values;s_=g.setup.values
    for i in range(1,len(g)):
        j=i-1
        while j>=0 and (t_[i]-t_[j])<=np.timedelta64(10,"m"):
            if s_[j]!=s_[i]:dup[g.index[i]]=True;break
            j-=1
x["dup"]=dup;n1=x[~x.dup].groupby(["setup","date"]).size().rename("nn").reset_index();h=h.merge(n1,how="left",on=["setup","date"]);h["nf"]=h.nn.gt(0).astype(int)
Q["novel_10min"]=nov("nf",top);Q["dup_trade_share"]=dict(top3=x[x.fam.isin(top)].dup.mean(),rest=x[~x.fam.isin(top)].dup.mean())
# whole group: pooled distinct information: symbol-side-days added if 9 setups -> distinct per active seat-day
g3=u[u.t3];Q["group_distinct"]=dict(units=len(g3),distinct=len(g3.drop_duplicates(["symbol","side","date"])),active_seatdays=int(H[H.fam.isin(top)].active.sum()),distinct_not_in_rest=int((g3.k==g3.k3).sum() and g3[g3.k==g3.k3].drop_duplicates(["symbol","side","date"]).shape[0]))
c3=[]
for d,g in g3.groupby("date"):
    ss=[set(zip(y.symbol,y.side)) for _,y in g.groupby("setup")]
    for m_ in range(1,6):
        cs=[len(set().union(*c)) for c in itertools.combinations(ss,m_)] if len(ss)>=m_ else []
        if cs:c3.append((m_,np.mean(cs)))
Q["distinct_names_by_n_setups"]=pd.DataFrame(c3,columns=["m","n"]).groupby("m").n.agg(["mean","size"]).values.tolist()
# persistence and young controls with gate; none-gate rate without top3
z["g"]=z.index.map(gg);z["fg"]=z.f+z.g
w=z[["mean0","mean1"]]-z.groupby("fg")[["mean0","mean1"]].transform("mean");k=z.groupby("fg").mean0.transform("size")>=3;Q["persist_fam_gate"]=(w[k].mean0.corr(w[k].mean1),int(k.sum()))
ge_=z.f.str.startswith("GEN")&k;Q["persist_fam_gate_GEN"]=(w[ge_].mean0.corr(w[ge_].mean1),int(ge_.sum()))
a2=ar.assign(fam=ar.fam+ar.g);Q["young_fam_gate_matched"]=young(a2,"age_test","c_test")
Q["none_gate_no_top3"]=ar[(ar.g=="none")&~ar.fam.isin(top)].active.mean()
Q["none_gate_familymean"]=ar[ar.g=="none"].groupby("fam").active.mean().describe().to_dict()
# gate mix shift for families
hh=H.assign(g=H.setup.map(gg));aa=A.assign(g=A.setup.map(gg));Q["gate_rate"]={k:(aa[aa.g==k].active.mean(),hh[hh.g==k].active.mean(),(aa.g==k).mean(),(hh.g==k).mean()) for k in("up","down","other","none")}
# leavers -> graveyard file ever after
lv=sorted(set(A[A.fam.isin(top)].setup)-set(H[H.date=="2026-12-22"].setup));gy=raw[(raw.account=="graveyard")&(raw.date>="2026-12-05")];Q["leavers"]={s:(b[b.setup==s].date.max(),gy[gy.setup==s].date.min()) for s in lv}
Q["still_seated"]=H[(H.date=="2026-12-22")&H.fam.isin(top)][["setup","account"]].values.tolist()
Q["setup_rec"]={s:rec(tst[tst.setup==s]) for s in set(A[A.fam.isin(top)].setup) if (tst.setup==s).sum()>30}
l=tst[tst.fam=="L3"].groupby("date").r.agg(["sum","size"]).sort_values("sum");Q["L3_worst_days"]=l.head(5).reset_index().values.tolist()
for n_,g_ in(("L3",l),):Q["L3_wo_worst"]=(l["sum"].iloc[1:].sum()/l["size"].iloc[1:].sum())
Q["last_day_only_12_22"]=dict(best3=H[(H.date=="2026-12-22")&H.fam.isin(top)].active.agg(["mean","size"]).tolist(),book=H[H.date=="2026-12-22"].active.mean())
Q["units_per_active_top3"]=len(g3)/50
O["round2"]=Q;json.dump(O,open(B+"/verify_t4_mix/results.json","w"),indent=1,default=lambda x:x.item() if hasattr(x,"item") else str(x))
print("=====")
for k,v in Q.items():print(k,json.dumps(v,default=lambda x:round(float(x),4) if not isinstance(x,str) else x))
