"""SCAN3_1207: sliding-scale pool for the post-earnings dip. Educational only - not financial advice."""
import numpy as np, pandas as pd
SW='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/'
a=pd.read_parquet(SW+'C_earnings/cpanel.parquet'); r=pd.read_parquet(SW+'C_earnings/reports.parquet')
c=a.c.to_numpy(); h=a.h.to_numpy(); l=a.l.to_numpy(); o=a.o.to_numpy(); seg=a.seg.to_numpy(); n=len(a)
spy=a[a.symbol=='SPY'].set_index('date').c; spyc=a.date.map(spy).to_numpy()
out=[]
for off in (0,1):
    j=r._i.to_numpy()+off; ok=(j+10<n)&(seg[np.minimum(j+10,n-1)]==seg[r._i.to_numpy()])
    e=r[ok].copy(); j=j[ok]; e['off']=off; e['edate']=a.date.to_numpy()[j]; e['px']=c[j]
    for k in ('r5_pct','r20_pct','r60_pct','r250','adv20','atr','rvol'): e[k]=a[k].to_numpy()[j]
    e['drop']=e.px/e.pre_c-1; e['atrp']=e.atr/e.px
    for H in (1,2,3,5,10):
        e[f'f{H}']=c[j+H]/c[j]-1; e[f'x{H}']=e[f'f{H}']-(spyc[j+H]/spyc[j]-1)
    for H in (1,2,3,5):
        hi=np.max(np.stack([h[j+k] for k in range(1,H+1)]),0); lo=np.min(np.stack([l[j+k] for k in range(1,H+1)]),0)
        e[f'mfe{H}']=hi/c[j]-1; e[f'mae{H}']=lo/c[j]-1
    # first-touch: +1 ATR before -1 ATR within 3 sessions (daily bars; same-bar both -> counted as loss)
    up=np.full(len(j),np.nan)
    for t,jj in enumerate(j):
        A=a.atr_c.to_numpy()[jj]; tgt=c[jj]+A; stp=c[jj]-A; res=0.0
        for k in range(1,4):
            if l[jj+k]<=stp: res=0.0; break
            if h[jj+k]>=tgt: res=1.0; break
        else: res=np.nan  # neither within 3 days
        up[t]=res
    e['up1atr_first3']=up
    out.append(e)
E=pd.concat(out,ignore_index=True)
d=E.edate.astype(str)
E=E[~((d>='2024-11-01')&(d<='2025-02-28'))&(d>='2019-06-01')]
d=E.edate.astype(str)
E['era']=np.where(d<'2023-01-01','FIT 2019-22','TEST 2023-26')
# pool: liquid, dropped >= 2% from the pre-earnings close
E=E[(E.adv20>=20e6)&(E.px>=10)&(E['drop']<=-0.02)]
E.to_parquet('pool.parquet'); print(E.groupby(['off','era']).size())
