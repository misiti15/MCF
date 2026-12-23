import pandas as pd, json
P=pd.read_csv('setups.csv'); names=set(P.setup)
T=pd.read_parquet('_all_live.parquet'); T=T[T.setup.isin(names)].copy()
cols=['setup','symbol','side','date','signal_time','entry_time','entry','stop','target','exit_time','exit','exit_reason','r','cost_r','r_raw','shares','pnl','pnl_adj','mae_r','mfe_r','slip_bps','account']
T=T[cols].sort_values(['date','entry_time']).reset_index(drop=True)
T.to_parquet('live_trades.parquet'); T.to_csv('live_trades.csv.gz',index=False)
S=pd.read_parquet('_all_signals.parquet'); S=S[S.setup.isin(names)]
S[S.run_id==1].drop(columns=['run_id']).to_parquet('live_signals.parquet')
print('live trades',len(T),'signals run1',(S.run_id==1).sum())
