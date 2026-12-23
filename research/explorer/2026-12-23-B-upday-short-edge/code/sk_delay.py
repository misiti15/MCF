"""SKEPTIC: own 1-min delay test (0..10 min) for S1 and POOL1222-006, fragility of the day t, universe survivorship. No common.py / agent imports. Educational only - not financial advice."""
import os,glob,numpy as np,pandas as pd
D=os.environ["B1_PANEL"]; OUT=os.path.dirname(os.path.abspath(__file__))+"/../results"; ld=lambda k:np.load(f"{D}/{k}.npy",mmap_mode="r")
days=pd.read_csv(D+"/days.csv",dtype=str).iloc[:,0].to_numpy(str); syms=pd.read_csv(D+"/syms.csv",dtype=str,keep_default_na=False).iloc[:,0].to_numpy(str); H=np.load(os.environ["B1_TMP"]+"/sk_hits.npz")
L=pd.Timestamp("2024-11-01",tz="America/New_York");U=pd.Timestamp("2025-03-01",tz="America/New_York")
T=pd.concat([pd.DataFrame(dict(setup=k,j=H[k])) for k in("006","S1")]); j=T.j.to_numpy(); T["s"]=syms[ld("sym_codes")[j]]; T["d"]=days[ld("day")[j]]; T["t"]=[t//100*60+t%100 for t in ld("a_tod")[j].astype(int)]; T["ap"]=ld("a_atr_d_pct")[j].astype(float); T["gap"]=ld("a_gap")[j].astype(float)
def sim(x,e,u,geom,w,tier):
    stop=e+u; tg={"t05s1":.5,"t1s1":1.}.get(geom); best=e; kind=0; px=x[-1,3]
    for o,h,l,c in x:
        if h>=stop: kind,px=2,max(stop,o); break
        if tg and l<=e-tg*u: kind,px=1,e-tg*u; break
        best=min(best,l)
        if not tg and e-best>=u: stop=min(stop,best+u)
    r=(e-px-tier*((.01+e/1e4)*w+(0 if kind==1 else .01+px/1e4+.02*(kind==2))))/u; return r-(1.4e-4*e+(3e-4*e if r<=-1 else 0))/u
rows=[]
for s,g in T.groupby("s"):
    b=pd.read_parquet(f"/home/user/MCF/data/cache_hist/1Min/{s}.parquet",filters=[[("__index_level_0__","<",L)],[("__index_level_0__",">=",U)]]); ix=b.index.tz_convert("America/New_York").tz_localize(None); ds=ix.strftime("%Y-%m-%d").to_numpy(); mm=(ix.hour*60+ix.minute).to_numpy(); b=b[["open","high","low","close"]].to_numpy(float)
    for r in g.itertuples():
        k=ds==r.d; m,x=mm[k],b[k]; flat=775 if r.d in("2025-07-03","2025-11-28","2025-12-24","2026-11-27") else 955; x=x[m<flat]; m=m[m<flat]; c=x[m<r.t][-1,3]; u=.25*r.ap/100*c; w=1.4 if r.t<630 else 1.; tier=3. if abs(r.gap)>=20 or c<5 else 1.
        for geom in(("holdtr",) if r.setup=="006" else("t05s1","t1s1","holdtr")):
            o=dict(setup=r.setup,exit=geom,d=r.d,s=s,v=0)
            for lag in(0,1,2,3,4,5,10):
                q=np.searchsorted(m,r.t+lag)
                if q<len(m): o[f"L{lag}"]=sim(x[q:],x[q,0],u,geom,w,tier)
            rows.append(o)
Z=pd.DataFrame(rows); dt=pd.read_csv(D+"/spy_daytypes.csv",dtype=str).set_index("date").iloc[:,-1]; Z["up"]=Z.d.map(dt)=="up"; Lc=[c for c in Z if c[0]=="L"]
def st(r,d):
    g=pd.DataFrame(dict(r=r,d=d)).dropna().groupby("d").r.agg(["sum","size"]); mu=g["sum"].sum()/g["size"].sum(); return mu,mu/(np.sqrt(((g["sum"]-g["size"]*mu)**2).sum())/g["size"].sum()),g
out=[]
for (a,e),g in Z.groupby(["setup","exit"]):
    for cut,k in(("all",g.d>""),("up",g.up),("VALID",g.d>"2026"),("ex0407",g.d!="2025-04-07"),("exboth",~g.d.isin(["2025-04-07","2026-04-02"]))):
        out.append(dict(setup=a,exit=e,cut=cut,**{c:"%.3f (%.1f)"%st(g[c][k],g.d[k])[:2] for c in Lc}))
O=pd.DataFrame(out); O.to_csv(OUT+"/sk_delay.csv",index=False); print("avg R (day t) by entry delay in minutes after the bar close (L0 = next minute open)\n",O.to_string())
rng=np.random.default_rng(3)
P=pd.DataFrame({"d":days[ld("day")[H["S1"]]]})
for e in("t05s1","holdtr"):
    r=ld("a_r_short_"+e)[H["S1"]].astype(float); one=.25*ld("a_atr_d_pct")[H["S1"]].astype(float)/100; r=r-1.4e-4/one-np.where(r<=-1,3e-4/one,0); mu,t,g=st(r,P.d); dm=(g["sum"]/g["size"])
    sg=rng.choice([-1,1],(20000,len(g))); S=(sg*g["sum"].to_numpy()).sum(1)/g["size"].sum(); se=np.sqrt(((sg*g["sum"].to_numpy()-S[:,None]*g["size"].to_numpy())**2).sum(1))/g["size"].sum(); ts=S/se
    bi=rng.integers(0,len(g),(20000,len(g))); bb=g["sum"].to_numpy()[bi].sum(1)/g["size"].to_numpy()[bi].sum(1)
    print("S1",e,"t",round(t,2),"sign-flip p on t",(abs(ts)>=t).mean(),"on mean",(abs(S)>=mu).mean(),"day bootstrap 95%",np.percentile(bb,[2.5,97.5]).round(3),"P(<=0)",(bb<=0).mean(),"equal-day-weight mean %.3f t %.2f"%(dm.mean(),dm.mean()/dm.std()*len(dm)**.5),"green days",(dm>0).mean())
print("max same-minute entries",T.groupby(["setup","d","t"]).size().groupby(level=0).nlargest(3).to_string())
day=ld("day");sc=ld("sym_codes"); f=np.flatnonzero(np.r_[True,np.diff(ld("sd"))!=0]); q=pd.DataFrame(dict(d=days[day[f]],s=sc[f])); print("symbols by month",q.groupby(q.d.str[:7]).s.nunique().to_dict()); last=q.groupby("s").d.max(); print("symbols whose last panel day is before 2026-10:",(last<"2026-10").sum(),"of",len(last),[syms[i] for i in last.index[last<"2026-10"]][:20])
