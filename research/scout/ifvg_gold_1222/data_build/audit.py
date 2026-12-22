import sys,pandas as pd,numpy as np
df=pd.read_parquet(sys.argv[1])
df['et']=df.ts.dt.tz_convert('America/New_York')
et=df.et
# minute-of-day distribution (ET)
mod=et.dt.hour*60+et.dt.minute
h=pd.Series(mod//60).value_counts().sort_index()
print('bars per ET hour:',h.to_dict())
# session open: first bar at/after 17:00 ET following a >=30 min gap
gap=df.ts.diff().dt.total_seconds()/60
big=df[gap>=30].copy(); big['gapmin']=gap[gap>=30]
big['etstr']=big.et.dt.strftime('%a %H:%M')
print('n gaps>=30m',len(big))
print(big.et.dt.strftime('%H:%M').value_counts().head(15))
print(big.et.dt.day_name().value_counts())
# per weekday-evening: does a bar exist 18:00-18:14 ET on Sun-Thu evenings?
d=df.set_index('et')
days=pd.date_range(et.min().normalize(),et.max().normalize(),freq='D',tz='America/New_York')
rows=[]
for day in days:
  if day.weekday() in (6,0,1,2,3):
    s=day+pd.Timedelta(hours=18); e=s+pd.Timedelta(minutes=15)
    n=((et>=s)&(et<e)).sum() if False else None
    rows.append(day)
ets=et.values
def cnt(s,e): return np.searchsorted(ets,np.datetime64(e.tz_convert('UTC').tz_localize(None)))-np.searchsorted(ets,np.datetime64(s.tz_convert('UTC').tz_localize(None)))
ets=df.ts.dt.tz_localize(None).values
res=[]
for day in rows:
  s=day+pd.Timedelta(hours=18)
  res.append((day.date(),day.day_name()[:3],cnt(s,s+pd.Timedelta(minutes=15)),cnt(s,s+pd.Timedelta(hours=6)),cnt(s-pd.Timedelta(hours=1),s)))
r=pd.DataFrame(res,columns=['date','dow','n_first15','n_6h','n_1700_1800'])
r['year']=pd.to_datetime(r.date).dt.year
print(r.groupby(['year']).apply(lambda g: pd.Series({'evenings':len(g),'open15_ok(>=10)':(g.n_first15>=10).sum(),'6h_ok(>=300)':(g.n_6h>=300).sum(),'bars17-18':(g.n_1700_1800>0).sum()})))
print(r.groupby('dow').apply(lambda g: pd.Series({'evenings':len(g),'open15_ok':(g.n_first15>=10).sum(),'6h_ok':(g.n_6h>=300).sum()})))
r.to_csv(sys.argv[2],index=False)
