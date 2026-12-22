import sys,pandas as pd,numpy as np
m=pd.read_parquet(sys.argv[1]); et=m.ts_et
# session date = ET date of 18:00 open + 6h shift: session_id = (et + 6h).date
sid=(et.dt.tz_localize(None)+pd.Timedelta(hours=6)).dt.date
m['sid']=sid
mod=et.dt.hour*60+et.dt.minute
m['asia']=(mod>=18*60)|(mod<0)  # 18:00-23:59
g=m.groupby('sid').agg(n=('close','size'),asia=('asia','sum'),first=('ts_et','min'),src=('src','first'))
g['first_hm']=g['first'].dt.strftime('%H:%M')
g['dow']=pd.to_datetime(g.index).day_name().str[:3]
g=g[g.dow.isin(['Mon','Tue','Wed','Thu','Fri'])]
g['year']=pd.to_datetime(g.index).year
g['open_ok']=g.first_hm.between('18:00','18:10')
g['asia_ok']=g.asia>=330
g['full_ok']=g.n>=1300
print(g.groupby('year')[['open_ok','asia_ok','full_ok']].agg(['sum','size']).to_string())
print('bad sessions sample:'); print(g[~(g.open_ok&g.asia_ok)].tail(30).to_string())
g.to_csv(sys.argv[2])
# source switch jumps
m['ret']=m.close.pct_change().abs()
sw=m.src.ne(m.src.shift())
print('max abs 1m ret overall',m.ret.max())
big=m[m.ret>0.01]; print('1m moves >1%:',len(big)); print(big[['ts_et','close','ret']].head(20).to_string())
