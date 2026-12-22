import sys,pandas as pd
df=pd.read_parquet(sys.argv[1]);df['et']=df.ts.dt.tz_convert('America/New_York')
for d in sys.argv[2:]:
  s=pd.Timestamp(d+' 15:30',tz='America/New_York');e=s+pd.Timedelta(hours=7)
  x=df[(df.et>=s)&(df.et<e)]
  g=x.et.diff().dt.total_seconds()/60
  print(d,pd.Timestamp(d).day_name(),'n=',len(x),'first',x.et.min(),'last',x.et.max())
  print('  gaps:',[(str(t.time()),int(m)) for t,m in zip(x.et[g>2],g[g>2])])
