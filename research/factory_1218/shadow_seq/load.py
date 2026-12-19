import sqlite3, glob, os, sys, re
import pandas as pd
S='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218'
sys.path.insert(0, S+'/code'); os.chdir(S+'/code')
from mcf.config import load_config
from mcf.costs import cost_r_lr8
cfg=load_config()
out=[]
for f in sorted(glob.glob(S+'/journals/*.db')):
    acct=os.path.basename(f)[:-3]
    con=sqlite3.connect(f)
    x=pd.read_sql("SELECT run_id, strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, meta, shares, pnl, pnl_adj, r_multiple FROM trades WHERE run_id IN (1,3) AND exit_time IS NOT NULL", con)
    con.close(); x['account']=acct; out.append(x)
t=pd.concat(out, ignore_index=True)
t['date']=t['date'].astype(str).str[:10]
t['r']=cost_r_lr8(t,cfg).astype(float)
t=t[t['r'].notna()]
ts=pd.to_datetime(t['entry_time'].astype(str),utc=True,format='mixed').dt.tz_convert('America/New_York')
t['m']=ts.dt.hour*60+ts.dt.minute
t['entry_time']=t['entry_time'].astype(str).str[:16]
t['mode']=t['meta'].astype(str).str.extract(r'mode=([a-z_]+)')[0]
t['kind']=t['run_id'].map({1:'live',3:'shadow'})
t['k']=t['kind']+'|'+t['strategy']+'|'+t['symbol']+'|'+t['date']+'|'+t['entry_time']
# live: identical signals once across accounts; shadow kept per account (dedupe within kind)
t=t.drop_duplicates('k').drop(columns=['k','meta'])
t.to_pickle(S+'/work/shadow_seq/trades.pkl')
print(t.groupby(['kind','mode'],dropna=False).agg(n=('r','size'),avg=('r','mean'),setups=('strategy','nunique')))
