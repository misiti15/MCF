import sqlite3,pandas as pd,json,numpy as np
c=sqlite3.connect('file:/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/prim/mcf-data-testing2.db?mode=ro',uri=True)
s=pd.read_sql("select day,ts,symbol,strategy,side,status,reason,info from signals where run_id=3 and status in ('shadow_skipped','shadow_entered') and day<='2026-12-21'",c)
s['mode']=[json.loads(i or '{}').get('mode') for i in s['info']]; s=s[s['mode']=='only']
t=pd.to_datetime(s.ts.str[:19]); s['m']=t.dt.hour*60+t.dt.minute
seats=pd.read_csv('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r1/shadowcap/s4_shadow_seats.csv'); o=seats[(seats['mode']=='only')&(seats.account=='testing2')]
keys=set(zip(o.strategy,o.day))
tr=pd.read_csv('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth/trades.csv'); L=tr[[k in keys for k in zip(tr.setup,tr.date)]].copy()
tt=pd.to_datetime(L.entry_time); L['m']=tt.dt.hour*60+tt.dt.minute
L['side_i']=np.where(L.side.astype(str).isin(['short','-1']),-1,1)
g={k:x for k,x in s.groupby(['strategy','day','symbol'])}
pol=pd.read_csv('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r1/shadowcap/s3_polls.csv'); pol=pol[pol.account=='testing2']; pt=pd.to_datetime(pol.t,format='%H:%M:%S'); pol['m']=pt.dt.hour*60+pt.dt.minute
pdays=set(pol.day); pm={d:set(x.m) for d,x in pol.groupby('day')}
out=[]
for r in L.itertuples():
    x=g.get((r.setup,r.date,r.symbol)); st='no_shadow_signal'; why=''
    if x is not None:
        y=x[(x.m-r.m).abs()<=2]
        if len(y): st=y.status.iloc[0]; why=str(y.reason.iloc[0])[:20]
    poll=None
    if r.date in pdays: poll=any((r.m+k) in pm[r.date] for k in (0,1))
    out.append((st,why if st=='shadow_skipped' else '',poll))
d=pd.DataFrame(out,columns=['st','why','t2_polled'])
print(d.groupby(['st','why']).size().sort_values(ascending=False).head(10))
print(d[d.t2_polled.notna()].groupby(['st','t2_polled']).size())
