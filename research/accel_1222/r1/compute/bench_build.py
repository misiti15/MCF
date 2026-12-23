import sys,time,json,statistics,os
sys.path.insert(0,'/home/user/MCF'); sys.path.insert(1,sys.argv[1])
import numpy as np
from mcf.research.generator import data as D
def eq(a,b):
    if set(a)!=set(b): return False
    for k in a:
        x,y=np.asarray(a[k]),np.asarray(b[k])
        if x.dtype!=y.dtype or x.shape!=y.shape: return False
        if x.dtype==object:
            if not all(p==q for p,q in zip(x,y)): return False
        elif not np.array_equal(x,y,equal_nan=True): return False
    return True
def main():
    import fastbuild as FB
    m=sys.argv[2]; reps=int(sys.argv[3]); F=sys.argv[1]
    D.build_month(m); FB.build_month(m)  # warm (numba compile, file cache)
    tb,ta=[],[]
    for i in range(reps):
        t=time.time(); a=D.build_month(m); tb.append(time.time()-t)
        t=time.time(); b=FB.build_month(m); ta.append(time.time()-t)
        same=eq(a,b)
    # disk month cache: uncompressed npz of the reference arrays
    p=os.path.join(F,f"mc_{m}.npz"); t=time.time(); np.savez(p,**{k:(v if v.dtype!=object else v.astype(str)) for k,v in a.items()}); ts=time.time()-t
    sz=os.path.getsize(p); tl=[]
    for i in range(reps):
        t=time.time(); z=np.load(p,allow_pickle=False); c={k:z[k] for k in z.files}; c["sym_names"]=c["sym_names"].astype(object); tl.append(time.time()-t)
    same_cache=eq(a,c); os.remove(p)
    print(json.dumps({"month":m,"rows":int(len(a['tod'])),"build_before_s":[round(x,2) for x in tb],"build_after_s":[round(x,2) for x in ta],
      "median_before":round(statistics.median(tb),2),"median_after":round(statistics.median(ta),2),"identical":same,
      "cache_write_s":round(ts,2),"cache_MB":round(sz/1e6,1),"cache_load_s":[round(x,2) for x in tl],"identical_cache":same_cache}))
if __name__=='__main__': main()
