"""Frozen a9 rules (selected by LOGO CV on TRAIN, zero-GOOD-loss criterion). Shared by fit_params.py and predict.py."""
import numpy as np, pandas as pd
def tier(f):
    long=(f.side=='long'); bt=f.bt18_bt_wo_best
    r0=long & bt.notna() & (bt<=0.0)                              # REJECT_0: pre-live, 2-year backtest
    dt=f.e5_day_t; r5=dt.notna() & (dt<=-1.0)                     # REJECT_5: first 5 live sessions
    a5=(f.side=='short') & (f.e5_wo_best.fillna(-9)>0.1) & (f.e5_avg.fillna(-9)>0.2)   # ACCEPT_5 (failed CV; low trust)
    t=pd.Series('UNDECIDED',index=f.index)
    t[a5]='ACCEPT_5'; t[r5]='REJECT_5'; t[r0]='REJECT_0'
    return t
