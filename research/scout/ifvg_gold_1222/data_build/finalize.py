import sys,pandas as pd,numpy as np
S=sys.argv[1]
m=pd.read_parquet(S+'/dl/work/gold_1m_norm.parquet')
lag=pd.read_csv(S+'/dl/work/lagcheck.csv',parse_dates=['sid'])
m['sid']=(m.ts_et.dt.tz_localize(None)+pd.Timedelta(hours=6)).dt.normalize()
fix=lag[(lag.best_lag!=0)&(lag.corr_best>0.7)&(lag.corr0<0.3)]
y2020=fix[fix.sid.dt.year==2020]; drop=fix[fix.sid.dt.year!=2020]
sh={d:-60 for d in pd.bdate_range('2020-03-09','2020-03-27')}
s=m.sid.map(sh).fillna(0)
m['utc']=m.utc-pd.to_timedelta(s,unit='m')
print('shifted sessions 2020:',len(sh),'bars',(s!=0).sum())
dropset=set(drop.sid)
print('dropped misaligned sessions:',sorted(d.date().isoformat() for d in dropset))
m=m[~m.sid.isin(dropset)]
m['ts_et']=m.utc.dt.tz_convert('America/New_York')
m['sid']=(m.ts_et.dt.tz_localize(None)+pd.Timedelta(hours=6)).dt.normalize()
lock=(m.sid>=pd.Timestamp('2024-11-01'))&(m.sid<=pd.Timestamp('2025-02-28'))
print('locked-block bars removed',lock.sum()); m=m[~lock]
m=m.sort_values('utc').drop_duplicates('utc')
out=m[['ts_et','open','high','low','close']].copy()
out['src']=m.src.values
o=out.copy();o['ts_et']=o.ts_et.dt.strftime('%Y-%m-%d %H:%M:%S%z')
o.to_csv(S+'/data/gold_1m.csv',index=False)
x=out.set_index('ts_et')
r=x.resample('15min',label='left',closed='left').agg({'open':'first','high':'max','low':'min','close':'last','src':'count'}).dropna(subset=['open'])
r=r.rename(columns={'src':'n_1m'}).reset_index()
r['ts_et']=r.ts_et.dt.strftime('%Y-%m-%d %H:%M:%S%z')
r.to_csv(S+'/data/gold_15m.csv',index=False)
print('1m rows',len(o),'15m rows',len(r),o.ts_et.iloc[0],o.ts_et.iloc[-1])
print('15m n_1m dist',r.n_1m.value_counts().sort_index().to_dict())
