"""T1/B1 [added]: do emitted, evaluated triggers (Offline recompute + tracer) still get a Live row after the account halt / setup latch? Educational only — not financial advice."""
import pandas as pd,glob,os,json
S=os.environ.get("A11_S","/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"); H=os.path.dirname(os.path.abspath(__file__))
P='/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/'
s=pd.read_csv(P+'signals_arena.csv.gz',low_memory=False); s=s[(s.date>='2026-12-02')&(s.account!='graveyard')].sort_values('ts')
hr=['daily loss limit','halted','scaled loss limit','shock-v failsafe']; sod=lambda x: x.str[11:13].astype(int)*3600+x.str[14:16].astype(int)*60+x.str[17:19].astype(int)
s['sec']=sod(s.ts)
halt=s[s.reason.isin(hr)].groupby(['date','account']).sec.min().rename('halt'); la=s[s.reason.astype(str).str.startswith('setup daily loss limit')].groupby(['date','account','setup']).sec.min().rename('latch')
t=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(S+'/t2/traced_*.parquet'))]); t['date']=t.date.astype(str)
t=t[t.emit.astype(bool)]; print('emitted trigger moments',len(t),'evaluated',int(t.ok.sum())); t=t[t.ok.astype(bool)].copy()
rows=set(zip(s.date,s.account,s.setup,s.symbol)); t['row']=[x in rows for x in zip(t.date,t.account,t.setup,t.symbol)]
t=t.join(halt,on=['date','account']).join(la,on=['date','account','setup'])
t['state']='neither'; t.loc[t.poll>t.latch,'state']='after latch'; t.loc[t.poll>t.halt,'state']='after account halt'
t['grp']=(t.account=='gen').map({True:'gen',False:'Testing A-H'})
r=t.groupby(['grp','state']).row.agg(['sum','size']); r['share']=r['sum']/r['size']; print(r.to_string())
q=t[t.setup.str.startswith('GEN-')]; r2=q.groupby(['grp','state']).row.agg(['sum','size']); r2['share']=r2['sum']/r2['size']; print('GEN setups only'); print(r2.to_string())
print(t[(~t.row)&(t.state!='neither')][['date','account','setup','symbol','tod','state']].to_string())
json.dump({"note":"Educational only — not financial advice","all":r.reset_index().to_dict('records'),"gen_setups":r2.reset_index().to_dict('records')},open(H+'/capture_after.json','w'),indent=1,default=float)
