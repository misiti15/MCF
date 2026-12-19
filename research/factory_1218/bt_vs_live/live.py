import sqlite3, sys, pandas as pd, numpy as np
S='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218'
sys.path.insert(0, S+'/code')
from mcf.config import load_config
from mcf.costs import cost_r_lr8
cfg=load_config()
accts=['primary','testing','testing2','gen','graveyard','livelab','explore1','testingd','testinge','testingf']
tr=[]
for a in accts:
    con=sqlite3.connect(f'{S}/journals/{a}.db')
    x=pd.read_sql("SELECT strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, meta, shares, pnl, pnl_adj, r_multiple FROM trades WHERE run_id=1 AND exit_time IS NOT NULL", con)
    x['account']=a; tr.append(x)
t=pd.concat(tr,ignore_index=True)
t['date']=t['date'].astype(str).str[:10]
t['r']=cost_r_lr8(t,cfg).astype(float)
t=t[t['r'].notna()]
t['entry_time']=t['entry_time'].astype(str).str[:16]
t['k']=t['strategy']+'|'+t['symbol']+'|'+t['date']+'|'+t['entry_time']
t=t.drop_duplicates('k')
t[['strategy','symbol','side','date','entry_time','account','r']].to_parquet(S+'/work/bt_vs_live/live_trades.parquet')
print(len(t), t.date.min(), t.date.max(), t.strategy.nunique())
