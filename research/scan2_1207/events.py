"""SCAN2_1207: owner's post-earnings dip scanner v2 - event table. Educational only - not financial advice."""
import numpy as np, pandas as pd, sys
SW='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/'
a=pd.read_parquet(SW+'C_earnings/cpanel.parquet'); r=pd.read_parquet(SW+'C_earnings/reports.parquet')
L0,L1='2024-11-01','2025-02-28'
assert not ((a.date>=L0)&(a.date<=L1)).any()
c=a.c.to_numpy(); seg=a.seg.to_numpy(); n=len(a)
spy=a[a.symbol=='SPY'].set_index('date').c
spyc=a.date.map(spy).to_numpy()
rows=[]
for off in (0,1,2):
    j=r._i.to_numpy()+off
    ok=(j<n)&(seg[np.minimum(j,n-1)]==seg[r._i.to_numpy()])
    e=r[ok].copy(); j=j[ok]
    e['off']=off; e['edate']=a.date.to_numpy()[j]; e['px']=c[j]
    for k in ('r5_pct','r20_pct','r60_pct','r250_pct' if 'r250_pct' in a else 'r250','adv20','atr','hi52'):
        e[k]=a[k].to_numpy()[j]
    e['drop_since_pre']=e.px/e.pre_c-1
    for H in (1,2,3,5,10):
        jj=np.minimum(j+H,n-1); good=(j+H<n)&(seg[jj]==seg[j])
        f=np.where(good,c[jj]/c[j]-1,np.nan); fs=np.where(good,spyc[jj]/spyc[j]-1,np.nan)
        e[f'f{H}']=f; e[f'x{H}']=f-fs
        # path low/high over the hold (stop / target view)
    for H in (5,):
        lo=np.full(len(j),np.nan); hi=np.full(len(j),np.nan)
        l=a.l.to_numpy(); h=a.h.to_numpy()
        for t,jj in enumerate(j):
            if jj+H<n and seg[jj+H]==seg[jj]:
                lo[t]=l[jj+1:jj+H+1].min()/c[jj]-1; hi[t]=h[jj+1:jj+H+1].max()/c[jj]-1
        e['mae5']=lo; e['mfe5']=hi
    rows.append(e)
E=pd.concat(rows,ignore_index=True)
d=E.edate.astype(str)
E['win']=np.select([d<'2021-01-01',(d>='2021-01-04')&(d<='2022-12-30'),(d>='2023-01-03')&(d<='2024-09-13'),(d>='2024-09-16')],['W0 2019-20','W1 2021-22','W2 2023-24','W3 2024-26'],'')
E=E[(E.win!='')&~((d>=L0)&(d<=L1))]
E.to_parquet('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/scan2/events.parquet')
print(E.shape, E.groupby(['off','win']).size().unstack())
