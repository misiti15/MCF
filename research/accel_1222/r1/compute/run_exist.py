import sys,time,json
from pathlib import Path
sys.path.insert(0,'/home/user/MCF'); sys.path.insert(1,sys.argv[1])
from mcf.research.generator import data as D
import existcache as E
def main():
    F=Path(sys.argv[1]); M=('2025-06','2026-03')
    P=D.load(workers=1, months=list(M), log=lambda *a:None)
    old, new = F/'cfg_aa89df45c8', F/'cfg_c8249a3edf'; cache=F/'ek_cache'
    t=time.time(); _,_,s0=E.cached_existing_keys(P,M,old,cache); tc=time.time()-t
    t=time.time(); a,ska,s1=E.cached_existing_keys(P,M,new,cache); tw=time.time()-t
    t=time.time(); b,skb=E.ref_existing_keys(P,M,new); tr=time.time()-t
    t=time.time(); a2,ska2,s2=E.cached_existing_keys(P,M,new,cache); tw2=time.time()-t
    same = (set(a)==set(b)) and all(np.array_equal(a[k],b[k]) for k in a) and ska==skb
    same2 = (set(a2)==set(b)) and all(np.array_equal(a2[k],b[k]) for k in a2) and ska2==skb
    print(json.dumps({"cold_fill_old_cfg_s":round(tc,1),"cold_stats":s0,"warm_new_cfg_s":round(tw,1),"warm_stats":s1,
        "reference_new_cfg_s":round(tr,1),"fully_warm_s":round(tw2,1),"fully_warm_stats":s2,"setups":len(b),"skipped":len(skb),
        "identical_incremental":same,"identical_fully_warm":same2,
        "n_keys_total":int(sum(len(v) for v in b.values()))}))
import numpy as np
if __name__=='__main__': main()
