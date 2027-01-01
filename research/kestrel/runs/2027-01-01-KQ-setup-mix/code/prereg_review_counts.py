# R-free feasibility check for the KQ-16 pre-registration review. Reads NO R column.
import sys, numpy as np, pandas as pd
S=sys.argv[1]
cols=["acct","strategy","symbol","side","side_lbl","date","hm","dup","graveyard","arena_era","stop_pct","spread_frac","tide3"]
T=pd.read_parquet(S+"/out/lots.parquet",columns=cols); U=T[~T.dup].copy()
U["date"]=U["date"].astype(str)
print(U.acct.unique(), U.arena_era.unique(), U.side_lbl.unique(), U.tide3.unique())
A=U[U.graveyard==0]
def tb(h): return np.where(h<630,"a",np.where(h<750,"b","c"))
A=A.assign(tb=tb(A.hm.values))
def stats(df,flag,name,grp="strategy"):
    d=df[flag.notna()].copy(); d["f"]=flag[flag.notna()].astype(int)
    tot=d.f.var(ddof=0); gm=d.groupby(grp).f.transform("mean"); V=1-((gm-d.f.mean())**2).mean()/tot
    g=d.groupby(grp).f.agg(["sum","count"]); g["nB"]=g["count"]-g["sum"]
    ok=g[(g["sum"]>=10)&(g.nB>=10)].index; ov=g[(g["sum"]>=1)&(g.nB>=1)].index
    k=d[d[grp].isin(ok)]
    print(f"{name}: lots A {int(d.f.sum())} B {int((1-d.f).sum())} sessions {d.date.nunique()} groups {len(g)} overlap {len(ov)} (lots {d[grp].isin(ov).mean():.2f}) ge10 {len(ok)} lots-share {len(k)/len(d):.2f} sess {k.date.nunique()} V {V:.3f}")
    return d
pub=lambda d:d[(d.date<="2026-11-19")]
# C1
sh=A[A.side_lbl.astype(str).str.lower().str.startswith("s")]; p=pub(sh); q1,q2=p.stop_pct.quantile([1/3,2/3]); print("C1 bp",q1,q2,len(p))
def f3(x,q1,q2,hiA): 
    f=pd.Series(np.nan,index=x.index); f[x<=q1]=0 if hiA else 1; f[x>q2]=1 if hiA else 0; return f
for nm,d in [("PUB",p),("LATER",sh[sh.date>"2026-11-19"]),("FULL",sh)]:
    stats(d,f3(d.stop_pct,q1,q2,True),"C1 "+nm); d2=d.assign(cell=d.strategy+"|"+tb(d.hm.values)); stats(d2,f3(d2.stop_pct,q1,q2,True),"C1 L3 "+nm,"cell")
# C3
q=A[A.spread_frac.notna()]; p3=pub(q); s1,s2=p3.spread_frac.quantile([1/3,2/3]); print("C3 bp",s1,s2,len(p3))
for nm,d in [("PUB",p3),("LATER",q[q.date>"2026-11-19"]),("FULL",q)]:
    stats(d,f3(d.spread_frac,s1,s2,False),"C3 "+nm)
print("spearman stop_pct vs spread_frac: arena PUB all", p3.stop_pct.corr(p3.spread_frac,method="spearman"), " shorts", p.stop_pct.corr(p.spread_frac,method="spearman"))
pp=p[p.spread_frac.notna()]; a=f3(pp.stop_pct,q1,q2,True); b=f3(pp.spread_frac,s1,s2,False)
print("C1 x C3 flags on PUB shorts:\n",pd.crosstab(a.fillna(-1),b.fillna(-1)))
# C2
core=["L3-gap-slope-fromopen-FD","RW3-gapdn-rsi5pop-flowsell-short-FD","RW5-heat30-flowsell-rsi5pop-gapdn-short-FD"]
print("primary acct key candidates", [x for x in U.acct.unique()])
c=A[A.strategy.isin(core)]; print(c.groupby("acct").size())
for key in c.acct.unique():
    cp=pub(c[c.acct==key]); 
    if len(cp)==530:
        f=pd.Series((cp.hm<780).astype(float),index=cp.index); stats(cp,f,"C2 PUB"); print(cp.assign(a=(cp.hm<780)).groupby(["strategy","a"]).size())
        cs=cp.assign(cell=cp.strategy+"|"+cp.date); stats(cs,f,"C2 L3","cell")
        g=cs.assign(a=(cs.hm<780).astype(int)).groupby("cell").a.agg(["sum","count"]); print("setup-sessions",len(g),"A-only",((g["sum"]==g["count"])).sum(),"B-only",(g["sum"]==0).sum(),"both",((g["sum"]>0)&(g["sum"]<g["count"])).sum())
# C4
w=A[(A.date>="2026-12-02")&(A.date<="2026-12-24")]
isS=w.side_lbl.astype(str).str.lower().str.startswith("s")
f=pd.Series(np.nan,index=w.index); t=w.tide3.astype(str)
f[(isS&(t=="down"))|(~isS&(t=="up"))]=1; f[(isS&(t=="up"))|(~isS&(t=="down"))]=0
d=stats(w,f,"C4 ARENA-PUB"); print(d.groupby(["tide3"]).date.nunique())
# C5
w=A[A.date<="2026-12-24"]; f=pd.Series((w.date>="2026-12-02").astype(float),index=w.index); stats(w,f,"C5")
