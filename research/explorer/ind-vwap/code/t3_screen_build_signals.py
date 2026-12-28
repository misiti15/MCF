"""A14's signals.py recipe: every Live lab setup -> first qualifying bar per stock-day, screen R at its own exit geometry; plus the VWAP reading at that bar and the whole eligible universe (for the same-minute control)."""
import sys,os,glob,json,zlib,warnings,time; warnings.filterwarnings('ignore'); S=sys.argv[1]; X=S+'/screen'; W=X+'/w'; os.chdir(W); sys.path[:0]=[W]
from multiprocessing import Pool
import numpy as np,pandas as pd,yaml
import pyarrow.dataset as pds
from mcf.research.generator import data as D
from mcf.research.arena import data as AD, indicators as IN
_compute,CACHE=IN.compute,{}
def cached(df,names=None,context=True):
    if names is None: return _compute(df,names=names,context=context)
    c=CACHE.setdefault((id(df),context),{}); todo=[n for n in dict.fromkeys(names) if n not in c]
    if todo:
        y=_compute(df,names=todo,context=context)
        for n in todo: c[n]=y[n].copy()
    return pd.DataFrame({n:c[n] for n in names},index=df.index,copy=False)
IN.compute=cached
from mcf.strategies.setups import LabStrategy
NP=6; RD=['v_sd','v_datr','v_slope5','v_side','v_cross','v_width']; G=['t05s1','t1s1','t1s05','t05s05','hold','holdtr']
def configs():
    cf={}
    for f in sorted(glob.glob(W+'/config/*.yaml')):
        for k,v in ((yaml.safe_load(open(f)) or {}).get('strategies') or {}).items():
            if isinstance(v,dict) and v.get('type')=='lab' and v.get('module') and (k not in cf or v.get('enabled')): cf[k]=v
    s=pd.read_csv(X+'/live_setups.csv').setup.unique(); return {k:cf[k] for k in sorted(s) if k in cf},sorted(set(s)-set(cf))
def job(a):
    m,part=a; ck=f'{X}/ck/{m}_{part}'
    if os.path.exists(ck+'.json'): return m,part,json.load(open(ck+'.json'))
    lib=AD._lib(); assert m not in lib.LOCKED_MONTHS; us=sorted(open(W+'/research/lab_symbols.txt').read().split()); mine=[u for u in us if zlib.crc32(u.encode())%NP==part]
    ds=pds.dataset(f'{lib.DATA}/frames/month={m}',format='parquet'); ld=lambda s,c=None: ds.to_table(columns=c,filter=pds.field('symbol').isin(s)).to_pandas()
    df=ld(mine); df['date']=pd.to_datetime(df.date).dt.date; df['symbol']=df.symbol.astype(str); df=df.merge(lib.load_context(m),on=['date','tod'],how='left').sort_values(['symbol','date','tod'],kind='mergesort')
    d=lib.daily(); d=d[d.date.astype(str)>='2025-12-01'].sort_values(['symbol','date']); d['ret']=d.groupby('symbol').close.pct_change().clip(-.5,.5)*100
    x=d[d.adv20>=95e6].groupby('date').ret.std(); df['disp_prev']=df.date.map(x.shift(1).to_dict())
    spy=ld(['SPY'],['date','tod','dist_pdh_atr','dist_pdl_atr']).sort_values(['date','tod']); spy['date']=pd.to_datetime(spy.date).dt.date; df['spy_prng']=df.date.map((spy.dist_pdh_atr+spy.dist_pdl_atr).groupby(spy.date).first().to_dict())
    df=df[(df.adv20.to_numpy(float)>=20e6)&(df.date.astype(str)<='2026-09-15')].reset_index(drop=True); CACHE.clear(); out=AD.outcomes(df); a0=pd.Timestamp(m+'-01')
    ht=pd.concat([pd.read_parquet(f,columns=['symbol','date','tod','h','l','c'],filters=[('symbol','in',mine),('date','>=',a0),('date','<',a0+pd.offsets.MonthBegin(1))]) for f in glob.glob(X+'/extra/ht_*.parquet')])
    ht['symbol']=ht.symbol.astype(str); ht['date']=pd.to_datetime(ht.date).dt.date; ht=ht[ht.tod>1500].merge(df[['symbol','date']].drop_duplicates(),on=['symbol','date'])
    P=pd.concat([pd.DataFrame(dict(symbol=df.symbol,date=df.date,tod=df.tod.astype('int64'),h=df.high.astype(float),l=df.low.astype(float),c=df.close.astype(float),fi=np.arange(len(df)))),ht.assign(fi=-1)],ignore_index=True)
    P['tod']=P.tod.astype('int64'); P=P.sort_values(['symbol','date','tod'],kind='mergesort').reset_index(drop=True)
    g=P.groupby(['symbol','date'],sort=False).ngroup().to_numpy(); last=np.r_[np.flatnonzero(g[1:]!=g[:-1]),len(P)-1]; dend=last[g].astype('int64')
    fi=P.fi.to_numpy(); f2=np.zeros(len(df),'int64'); f2[fi[fi>=0]]=np.flatnonzero(fi>=0)
    Rv=.25*df.atr_d.to_numpy(float); cm=np.where((df.gap.abs().to_numpy()>=20)|(df.close.to_numpy()<5),3.,1.)
    for s in ('long','short'):
        for q,(u,dn,tr,ta) in D.SIMG.items(): out[f'{s}_{q}']=D.sim(P.h.to_numpy(float),P.l.to_numpy(float),P.c.to_numpy(float),P.tod.to_numpy(),dend,f2,Rv,cm,1 if s=='long' else -1,u,dn,tr,ta)
    del P,ht
    r=pd.concat([pd.read_parquet(f,filters=[('symbol','in',mine)]) for f in glob.glob(X+'/extra/rd_*.parquet')]); r=r[r.date.str[:7]==m]; ds_=df.date.astype(str)
    q=pd.DataFrame(dict(symbol=df.symbol,date=ds_,tod=df.tod.astype('int16'))).merge(r,on=['symbol','date','tod'],how='left'); assert len(q)==len(df)
    atr=df.atr_d.to_numpy(float); e=(q.c1-q.vw).to_numpy(float); sd=q.sd.to_numpy(float)
    q['v_datr']=e/np.where(atr>0,atr,np.nan); q['v_sd']=np.clip(e/np.where(sd>0,sd,np.nan),-8,8); q['fr_pct']=df.vwapDistPct.to_numpy(float); q['fr_datr']=(df.close-df.close/(1+df.vwapDistPct/100)).to_numpy(float)/np.where(atr>0,atr,np.nan)
    q['cdiff']=np.abs(q.c1-df.close.to_numpy()); K=['symbol','date','tod','adv20']+RD+['fr_pct','fr_datr','cdiff']; q['adv20']=df.adv20.to_numpy()
    cf,_=configs(); rows,err=[],{}; tod=df.tod.to_numpy(); adv=df.adv20.to_numpy(float); sym=df.symbol.to_numpy(); sdk=df.groupby(['symbol','date'],sort=False).ngroup().to_numpy()
    for k,v in cf.items():
        try:
            st=LabStrategy(k,v['module'],window=v.get('window'),symbols=v.get('symbols'),geom=v.get('geom')); lo,hi=v.get('window') or (950,1500); pre=adv>=float(v.get('min_adv') or 0)
            if st.symbols is not None: pre&=np.isin(sym,list(st.symbols))
            hit=np.flatnonzero(np.asarray(st.mod.mask(df),bool)&pre&(tod>=max(950,lo))&(tod<=min(1500,hi))); hit=hit[np.r_[True,sdk[hit][1:]!=sdk[hit][:-1]]] if len(hit) else hit
            side='long' if st.side==1 else 'short'; gm='hold' if st.structural else st.geom
            rows.append(q.iloc[hit][K].assign(setup=k,side=st.side,geom=gm,r=np.asarray(out[f'{side}_{gm}'])[hit]))
        except Exception as ex: err[k]=f'{type(ex).__name__}: {ex}'[:200]
    x=pd.concat(rows); x.to_parquet(ck+'.sig',index=False)
    u=q.adv20.to_numpy()>=95e6; U=q[u][['symbol','date','tod']+RD].copy()
    for c in RD: U[c]=U[c].astype('float32')
    for s in ('long','short'):
        for gm in G: U[f'{s}_{gm}']=np.asarray(out[f'{s}_{gm}'])[u].astype('float32')
    U.to_parquet(ck+'.uni',index=False,compression='zstd',use_byte_stream_split=RD+[f'{s}_{gm}' for s in ('long','short') for gm in G],use_dictionary=['symbol','date','tod'])
    json.dump(err,open(ck+'.json','w')); print(m,part,len(x),len(U),len(err),round(time.time()),flush=True); return m,part,err
if __name__=='__main__':
    os.makedirs(X+'/ck',exist_ok=True); J=[(m,i) for m in sys.argv[2].split(',') for i in range(NP)]
    if len(sys.argv)>3: job(J[0]); sys.exit()
    with Pool(2,maxtasksperchild=1) as p: res=p.map(job,J,chunksize=1)
    e={}; [e.update(r[2]) for r in res]; print('DONE errors',e)
