import pandas as pd, numpy as np, sys
W='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/work/bt_vs_live'; C='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/code'
sys.path.insert(0,W); from ana_lib import *
L=pd.read_csv(W+'/live_per_setup.csv')
pv=pd.read_csv(W+'/prior_bt_lab1104.csv'); D=L.merge(pv,on='setup'); D['bt2y_n']=D.bt2y_n.astype(float)
rs=pd.read_csv(C+'/research/history2y/rescore.csv'); R=L.merge(rs,on='setup')
rp=pd.read_csv(C+'/research/replay2y/per_setup.csv'); rp=rp.groupby('setup').apply(lambda g: pd.Series({'rp_avg':np.average(g.rp_avg_r,weights=g.rp_trades) if g.rp_trades.sum()>0 else np.nan,'rp_n':g.rp_trades.sum()})).reset_index()
P=L.merge(rp[rp.rp_n>=10],on='setup')
print(HDR)
print(fmt(summary(D,'bt2y','2-year backtest (bt_lab1104 lists, 11-04)')))
print(fmt(summary(R,'exp_r','2-year backtest (history2y rescore)')))
print(fmt(summary(R,'unseen_exp','  rescore unseen-period exp R')))
print(fmt(summary(P,'rp_avg','2-year replay sample (7 sessions; replay2y)')))
for c in ['t','wf_share_pos','dsr','ex_best_day','green_days','up_exp','down_exp','unseen_t','n']:
    print(c, round(spear(R[c].to_numpy(float),R.live_avg.to_numpy(float)),3), len(R))
D.to_csv(W+'/prior_bt_vs_live.csv',index=False)
