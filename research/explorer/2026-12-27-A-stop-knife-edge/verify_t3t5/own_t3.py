"""A16 verify T3: own build of B2/B3 from PREREG + AMENDMENTS, trades.parquet and verify_t2's own day table (not t2_sim's).
Written before reading t3_record/record.py. Educational only - not financial advice.
usage: own_t3.py <scratchpad dir> <out dir>"""
import sys, json, itertools, numpy as np, pandas as pd
B,O=sys.argv[1:3]; CORE=["R0","S1-","S1+","S2-","S2+","S3-","S3+"]; K=["account","date","setup"]
x=pd.read_parquet(f"{B}/data/trades.parquet").rename(columns={"strategy":"setup"})
R=pd.read_pickle(f"{B}/vt2_r.pkl"); RN=pd.read_pickle(f"{B}/vt2_r2.pkl")
def qinv(v,p): v=np.sort(v); return v[max(int(np.ceil(p*len(v)-1e-9))-1,0)]
def stats(S,N):                       # S,N : draws x dates -> avg, avg w/o best day
    T=S.sum(1); M=N.sum(1); S2=np.where(N>0,S,-np.inf); b=S2.argmax(1); i=np.arange(len(S))
    m2=M-N[i,b]; return T/M, np.where(m2>0,(T-S[i,b])/np.maximum(m2,1),np.nan)
def dayt(v): v=np.asarray(v); return v.mean()/(v.std(ddof=1)/np.sqrt(len(v))) if len(v)>2 else np.nan
QUAL=[s for s,g in x.groupby("setup") if g.date.nunique()>=5 and len(g)>=20]
def run(tab,vers=CORE,acct=None,drop=(),adj=0.0,shared=False,ndraw=40000,seed=99,setups=None,exact=True,only=None):
    rng=np.random.default_rng(seed); X=x[~x.date.isin(drop)]; T=tab[tab.version.isin(vers)&~tab.date.isin(drop)]
    if acct=="gen": X=X[X.account=="gen"]; T=T[T.account=="gen"]
    if acct=="AH": X=X[X.account!="gen"]; T=T[T.account!="gen"]
    live=X.groupby(K).r_lr8.agg(["sum","size"]).reset_index()
    T=T[T.setup.isin(QUAL)]
    kd=T.groupby(K).changed.max(); kd=set(kd[kd==1].index); TG={k:g for k,g in T.groupby(K) if k in kd}
    out=[]
    for s in (setups or QUAL):
        L=live[live.setup==s]
        if not len(L): continue
        dates=sorted(L.date.unique()); di={d:i for i,d in enumerate(dates)}; D=len(dates)
        S0=np.zeros(D); N0=np.zeros(D); np.add.at(S0,L.date.map(di).values,L["sum"].values); np.add.at(N0,L.date.map(di).values,L["size"].values)
        m=S0.sum()/N0.sum(); se=np.sqrt(D/(D-1)*((S0-m*N0)**2).sum())/N0.sum() if D>1 else np.nan
        base=stats(S0[None],N0[None]); opts=[]; unc=0
        for k,g in TG.items():
            if k[2]!=s: continue
            g=g.set_index("version").reindex([v for v in vers]); l=L[(L.account==k[0])&(L.date==k[1])].iloc[0]
            c=g[g.unc==0]; unc+=len(c)<len(g)
            dN=(c.added-c.removed).values.astype(float); dS=(c.total-l["sum"]).values.astype(float)+adj*c.added.values
            opts.append((di[k[1]],dS,dN,list(c.index),g))
        nk=len(opts); size=int(np.prod([len(o[1]) for o in opts],dtype=float)) if nk else 1
        # merge identical outcomes: exact weighted list when small
        mer=[]
        for d,dS,dN,_,_ in opts:
            u,c=np.unique(np.round(np.c_[dS,dN],9),axis=0,return_counts=True); mer.append((d,u[:,0],u[:,1],c/c.sum()))
        msz=int(np.prod([len(o[1]) for o in mer],dtype=float)) if nk else 1
        ex=exact and nk and not shared and msz<=400000
        if not nk: A,W=base; w=np.ones(1)
        else:
            if ex: idx=np.stack([a.ravel() for a in np.meshgrid(*[np.arange(len(o[1])) for o in mer],indexing="ij")],1); w=np.prod([o[3][idx[:,j]] for j,o in enumerate(mer)],0); use=mer
            elif shared:
                # same version for all days; if uncovered on a day: another covered version is drawn there
                v=rng.integers(0,len(vers),ndraw); w=np.ones(ndraw)/ndraw; use=opts; idx=np.zeros((ndraw,nk),int)
                for j,o in enumerate(opts):
                    pos={z:i for i,z in enumerate(o[3])}; mp=np.array([pos.get(z,-1) for z in vers]); q=mp[v]; r=rng.integers(0,len(o[3]),ndraw); idx[:,j]=np.where(q<0,r,q)
            else: idx=np.stack([rng.integers(0,len(o[1]),ndraw) for o in opts],1); w=np.ones(ndraw)/ndraw; use=opts
            n=len(idx); S=np.repeat(S0[None],n,0); N=np.repeat(N0[None],n,0)
            for j,o in enumerate(use): S[:,o[0]]+=o[1][idx[:,j]]; N[:,o[0]]+=o[2][idx[:,j]]
            A,W=stats(S,N)
        def wq(v,p):
            i=np.argsort(v,kind="stable"); c=np.cumsum(w[i]); return float(v[i][np.searchsorted(c,p-1e-9)])
        a5,a95,w5,w95=[float(z) for z in (wq(A,.05),wq(A,.95),wq(W,.05),wq(W,.95))] if nk else [base[0][0]]*2+[base[1][0]]*2
        a0,w0=float(base[0][0]),float(base[1][0]); e=1e-9
        reach=max(a95-a0,a0-a5,0); fl=lambda z,lo,hi:(z>0 and lo<-e) or (z<0 and hi>e)
        T0=S0.sum()
        out.append(dict(setup=s,days=D,n=int(N0.sum()),knife=nk,unc_days=unc,se=se,avg=a0,wo=w0,p5=a5,p95=a95,wo5=w5,wo95=w95,reach=reach,ratio=reach/se,half=(a95-a5)/2/se,
            pas=reach<=.25*se+e,pas_half=(a95-a5)/2<=.25*se+e,flip_a=fl(a0,a5,a95),flip_w=fl(w0,w5,w95),exact=bool(ex) or nk==0,combos=size,
            best_share=float(S0.max()/T0) if T0>0 else None,day_t=dayt(S0/N0)))
    return pd.DataFrame(out)
def summ(r):
    k=r[r.knife>0]; f=r.flip_a|r.flip_w
    return dict(n=len(r),b2=int(r.pas.sum()),b2p=round(100*r.pas.mean(),2),kn=len(k),kb2=int(k.pas.sum()),kb2p=round(100*k.pas.mean(),2),half=int(r.pas_half.sum()),khalf=int(k.pas_half.sum()),flips=int(f.sum()),flipp=round(100*f.mean(),2),flip_names=r[f].setup.str[:34].tolist())
if __name__=="__main__":
    res={}; m=run(R); m.to_csv(f"{O}/own_setups.csv",index=False,float_format="%.6f"); res["main"]=summ(m)
    k=m[m.knife>0]; res["dist"]=dict(med=m.ratio.median(),medk=k.ratio.median(),p90=m.ratio.quantile(.9),mx=m.ratio.max(),reach_medk=k.reach.median(),reach_max=m.reach.max(),se_med=m.se.median(),over1=int((m.ratio>1).sum()),unc_setups=int((k.unc_days>0).sum()),not_exact=int((~m.exact).sum()))
    f=lambda n,*a,**b: res.__setitem__(n,summ(run(*a,**b)))
    f("no_1202_1215",R,drop=("2026-12-02","2026-12-15")); f("no_1224",R,drop=("2026-12-24",)); f("AH",R,acct="AH"); f("gen",R,acct="gen"); f("yard-0.05",R,adj=-.05)
    f("earlier_only",R,vers=["R0","S1-","S2-","S3-"]); f("no_unknown",RN); f("shared",R,shared=True)
    # [added] adversarial: draws at seed 16; no S1+; no S1-; without impossible NM-AR 12-10 S1-
    f("mc5000_seed16",R,exact=False,ndraw=5000,seed=16)
    f("added_noS1+",R,vers=[v for v in CORE if v!="S1+"]); f("added_noS1",R,vers=["R0","S2-","S2+","S3-","S3+"])
    bad=(R.setup=="NM-AR-AM-gapdown-capitulation-long")&(R.date=="2026-12-10")&(R.version=="S1-"); f("added_wo_impossible_day",R[~bad]) 
    json.dump(res,open(f"{O}/own_t3.json","w"),indent=1,default=float)
    for a,b in res.items(): print(a,b)
    print(m[~m.pas|m.flip_a|m.flip_w].drop(columns=["combos"]).to_string(float_format="%.3f",max_colwidth=36))
