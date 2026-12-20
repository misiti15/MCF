"""Load closed Live lots (run 1) from all 10 account journals, LR8 R, identical signals once (factory_1218 logic)."""
import sqlite3, sys, os, glob, pandas as pd
W='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/rookie1219'
sys.path.insert(0, W+'/code'); os.chdir(W+'/code')
from mcf.config import load_config
from mcf.costs import cost_r_lr8
cfg=load_config(); tr=[]
for f in sorted(glob.glob(W+'/journals/*.db')):
    con=sqlite3.connect(f'file:{f}?mode=ro',uri=True)
    x=pd.read_sql("SELECT strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, meta, shares, pnl, pnl_adj, r_multiple FROM trades WHERE run_id=1 AND exit_time IS NOT NULL",con)
    con.close(); x['account']=os.path.basename(f)[:-3]; tr.append(x)
t=pd.concat(tr,ignore_index=True)
t['date']=t['date'].astype(str).str[:10]
t=t[t.date<='2026-12-18']
t['r']=cost_r_lr8(t,cfg).astype(float)
print('nan R', t.r.isna().sum())
t=t[t['r'].notna()]
t['entry_time']=t['entry_time'].astype(str).str[:16]
t['k']=t['strategy']+'|'+t['symbol']+'|'+t['date']+'|'+t['entry_time']
n0=len(t); t=t.drop_duplicates('k').drop(columns=['k','meta']).reset_index(drop=True)
print('lots',n0,'dedup',len(t),t.date.min(),t.date.max(),'setups',t.strategy.nunique())
t.to_pickle(W+'/work/trades.pkl')
