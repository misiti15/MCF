import pandas as pd, numpy as np, json, glob
W='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/work/bt_vs_live'
C='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/code'
t=pd.read_parquet(W+'/live_trades.parquet')
rows=[]
for s,g in t.groupby('strategy'):
    if len(g)<30: continue
    day=g.groupby('date').r.agg(['sum','size'])
    n=len(g); k=len(day); tot=g.r.sum()
    bd=day['sum'].idxmax()
    wo=(tot-day['sum'].max())/(n-day.loc[bd,'size']) if n>day.loc[bd,'size'] else np.nan
    pm=day['sum']/day['size']
    dt= day['sum'].mean()/ (day['sum'].std(ddof=1)/np.sqrt(k)) if k>=3 and day['sum'].std()>0 else np.nan
    et=pd.to_datetime(g.entry_time).dt.tz_localize('UTC').dt.tz_convert('America/New_York'); hh=et.dt.hour*100+et.dt.minute
    side=g.side.astype(str).str.lower().map(lambda x:'long' if x in('long','buy','1') else 'short').mode()[0]
    rows.append(dict(setup=s,live_n=n,live_days=k,live_avg=tot/n,live_tot=tot,live_wo_best=wo,
        live_best_share=(day['sum'].max()/tot if tot>0 else np.nan),live_day_t=dt,live_per_day=n/k,
        side=side,entry_hhmm_med=float(np.median(hh)),first=g.date.min(),last=g.date.max(),
        accounts=','.join(sorted(set(g.account))), gy_share=(g.account=='graveyard').mean()))
L=pd.DataFrame(rows)
fam=lambda s: s.split('-')[0] if '-' in s else s.rsplit('_',1)[0] if s.endswith(('_a','_b')) else s
L['family']=L.setup.map(lambda s: 'GEN' if s.startswith('GEN') else ('CWT' if s.startswith('CWT') else s.split('-')[0].split(' ')[0]))
L.to_csv(W+'/live_per_setup.csv',index=False)
print(len(L)); print(L.side.value_counts()); print(L.family.value_counts().head(20))
# screen
rows=[]
for f in sorted(glob.glob(C+'/research/generator/runs/*.json')):
    d=json.load(open(f))
    for p in d.get('picks') or []:
        sc=p['screen']; rows.append(dict(setup=p['name'],run=d['date'],scr_train_n=sc['train']['n'],scr_train=sc['train']['exp_r'],scr_train_t=sc['train']['t'],
          scr_valid_n=sc['valid']['n'],scr_valid=sc['valid']['exp_r'],scr_valid_t=sc['valid']['t'],scr_n=sc['all']['n'],scr_avg=sc['all']['exp_r'],scr_t=sc['all']['t'],
          scr_days=sc['all']['days'],scr_up=sc.get('exp_up'),scr_down=sc.get('exp_down'),scr_flat=sc.get('exp_flat'),
          scr_excess_tr=sc.get('excess_train'),scr_excess_va=sc.get('excess_valid'),scr_per_day=sc.get('per_day'),scr_score=sc.get('score'),geom=p['spec']['geom'],window=p['spec']['window']))
SC=pd.DataFrame(rows).drop_duplicates('setup',keep='last'); SC.to_csv(W+'/screen_src.csv',index=False)
print('screen picks',len(SC),'with live>=30:',SC.setup.isin(L.setup).sum())
# prior backtests
rs=pd.read_csv(C+'/research/history2y/rescore.csv'); print(rs.setup.tolist())
pv=pd.read_csv(C+'/research/preval_1107/all_setups.csv'); pv=pv[~pv.setup.str.contains(r'\[')]
pv=pv[pd.to_numeric(pv.bt2y_n,errors='coerce').notna()][['setup','bt2y','bt2y_n']]
print('preval bt numeric',len(pv),'live>=30', pv.setup.isin(L.setup).sum())
pv.to_csv(W+'/prior_bt_lab1104.csv',index=False)
