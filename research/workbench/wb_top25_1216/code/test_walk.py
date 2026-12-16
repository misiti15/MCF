import sys; sys.path.insert(0,'../code')
import numpy as np, pandas as pd
import evalx as E
from walk import walk
h=pd.read_parquet('../raw/raw_2026-10.parquet'); h['setup']=h.setup.astype(str)
E.set_ctx950(h)
names=[s for s in E.INV if E.INV[s]['geom'] in('holdtr','hold') ][:3]+['ULT-05-withgap-cont-long','RW3-gapdn-rsi5pop-flowsell-short-FD-WB4','CWT14-failbrk-orl-p10-long-WB5','NM-RWN4-ns2-spyup05-notfri-short']
T=pd.concat([E.build(h,{'parent':s}).assign(var=s) for s in names],ignore_index=True)
T=T[T.date<'2026-11-01']
T=T.groupby('var').head(80).reset_index(drop=True)
spy=E.spymap()
def ref(T,b):
    hhmm=b.index.hour*100+b.index.minute; mins=b.index.hour*60+b.index.minute; day=b.index.date.astype(str)
    O,H,Lo,C=(b[k].to_numpy(float) for k in('open','high','low','close'))
    out=[]
    for r in T.itertuples():
        ix=np.flatnonzero(day==r.date); hm=hhmm[ix]; sel=ix[(hm>=r.tod)&(hm<1555)]; after=ix[hm>=1555]
        s,e,stop,tgt=r.side,r.entry,r.stop,r.tgt; R=abs(e-stop); best=0.0; em=(r.tod//100)*60+r.tod%100
        spy0=spy.get((r.date,em-1)) if r.spy_exit==r.spy_exit else None
        px=None
        for k in sel:
            if (s==1 and Lo[k]<=stop) or (s==-1 and H[k]>=stop):
                px,kd,xt=(min(O[k],stop) if s==1 else max(O[k],stop)),1,hhmm[k];break
            if tgt==tgt and ((s==1 and H[k]>=tgt+0.01) or (s==-1 and Lo[k]<=tgt-0.01)):
                px,kd,xt=tgt,2,hhmm[k];break
            fav=H[k] if s==1 else Lo[k]; best=max(best,s*(fav-e)/R)
            if r.tstop==r.tstop and mins[k]+1-em>=r.tstop and best<r.tstop_r:
                px,kd,xt=C[k],0,hhmm[k]+1;break
            if spy0 is not None:
                sp=spy.get((r.date,mins[k]))
                if sp is not None and s*(sp/spy0-1)*100<=-r.spy_exit+1e-9:
                    px,kd,xt=C[k],0,hhmm[k]+1;break
            if r.trail_trig==r.trail_trig and best>=r.trail_trig:
                tr=e+s*(best-r.trail_dist)*R; stop=max(stop,tr) if s==1 else min(stop,tr)
        if px is None:
            px,kd,xt=(O[after[0]],0,1555) if len(after) else (C[sel[-1]],0,hhmm[sel[-1]]+1)
        out.append((px,kd,xt))
    return np.array(out)
bad=0;n=0
for sym,g in T.groupby('symbol'):
    b=E.bars_for(sym,True,False)
    px,kd,xt=walk(g,b,spy); r=ref(g,b)
    d=~(np.isclose(px,r[:,0])&(kd==r[:,1])&(xt==r[:,2]))
    bad+=d.sum(); n+=len(g)
    if d.any() and bad<6: print(g[d][['var','date','tod','side','entry','stop','tgt']].head(2).to_string(), px[d][:2], kd[d][:2], xt[d][:2], r[d][:2])
print('mismatch',bad,'of',n)
