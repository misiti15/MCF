import os
import sqlite3, json, sys
import pandas as pd, numpy as np
sys.path.insert(0,os.environ.get('WK08_CODE', '.'))
import res
from mcf.costs import with_cost_r
SEATS={"GEN-261227-01":"testing2","GEN-261220-02":"testingd","GEN-261227-02":"testinge","GEN-261221-18":"livelab"}
def trades(a,d0,d1):
    c=sqlite3.connect(f"file:{res.D}/{res.A[a]}?mode=ro",uri=True)
    t=pd.read_sql("select * from trades where run_id=1 and date>=? and date<=?",c,params=(d0,d1)); c.close()
    return with_cost_r(t)
if __name__=="__main__":
    for sid,a in SEATS.items():
        s=res.sig(a,'2026-12-01','2026-12-31'); s=s[s.strategy.str.startswith(sid)]
        t=trades(a,'2026-12-01','2026-12-31'); t=t[t.strategy.str.startswith(sid)]
        print('=====',s.strategy.iloc[0] if len(s) else sid,a)
        print(' days with signals',sorted(s.day.unique()))
        print(' status',dict(s.status.value_counts()),' reasons',dict(s[s.status=='skipped'].reason.str.replace(r'[0-9.]+','#',regex=True).value_counts()))
        if not len(t): continue
        t['lag_s']=(pd.to_datetime(t.entry_time,utc=True)-pd.to_datetime(t.signal_time,utc=True)).dt.total_seconds()
        t['stop_pct']=(t.entry-t.stop).abs()/t.entry*100
        print(t[['date','symbol','side','signal_time','entry_time','lag_s','entry','stop','target','stop_pct','slip_bps','exit_reason','r_raw','r_multiple','shares']].to_string(index=False)[:6000])
        print(' meta sample',str(t.meta.iloc[0])[:700])
        print(' sig info sample', str(s['info'].iloc[0])[:500])
