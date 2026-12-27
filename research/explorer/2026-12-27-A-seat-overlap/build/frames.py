import sys,time; sys.path[:0]=['/home/user/MCF/research/history2y','/home/user/MCF','/home/user/MCF/research/bdi/cwt/test_b']
import pandas as pd, build_frames as BF, prep
from multiprocessing import Pool
_b=BF.build
def safe(d,log=None):
    try: return _b(d,log=log)
    except ValueError as e:
        if 'No objects' in str(e): return None
        raise
BF.build=safe
def job(j):
    r=BF.one_chunk(j); h=[]
    for s in j[1]:
        a,_=prep.one(s)
        if a is not None:
            h.append(a.assign(**{c:a[c].astype('float32') for c in 'hlc'}).drop(columns='vwap'))
    return r,pd.concat(h) if h else None
if __name__=='__main__':
    t=time.time(); S=BF.BarStore(BF.CACHE).symbols(); (BF.DATA/'daily_parts').mkdir(parents=True,exist_ok=True); prep.OUT.mkdir(exist_ok=True)
    H=[];n=0
    with Pool(4) as p:
        for r,h in p.imap_unordered(job,[(i//20,S[i:i+20]) for i in range(0,len(S),20)]): H.append(h); n+=r[1]
    x=pd.concat(H,ignore_index=True); x.to_parquet(prep.OUT/'headtail.parquet',index=False)
    d=pd.concat([pd.read_parquet(f) for f in (BF.DATA/'daily_parts').glob('*.parquet')],ignore_index=True); d.to_parquet(BF.DATA/'daily.parquet',index=False)
    c=d.groupby('symbol').size(); print('rows',n,'syms',len(c),'days/sym',c.describe().to_dict(),time.time()-t,flush=True)
    BF.build_context(); print('ctx',time.time()-t)
