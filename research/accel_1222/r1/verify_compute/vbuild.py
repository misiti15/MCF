import sys,time,json
sys.path.insert(0,'/home/user/MCF'); sys.path.insert(1,'/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r1/compute')
import numpy as np
from mcf.research.generator import data as D
import fastbuild as FB
m='2025-09'
t=time.time(); a=D.build_month(m); ta=time.time()-t
t=time.time(); b=FB.build_month(m); tb=time.time()-t
bad=[]
for k in sorted(set(a)|set(b)):
    x,y=np.asarray(a.get(k)),np.asarray(b.get(k))
    if x.dtype!=y.dtype or x.shape!=y.shape: bad.append((k,'dtype/shape')); continue
    if x.dtype==object: ok=all(p==q for p,q in zip(x,y))
    else: ok=np.array_equal(x,y,equal_nan=x.dtype.kind=='f')
    if not ok: bad.append(k)
print(json.dumps({"month":m,"rows":int(len(a['tod'])),"ref_s":round(ta,1),"v3_s":round(tb,1),"keys":len(a),"mismatch":bad}))
