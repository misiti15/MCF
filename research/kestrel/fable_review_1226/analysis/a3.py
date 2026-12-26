import pandas as pd, numpy as np, sys, warnings
warnings.filterwarnings("ignore")
pd.set_option("display.width",250); pd.set_option("display.max_rows",200); pd.set_option("display.max_columns",30); pd.set_option("display.max_colwidth",70)
T=pd.read_parquet(sys.argv[1]); T=T[~T.dup]
sgn=np.sign(T.side.astype(float)); T["side"]=np.where(sgn>0,"long","short")
T["gross"]=sgn*(T.exit-T.entry)/(T.entry-T.stop).abs(); T["cost"]=T.gross-T.r
T["era"]=np.where(T.date>="2026-12-02","post","pre"); A=T[T.acct!="graveyard"]; P=A[A.era=="post"]
def st(g):
    d=g.groupby("date").r.sum(); n=len(g); tot=g.r.sum()
    dm=g.groupby("date").r.mean(); t=dm.mean()/(dm.std(ddof=1)/np.sqrt(len(dm))) if len(dm)>2 else np.nan
    ds=d.sort_values(ascending=False)
    wo1=(tot-ds.iloc[0])/(n-(g.date==ds.index[0]).sum()) if len(ds)>1 else np.nan
    wo2=(tot-ds.iloc[:2].sum())/(n-g.date.isin(ds.index[:2]).sum()) if len(ds)>2 else np.nan
    return pd.Series(dict(n=n,days=len(d),totR=round(tot,1),avg=round(tot/n,3),gross=round(g.gross.mean(),3),wo_best=round(wo1,3),wo_top2=round(wo2,3),best_share=round(ds.iloc[0]/tot,2) if tot>0 else np.nan,day_t=round(t,2),green=round((d>0).mean(),2)))
P["isgen"]=P.strategy.str.startswith("GEN")
print("post GEN vs hand x side"); print(P.groupby(["isgen","side"]).apply(st))
fade=P[P.fam.isin(["L3","RW3","RW5","RW7"])]
print("\ngap-down short fade families post"); print(st(fade)); print("rest"); print(st(P[~P.fam.isin(["L3","RW3","RW5","RW7"])]))
print("\nall-time (arena accts) for protected core"); 
for s in ["L3-gap-slope-fromopen-FD"]:
    pass
core=A[A.strategy.str.contains("L3-gap-slope-fromopen-FD|RW3|RW5")]
print(core.groupby(["strategy","era"]).apply(st).query("n>=40"))
# since 11-20
c2=A[A.fam.isin(["L3","RW3","RW5","RW7"])]
c2["per"]=np.where(c2.date<="2026-11-19","10-06..11-19",np.where(c2.date<"2026-12-02","11-20..12-01","12-02..12-24"))
print(c2.groupby("per").apply(st))
# daily long vs short
d=P.pivot_table(index="date",columns="side",values="r",aggfunc="sum"); n=P.pivot_table(index="date",columns="side",values="r",aggfunc="count")
print("\npost daily long R vs short R corr",round(d.long.corr(d.short),2)); print(pd.concat([d.round(1),n],axis=1).T)
dA=A.pivot_table(index="date",columns="side",values="r",aggfunc="sum").fillna(0); print("all arena corr",round(dA.long.corr(dA.short),2), "n days",len(dA))
# payoff
w=P[P.r>0]; l=P[P.r<=0]
print("\npost payoff: win rate",round(len(w)/len(P),3),"avg win",round(w.r.mean(),3),"avg loss",round(l.r.mean(),3),"share >=+1R",round((P.r>=1).mean(),3),"share<=-1R",round((P.r<=-1).mean(),3), "R from lots >=+2R",round(P[P.r>=2].r.sum(),1),"n",(P.r>=2).sum())
print("exit mix",P.exit_reason.value_counts(normalize=True).round(3).to_dict())
print("has target share",round((P.target.notna()&(P.target>0)).mean(),3))
tg=P[P.target.notna()&(P.target>0)]; tg["tgtR"]=(tg.target-tg.entry).abs()/(tg.entry-tg.stop).abs()
print("target distance R quantiles",tg.tgtR.quantile([.1,.25,.5,.75,.9]).round(2).to_dict())
tg["tb"]=pd.cut(tg.tgtR,[0,0.5,0.8,1.2,2,5,100]); print(tg.groupby("tb").apply(st))
print("no target"); print(st(P[~(P.target.notna()&(P.target>0))]))
# never worked proxy not available (no MFE). 
# setups & churn
seat=A.groupby("strategy").date.agg(["min","max","nunique","count"])
print("\nsetups ever traded arena",len(seat),"post",P.strategy.nunique(),"first traded on/after 12-02:",(seat["min"]>="2026-12-02").sum(), "median traded days all-time",seat["nunique"].median())
print("post-ARENA: share of lots from setups first seen after 12-02:",round(P.strategy.map(seat["min"]>="2026-12-02").mean(),3))
new=P[P.strategy.map(seat["min"]>="2026-12-02")]; old=P[~P.strategy.map(seat["min"]>="2026-12-02")]
print("new setups post"); print(st(new)); print("old setups post"); print(st(old))
# top lots concentration by symbol type? leveraged ETFs
print("\npost top symbols by lots"); print(P.groupby("symbol").apply(st).sort_values("n",ascending=False).head(12))
# graveyard post
G=T[(T.acct=="graveyard")]; print("\nGraveyard all",st(G).to_dict())
# Testing H since ARENA
H=P[P.acct=="primary"]; print("\nTesting H post by setup"); print(H.groupby("strategy").apply(st).sort_values("totR").head(12)); print(H.groupby("side").apply(st))
