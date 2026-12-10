import pandas as pd, numpy as np
B='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/'
exec(open(B+'verify/recompute.py').read().split("cache={}")[0])
P=pd.read_csv(B+'pack/precursors.csv.gz',usecols=['symbol','date','close','prev_close','dist_lod_atr','atr_d','ret_1d','gap'])
P['date']=P.date.astype(str)
P['low950']=P.close-P.dist_lod_atr*P.atr_d
P['ssr']=((P.low950/P.prev_close-1)<=-0.10)|(P.ret_1d<=-10)
cache={}
for name,f,col,key in F:
    short = ('short' in (key or f)) or key in('S1-G3-D0.5-S','S2-G5-F2-S','S3-T1030-any-S','S4-X8-early-S') or name in ('SE-2','SE-4')
    if not short: continue
    if f not in cache: cache[f]=pd.read_csv(B+f,low_memory=False)
    x=cache[f]; x=x[x[col]==key].copy() if col else x.copy(); x['date']=x.date.astype(str); x['split']=x.date.map(sp)
    x=x.merge(P[['symbol','date','ssr']],on=['symbol','date'],how='left')
    s=x.ssr.fillna(False).astype(bool)
    fv=x.split.isin(['FIT','VALIDATE'])
    print(f"{name:16s} SSR-at-0950 share {s.mean():.2f}  FIT+VAL avg all {x[fv].r.mean():+.3f}  SSR {x[fv&s].r.mean():+.3f} (n {int((fv&s).sum())})  non-SSR {x[fv&~s].r.mean():+.3f} (n {int((fv&~s).sum())})")
