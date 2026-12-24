"""T2: bars live saw vs the final pack (close revisions, late bars), and what a mid-session pack fetch differs by.
Educational only - not financial advice. Read-only. No replay match, no gate, no R figure is computed here."""
import gzip,json,subprocess,sys
import numpy as np,pandas as pd,pyarrow.parquet as pq
S=sys.argv[1]; R='/home/user/MCF'; out={}
g=lambda *a: subprocess.run(['git','-C',R,*a],capture_output=True,check=True).stdout
def pack(d,src='packs_all'):
    b=pq.read_table(f'{S}/{src}/1min-{d}.parquet').to_pandas(); b['ts']=pd.to_datetime(b.ts,utc=True).dt.tz_convert('America/New_York'); return b
# (a) signals.ref_price = last completed close live held at the decision; bar time = ts - bar_age_min
s=pd.read_parquet(f'{S}/tables/signals.parquet'); s=s[(s.day>='2026-11-17')&(s.account!='graveyard')].copy()
i=s['info'].map(lambda x: json.loads(x) if isinstance(x,str) and x else {}); s['age']=i.map(lambda d:d.get('bar_age_min')); s=s[s.age.notna()]
s['now']=pd.to_datetime(s.ts,utc=True,format='ISO8601').dt.tz_convert('America/New_York'); s['bar']=(s.now-pd.to_timedelta(s.age.astype(float),unit='m')).dt.round('1min')
rows=[]; late=[]   # bars: only the columns needed
days=sorted(s.day.unique())
for d in days:
    b=pack(d); x=s[s.day==d].merge(b[['symbol','ts','close','volume','high','low']],left_on=['symbol','bar'],right_on=['symbol','ts'],how='left',suffixes=('','_b'))
    x['bp']=(x.ref_price/x.close-1)*1e4; rows.append(x[['day','account','symbol','strategy','stop','ref_price','close','bp','age']])
    # (b) poll log: symbol listed 'late' although the final pack has a bar at lm; bar counts vs the final pack
    k=((b.ts.dt.hour*60+b.ts.dt.minute)-570).to_numpy(); code,names=pd.factorize(b.symbol); M=np.zeros((len(names),391),bool); M[code,k]=True; C=np.cumsum(M,1); ix={y:j for j,y in enumerate(names)}
    for f in g('ls-tree','-r','--name-only','origin/mcf-data',f'polls/{d}').decode().split():
        for l in gzip.decompress(g('show',f'origin/mcf-data:{f}')).decode().splitlines():
            p=json.loads(l)
            if p['exp']<20 or p['stale']: continue
            e=p['exp']-1; J=np.array([ix[y] for v in p['late'].values() for y in v if y in ix],int); n=int(M[J,e].sum()); m=short=tot=0
            for kk,v in p['miss'].items():
                J2=np.array([ix[y] for y in v if y in ix],int); c=C[J2,e]; h=p['exp']-int(kk); tot+=len(J2); m+=int((h<c).sum()); short+=int((h>c).sum())
            late.append((d,p['t'],p['fresh'],len(J),n,m,short,tot,p['got'],int(p['t'][-2:])))
x=pd.concat(rows); y=x[x.close.notna()]; q=y.bp.abs(); rs=(y.ref_price-y.close).abs()/(y.ref_price-y.stop).abs().replace(0,np.nan)
out['ref_vs_final_close']=dict(n=int(len(x)),bar_not_in_pack=int(x.close.isna().sum()),same_pct=round(100*(q<0.5).mean(),2),off_over_5bp_pct=round(100*(q>5).mean(),2),off_over_10pct_of_stop_pct=round(100*(rs>.1).mean(),2),p99_bp=round(float(q.quantile(.99)),2),by_day_same={d:round(100*(v.bp.abs()<.5).mean(),1) for d,v in y.groupby('day')})
L=pd.DataFrame(late,columns='day t fresh late late_but_in_pack fewer more listed got sec'.split())
out['late_bars_primary']=dict(polls=len(L),mean_fresh=round(L.fresh.mean()),late_listed_mean=round(L.late.mean()),late_but_final_pack_has_bar_mean=round(L.late_but_in_pack.mean(),1),pct_of_bars_at_lm=round(100*L.late_but_in_pack.sum()/(L.fresh.sum()+L.late_but_in_pack.sum()),3),by_sec_of_poll={str(k):round(100*v.late_but_in_pack.sum()/(v.fresh.sum()+v.late_but_in_pack.sum()),3) for k,v in L.groupby(pd.cut(L.sec,[-1,2,5,10,20,60]))},symbols_with_fewer_bars_than_final_mean=round(L.fewer.mean(),1),symbols_with_more_mean=round(L.more.mean(),1),worst=L.sort_values('late_but_in_pack').tail(5)[['day','t','fresh','late_but_in_pack','fewer']].values.tolist())
# (c) pack fetched at 12:03 / 10:44 vs the re-fetch weeks later, by minutes between bar start and that fetch
for d,t in (('2026-12-02','2026-12-02 12:04:01'),('2026-12-15','2026-12-15 10:44:41')):
    a,b=pack(d,'packs'),pack(d); m=a.merge(b,on=['symbol','ts'],how='outer',suffixes=('_a','_b'),indicator=True)
    common=set(a.symbol)&set(b.symbol); end=a.ts.max(); m=m[m.symbol.isin(common)&(m.ts<=end)]; m['ago']=((end-m.ts).dt.total_seconds()//60).astype(int)
    r={'last_bar':str(end)[11:16],'sym_only_in_partial':len(set(a.symbol)-set(b.symbol))}
    for nm,k in (('last bar',m.ago==0),('1 min before',m.ago==1),('2-5',m.ago.between(2,5)),('6-30',m.ago.between(6,30)),('>30',m.ago>30)):
        z=m[k]; bo=z[z._merge=='both']; r[nm]=dict(bars=len(z),missing_then=int((z._merge=='right_only').sum()),gone_later=int((z._merge=='left_only').sum()),close_changed_pct=round(100*((bo.close_a/bo.close_b-1).abs()>1e-5).mean(),3),volume_changed_pct=round(100*(bo.volume_a!=bo.volume_b).mean(),3),hl_changed_pct=round(100*((bo.high_a!=bo.high_b)|(bo.low_a!=bo.low_b)).mean(),3))
    bo=m[m._merge=='both']; ch=bo[(bo.close_a/bo.close_b-1).abs()>1e-3]; r['symbols_close_off_over_10bp']=ch.symbol.nunique(); r['examples']=ch.groupby('symbol').apply(lambda z:round(float((z.close_a/z.close_b).median()),4)).head(12).to_dict()
    out[f'partial_vs_refetch_{d}']=r
json.dump(out,open(sys.argv[2],'w'),indent=1,default=str); print(json.dumps(out,indent=1,default=str))
