"""T2: operational inputs - restarts, code version, priors source, fetch errors, universe build, poll coverage, orders,
signals dropped. Educational only - not financial advice. Read-only; no replay match, gate or R figure."""
import glob,io,json,os,re,sqlite3,subprocess,sys
import numpy as np,pandas as pd,pyarrow.parquet as pq
S=sys.argv[1]; W=f'{S}/t2_inputs'; out={}; NY='America/New_York'
J=pd.read_csv(f'{W}/trade_jobs.csv'); J=J[J.tconcl=='success'].copy(); J['acc']=J.name.str.extract(r'\((\w+)\)'); J['day']=J.tstart.str[:10]
pat=lambda p,t: re.findall(p,t,re.M)
rows=[];bl=[]
for f in sorted(glob.glob(f'{W}/logs/*.txt')):
    d,a,hm,_=os.path.basename(f)[:-4].split('_'); t=open(f,errors='ignore').read()
    rows.append(dict(day=d,acc=a,hm=hm,kb=len(t)/1e3,saved=bool(pat(r'Cache saved with key: priors-',t)),reuse=bool(pat(r'prep: reusing',t)),
      syms=(pat(r'job \d\d:\d\d: (\d+) symbols',t) or [None])[0],uni=(pat(r'prep: universe (\d+)',t) or [None])[0],
      fetch_err=len(pat(r'fetch error batch',t)),fetch_err_polls=len(set(x[:19] for x in pat(r'^\W?(\S+Z) fetch error batch',t))),push_fail=len(pat(r'git push -q failed',t)),
      stop_moves=len(pat(r'Z STOP ',t)),time_stop=len(pat(r'Z TIME STOP .* min, best',t)),spy=len(pat(r'Z SPY EXIT .* since entry',t)),scale=len(pat(r'Z SCALE-OUT ',t)),
      enter=len(pat(r'Z ENTER ',t)),restored=sum(map(int,pat(r'restored (\d+) MCF orders',t))),rearm=sum(map(int,pat(r're-armed trade management for (\d+)',t))),
      ignored=(pat(r'ignoring intraday edits to: (.*)$',t) or [''])[0].strip(),nasdaq_fail=bool(pat(r'Nasdaq calendar unavailable',t)),earn=(pat(r'trading days \(([\w-]+)\): (\d+)',t) or [('','')])[0],
      latch_restored=len(pat(r'restore: ',t)),shadow_skip=len(pat(r'every other poll',t)),recon_missing=len(pat(r'were missing from the day',t)),borrow_fail=len(pat(r'borrow list load failed|can_short .* failed',t)),move_fail=len(pat(r'move stop .* failed',t))))
L=pd.DataFrame(rows).sort_values(['acc','day','hm']); L.to_csv('job_log_facts.csv',index=False)
L['k']=L.groupby(['acc','day']).cumcount(); first=L[L.k==0]; later=L[L.k>0]
own=L[L.saved].groupby('day').acc.first(); aft=later[later.reuse].copy(); aft['owner']=aft.day.map(own)
out['jobs']=dict(sessions=L.day.nunique(),account_sessions=len(first),jobs=len(L),handover_jobs=len(later),log_mb_total=round(L.kb.sum()/1e3,1),log_kb_per_day=round(L.groupby('day').kb.sum().mean()),
  successor_ran_on_other_accounts_priors_pct=round(100*(aft.owner!=aft.acc).mean(),1),priors_owner_by_day=own.to_dict(),
  symbols_changed_at_handover=int((L.dropna(subset=['syms']).groupby(['acc','day']).syms.nunique()>1).sum()),
  fetch_error_account_polls=int(L.fetch_err_polls.sum()),fetch_error_batches=int(L.fetch_err.sum()),fetch_error_days=int((L.groupby('day').fetch_err.sum()>0).sum()),push_failures=int(L.push_fail.sum()),
  orders_restored_from_broker=int(L.restored.sum()),lots_rearmed_after_restart=int(L.rearm.sum()),stop_moves=int(L.stop_moves.sum()),time_stops=int(L.time_stop.sum()),spy_exits=int(L.spy.sum()),scale_outs=int(L.scale.sum()),failed_stop_moves=int(L.move_fail.sum()),
  jobs_with_config_edits_ignored=int((L.ignored!='').sum()),ignored_keys=L.ignored.value_counts().head(6).to_dict(),earnings_source=L.earn.map(lambda x:x[0]).value_counts().to_dict(),days_nasdaq_failed=int((L.groupby('day').nasdaq_fail.max()).sum()),
  earnings_n_by_day={d:sorted({x[1] for x in v if x[1]}) for d,v in first.groupby('day').earn},borrow_fail=int(L.borrow_fail.sum()),latch_restore_lines=int(L.latch_restored.sum()))
JJ=J.sort_values('tstart'); g=JJ.groupby(['acc','day']); sh=JJ.groupby('day').sha.nunique(); out['jobs']['sessions_with_two_code_versions']=int((sh>1).sum())
fs=pd.to_datetime(g.tstart.min(),utc=True,format='ISO8601').dt.tz_convert(NY).dt.strftime('%H:%M'); fd=fs.groupby('day').max(); out['jobs']['first_trade_step_after_0930']={k:v for k,v in fd.items() if v>'09:30'}
# polls
P=pd.read_parquet(f'{S}/tables/polls.parquet'); P=P[P.account!='graveyard']; P['ts']=pd.to_datetime(P.day+' '+P.t); P=P.sort_values(['account','day','ts'])
P['gap']=P.groupby(['account','day']).ts.diff().dt.total_seconds(); P=P[(P.t>='09:50')&(P.t<'15:50')]
u=P[P.day!='2026-11-27'].groupby(['account','day']).lm.nunique()
ho=[]
for (a,d),v in g:
    if a=='graveyard' or len(v)<2: continue
    p=P[(P.account==a)&(P.day==d)]; e=pd.to_datetime(v.tend.iloc[0]).tz_localize(None); q=p[p.ts>e]
    if len(q) and len(p[p.ts<=e]): ho.append((q.ts.min()-p[p.ts<=e].ts.max()).total_seconds())
out['polls']=dict(account_sessions=len(u),minutes_0950_1549=360,minutes_that_were_the_newest_bar_of_some_poll_mean=round(u.mean(),1),minutes_never_newest_pct=round(100*(1-u.mean()/360),1),gap_s={k:round(float(P.gap.quantile(v))) for k,v in dict(p50=.5,p90=.9,p99=.99).items()},handover_gap_s=dict(n=len(ho),median=float(np.median(ho)),p90=float(np.quantile(ho,.9)),max=max(ho)),polls_after_3min_gap=int((P.gap>180).sum()),first_poll_missing=0)
# signals
s=pd.read_parquet(f'{S}/tables/signals.parquet'); s=s[(s.day>='2026-11-18')&(s.account!='graveyard')]; N=len(s); r=s.reason.astype(str)
k=np.select([s.status=='submitted',s.status=='rejected',r.str.startswith('spread'),r.str.contains('no two-sided|no quote'),r.str.startswith('crosscheck'),r.str.startswith('cost filter'),r.str.contains('passed at quote'),r.str.contains('ETB'),r.str.startswith('setup daily loss'),r.str.contains('scaled loss|daily loss limit|halted|shock'),r.str.contains('max concurrent'),r.str.contains('max positions|max trades|lot cap|max lots'),r.str.contains('twin|opposite|already in symbol'),r.str.contains('burst'),r.str.contains('position mismatch'),r.str.contains('liquidity cap'),r.str.contains('before '),r.str.contains('missed: '),r.str.contains('already through|below min'),r.str.contains('split-tape')],
 ['submitted','rejected','spread','bad quote','crosscheck','cost filter','passed at quote','ETB','setup -2R stop','account halt','400 slots','setup/lot caps','twin/opposite','burst brake','position mismatch','size<1 after cap','before 09:50','late trigger','price through stop/target','split tape'],'other')
s=s.assign(k=k); c=s.k.value_counts(); out['signals']=dict(rows=N,share_pct={a:round(100*b/N,2) for a,b in c.items()},arena_from_1202={a:round(100*b,2) for a,b in s[s.day>='2026-12-02'].k.value_counts(normalize=True).items()},rejected_reasons=s[s.k=='rejected'].reason.str.replace(r'[0-9a-f-]{20,}|\d+(\.\d+)?','N',regex=True).str[:90].value_counts().head(8).to_dict(),other=s[s.k=='other'].reason.str[:60].value_counts().head(6).to_dict())
i=s['info'].map(lambda x: json.loads(x) if isinstance(x,str) and x else {}); sub=s[s.status=='submitted']; ii=i[sub.index]
out['signals']['submitted_size_cut_by_volume_cap_pct']=round(100*ii.map(lambda d:'size_capped_from' in d).mean(),2)
Q=pd.read_parquet(f'{S}/tables/quotes.parquet'); Q=Q[Q.account!='graveyard']; b=Q[Q.bid.notna()]; lag=(pd.to_datetime(b.qts,utc=True,format='ISO8601')+pd.to_timedelta(b.age_s,unit='s')-pd.to_datetime(b.t,utc=True,format='ISO8601')).dt.total_seconds()
out['quotes']=dict(rows=len(Q),with_quote_pct=round(100*len(b)/len(Q),1),age0_pct=round(100*(b.age_s==0).mean(),1),signal_rows=N,lag_s={k:round(float(lag.quantile(v)),1) for k,v in dict(p10=.1,p50=.5,p90=.9).items()})
# orders vs fills
O=pd.concat([pd.read_sql("select broker_order_id,created_at,qty,status ost from orders where created_at>='2026-10-06'",sqlite3.connect(f'file:{S}/tables/{a}.db?mode=ro',uri=True)).assign(account=a) for a in J.acc.unique() if a!='graveyard'])
T=pd.read_parquet(f'{S}/tables/trades.parquet'); T=T[(T.run_id==1)&(T.account!='graveyard')&(T.date>='2026-11-18')]
m=T.merge(O,on=['broker_order_id','account'],how='left'); dl=(pd.to_datetime(m.entry_time,utc=True,format='ISO8601')-pd.to_datetime(m.created_at,utc=True,format='ISO8601')).dt.total_seconds()
bq=b[b.status=='submitted'].merge(sub[['account','ts','symbol','strategy','broker_order_id']],left_on=['account','t','sym','strat'],right_on=['account','ts','symbol','strategy']).merge(O,on=['broker_order_id','account']); de=(pd.to_datetime(bq.created_at,utc=True,format='ISO8601')-pd.to_datetime(bq.qts,utc=True,format='ISO8601')-pd.to_timedelta(bq.age_s,unit='s')).dt.total_seconds()
allo=O[(O.created_at<'2026-11-18')]
out['orders']=dict(submitted=len(sub),with_trade=int(sub.broker_order_id.isin(T.broker_order_id).sum()),filled_short_of_order_pct=round(100*(m.shares<m.qty).mean(),2),created_at_minus_fetch_s={k:round(float(de.quantile(v)),3) for k,v in dict(p05=.05,p50=.5,p95=.95,p99=.99).items()},n_check=len(de),fill_minus_created_s={k:round(float(dl.quantile(v)),2) for k,v in dict(p05=.05,p50=.5,p95=.95,p99=.99).items()},orders_before_quote_log=len(allo),sessions_before_quote_log=allo.created_at.str[:10].nunique(),exit_parts_pct=round(100*T.meta.astype(str).str.contains('exit_parts').mean(),2))
# borrow snapshot vs live's own flag use
bb=[]
fl=subprocess.run(['git','-C','/home/user/MCF','ls-tree','-r','--name-only','origin/mcf-data-borrow','borrow'],capture_output=True,text=True).stdout.split()
idx=[json.loads(x) for x in subprocess.run(['git','-C','/home/user/MCF','show','origin/mcf-data-borrow:borrow/index.jsonl'],capture_output=True,text=True).stdout.splitlines()]
for f in fl:
    d=f.split('/')[-1][:10]
    if not f.endswith('.csv.gz') or d<'2026-11-18': continue
    z=pd.read_csv(io.BytesIO(subprocess.run(['git','-C','/home/user/MCF','show',f'origin/mcf-data-borrow:{f}'],capture_output=True).stdout),compression='gzip',keep_default_na=False,na_values=['']); ok=dict(zip(z.symbol,z.shortable.astype(str).str.lower().isin(['1','true'])&z.easy_to_borrow.astype(str).str.lower().isin(['1','true'])))
    v=s[(s.day==d)&(s.side==-1)&(s.k!='before 09:50')]; v=v[~v.k.isin(['burst brake','position mismatch','split tape'])]; live=(v.k!='ETB'); sn=v.symbol.map(ok)
    y=pd.DataFrame(dict(sym=v.symbol,live=live,sn=sn)).dropna(); u2=y.drop_duplicates(); bb.append((d,len(y),int((y.live!=y.sn).sum()),int((~y.live&y.sn).sum()),int((y.live&~y.sn.astype(bool)).sum()),u2.sym.nunique(),int((u2.groupby('sym').live.nunique()>1).sum())))
B=pd.DataFrame(bb,columns='day short_rows disagree live_no_snap_yes live_yes_snap_no symbols symbols_both_ways_in_day'.split()); B.to_csv('borrow_snapshot_vs_live.csv',index=False)
out['borrow']=dict(sessions_with_snapshot=len(B),of=s.day.nunique(),missing=sorted(set(s.day)-set(B.day)),disagree_pct=round(100*B.disagree.sum()/B.short_rows.sum(),2),live_no_snap_yes=int(B.live_no_snap_yes.sum()),live_yes_snap_no=int(B.live_yes_snap_no.sum()),short_rows=int(B.short_rows.sum()),symbol_days_flag_flipped=int(B.symbols_both_ways_in_day.sum()),index_last=idx[-3:])
json.dump(out,open('ops.json','w'),indent=1,default=str); print(json.dumps(out,indent=1,default=str))
