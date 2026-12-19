"""Load closed live lots (run 1) from the fetched journals with LR8 R (same logic as mcf/report/c20.read_journals)."""
import sqlite3, sys, pandas as pd
from pathlib import Path
J=Path('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/journals')
def load():
    from mcf.config import load_config
    from mcf.costs import cost_r_lr8
    cfg=load_config(); tr=[]
    for f in sorted(J.glob('*.db')):
        con=sqlite3.connect(f'file:{f}?mode=ro',uri=True)
        x=pd.read_sql("SELECT strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, meta, shares, pnl, pnl_adj, r_multiple FROM trades WHERE run_id=1 AND exit_time IS NOT NULL",con)
        con.close(); x['account']=f.stem; tr.append(x)
    t=pd.concat(tr,ignore_index=True)
    t['date']=t['date'].astype(str).str[:10]
    t['r']=cost_r_lr8(t,cfg).astype(float); t=t[t['r'].notna()]
    t['entry_time']=t['entry_time'].astype(str).str[:16]
    t['k']=t['strategy']+'|'+t['symbol']+'|'+t['date']+'|'+t['entry_time']
    return t.drop_duplicates('k').drop(columns='k').reset_index(drop=True)
if __name__=='__main__':
    t=load(); t.drop(columns=['meta']).to_parquet(sys.argv[1]); print(len(t), t.date.min(), t.date.max())
