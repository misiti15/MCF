"""Independent check of A15 T3. Educational only - not financial advice. Written from PREREG + AMENDMENTS only."""
import sys, json, os
import numpy as np, pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); X=H+"/../.."
sys.path.insert(0,X+"/2026-12-25-A-verdict-clock/t2_forecast")
import forecast
SEED=20261227
tag=pd.read_csv(H+"/../build/spy_tags.csv").set_index("date")
T=pd.read_csv(X+"/2026-12-24-A-seat-use/data/trades.csv.gz",parse_dates=["entry_time"])
def dedupe(T):
    T=T.sort_values(["setup","date","symbol","side","entry_time","account"],kind="stable")
    keep=np.ones(len(T),bool); last=None
    K=list(zip(T.setup,T.date,T.symbol,T.side)); A=T.account.values; E=T.entry_time.values.astype("datetime64[s]").astype(int)
    kept=[]
    for i,k in enumerate(K):
        if k!=last: kept=[];last=k
        if any(a!=A[i] and E[i]-e<=120 for a,e in kept): keep[i]=False
        else: kept.append((A[i],E[i]))
    return T[keep]
def sessions(D,mind=5,split=False,wins=None,unit="setup",weight=False,demean=True,minser=10,drop=()):
    D=D[~D.date.isin(drop)]
    r=D.r.clip(-wins,wins) if wins else D.r
    g=D.assign(r=r).groupby([unit,"side","date"]).r.mean().rename("v").reset_index()
    n=g.groupby([unit,"side"]).v.transform("size"); g=g[n>=mind].copy()
    ks=[unit,"side"]+([g.date>="2026-12-02"] if split else [])
    if demean: g["v"]-=g.groupby(ks).v.transform("mean")
    p=g.groupby(["date","side"]).v.agg(["mean","size"]).unstack("side")
    ok=(p["size"].fillna(0)>=minser).all(axis=1)
    return p["mean"][ok][[1,-1]], p["size"], g
def S(Y,lab):
    """Y N x k centred per side; lab (draws x N)"""
    Y=np.asarray(Y,float); Y=Y-Y.mean(0); tot=(Y**2).sum(); out=np.zeros(len(lab))
    for c in range(lab.max()+1):
        m=(lab==c).astype(float); n=m.sum(1); out+=((m@Y)**2).sum(1)/np.maximum(n,1)
    return out/tot
def test(Y,lab,draws=10000,seed=SEED):
    lab=pd.factorize(np.asarray(lab))[0]; N=len(lab); rng=np.random.default_rng(seed)
    P=rng.permuted(np.tile(lab,(draws,1)),axis=1); C=np.array([np.roll(lab,s) for s in range(1,N)])
    o=S(Y,lab[None])[0]; a=S(Y,P); b=S(Y,C); f=lambda x:(1+(x>=o-1e-12).sum())/(1+len(x)); m=a.mean()
    return dict(N=N,tags=int(lab.max()+1),raw=round(o,4),luck=round(m,4),adj=round((o-m)/(1-m),4),p_shuf=round(f(a),4),p_shift=round(f(b),4),p=round(max(f(a),f(b)),4))
if __name__=="__main__":
    D=dedupe(T); R={"trades":len(T),"removed":len(T)-len(D)}
    g=forecast.load("2026-12-24"); R["trades_load"]=int(g.trades.sum()); R["sessions"]=int(D.date.nunique())
    Y,sz,s=sessions(D); q=s.groupby("side").setup.nunique()
    R["series"]=q.to_dict(); R["dropped"]=[d for d in sz.index if d not in Y.index]
    R["median_series"]=sz.loc[Y.index].median().to_dict(); R["corr"]=round(Y.corr().iloc[0,1],3); R["sd"]=Y.std().round(3).to_dict()
    L=tag.loc[Y.index]; R["tagcounts"]=L.tag.value_counts().to_dict()
    gap=L.tag.str.split(" / ").str[0]; mv=L.tag.str.split(" / ").str[1]
    R["nine"]=test(Y,L.tag); R["gap"]=test(Y,gap); R["move"]=test(Y,mv)
    R["long_only"]=test(Y[[1]],L.tag); R["short_only"]=test(Y[[-1]],L.tag)
    def run(name,Dx=D,tg=tag.tag,**k):
        y,_,_=sessions(Dx,**k); R[name]=test(y,tg.loc[y.index])
    run("split1202",split=True); run("min20",mind=20)
    t2=tag.tag.copy(); t2["2026-12-18"]=t2["2026-12-18"].replace("gap-down","flat-open"); R["dec18"]=[tag.tag["2026-12-18"],t2["2026-12-18"]]
    run("dividend",tg=t2); run("no_half",drop=("2026-11-27","2026-12-24"))
    # clock cluster of 10-30
    c=g.sort_values("date").copy(); c["cs"]=c.groupby("setup").seated.cumsum(); c["ct"]=c.groupby("setup").trades.cumsum()
    ck=c[(c.cs>=15)&(c.ct>=30)].groupby("setup").date.min(); R["clock"]=[len(ck),int((ck=="2026-10-30").sum())]
    run("no_1030",Dx=D[~D.setup.isin(ck.index[ck=="2026-10-30"])])
    try: run("min30",mind=30)
    except Exception as e: R["min30"]=str(e)
    up=(tag.after_0950_pct>0).astype(str); run("hindsight",tg=up)
    hq=pd.Series(pd.qcut(L.after_0950_pct,9,labels=False).astype(str),index=L.index); R["V_hindsight9bins"]=test(Y,hq)
    # refutation variants [added by verifier]
    run("V_winsor2",wins=2); run("V_no_demean",demean=False); run("V_family_side",unit="family",minser=1)
    run("V_all57",minser=1); run("V_no_dedupe",Dx=T)
    run("V_no_graveyard",Dx=D[D.account!="graveyard"])
    run("V_from1028",drop=tuple(d for d in D.date.unique() if d<"2026-10-28"))
    # one combined vector: long minus short, long plus short
    R["V_long_minus_short"]=test((Y[1]-Y[-1]).to_frame(),L.tag); R["V_long_plus_short"]=test((Y[1]+Y[-1]).to_frame(),L.tag)
    lo=[(d,test(Y.drop(d),L.tag.drop(d),2000)) for d in Y.index]; ps=[x["p"] for _,x in lo]
    R["V_leave_one_date"]={"min_p":min(ps),"date":lo[int(np.argmin(ps))][0],"max_adj":max(x["adj"] for _,x in lo)}
    Y.to_csv(H+"/sessions.csv")
    json.dump(R,open(H+"/results.json","w"),indent=1,default=str)
    for k,v in R.items(): print(k,v)
