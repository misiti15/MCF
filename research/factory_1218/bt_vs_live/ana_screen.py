import pandas as pd, numpy as np, sys
sys.path.insert(0,'/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/work/bt_vs_live')
from ana_lib import *
W='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/work/bt_vs_live'
L=pd.read_csv(W+'/live_per_setup.csv'); SC=pd.read_csv(W+'/screen_src.csv')
D=L.merge(SC,on='setup')
D['scr_agree']=((D.scr_train>0)&(D.scr_valid>0)).astype(int)
D['scr_min']=D[['scr_train','scr_valid']].min(axis=1)
D['scr_regime_min']=D[['scr_up','scr_down']].min(axis=1)
D['scr_exc_min']=D[['scr_excess_tr','scr_excess_va']].min(axis=1)
D['scr_shrunk']=D.scr_n/(D.scr_n+150)*D.scr_avg+150/(D.scr_n+150)*(-0.10)
D.to_csv(W+'/screen_vs_live.csv',index=False)
print(HDR)
for c,lab in [('scr_avg','2-year screen all-period avg R'),('scr_valid','2-year screen VALID avg R'),('scr_train','screen TRAIN avg R')]:
    print(fmt(summary(D,c,lab)))
print()
feats=['scr_avg','scr_t','scr_train','scr_valid','scr_valid_t','scr_train_t','scr_agree','scr_min','scr_up','scr_down','scr_flat','scr_regime_min','scr_excess_tr','scr_excess_va','scr_exc_min','scr_n','scr_per_day','scr_score','scr_shrunk']
rows=[]
for f in feats:
    rows.append(dict(feature=f, rho_live_avg=spear(D[f].to_numpy(float),D.live_avg.to_numpy(float)),
       rho_live_wo=spear(D[f].to_numpy(float),D.live_wo_best.to_numpy(float)),
       rho_live_day_t=spear(D[f].to_numpy(float),D.live_day_t.to_numpy(float)),
       ci=boot(lambda q: spear(q[f].to_numpy(float),q.live_avg.to_numpy(float)),D,1000)))
F=pd.DataFrame(rows); print(F.round(3).to_string())
F.to_csv(W+'/screen_features.csv',index=False)
print(D.groupby('side')[['scr_avg','live_avg']].agg(['mean','count']).round(3))
print(D.groupby('geom')[['scr_avg','live_avg']].agg(['mean','count']).round(3))
print(D.groupby('window')[['scr_avg','live_avg']].agg(['mean','count']).round(3))
print('live>0 setups', (D.live_avg>0).sum(), 'of', len(D)); print(D.sort_values('live_avg',ascending=False)[['setup','live_n','live_avg','live_wo_best','scr_avg','scr_valid','scr_t']].head(10).to_string())
