import sys,json,glob,gzip,collections,numpy as np,pandas as pd
sys.path[:0]=['.','/home/user/MCF']
from mcf.replay.store import read_pack
from pop import d
pk=read_pack('packs_all/1day-2026-12-24.parquet'); p=pk if not isinstance(pk,dict) else pd.concat(pk,names=['symbol']).reset_index()
p=p.reset_index() if 'symbol' not in p.columns else p
tc=[c for c in p.columns if str(p[c].dtype).startswith('datetime')][0]; p['dd']=pd.to_datetime(p[tc],utc=True).dt.strftime('%Y-%m-%d')
W=p.pivot_table(index='symbol',columns='dd',values='close'); cols=list(W.columns)
acc=sorted(d.account.unique()); allu=set()
fl={}
for day in sorted(d.date.unique()):
    pr=[c for c in cols if c<day][-3:]; out=[]
    for a in acc:
        u=pd.read_csv(f'uni/{a}_{day}.csv.gz').set_index('symbol'); allu|=set(u.index)
        m={c:round(float((abs(W[c].reindex(u.index)/u.price-1)<.0005).mean()),3) for c in pr}
        out.append((max(m,key=m.get),max(m.values()),u.built_at.iloc[0][:16] if 'built_at' in u else None))
    u['stale']=0
    print(day,pr[-1],collections.Counter(out).most_common(3))
    if out[-1][0]!=pr[-1]:
        # how many names flip the core price/adv/atr floors with a fresh file?
        n=[x for x in sorted(d.date.unique()) if x>day][0]; v=pd.read_csv(f'uni/{acc[-1]}_{n}.csv.gz').set_index('symbol')
        core=lambda x:set(x[(x.adv>=5e6)&(x.atr_pct>=1)&(x.price>=5)].index)
        print('   floors (>=5M, ATR>=1, px>=5): used',len(core(u)),'next-day file',len(core(v)),'would add',len(core(v)-core(u)),'would drop',len(core(u)-core(v)))
last=cols[-1]; adv=p[p.dd>='2026-12-01'].assign(dv=lambda x:x.close*x.volume).groupby('symbol').dv.mean()
print('never in any universe, adv>20M:',adv[(adv>2e7)&~adv.index.isin(allu)].sort_values(ascending=False).div(1e6).round(0).to_dict())
# SPY bars missing in Live, by account-day; and share of the watchlist
mm=collections.defaultdict(list)
for f in sorted(glob.glob('polls/*/polls/2026-12-*/*.jsonl.gz')):
    a,day=f.split('/polls/')[1].split('/')[0] if 0 else f.split('/')[1],f.split('/')[-2]
    for l in gzip.open(f,'rt'):
        j=json.loads(l)
        if not '09:50'<=j['t']<='15:05': continue
        for k,v in (j.get('miss') or {}).items():
            if 'SPY' in v: mm[a,day].append((j['t'],int(k),len(v)))
for k,v in mm.items(): print(k,len(v),v[:3],v[-1])
