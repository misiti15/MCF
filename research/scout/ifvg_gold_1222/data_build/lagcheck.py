import sys,json,pandas as pd,numpy as np
m=pd.read_parquet(sys.argv[1]); g=json.load(open(sys.argv[2]))
gl=pd.Series([c for t,c in g],index=pd.to_datetime([t for t,c in g],utc=True))
gl=gl[~gl.index.duplicated()]
gold=m.set_index('utc').close
et=gl.index.tz_convert('America/New_York')
mask=(et.hour>=9)&((et.hour<16))&~((et.hour==9)&(et.minute<30))
gl=gl[mask]
sid=(et[mask].tz_localize(None)+pd.Timedelta(hours=6)).date
res=[]
for d,s in gl.groupby(sid):
  idx=pd.date_range(s.index.min(),s.index.max(),freq='min')
  r1=s.reindex(idx).ffill().pct_change()
  out={}
  for lag in (-180,-120,-60,0,60,120,180):
    r2=gold.reindex(idx+pd.Timedelta(minutes=lag)).ffill().pct_change()
    out[lag]=np.corrcoef(np.nan_to_num(r1.values[1:]),np.nan_to_num(r2.values[1:]))[0,1]
  b=max(out,key=lambda k:-1 if np.isnan(out[k]) else out[k])
  res.append((d,b,out[b],out[0]))
r=pd.DataFrame(res,columns=['sid','best_lag','corr_best','corr0'])
r.to_csv(sys.argv[3],index=False)
print(len(r),r.best_lag.value_counts().to_dict());print('corr0 median',r.corr0.median())
bad=r[r.best_lag!=0];print(bad.to_string())
