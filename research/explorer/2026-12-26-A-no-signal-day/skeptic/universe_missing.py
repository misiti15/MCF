import sys,json,glob,gzip,sqlite3,collections,numpy as np,pandas as pd
sys.path[:0]=['.','/home/user/MCF']
from mcf.replay.store import read_pack
from pop import d
import yaml
cf=yaml.safe_load(open('/home/user/MCF/config/default.yaml')); mp=cf['costs']['min_price']; print('min_price',mp,{k:v for k,v in cf['universe'].items() if k!='ptp_denylist'})
p=read_pack('packs_all/1day-2026-12-24.parquet'); p=p if not isinstance(p,dict) else pd.concat(p,names=['symbol']).reset_index()
p=p.reset_index() if 'symbol' not in p.columns else p
tc=[c for c in p.columns if str(p[c].dtype).startswith('datetime')][0]; p['dd']=pd.to_datetime(p[tc],utc=True).dt.strftime('%Y-%m-%d')
p=p.sort_values(['symbol','dd']); pc=p.groupby('symbol').close.shift(); p['tr']=np.maximum(p.high-p.low,np.maximum((p.high-pc).abs(),(p.low-pc).abs())); p['dv']=p.close*p.volume
excl=collections.defaultdict(list); 
for day in sorted(d.date.unique()):
    q=p[p.dd<day].groupby('symbol').tail(20); g=q.groupby('symbol'); z=pd.DataFrame(dict(px=g.close.last(),adv=g.dv.mean(),n=g.size())); z['atr']=q.groupby('symbol').tr.apply(lambda s:s.tail(14).mean())/z.px*100
    ok=z[(z.px>=mp)&(z.adv>=1e6)&(z.atr>=1)&(z.n>=15)]; u=set(pd.read_csv(f'uni/gen_{day}.csv.gz',keep_default_na=False).symbol)
    mi=ok.loc[~ok.index.isin(u)]
    for s in mi.index[mi.adv>=5e6]: excl[s].append(day)
    print(day,'pass clean floors',len(ok),'not in file',len(mi),'of them ADV>=5M',int((mi.adv>=5e6).sum()),'>=20M',int((mi.adv>=2e7).sum()))
full=[s for s in excl if len(excl[s])==17]; print('missing all 17 days',len(full),full); print('part',{s:len(v) for s,v in excl.items() if len(v)<17})
q=[]
for a in ['primary','testing2','gen','explore1']:
    c=sqlite3.connect(f'file:t4/journal_{a}.db?mode=ro',uri=True); q.append(pd.read_sql("select symbol,min(day) f,max(day) l,count(*) n from signals where symbol in ('GS','PTC','JOBY','SOUN','SMR','AUR','BULL','KVUE','ROKU','AGQ','BTDR','CONL') group by 1",c).assign(a=a))
print(pd.concat(q).to_string())
pr=pd.read_parquet('pri/2026-12-22.parquet'); print('GS in pri',{s:s in pr.index for s in ['GS','JOBY','ROKU']})
