import pandas as pd, numpy as np, sys
W='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/work/bt_vs_live'; sys.path.insert(0,W)
from ana_lib import spear, boot
D=pd.read_csv(W+'/bt_vs_live.csv'); se=D.live_se.to_numpy(float)
D['short']=(D.side=='short').astype(float)
D['sx']=D.short*D.bt_avg; D['lx']=(1-D.short)*D.bt_avg
D['sx2']=D.short*D.bt_avg_2xcost; D['lx2']=(1-D.short)*D.bt_avg_2xcost
M={'M0 constant':[],'M1 bt avg':['bt_avg'],'M2 bt avg 2x cost':['bt_avg_2xcost'],'M3 bt avg + cost/R':['bt_avg','bt_cost'],
   'M4 side + side x bt avg':['short','sx','lx'],'M5 side + side x bt 2x-cost':['short','sx2','lx2'],'M6 bt w/o best day':['bt_wo_best'],'M7 side only':['short']}
y=D.live_avg.to_numpy(float); w=1/(se**2+0.04**2)
rows=[]
for k,cols in M.items():
    X=np.c_[np.ones(len(D)),D[cols].to_numpy(float)] if cols else np.ones((len(D),1))
    pred=np.zeros(len(D))
    for i in range(len(D)):
        m=np.arange(len(D))!=i
        b=np.linalg.lstsq(X[m]*np.sqrt(w[m])[:,None],y[m]*np.sqrt(w[m]),rcond=None)[0]; pred[i]=X[i]@b
    D['pred_'+k[:2]]=pred
    mse=np.average((y-pred)**2,weights=w)
    rows.append(dict(model=k,loo_wmse=mse,loo_spearman=spear(pred,y) if cols else np.nan,
       top_quartile_live=np.mean(y[pred>=np.quantile(pred,0.75)]) if cols else np.nan,
       top_q_live_pos=np.mean(y[pred>=np.quantile(pred,0.75)]>0) if cols else np.nan,
       pred_pos_n=int((pred>0).sum()), pred_pos_live_pos=np.mean(y[pred>0]>0) if (pred>0).any() else np.nan))
R=pd.DataFrame(rows); R['skill_vs_M0']=1-R.loo_wmse/R.loo_wmse.iloc[0]
print(R.round(4).to_string()); R.to_csv(W+'/cv_models.csv',index=False)
D.to_csv(W+'/bt_vs_live_pred.csv',index=False)
# full-sample fit of M5 for the mapping table
X=np.c_[np.ones(len(D)),D[['short','sx2','lx2']].to_numpy(float)]
b=np.linalg.lstsq(X*np.sqrt(w)[:,None],y*np.sqrt(w),rcond=None)[0]; print('M5 coef (const, short, short x bt2x, long x bt2x):',b.round(3))
X=np.c_[np.ones(len(D)),D[['short','sx','lx']].to_numpy(float)]
b4=np.linalg.lstsq(X*np.sqrt(w)[:,None],y*np.sqrt(w),rcond=None)[0]; print('M4 coef (const, short, short x bt, long x bt):',b4.round(3))
# GEN screen vs bt rerun on common setups
S=pd.read_csv(W+'/screen_vs_live.csv')[['setup','scr_avg','scr_valid']]; G=D.merge(S,on='setup')
print('GEN common',len(G),'rho screen~bt',round(spear(G.scr_avg.to_numpy(float),G.bt_avg.to_numpy(float)),3),'screen mean',G.scr_avg.mean().round(3),'bt mean',G.bt_avg.mean().round(3),
 'rho live~screen',round(spear(G.scr_avg.to_numpy(float),G.live_avg.to_numpy(float)),3),'rho live~bt',round(spear(G.bt_avg.to_numpy(float),G.live_avg.to_numpy(float)),3),'live mean',G.live_avg.mean().round(3))
