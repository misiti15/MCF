import numpy as np, pandas as pd, json, sys
sys.path.insert(0,'/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/dd1209/scout/code')
from mcf.analytics.robust import day_t
def st(r, d):
    """r: R array, d: day codes (int). returns n, avg, wob, bds, wo2, dayt, worst"""
    n=len(r)
    if n==0: return dict(n=0)
    u,inv=np.unique(d,return_inverse=True); s=np.bincount(inv,r); c=np.bincount(inv)
    tot=r.sum(); o=np.argsort(-s)
    wob=(tot-s[o[0]])/(n-c[o[0]]) if len(u)>1 else np.nan
    wo2=(tot-s[o[:2]].sum())/(n-c[o[:2]].sum()) if len(u)>=3 else np.nan
    dt=day_t(s/c) if len(u)>2 else np.nan
    return dict(n=n,ses=len(u),avg=tot/n,wob=wob,bds=s.max()/tot if tot>0 else np.nan,wo2=wo2,t=float(dt),worst=s.min(),tot=tot)
def verdict(vb,vg,lb,lg):
    if vg['n']==0: return 'FAIL'
    da=vg['avg']-vb['avg']; dw=vg['wob']-vb['wob']; wd=vg['worst']>=vb['worst']-0.1*abs(vb['worst'])
    imp=[da>=0.01,dw>=0.01,wd]; pos=vg['avg']>0 and vg['wob']>0 and vg['n']>=30
    ln=lg.get('n',0); lok=bool(lg['avg']>=lb['avg']-0.02) if ln>=15 else None
    if all(imp) and pos and lok is True: return 'PASS'
    if all(imp) and pos and lok is None: return 'PASS (live thin)'
    if all(imp) or (sum(imp)==2 and vg['wob']>0): return 'NEAR'
    return 'FAIL'
def mask(d,conds):
    m=np.ones(len(d),bool)
    for f,op,c in conds:
        x=d[f].to_numpy(float); m&=(x>=c) if op=='>=' else (x<=c)
    return m  # NaN -> False via comparison
