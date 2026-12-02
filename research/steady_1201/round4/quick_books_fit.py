"""FIT-only first look (in-sample): cost profile and 6 single-feature balanced books x 2 stops (12 configs). Educational only - not financial advice."""
import sys; sys.path.insert(0,'.')
import numpy as np, pandas as pd, time
import common as C
d=pd.read_parquet('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/r4data/fit.parquet')
days=sorted(d.date.unique())
# cost profile
for st in ('05','10'):
    for mode in ('M','P'):
        g,k,cL,cS,pc,w=C.trade_table(d,mode,st,'L')
        print(st,mode,'w med',np.nanmedian(w).round(1),'LIVE cost med',np.nanmedian(cL).round(3),'LR8s',np.nanmedian(cS).round(3),'share pc<=0.05',(pc<=0.05).mean().round(3), 'gross L mean', np.nanmean(g).round(4))
t0=time.time()
for name,sc in [('rand',np.random.default_rng(1).random(len(d))),('-rs_sec_30',-d.rs_sec_30),('-on1',-d.on1),('intr1',d.intr1),('-or_w',-d.or_w),('-gap',-d.gap)]:
    for st in ('05','10'):
        T=C.book(d,sc.to_numpy() if hasattr(sc,'to_numpy') else sc,10,'P',st,0.05,None)
        s=C.dstats(T,days)
        print(name,st,{k:(round(v,3) if isinstance(v,float) else v) for k,v in s.items() if k in('n','r','t','gross','cost','tpd','green_days','green_weeks','long_share','r_L','r_S','up','down','flat')})
print(time.time()-t0)
