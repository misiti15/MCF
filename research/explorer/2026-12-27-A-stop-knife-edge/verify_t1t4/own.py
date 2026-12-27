"""Verifier's own T1 + T4 numbers (written before reading census.py / noise.py). usage: own.py <data> <vtmp> [mine]. Educational only - not financial advice."""
import sys,json,numpy as np,pandas as pd
D,T=sys.argv[1:3]; mine=len(sys.argv)>3; o={}
K=["account","date","setup"]
q=pd.read_parquet(T+"/vpolls.parquet").sort_values(["account","date","t"],kind="stable").reset_index(drop=True); q["i"]=q.groupby(["account","date"]).cumcount()
assert not q.duplicated(["account","date","t"]).any()
p=pd.read_parquet(T+"/vpaths.parquet")
if not mine: p=p.drop(columns=["open","closed"]).merge(pd.read_parquet(D+"/paths.parquet")[K+["t","open","closed"]],on=K+["t"])
s=pd.read_parquet(D+"/signals.parquet").rename(columns={"day":"date","strategy":"setup"}); x=pd.read_parquet(D+"/trades.parquet").rename(columns={"strategy":"setup"})
s["ts"]=pd.to_datetime(s.ts,utc=True,format="ISO8601"); s["t"]=s.ts.dt.floor("s").astype(q.t.dtype); s=s.merge(q[["account","date","t","i"]],on=["account","date","t"],how="left"); o["signals_without_poll"]=int(s.i.isna().sum())
no=("burst brake","not shortable","split-tape","position mismatch","missed","same setup","shorts disabled","halted","price below minimum","daily loss limit","scaled loss limit","shock-v","before")
s["reach"]=~s.reason.fillna("").str.startswith(no); s["ref"]=s.reason.fillna("").str.startswith("setup daily loss limit")
U=x.groupby(K).agg(R=("r_lr8","sum"),n=("r_lr8","size")).reset_index(); o["setup_days"]=len(U); o["trades"]=int(U.n.sum()); o["setups"]=U.setup.nunique()
rf=s[s.ref].sort_values("ts").groupby(K).agg(fi=("i","first"),fr=("reason","first"),ft=("t","first")).reset_index(); o["refusal_days"]=len(rf); o["refusal_without_trade"]=len(rf.merge(U,on=K,how="left").query("n!=n"))
# dense grid: every setup-day x every poll of its account-day, absent = 0
W=U[K].merge(q[["account","date","t","i","et","lms"]],on=["account","date"]).merge(p.drop(columns="unmarked"),on=K+["t"],how="left"); W[["closed","open","nlots","lots"]]=W[["closed","open","nlots","lots"]].fillna(0)
ah=(W.account!="gen")&(W.date>"2026-12-02"); W["ah"]=ah; W["V"]=W.closed+np.where(ah,W.open,0); W["M"]=W[["V","closed"]].min(axis=1)
W=W.sort_values(K+["i"]).reset_index(drop=True); g=W.groupby(K)
U=U.merge(g.agg(low=("V","min"),lowM=("M","min")).reset_index(),on=K).merge(rf,on=K,how="left"); U["ref"]=U.fi.notna(); U["ah"]=(U.account!="gen")&(U.date>"2026-12-02")
def first(m,n): return W[m].groupby(K).agg(**{n:("i","first"),n+"_t":("t","first"),n+"_closed":("closed","first"),n+"_V":("V","first"),n+"_n":("nlots","first")}).reset_index()
R=s[s.reach][["account","date","i"]].drop_duplicates().assign(chk=True); W=W.merge(R,on=["account","date","i"],how="left"); W["chk"]=W.chk.eq(True)
for m,n in [(W.V<=-2,"x"),(((W.V<=-2)&W.chk)|(W.closed<=-2),"e"),((W.closed<=-2),"cl")]: U=U.merge(first(m,n),on=K,how="left")
def share(m,B=U):
    y=m.astype(float); a=pd.DataFrame({"d":B.date,"y":y}).groupby("d").y.agg(["sum","size"]); G=len(a); r=a["sum"].sum()/a["size"].sum()
    se=np.sqrt(G/(G-1)*((a["sum"]-r*a["size"])**2).sum())/a["size"].sum(); from scipy.stats import t as tt; h=tt.ppf(.975,G-1)*se
    return [int(y.sum()),len(B),round(100*r,1),round(100*(r-h),1),round(100*(r+h),1)]
C=U.low<=-2; lat=C&~U.ref
o["T1"]={"within.5":share((U.low>-2.5)&(U.low<=-1.5)),"near":share((U.low>-2)&(U.low<=-1.5)),"just":share((U.low>-2.5)&(U.low<=-2)),"within.25":share((U.low>-2.25)&(U.low<=-1.75)),"cross":share(C),"ref":share(U.ref),"latent":share(lat),
 "latent_latched":int((lat&U.e.notna()).sum()),"latent_never":int((lat&U.e.isna()).sum()),"AH":[share(((U.low>-2.5)&(U.low<=-1.5))[U.ah],U[U.ah]),int((C&U.ah).sum()),int((lat&U.ah).sum())],
 "rec>-2":share(U.R[C]>-2,U[C]),"rec>0":share(U.R[C]>0,U[C]),"either":[int((U.lowM<=-2).sum()),int(((U.lowM>-2)&(U.lowM<=-1.5)).sum()),int(((U.lowM<=-2)&(U.lowM>-2.5)).sum()),int(((U.lowM<=-2)&~U.ref).sum())],
 "exact_boundary":int(U.low.isin([-2,-1.5,-2.5]).sum()),"never_below0":int((U.low>=0).sum()),
 "final<=-2_low>-2":int(((U.R<=-2)&~C).sum())}
co=U.x_closed<=-2; o["T1"]["first_touch"]={"closed":[int((C&co).sum()),int((C&co&(U.R>-2)).sum()),int((C&co&(U.R>0)).sum())],"open":[int((C&~co).sum()),int((C&~co&(U.R>-2)).sum()),int((C&~co&(U.R>0)).sum())]}
o["T1"]["closed_first_gen_or_1202"]=int((C&co&~U.ah).sum())
b=[(-np.inf,-4)]+[(-4+.25*k,-3.75+.25*k) for k in range(16)]; o["T1"]["bands"]={f"({a},{z}]":[int(((U.low>a)&(U.low<=z)).sum()),int(((U.low>a)&(U.low<=z)&U.ref).sum())] for a,z in b}
gen=U.setup.str.startswith("GEN"); w5=(U.low>-2.5)&(U.low<=-1.5); o["T1"]["gen"]=[[int((w5&m).sum()),int(m.sum()),round(100*C[m].mean(),1)] for m in (gen,~gen)]
A=U.groupby("setup").n.mean().reindex(U.setup).values; o["T1"]["busy"]=[[int((w5&m).sum()),int(m.sum()),round(100*C[m].mean(),1)] for m in ((A<=3),(A>3)&(A<=6),(A>6)&(A<=10),A>10)]
et=U.x_t.dt.tz_convert("America/New_York"); h=et.dt.hour+et.dt.minute/60; o["T1"]["touch_h"]=[int((h<11).sum()),int(((h>=11)&(h<13)).sum()),int(((h>=13)&(h<15)).sum()),int((h>=15).sum()),str((h[C]).median())]
xs=s[s.status=="submitted"].merge(U[K+["x","e"]],on=K); o["T1"]["trades_after_touch"]=[int((xs.i>xs.x).sum()),int((xs.i>=xs.x).sum()),len(xs[xs.i>xs.x].drop_duplicates(K)),len(xs[xs.i>=xs.x].drop_duplicates(K)),"after latch poll",int((xs.i>xs.e).sum()),int((xs.i>=xs.e).sum())]
nv=xs[(xs.i>xs.x)&xs.e.isna()]; o["T1"]["never_latched_trading"]=len(nv.drop_duplicates(K))
nm=U[(U.low>-2)&(U.low<=-1.5)]; k=nm.setup.value_counts(); o["T1"]["repeat"]=[len(k),int((k>1).sum()),int(k[k>1].sum()),int(k.max())]
z=(U.ft-U.x_t).dt.total_seconds()/60; z=z[U.ref&C]; o["T1"]["touch_to_refusal_min"]=[len(z),z.median(),z.quantile(.9),z.max(),int((z==0).sum())]
# ---- T4
W["dV"]=W.groupby(K).V.shift(-1)-W.V; W["gap"]=(W.groupby(K).t.shift(-1)-W.t).dt.total_seconds()
W=W.merge(U[K+["e"]],on=K)
gg=W.groupby(K); nx=lambda c: gg[c].shift(-1)
W["same"]=(nx("lots")==W.lots)&((nx("closed")-W.closed).abs()<1e-9)
N=W[W.ah&(W.gap<=90)&W.V.between(-2.5,-1.5)&W.dV.notna()]
def ds(d): d=d.abs(); return [len(d),round(d.median(),3),round(d.quantile(.9),3),round(d.quantile(.95),3)]+[round(100*(d>c).mean(),1) for c in (.1,.25,.5)]
sm=N[N.same]; pre=sm.e.isna()|(sm.i<sm.e)
o["T4"]={"same":ds(sm.dV),"setup_days":len(sm.drop_duplicates(K)),"rest":ds(N[~N.same].dV),"all":ds(N.dV),"prelatch":ds(sm[pre].dV),"open>=1":ds(sm[sm.nlots>0].dV),"open>=1_prelatch":ds(sm[pre&(sm.nlots>0)].dV),"zero_share":round(100*(sm.nlots==0).mean(),1),
 "lots":{str(a):ds(sm[(sm.nlots>=a)&(sm.nlots<=b)].dV) for a,b in ((0,0),(1,1),(2,2),(3,3),(4,5),(6,10),(11,999))}}
w=1/sm.groupby(K).dV.transform("size"); o["T4"]["eqwt"]=[round(100*(w*(sm.dV.abs()>c)).sum()/w.sum(),1) for c in (.1,.25,.5)]
for nme,sel in (("AH",U.ah),("all",U.ah|True)): o["T4"][nme]=[int((C&sel).sum()),int((U.e.notna()&sel).sum()),int((U.e.notna()&~C&sel).sum()),int((C&U.e.isna()&sel).sum()),int((U.ref&sel).sum())]
qk=q[["account","date","i","t"]]; c=U[C&U.ah]; chkp=R.merge(qk,on=["account","date","i"]).sort_values("i"); m=c[K+["x","x_t"]].merge(chkp[["account","date","i","t"]],on=["account","date"]); m=m[m.i>=m.x].groupby(K).first().reset_index(); dt=(m.t-m.x_t).dt.total_seconds()
mv=m.merge(W[K+["i","V"]],on=K+["i"]); o["T4"]["to_check"]=[len(c)-len(m),dt.median(),dt.quantile(.75),dt.quantile(.9),dt.max(),round(100*(dt==0).mean(),1),float((m.i-m.x).median()),int((mv.V>-2).sum())]
r=c[c.ref]; dt=(r.ft-r.x_t).dt.total_seconds(); o["T4"]["to_refusal"]=[len(r),dt.median(),dt.quantile(.9),dt.max(),float((r.fi-r.x).median())]
o["T4"]["polls_with_check"]=round(100*len(R)/len(q),1)
q["gap"]=(q.groupby(["account","date"]).t.shift(-1)-q.t).dt.total_seconds(); gp=q.gap.dropna(); o["T4"]["gaps"]=[gp.median(),gp.quantile(.95),gp.max(),round(100*(gp>90).mean(),1),int((gp>180).sum()),round(100*(gp>180).mean(),1),"stale",int(q.stale.sum()),"unmarked",int(p.unmarked.sum())]
F=U[U.ref]; opn=F.fr.str.contains("open"); os_=-2-F.e_V; o["T4"]["over"]={n:[int(m.sum()),round(os_[m].median(),3),round(os_[m].quantile(.9),3),round(os_[m].max(),2)]+[round(100*(os_[m].abs()<=c).mean(),1) for c in (.1,.25,.5)]+[int((os_[m]<0).sum())] for n,m in (("open",opn),("closed",~opn),("all",opn|True))}
o["T4"]["fires_AH_lots>=6"]=[int((F.ah&(F.e_n>=6)).sum()),int((F.ah&F.e_n.between(6,10)).sum()),int((F.ah&(F.e_n>10)).sum()),int(F.ah.sum())]
J=q[(q.lms==0)&(q.i>0)].groupby(["account","date"]).agg(n=("i","size"),hi=("i","first"),ht=("t","first")).reset_index(); o["T4"]["handover"]=[len(J),J.n.max(),str(J.ht.dt.tz_convert("America/New_York").dt.strftime("%H:%M").min()),str(J.ht.dt.tz_convert("America/New_York").dt.strftime("%H:%M").max())]
f=F.merge(J,on=["account","date"]); o["T4"]["handover_fires"]=[len(f),int((f.e<f.hi).sum()),int((f.e==f.hi).sum()),int(((f.t if 0 else f.e_t)>f.ht).sum())]
y=U[U.ah&U.e.notna()&~(U.cl<=U.e)].merge(J,on=["account","date"]); y=y[(y.e<y.hi)&~(y.fi<y.hi)]; o["T4"]["silent_open_latches_at_handover"]=len(y)
yy=y.merge(W[K+["i","V"]],left_on=K+["hi"],right_on=K+["i"]); o["T4"]["recovered_at_handover"]=int((yy.V>-2).sum()); zz=xs.merge(y[K+["hi"]],on=K); o["T4"]["entries_after"]=int((zz.i>=zz.hi).sum())
al=s[(s.status=="submitted")|s.ref].merge(U[K+["e"]],on=K); al["pred"]=al.i>=al.e; o["replica"]=[int((al.pred==al.ref).sum()),len(al),int((F.e==F.fi).sum()),len(F)]
json.dump(o,open("own_minepath.json" if mine else "own.json","w"),indent=1,default=lambda v:v.item() if hasattr(v,"item") else str(v))
if not mine: U.to_pickle(T+"/U.pkl")
print(json.dumps(o,default=lambda v:v.item() if hasattr(v,"item") else str(v)).replace('"T4"','\n"T4"').replace("], ","],\n"))
