"""Never-seated subsets, queue order, lag by alphabet. Own code. Educational only - not financial advice."""
import json,pandas as pd,numpy as np
from pathlib import Path
W=Path('/tmp/claude-0/-home-user-MCF/eb9fdbf1-da90-55f4-a89d-075c91a83b7d/scratchpad/verify_t3'); V=Path(__file__).parent
T=pd.read_pickle(W/'T2.pkl'); near=[];clean=[]
G={k:g for k,g in T.groupby(['account','t'])}
for r in T.itertuples():
    g=G[r.account,r.t]; o=g[g.fam!=r.fam].sort_values('pos'); lo=[f for p,f in zip(o.pos,o.fetch) if p<r.pos]; hi=[f for p,f in zip(o.pos,o.fetch) if p>=r.pos]
    lo=lo[-1] if lo else None; hi=hi[0] if hi else None; own=g[(g.fam==r.fam)&(g.index!=r.Index)].fetch
    near.append((lo is not None or hi is not None) and any((lo is None or v>lo) and (hi is None or v<hi) for v in own)); clean.append(lo is not None and hi is None and not any(v<lo for v in own))
T['near'],T['clean']=near,clean; M=['K0','K1','K2','K3a','K3b','Kstar']; f=lambda x:{m:round(100*x['ok_'+m].mean(),2) for m in M}|{'n':len(x),'K2>K1/K1>K2':[int((x.ok_K2&~x.ok_K1).sum()),int((x.ok_K1&~x.ok_K2).sum())]}
A=T[T.anch]; o={'near_share':round(A.near.mean(),3),'without_near':f(A[~A.near]),'with_near':f(A[A.near]),'clean':f(T[T.clean]),'one_row_per_poll':f(T.sort_values('pos').drop_duplicates(['account','t'])),
 'n_polls':int(T.groupby(['account','t']).ngroups),'own_lag_share_fallback':round(1-T.anch.mean(),3)}
q=pd.read_pickle(W/'q.pkl'); c=q[~q.test].sort_values(['account','t','fetch']); same=(c.account==c.account.shift())&(c.t==c.t.shift()); p=c.pos.tolist()
o['order_ok']=round(float(np.mean([p[i]>=p[i-1] for i in np.where(same)[0]])),4)
json.dump(json.load(open(V/'results.json'))|{'never_seated_checks':o},open(V/'results.json','w'),indent=1); print(json.dumps(o))
