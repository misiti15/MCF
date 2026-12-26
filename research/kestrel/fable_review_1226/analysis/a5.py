import pandas as pd, numpy as np, sys, warnings
warnings.filterwarnings("ignore")
T=pd.read_parquet(sys.argv[1]); T=T[~T.dup]
sgn=np.sign(T.side.astype(float)); T["side"]=np.where(sgn>0,"long","short")
A=T[T.acct!="graveyard"]; P=A[A.date>="2026-12-02"].copy()
def pw(g,nm,eff=0.05):
    d=g.groupby("date").r.agg(["sum","count"]); nd=17
    s=d["sum"].std(); n=len(g)/nd
    # residual vs same-side arena mean
    print(f"{nm}: lots/session {n:.0f}, day sd {s:.1f}R -> sessions for t=2 at +{eff}: {(2*s/(eff*n))**2:.0f}; t=2.8: {(2.8*s/(eff*n))**2:.0f}")
pw(P,"whole arena"); pw(P[P.side=="short"],"all shorts"); pw(P[P.side=="long"],"all longs")
pw(P[P.fam.isin(["L3","RW3","RW5","RW7"])],"gap-down fade family"); pw(P[P.strategy.str.startswith("GEN")&(P.side=="short")],"GEN shorts"); pw(P[P.fam=="ULT"],"ULT"); pw(P[P.fam=="CWT14"],"CWT14")
P["tg"]=np.where(P.target.notna()&(P.target>0),"target","no target")
print(P.groupby(["side","tg"]).r.agg(["count","mean","sum"]).round(3))
# market-neutralised book: per day demean by side
g=P.groupby(["date","side"]).r.transform("mean"); P["res"]=P.r-g
# hedged pair: daily long sum + short sum
d=P.pivot_table(index="date",columns="side",values="r",aggfunc="mean")
print("daily mean R long, short; corr",round(d.long.corr(d.short),2)); 
# all-time weekly arena avg
A["wk"]=pd.to_datetime(A.date).dt.strftime("%m-%d"); 
w=A.groupby(pd.to_datetime(A.date).dt.to_period("W")).r.agg(["count","mean","sum"]).round(3); print(w)
