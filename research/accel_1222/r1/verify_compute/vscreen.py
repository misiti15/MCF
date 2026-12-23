import sys,time,json
sys.path.insert(0,'/home/user/MCF'); sys.path.insert(1,'/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r1/compute')
from mcf.research.generator import data as D, screen as S
import fastscreen2 as F2
P=D.load(workers=1, months=['2025-09','2026-03'], log=lambda *a:None)
q=S.quantile_table(P,seed=20261229); specs,_=S.generate(q,1500,20261229,set(),set())
orig=S.spec_mask_idx
def run(fn):
    S.spec_mask_idx=fn; t=time.time(); r=S.screen(P,specs,workers=1,log=lambda *a:None); return time.time()-t,r
F2.prebuild(P)
T={'ref':[],'v2':[]}
for order in (('ref','v2'),('v2','ref')):
    for o in order:
        d,r=run(orig if o=='ref' else F2.spec_mask_idx); T[o].append(round(d,2))
        if o=='ref': rr=r
        else: rv=r
S.spec_mask_idx=orig
jr=[json.dumps(x,sort_keys=True) for x in rr]; jv=[json.dumps(x,sort_keys=True) for x in rv]
rk=lambda R:[x['key'] for x in S.rank(R)]
# extra: direct idx equality vs first_rows(reference) for every spec
nd_idx=0; nonempty=0
import numpy as np
for s in specs:
    a=S.first_rows(P.sd, orig(P,s)); b=F2.spec_mask_idx(P,s)
    nonempty+= len(a)>0; nd_idx += not np.array_equal(a,b)
print(json.dumps({"rows":P.n,"n_specs":len(specs),"times":T,"differ":sum(a!=b for a,b in zip(jr,jv)),"rank_same":rk(rr)==rk(rv),
 "n_ranked":len(rk(rr)),"tier1":[sum(x['tier1'] for x in R if x.get('score') is not None) for R in (rr,rv)],"idx_differ":nd_idx,"specs_nonempty":nonempty,
 "dtypes":sorted({str(P.a[c[0]].dtype) for s in specs for c in s.conds})}))
