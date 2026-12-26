import pandas as pd, numpy as np, sys
pd.set_option("display.width",250); pd.set_option("display.max_rows",200)
T=pd.read_parquet(sys.argv[1])
print("dups",T.dup.sum()); 
sgn=np.sign(T.side.astype(float)); T["side"]=np.where(sgn>0,"long","short")
print(T.side.value_counts().to_dict())
T["gross"]=sgn*(T.exit-T.entry)/(T.entry-T.stop).abs()
T["cost"]=T.gross-T.r
T["era"]=np.where(T.date>="2026-12-02","post","pre")
T["live"]=T.acct!="graveyard"
def st(g):
    d=g.groupby("date").r.sum(); n=len(g); tot=g.r.sum()
    best=d.max() if len(d) else 0
    dm=g.groupby("date").r.mean()
    t=dm.mean()/(dm.std(ddof=1)/np.sqrt(len(dm))) if len(dm)>2 else np.nan
    nb=g[g.date!=d.idxmax()] if len(d)>1 else g
    return pd.Series(dict(n=n,days=len(d),totR=round(tot,1),avg=round(tot/n,3),gross=round(g.gross.mean(),3),cost=round(g.cost.mean(),3),win=round((g.r>0).mean(),3),wo_best=round(nb.r.mean(),3),best_share=round(best/tot,2) if tot>0 else np.nan,day_t=round(t,2)))
print("\n== all, dedup, by era x graveyard"); print(T[~T.dup].groupby(["era","live"]).apply(st))
A=T[(~T.dup)&T.live]
print("\n== arena (non-GY) by era x side"); print(A.groupby(["era","side"]).apply(st))
print("\n== arena by era x acct"); print(A.groupby(["era","acct"]).apply(st))
P=A[A.era=="post"]
print("\n== post-ARENA arena by family"); print(P.groupby("fam").apply(st).sort_values("totR"))
print("\n== post by family x side"); print(P.groupby(["fam","side"]).apply(st).sort_values("totR").head(25))
P=P.copy(); P["tod"]=pd.cut(P.hm,[0,600,630,660,720,780,840,900,960],labels=["<10:00","10:00","10:30","11:00","12:00","13:00","14:00","15:00"],right=False)
print("\n== post by entry time"); print(P.groupby("tod").apply(st))
print("\n== post by side x tod"); print(P.groupby(["side","tod"]).apply(st))
print("\n== post by exit reason"); print(P.groupby("exit_reason").apply(st).sort_values("n",ascending=False).head(15))
P["holdb"]=pd.cut(P.hold,[0,5,15,30,60,120,240,500])
print("\n== post by hold"); print(P.groupby("holdb").apply(st))
P["costb"]=pd.cut(P.cost,[-5,0.03,0.06,0.1,0.15,0.25,0.5,20])
print("\n== post by cost R bucket"); print(P.groupby("costb").apply(st))
P["px"]=pd.cut(P.entry,[0,5,10,20,50,100,300,1e5])
print("\n== post by price"); print(P.groupby("px").apply(st))
P["stoppct"]=pd.cut((P.entry-P.stop).abs()/P.entry*100,[0,0.3,0.5,0.8,1.2,2,4,100])
print("\n== post by stop distance %"); print(P.groupby("stoppct").apply(st))
print("\n== post by week"); P["wk"]=pd.to_datetime(P.date).dt.strftime("%G-%V"); print(P.groupby("wk").apply(st))
