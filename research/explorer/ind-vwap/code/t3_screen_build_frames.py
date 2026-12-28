"""stage/*.zst -> lab frames (build_frames.one_chunk unchanged), 15:05-15:55 tail (prep.one unchanged) and VWAP readings per 5-min decision row. No outcome is related to a reading here."""
import sys,os,time,glob,shutil; S,BLK,MON=sys.argv[1],sys.argv[2],sys.argv[3].split(','); W=S+'/screen/w'
os.environ['MCF_ROOT']=W; os.chdir(W)
sys.path[:0]=[W+'/research/history2y',W,W+'/research/bdi/cwt/test_b']
import numpy as np, pandas as pd, build_frames as BF, prep, types
from multiprocessing import Pool
from mcf.hunch import data as D
from mcf.data.bars import close_min
from mcf.hunch import v2 as V; V.load=lambda *a,**k: types.SimpleNamespace(symbols=[])      # only build.vwap_feats is used
_a=sys.argv; sys.argv=['build.py',S+'/bars1',S+'/screen/x']; B=types.ModuleType('B'); exec(compile(open('/home/user/ie/research/explorer/ind-vwap/code/build.py').read(),'build.py','exec'),B.__dict__); sys.argv=_a
FL=sorted(glob.glob(S+'/screen/stage/*.zst')); EX=S+'/screen/extra'; os.makedirs(EX,exist_ok=True)
_b=BF.build
def safe(d,log=None):
    try: return _b(d,log=log)
    except ValueError as e:
        if 'No objects' in str(e): return None
        raise
BF.build=safe
T5=np.arange(20,331,5)                                   # minutes from the open at the 09:50 .. 15:00 decision bars
def readings(m):
    m=m[~m.index.duplicated()]; idx=m.index.tz_convert(D.TZ); mi=np.asarray(idx.hour*60+idx.minute-570); day=np.asarray(idx.strftime('%Y-%m-%d'))
    lim={d:close_min(d)-570 for d in np.unique(day)}; k=(mi>=0)&(mi<np.array([lim[d] for d in day])); m,mi,day=m[k],mi[k],day[k]
    tp=((m.high+m.low+m.close)/3).to_numpy(float); v=m.volume.to_numpy(float); c=m.close.to_numpy(float); out=[]
    for d in np.unique(day):
        a,z=np.searchsorted(day,d),np.searchsorted(day,d,'right'); x=tp[a:z]-tp[a]; w=np.cumsum(v[a:z]); w=np.where(w>0,w,np.nan); mu=np.cumsum(v[a:z]*x)/w; sd=np.sqrt(np.clip(np.cumsum(v[a:z]*x*x)/w-mu**2,0,None))
        j=np.searchsorted(mi[a:z],T5,'left')-1; ok=(j>=0)&(T5<=lim[d]); j=np.where(ok,j,0)     # last 1-min bar with start minute < T5, i.e. complete at the signal time
        out.append(pd.DataFrame(dict(date=d,min=T5,c1=np.where(ok,c[a:z][j],np.nan),vw=np.where(ok,tp[a]+mu[j],np.nan),sd=np.where(ok,sd[j],np.nan))))
    o=pd.concat(out,ignore_index=True)
    b3=D.own_features(D.bars3(m,close_min)); b3['date']=b3.date.astype(str); f=B.vwap_feats(m,b3); f['date']=b3.date.to_numpy(); f['b']=b3.b.to_numpy(int)
    o['b']=o['min']//3-1                                 # last complete 3-min bar
    return o.merge(f[['date','b','v_slope5','v_side','v_cross','v_width']],on=['date','b'],how='left')
def job(j):
    k,syms=j; x=pd.concat([pd.read_parquet(f,filters=[('symbol','in',syms)]) for f in FL],ignore_index=True); x['symbol']=x.symbol.astype(str)
    cd=f'{S}/screen/tmp/{BLK}_{k}'; os.makedirs(cd+'/1Min',exist_ok=True); H=[]; RD=[]; have=[]
    for s,g in x.groupby('symbol',sort=True):
        g=g.drop(columns='symbol').set_index('ts').sort_index(); g=g[~g.index.duplicated()]; g.index.name=None; g=g.astype({'volume':'float64'})
        assert not ((g.index>='2024-11-01')&(g.index<'2025-03-01')).any()
        g.to_parquet(f'{cd}/1Min/{s}.parquet'); have.append(s)
        r=readings(g.tz_convert(D.TZ)); r=r[r.date.str[:7].isin(MON)]
        if len(r): RD.append(r.assign(symbol=s))
    from pathlib import Path
    BF.CACHE=Path(cd); prep.CACHE=Path(cd+'/1Min')
    r=BF.one_chunk((k,have))
    for s in have:
        a,_=prep.one(s)
        if a is not None:
            a=a[(a.tod>1500)&(a.date.dt.strftime('%Y-%m').isin(MON))]; H.append(a.assign(**{c:a[c].astype('float32') for c in 'hlc'}).drop(columns='vwap'))
    pd.concat(H).to_parquet(f'{EX}/ht_{BLK}_{k}.parquet',index=False)
    q=pd.concat(RD); q['tod']=((570+q['min'])//60*100+(570+q['min'])%60).astype('int16'); q=q.drop(columns=['min','b']); q=q.astype({c:'float32' for c in q.columns if q[c].dtype=='float64'}); q.to_parquet(f'{EX}/rd_{BLK}_{k}.parquet',index=False,compression='zstd')
    shutil.rmtree(cd)
    for p in glob.glob(f'{BF.DATA}/frames/month=*/part-{k:03d}.parquet'):
        if p.split('month=')[1][:7] not in MON: os.remove(p)
        else:                                                      # same values, tighter encoding (disk budget)
            f=pd.read_parquet(p); fl=[c for c in f if f[c].dtype=='float32']; f.to_parquet(p,index=False,compression='zstd',compression_level=6,use_byte_stream_split=fl,use_dictionary=[c for c in f if c not in fl])
    return r
if __name__=='__main__':
    t=time.time(); BF.DATA.mkdir(parents=True,exist_ok=True); (BF.DATA/'daily_parts').mkdir(exist_ok=True); off=0 if BLK=='b1' else 500
    syms=sorted(set(open('research/lab_symbols.txt').read().split())); J=[(off+i//20,syms[i:i+20]) for i in range(0,len(syms),20)]
    if len(sys.argv)>4: J=J[:int(sys.argv[4])]
    n=0
    with Pool(2,maxtasksperchild=8) as p:
        for i,r in enumerate(p.imap_unordered(job,J)): n+=r[1]; print(i,r,round(time.time()-t),flush=True)
    print('DONE',n)
