import pandas as pd, numpy as np, sys, warnings
warnings.filterwarnings("ignore")
T=pd.read_parquet(sys.argv[1]); T=T[~T.dup]
sgn=np.sign(T.side.astype(float)); T["side"]=np.where(sgn>0,"long","short")
A=T[T.acct!="graveyard"]
for nm,P in [("post",A[A.date>="2026-12-02"]),("all",A)]:
    P=P.copy()
    g=P.groupby(["date","side"]).r.agg(["sum","count"]).rename(columns={"sum":"S","count":"N"})
    P=P.join(g,on=["date","side"])
    s=P.groupby(["strategy","date","side"]).r.agg(["sum","count"]).reset_index().merge(g.reset_index(),on=["date","side"])
    s["ctrl"]=(s.S-s["sum"])/(s.N-s["count"]).replace(0,np.nan)   # leave-one-setup-out same-side mean R that day
    s["resid"]=s["sum"]-s["count"]*s.ctrl
    k=s.groupby("strategy").agg(days=("date","nunique"),raw=("sum","std"),res=("resid","std"))
    k=k[k.days>=8]
    print(nm,"setups",len(k),"median raw day sd",round(k.raw.median(),2),"median residual day sd",round(k.res.median(),2),"median variance ratio",round(((k.res/k.raw)**2).median(),2))
    u=P.groupby(["date","symbol","side"]).size()
    print("  lots",len(P),"unique symbol-side-days",len(u),"ratio",round(len(P)/len(u),2))
    # same-side day factor share of lot variance
    print("  share of lot-R variance explained by date x side mean:",round(1-((P.r-P.S/P.N)**2).sum()/((P.r-P.r.mean())**2).sum(),3))
    # book-level: variance of daily total explained by net side count * side mean?
