import pandas as pd, numpy as np, sys, warnings
warnings.filterwarnings("ignore")
pd.set_option("display.width",250); pd.set_option("display.max_rows",200)
T=pd.read_parquet(sys.argv[1]); T=T[~T.dup]
sgn=np.sign(T.side.astype(float)); T["side"]=np.where(sgn>0,"long","short")
T["gross"]=sgn*(T.exit-T.entry)/(T.entry-T.stop).abs(); T["cost"]=T.gross-T.r
T["era"]=np.where(T.date>="2026-12-02","post","pre"); A=T[T.acct!="graveyard"]; P=A[A.era=="post"]
for nm,g in [("all live incl GY",T),("arena pre",A[A.era=="pre"]),("arena post",P),("GY post",T[(T.acct=="graveyard")&(T.era=="post")])]:
    print(nm, "n",len(g),"avg",round(g.r.mean(),3),"gross",round(g.gross.mean(),3),"cost",round(g.cost.mean(),3),"journalR",round(g.r_multiple.mean(),3),"sd",round(g.r.std(),3),"med cost",round(g.cost.median(),3))
print("post side gross/cost"); print(P.groupby("side")[["r","gross","cost"]].mean().round(3))
# SPY-ish day direction proxy: none; skip
# per-setup stats post
def setup_tab(g):
    d=g.groupby("date").r.agg(["sum","count"])
    return pd.Series(dict(n=len(g),days=len(d),avg=g.r.mean(),sd=g.r.std(),tot=g.r.sum(),day_sd=d["sum"].std(),tpd=len(g)/len(d)))
for nm,g in [("post",P),("all arena",A)]:
    s=g.groupby("strategy").apply(setup_tab); 
    print("\n",nm,"setups",len(s),"with>=30 trades",(s.n>=30).sum(),">=30 & >=15 days",((s.n>=30)&(s.days>=15)).sum())
    s2=s[s.n>=30]
    print(" median trades",s2.n.median(),"median active days",s2.days.median(),"median trades/active day",round(s2.tpd.median(),2),"median per-trade sd",round(s2.sd.median(),3),"median day sd",round(s2.day_sd.median(),3))
    print(" share avg>0:",round((s2.avg>0).mean(),3)," weighted mean",round(g.r.mean(),3))
    # heterogeneity: observed var of setup avg vs expected sampling var (day-cluster)
    def se(gg):
        dm=gg.groupby("date").r.sum(); n=len(gg); return np.sqrt(len(dm))*dm.std()/n if len(dm)>2 else np.nan
    sevals=g.groupby("strategy").apply(se).reindex(s2.index)
    ok=sevals.notna()&(sevals>0)
    z=((s2.avg-g.r.mean())/sevals)[ok]
    print(" z of setup avg vs pool mean: sd",round(z.std(),2),"(1.0 = pure noise); share |z|>2:",round((z.abs()>2).mean(),3),"n",len(z), " z>2:",(z>2).sum()," z<-2:",(z<-2).sum())
    tau2=max(0,np.average((s2.avg[ok]-g.r.mean())**2,weights=1/sevals[ok]**2)-1/np.mean(1/sevals[ok]**2)*0+0) 
    # DerSimonian-Laird
    w=1/sevals[ok]**2; mu=np.sum(w*s2.avg[ok])/w.sum(); Q=np.sum(w*(s2.avg[ok]-mu)**2); k=ok.sum(); C=w.sum()-np.sum(w**2)/w.sum(); tau2=max(0,(Q-(k-1))/C)
    print(" DL random effects: mu",round(mu,3),"Q",round(Q,1),"df",k-1,"tau (true between-setup sd of avg R)",round(np.sqrt(tau2),3))
# split-half persistence: odd/even sessions
for nm,g in [("post",P),("all arena",A),("pre",A[A.era=="pre"])]:
    ds=sorted(g.date.unique()); odd=set(ds[::2])
    a=g[g.date.isin(odd)].groupby("strategy").r.agg(["mean","count"]); b=g[~g.date.isin(odd)].groupby("strategy").r.agg(["mean","count"])
    j=a.join(b,lsuffix="a",rsuffix="b",how="inner"); j=j[(j.counta>=15)&(j.countb>=15)]
    print(nm,"split-half (odd/even sessions) setups",len(j),"pearson",round(j.meana.corr(j.meanb),3),"spearman",round(j.meana.corr(j.meanb,method="spearman"),3))
    # first half -> second half
    h=ds[len(ds)//2]; a=g[g.date<h].groupby("strategy").r.agg(["mean","count"]); b=g[g.date>=h].groupby("strategy").r.agg(["mean","count"])
    j=a.join(b,lsuffix="a",rsuffix="b",how="inner"); j=j[(j.counta>=15)&(j.countb>=15)]
    top=j[j.meana>0]
    print("   first->second half setups",len(j),"spearman",round(j.meana.corr(j.meanb,method="spearman"),3),"| first-half winners",len(top),"their 2nd-half avg (trade-wtd)",round((top.meanb*top.countb).sum()/top.countb.sum(),3) if len(top) else None,"losers' 2nd half",round((j[j.meana<=0].meanb*j[j.meana<=0].countb).sum()/j[j.meana<=0].countb.sum(),3))
# power
print("\nPOWER: sessions for +0.05R/trade setup to reach day-clustered t=2 (80% power needs t~2.8)")
s=P.groupby("strategy").apply(setup_tab); s=s[s.n>=20]
nd=P.date.nunique()
s["act_rate"]=s.days/nd
for q in [0.25,0.5,0.75,0.9]:
    tpd=s.tpd.quantile(q); dsd=s.day_sd.quantile(q); ar=s.act_rate.quantile(q); sd=s.sd.quantile(q)
    print(f" q{q}: trades/active day {tpd:.1f}, day-sum sd {dsd:.2f}R, active-day rate {ar:.2f}, per-trade sd {sd:.2f}")
med=s.median()
for eff in [0.05,0.10,0.20]:
    for label,tpd,dsd,ar in [("median setup",med.tpd,med.day_sd,med.act_rate),("busy (q90 trades)",s.tpd.quantile(.9),s.day_sd.quantile(.9),s.act_rate.quantile(.9))]:
        mu_day=eff*tpd
        for t in [2.0,2.8]:
            days=(t*dsd/mu_day)**2
            print(f"  effect {eff} {label}: active days for t={t}: {days:.0f}  -> sessions {days/ar:.0f}")
# book-level: whole arena day sd
d=P.groupby("date").r.agg(["sum","count"]); print("\narena post day sum sd",round(d["sum"].std(),1),"mean trades/day",round(d["count"].mean()),"-> arena-wide +0.05R/lot detectable (t=2) in days:",round((2*d["sum"].std()/(0.05*d["count"].mean()))**2,1))
print(d.round(1).T)
