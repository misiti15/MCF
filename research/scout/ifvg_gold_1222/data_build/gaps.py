import sys,pandas as pd
df=pd.read_parquet(sys.argv[1])
n=df.ts.dt.tz_localize(None)
g=n.diff().dt.total_seconds()/60
x=pd.DataFrame({'end':n[g>=30],'gap':g[g>=30]})
x['end_hm']=x.end.dt.strftime('%H:%M')
x['et_if_utc']=df.ts[g>=30].dt.tz_convert('America/New_York').dt.strftime('%H:%M')
x['et_if_ny7']=(x.end-pd.Timedelta(hours=7)).dt.strftime('%H:%M')
x['m']=x.end.dt.to_period('M')
print(x.groupby('m').agg(endlab=('end_hm',lambda s:s.value_counts().index[0]),et_utc=('et_if_utc',lambda s:','.join(sorted(set(s)))),ny7=('et_if_ny7',lambda s:','.join(sorted(set(s))))).to_string())
