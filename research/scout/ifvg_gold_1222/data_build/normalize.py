import sys,json,pandas as pd,numpy as np
raw,recent,out=sys.argv[1:4]
df=pd.read_parquet(raw)
df['lab']=df.ts.dt.tz_localize(None)
df=df.sort_values('lab').reset_index(drop=True)
g=df.lab.diff().dt.total_seconds().div(60).fillna(1e9)
df['sess']=(g>=30).cumsum()
starts=df.groupby('sess').lab.first()
offs={};log=[]
prev=None
for s,L in starts.items():
    hit=None
    for o in (0,1,2,3,4):
        et=(L-pd.Timedelta(hours=o)).tz_localize('UTC').tz_convert('America/New_York')
        m=et.hour*60+et.minute
        if 18*60<=m<18*60+10: hit=o;break
    if hit is None:
        hit=prev if prev is not None else 2; kind='inherit'
    else: kind='anchor'
    offs[s]=hit;prev=hit;log.append((str(L),hit,kind))
df['off']=df.sess.map(offs)
df['utc']=(df.lab-pd.to_timedelta(df.off,unit='h')).dt.tz_localize('UTC')
lg=pd.DataFrame(log,columns=['label_start','offset_h','kind'])
print(lg.kind.value_counts().to_dict(), lg.groupby('kind').offset_h.value_counts().to_dict())
print(lg[lg.kind=='inherit'].to_string())
# last date with nonzero offset
lg['d']=pd.to_datetime(lg.label_start)
print('last nonzero offset',lg[lg.offset_h>0].d.max(),' first zero-offset anchor',lg[(lg.offset_h==0)&(lg.kind=='anchor')].d.min())
a=df[['utc','open','high','low','close']].assign(src='repo1')
j=json.load(open(recent))
rows=[r for d,v in j['days'].items() for r in v]
b=pd.DataFrame(rows,columns=['t','open','high','low','close'])
b['utc']=pd.to_datetime(b.t,unit='s',utc=True);b=b.drop(columns='t').assign(src='duka_recent')
b=b[b.utc>a.utc.max()]
m=pd.concat([a,b]).drop_duplicates('utc',keep='first').sort_values('utc').reset_index(drop=True)
m['ts_et']=m.utc.dt.tz_convert('America/New_York')
print(len(m),m.ts_et.min(),m.ts_et.max(),m.src.value_counts().to_dict())
lg.to_csv(out.replace('.parquet','_offsets.csv'),index=False)
m.to_parquet(out)
