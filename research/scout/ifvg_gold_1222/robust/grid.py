import numpy as np, pandas as pd, itertools, pickle, time, sys
sys.path.insert(0,'/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ifvg/robust')
from engine import *
d=load(); t=d['t']; h=d['h']; l=d['l']; o=d['o']; c=d['c']
sessd=np.unique(d['sd']).astype(np.int64)
years=(sessd.astype('datetime64[D]').astype('datetime64[Y]').astype(int)+1970)

def stats(R,s,et,xt):
    n=len(R)
    if n==0: return dict(n=0)
    df=pd.DataFrame({'s':s,'R':R}); day=df.groupby('s').R.sum()
    tot=R.sum(); nd=len(day); ds=day.sort_values(ascending=False).values
    def wo(k): return (tot-ds[:k].sum())/(n-  df[df.s.isin(day.sort_values(ascending=False).index[:k])].shape[0]) if n>k else np.nan
    dt=day.mean()/(day.std(ddof=1)/np.sqrt(nd)) if nd>2 and day.std()>0 else np.nan
    w=R[R>0].sum(); lo=-R[R<0].sum()
    eq=np.cumsum(R); dd=(np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max()
    ls=0;cur=0
    for r in R:
        cur=cur+1 if r<0 else 0; ls=max(ls,cur)
    hrs=(xt-et).sum()/60.0
    yr=years[s]
    a=R[yr<=2022]; b=R[yr>=2023]
    py={int(y):round(float(R[yr==y].mean()),3) for y in np.unique(yr)}
    return dict(n=n,days=nd,avgR=R.mean(),totR=tot,avgR_wo_best=wo(1),avgR_wo_top2=wo(2),day_t=dt,
                best_share=ds[0]/tot if tot>0 else np.nan,win=(R>0).mean(),pf=w/lo if lo>0 else np.nan,
                maxdd=dd,lose_streak=ls,R_per_hr=tot/hrs if hrs>0 else np.nan,hold_min=(xt-et).mean(),
                avgR_2020_22=a.mean() if len(a) else np.nan,avgR_2023_26=b.mean() if len(b) else np.nan,
                yrs_pos=sum(v>0 for v in py.values()),per_year=py)

TFS=[5,15,30]; RRS=[0.75,1.0,1.5,2.0]; STOPS=['swing','buf10','body']; BES=[0,1]; ENT=['mkt','lim']; ANS=list(ANCH); CNT=[1,2]; CUT=[0,1]
if __name__=='__main__':
    rows=[]; store={}
    t0=time.time()
    for tf in TFS:
        bt,bo,bh,bl,bc=bars(d,tf)
        for an in ANS:
            ev=find_events(bt,bo,bh,bl,bc,tf,t,sessd,ANCH[an],64)
            jc,C,dr,sw,bd,lim,i0,nev=ev
            for stp in STOPS:
                if stp=='swing': st=np.where(dr==-1,np.ceil(sw/TICK-1e-6)*TICK,np.floor(sw/TICK+1e-6)*TICK)
                elif stp=='body': st=np.where(dr==-1,np.ceil(bd/TICK-1e-6)*TICK,np.floor(bd/TICK+1e-6)*TICK)
                else:
                    raw=sw+0.10*(sw-C); st=np.where(dr==-1,np.ceil(raw/TICK-1e-6)*TICK,np.floor(raw/TICK+1e-6)*TICK)
                for rr,be,en,cn,cu in itertools.product(RRS,BES,ENT,CNT,CUT):
                    out=run_cfg(h,l,o,c,t,sessd,ANCH[an],jc,C,dr,st,lim,i0,nev,rr,be,en=='lim',cn,cu,False,False,True)
                    R,et,xt,dd_,ss,ok,risk,Rf,evq=out
                    key=(tf,rr,stp,be,en,an,cn,cu)
                    st_=stats(R[ok],ss[ok],et[ok],xt[ok])
                    st_.update(dict(tf=tf,rr=rr,stop=stp,be=be,entry=en,anchor=an,count=cn,tcut=cu,
                        shorts=(dd_[ok]==-1).mean(),med_risk=np.median(risk[ok]) if ok.any() else np.nan,flip_avgR=Rf[ok].mean() if ok.any() else np.nan))
                    rows.append(st_)
                    store[key]=(R[ok].astype(np.float32),Rf[ok].astype(np.float32),ss[ok].astype(np.int32),et[ok],xt[ok],dd_[ok].astype(np.int8),risk[ok].astype(np.float32))
            print(tf,an,round(time.time()-t0),flush=True)
    G=pd.DataFrame(rows); G.to_pickle(R0+'out/grid.pkl')
    with open(R0+'out/store.pkl','wb') as f: pickle.dump(store,f)
    print(len(G))
