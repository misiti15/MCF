"""Shared-input checks: SPY/QQQ in late/miss/none lists of Live's polls; universe adv against the daily pack; earnings blackout size per day."""
import sys,json,glob,gzip,collections,numpy as np,pandas as pd
S='/tmp/claude-0/-home-user-MCF/174d340f-130c-539a-ae85-9d0d2b0c49f2/scratchpad'; sys.path[:0]=[S,'/home/user/MCF']
from mcf.replay.store import read_pack
R={'polls':{},'ident':{}}
def flat(v): 
    if isinstance(v,dict): return [s for x in v.values() for s in (x if isinstance(x,list) else [])]+list(k for k in v)
    return v if isinstance(v,list) else []
tot=collections.Counter(); ex=[]; low=[]
for f in sorted(glob.glob(f'{S}/polls/*/polls/2026-12-*/*.jsonl.gz')):
    a,day=f.split('/polls/')[1].split('/')[0],f.split('/')[-2]
    for l in gzip.open(f,'rt'):
        try:j=json.loads(l)
        except Exception: continue
        t=j.get('t','')
        if not '09:50'<=t<='15:05': continue
        tot['polls']+=1; tot['stale']+=bool(j.get('stale'))
        for k in ('late','miss','none'):
            s=set(flat(j.get(k)))
            for x in ('SPY','QQQ'):
                if x in s: tot[k+'_'+x]+=1; ex.append((a,day,t,k,x))
        g=j.get('got'); n=j.get('n')
        if g and n and g<0.9*n: tot['got<90%']+=1; low.append((a,day,t,g,n))
R['polls']=dict(tot); R['ex']=ex[:15]; R['low']=low[:15]
E={}
for f in sorted(glob.glob(f'{S}/live/gen/earnings/2026-12-*.json')):
    j=json.load(open(f)); s=j if isinstance(j,list) else j.get('symbols',j); E[f[-15:-5]]=[len(s),(j.get('source') if isinstance(j,dict) else None)]
R['earnings']=E
U={}
for day in ['2026-12-04','2026-12-10','2026-12-17','2026-12-22']:
    u=pd.read_csv(f'{S}/uni/gen_{day}.csv.gz').set_index('symbol'); p=read_pack(f'{S}/packs_all/1day-{day}.parquet')
    if isinstance(p,dict): p=pd.concat(p,names=['symbol']).reset_index()
    p=p.reset_index() if 'symbol' not in p.columns else p
    tc=[c for c in p.columns if str(p[c].dtype).startswith('datetime')][0]; p['dd']=pd.to_datetime(p[tc],utc=True).dt.strftime('%Y-%m-%d'); p=p[p.dd<day]
    p=p.sort_values('dd').groupby('symbol').tail(20); adv=(p.close*p.volume).groupby(p.symbol).mean(); last=p.groupby('symbol').close.last()
    z=u.join(adv.rename('a2')).join(last.rename('l2')); q=z.a2/z.adv; lq=z.l2/z.price
    big=set(adv[(adv>5e6)&(last.reindex(adv.index)>=5)].index)-set(u.index)
    U[day]=dict(n=len(z),no_pack=int(z.a2.isna().sum()),adv_ratio_p5_50_95=[round(float(x),3) for x in q.quantile([.05,.5,.95])],price_exact=round(float((abs(lq-1)<.001).mean()),4),pack_over5M_not_in_universe=len(big),ex=sorted(big)[:12],spy=[round(float(z.price.get('SPY',np.nan)),2),round(float(z.l2.get('SPY',np.nan)),2)])
R['universe']=U
json.dump(R,open('/home/user/rs/research/explorer/2026-12-26-A-no-signal-day/skeptic/inputs.json','w'),indent=1,default=str); print(json.dumps(R,default=str))
