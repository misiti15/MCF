"""Independent check of T2 (own code from PREREG.md). Live, testing accounts. Educational only - not financial advice."""
import os
os.environ["OMP_NUM_THREADS"]=os.environ["OPENBLAS_NUM_THREADS"]="1"
import json, re, numpy as np, pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); D=H+"/../data/"
rng=np.random.default_rng(1223); out={}; R=lambda v: round(float(v),4)
b=pd.read_csv(D+"setup_sessions.csv.gz"); b=b[(b.seat_inferred==0)&(b.account!="graveyard")].copy()
out["dup_rows"]=int(b.duplicated(["date","account","setup"]).sum())
t=pd.read_csv(D+"trades.csv.gz"); s=pd.read_csv(D+"signals_arena.csv.gz")
sd=pd.concat([t[["setup","side"]],s[["setup","side"]]]).drop_duplicates().groupby("setup").side.agg(lambda x:"both" if len(x)>1 else str(x.iloc[0]))
def side(k):
    f=re.findall(r"(?:^|[-_])(long|short)(?=$|[-_])",k)
    return f[-1] if f else {"1":"long","-1":"short"}.get(sd.get(k,"unknown"),sd.get(k,"unknown"))
W=["OPEN","AM","LAM","MID","LUNCH","PM","LATE"]
b["side"]=b.setup.map({k:side(k) for k in b.setup.unique()})
b["fam"]=[f if f!="GEN" else "GEN-"+next((w for w in k.split("-") if w in W),"NA") for k,f in zip(b.setup,b.family)]
b["gen"]=(b.family=="GEN").astype(int)
a=b[b.arena==1].copy()
out["n"]=[len(a),a.setup.nunique(),a.date.nunique()]
def gaps(d,minn=10,key="fam"):
    """row-level leave-account-out expectation; fallback same side"""
    c=d.groupby(["account",key,"side"]).active.agg(["sum","size"]).reset_index()
    g=c.groupby([key,"side"])[["sum","size"]].transform("sum"); sa=c.groupby(["account","side"])[["sum","size"]].transform("sum")
    ss=c.groupby("side")[["sum","size"]].transform("sum"); al=c.groupby("account")[["sum","size"]].transform("sum"); T=c[["sum","size"]].sum()
    n1=g["size"]-c["size"]; x1=g["sum"]-c["sum"]; n2=ss["size"]-sa["size"]; x2=ss["sum"]-sa["sum"]
    e=np.where(n1>=minn,x1/n1.clip(lower=1),np.where(n2>=minn,x2/n2.clip(lower=1),(T["sum"]-al["sum"])/(T["size"]-al["size"])))
    c["ex"]=e*c["size"]; q=c.groupby("account")[["sum","size","ex"]].sum(); r=(q["sum"]-q.ex)/q["size"]
    m=(r*q["size"]).sum()/q["size"].sum(); return r,np.sqrt((q["size"]*(r-m)**2).sum()/q["size"].sum())
r,sdv=gaps(a); out["raw"]=a.groupby("account").active.mean().map(R).to_dict(); out["gap"]=r.map(R).to_dict(); out["sd"]=R(sdv)
def perm(d,strata,B=500,**k):
    u=d.groupby("setup").agg(account=("account",lambda z:z.value_counts().index[0]),**{c:(c,"first") for c in strata})
    st=u[strata].astype(str).agg("|".join,axis=1).values; lab=u.account.values
    dd=d.copy(); ix=u.index.get_indexer(d.setup); dd["account"]=lab[ix]; r0,s0=gaps(dd,**k); S=[];G=[]
    for _ in range(B):
        l=lab.copy()
        for v in np.unique(st): i=np.flatnonzero(st==v); l[i]=l[rng.permutation(i)]
        dd["account"]=l[ix]; q,z=gaps(dd,**k); S.append(z);G.append(q)
    G=pd.DataFrame(G); z0=(r0-G.mean())/G.std(); zz=(G-G.mean())/G.std()
    return dict(sd=R(s0),med=R(np.median(S)),p95=R(np.percentile(S,95)),p=R((sum(x>=s0 for x in S)+1)/(B+1)),
      gen_p=R(((zz.get("gen",zz.iloc[:,0]).abs()>=abs(z0.get("gen",z0.iloc[0]))).sum()+1)/(B+1)),gen_p_max=R(((zz.abs().max(axis=1)>=abs(z0.get("gen",z0.iloc[0]))).sum()+1)/(B+1)),gap_gen=R(r0.get("gen",np.nan)))
out["perm_side"]=perm(a,["side"],1000); out["perm_side_gen"]=perm(a,["side","gen"],1000)
out["perm_[added]_minn30"]=perm(a,["side"],minn=30); out["perm_[added]_within_family_side"]=perm(a,["fam","side"])
out["perm_[added]_GEN_only"]=perm(a[a.gen==1],["side"]); out["perm_[added]_no_Generator"]=perm(a[a.account!="gen"],["side"])
out["perm_ARENA_A_only"]=perm(a[a.date<="2026-12-11"],["side"]); out["perm_HOLD_only"]=perm(a[a.date>"2026-12-11"],["side"])
out["loo_session_sd_p[added]"]={d[5:]:[(lambda q:(q["sd"],q["p"],q["gap_gen"]))(perm(a[a.date!=d],["side"],200))] for d in sorted(a.date.unique())}
# CIs for gen gap
st=a.setup.unique(); grp={k:x for k,x in a.groupby("setup")}; bs=[]
for _ in range(600):
    pk=rng.choice(st,len(st)); w=pd.Series(pk).value_counts(); x=a.loc[a.index.repeat(a.setup.map(w).fillna(0).astype(int))]; bs.append(gaps(x)[0])
out["ci_setup"]={k:[R(v) for v in np.percentile(q.dropna(),[2.5,97.5])] for k,q in pd.DataFrame(bs).items()}
# shares
def X(d,f): return np.column_stack([np.ones(len(d))]+[pd.get_dummies(d[c],drop_first=True).values.astype(float) for c in f])
def r2(d,f):
    m=X(d,f); y=d.active.values.astype(float); e=y-m@np.linalg.lstsq(m,y,rcond=None)[0]; return 1-(e@e)/((y-y.mean())**2).sum(),np.linalg.matrix_rank(m)
def sh(d,f):
    F,k=r2(d,f); o={"R2":R(F)}
    for c in f: q,kk=r2(d,[z for z in f if z!=c]); o[c]=dict(unique=R(F-q),chance=R((k-kk)*(1-F)/(len(d)-k)),alone=R(r2(d,[c])[0]))
    return o
out["shares"]=sh(a,["setup","date","account"])
dp=b.duplicated(["setup","date"],keep=False); m=b[~dp].copy(); out["shares_whole"]=sh(m,["setup","date","account"])
na=a.groupby("setup").account.nunique(); out["ARENA_setups_in_2_accounts"]=int((na>1).sum())
# movers
na=m.groupby("setup").account.nunique(); stay=m[m.setup.isin(na[na==1].index)]; dr=stay.groupby("date").active.mean()
drg=stay.groupby(["date","gen"]).active.mean()
mv=[]
for k,x in m[m.setup.isin(na[na>1].index)].sort_values("date").groupby("setup"):
    x=x.assign(dm=x.active-x.date.map(dr),dmg=[v-drg.get((d,g),np.nan) for v,d,g in zip(x.active,x.date,x.gen)],sig=(x.signals>0)*1,sp=(x.account!=x.account.shift()).cumsum())
    L=[y for _,y in x.groupby("sp") if len(y)>=5]
    for p,q in zip(L,L[1:]):
        if p.account.iloc[0]!=q.account.iloc[0]: mv.append((k,p.account.iloc[0],q.account.iloc[0],q.date.iloc[0],p.active.mean(),q.active.mean(),q.dm.mean()-p.dm.mean(),p.sig.mean(),q.sig.mean(),x.gen.iloc[0],q.dmg.mean()-p.dmg.mean(),p.date.iloc[-1]))
mv=pd.DataFrame(mv,columns="setup frm to date r0 r1 ch s0 s1 gen chg last".split())
def ci(d,c="ch"):
    g=d.groupby("setup")[c].agg(["sum","size"]).values; w=rng.integers(0,len(g),(10000,len(g))); return [R(v) for v in np.percentile(g[w,0].sum(1)/g[w,1].sum(1),[2.5,97.5])]
f=lambda d:dict(n=len(d),setups=int(d.setup.nunique()),r0=R(d.r0.mean()),r1=R(d.r1.mean()),ch=R(d.ch.mean()),ci=ci(d),ch_vs_same_GEN_class_day=R(d.chg.mean()),ci2=ci(d,"chg"))
out["movers"]={"all":f(mv),"nonGEN":f(mv[mv.gen==0]),"GEN":f(mv[mv.gen==1]),"from_gen":f(mv[mv.frm=="gen"]),"to_gen_n":int((mv.to=="gen").sum())}
out["moves_arena"]=int((mv.date>="2026-12-02").sum()); out["moves_starting_1202"]=int((mv.date=="2026-12-02").sum()); out["move_dates"]=mv.date.value_counts().head(8).to_dict()
out["movers_before_ARENA_and_after_pre"]=None
# stayer drift from first 5+ to later? where do GEN stayers live
out["GEN_stayers_by_account"]=stay[stay.gen==1].groupby("account").setup.nunique().to_dict()
# from-Generator moves inside common era; generator signal share by date
g=a[a.gen==1].assign(sig=(a.signals>0)*1,ing=lambda z:z.account=="gen"); p=g.pivot_table(index="date",columns="ing",values=["active","sig"]); out["GEN_daily_gap_active"]={k[5:]:R(v) for k,v in (p.active[True]-p.active[False]).items()}
out["GEN_daily_gap_sig"]={k[5:]:R(v) for k,v in (p.sig[True]-p.sig[False]).items()}
out["GEN_rates"]={str(k):[len(x),x.setup.nunique(),R(x.active.mean()),R(x.sig.mean())] for k,x in g.groupby("ing")}
hal=s[s.bucket.isin(["halted","halt"])|(s.reason=="daily loss limit")][["setup","date","account"]].drop_duplicates().assign(h=1)
z=a.merge(hal,how="left",on=["setup","date","account"]); z["h"]=z.h.fillna(0); z["hs"]=((z.h==1)&(z.active==0))*1
out["halt_share"]={k:[R(x.h.mean()),R(x.hs.mean())] for k,x in z.groupby("account")}
out["halt_dates_gen"]=z[(z.account=="gen")&(z.h==1)].groupby("date").size().to_dict()
bad=z[(z.account=="gen")&(z.h==1)].date.unique()
out["gen_gap_excl_halt_dates[added]"]=R(gaps(a[~a.date.isin(bad)])[0]["gen"])
fs=s[s.account!="graveyard"].groupby(["date","account"]).ts.min().str[11:16].unstack(); out["first_signal"]=fs.to_dict("index")
json.dump(out,open(H+"/results.json","w"),indent=1); print(json.dumps(out))
