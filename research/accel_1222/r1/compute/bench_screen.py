"""Before/after timing + exact diff of the generator screen. args: months seed nspecs reps workers"""
import sys,time,json,importlib,statistics
sys.path.insert(0,'/home/user/MCF'); sys.path.insert(1, sys.argv[6] if len(sys.argv)>6 else '.')
from mcf.research.generator import data as D, screen as S
def main():
    months, seed, n, reps, workers = sys.argv[1].split(','), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    proto = sys.argv[7] if len(sys.argv)>7 else 'fastscreen'
    t=time.time(); P=D.load(workers=1 if len(months)<3 else 3, months=months, log=lambda *a:None); tl=time.time()-t
    q=S.quantile_table(P,seed=seed); specs,_=S.generate(q,n,seed,set(),set())
    orig = S.spec_mask_idx
    def run():
        t=time.time(); r=S.screen(P,specs,workers=workers,log=lambda *a:None); return time.time()-t, r
    tb=[];ta=[]
    FS=importlib.import_module(proto); tp=time.time(); FS.prebuild(P); tpre=time.time()-tp
    for i in range(reps):
        S.spec_mask_idx = orig; d,rb=run(); tb.append(d)
        FS.install(); d,ra=run(); ta.append(d)
    S.spec_mask_idx = orig
    jb=[json.dumps(x,sort_keys=True) for x in rb]; ja=[json.dumps(x,sort_keys=True) for x in ra]
    diff=sum(a!=b for a,b in zip(jb,ja)); rk=lambda R:[x['key'] for x in S.rank(R)]
    out={"months":months,"seed":seed,"n_specs":len(specs),"rows":P.n,"workers":workers,"panel_load_s":round(tl,1),
         "before_s":[round(x,2) for x in tb],"after_s":[round(x,2) for x in ta],"prebuild_s":round(tpre,2),
         "median_before":round(statistics.median(tb),2),"median_after":round(statistics.median(ta),2),
         "speedup":round(statistics.median(tb)/statistics.median(ta),2),"specs_differing":diff,"rank_identical":rk(rb)==rk(ra),
         "tier1_before":sum(x['tier1'] for x in rb if x.get('score') is not None),"tier1_after":sum(x['tier1'] for x in ra if x.get('score') is not None)}
    print(json.dumps(out))

if __name__=='__main__':
    main()
