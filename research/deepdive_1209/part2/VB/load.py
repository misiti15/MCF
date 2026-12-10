import pandas as pd, numpy as np
PK='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/pack'
FE=['setup','date','symbol','side','tod','gap_pct','atr_d','price','adv20_usd','vwap_dist_pct','from_open_pct','or_range_atr','spy_from0930_pct','spy_rv20','r_lr8']
bt=pd.read_csv(PK+'/bt_trades.csv.gz',low_memory=False,usecols=lambda c: c in FE+['sim_split','book_proxy_ok','atr_pct'])
assert not ((bt.date>='2024-11-01')&(bt.date<='2025-02-28')).any()
bt=bt[bt.book_proxy_ok].copy(); bt['atrp']=bt.atr_d/bt.price*100
lv=pd.read_csv(PK+'/live_trades.csv.gz',low_memory=False)
lv=lv[(lv.window=='LIVE_OOS_1102_1208')&lv.dup_first].copy(); lv['atrp']=lv.atr_d/lv.price*100
bt.to_pickle('bt.pkl'); lv.to_pickle('lv.pkl')
print(bt.shape, lv.shape, bt.sim_split.value_counts().to_dict())
for c in ['tod','vwap_dist_pct','spy_from0930_pct','gap_pct','atrp','atr_pct','or_range_atr','adv20_usd']:
    print(c, bt[c].describe()[['25%','50%','75%']].round(3).tolist(), lv[c].describe()[['25%','50%','75%']].round(3).tolist())
print('bt tod<950 with or_range', (bt.tod<950).mean(), ' live', (lv.tod<950).mean())
