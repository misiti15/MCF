"""a4_hier_bayes predict: hierarchical Bayes vetting score (side -> family group (fg) + crossed mechanism shrinkage,
plus 2-year backtest / bt_lab1104 / 2-year replay sample / parent record with side-specific calibrated weights).
Reads shared/features.csv (+ TRAIN live lots for the reference records), writes predictions.csv next to this script.
Main call uses 0 live sessions (chosen in grouped CV); p_good_k5 / pred_avg_r_k5 = same model + first 5 live days.
Educational only - not financial advice. Never reads shared/LOCKED/."""
import os, sys, json, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from hb import load_features, daily_from_lots, record_stats, hier_prior, fit_sources, apply_sources, live_update, S
from scipy.stats import norm
P=json.load(open(os.path.join(HERE,'params.json'))); cfg=P['best']
F=load_features()
sp=pd.read_csv(S+'/split.csv'); TR=set(sp[sp.split=='TRAIN'].setup)
FT=F[F.setup.isin(TR)].reset_index(drop=True)
lots=pd.read_parquet(S+'/live_lots_open.parquet',columns=['strategy','date','r'])
D=daily_from_lots(lots[lots.strategy.isin(TR)]); rec=record_stats(D)
# source calibration on all TRAIN setups (residuals vs hierarchy), as in CV
pm_tr,_=hier_prior(rec,FT,FT,cfg['taus']); rr=rec.reindex(FT.setup); ok=(rr.D>=5).values
model=fit_sources(FT[ok].reset_index(drop=True),pd.Series((rr.y.values-pm_tr.values)[ok]),
                  pd.Series((1/(rr.se.values**2+0.1**2))[ok]),cfg['srcs'],cfg['lam'])
# hierarchy prior: TEST/other rows use all TRAIN records; TRAIN rows leave their own group out
mu0=pd.Series(np.nan,index=F.setup); v0=mu0.copy()
pm,pv=hier_prior(rec,FT,F[~F.setup.isin(TR)],cfg['taus']); mu0[pm.index]=pm.values; v0[pv.index]=pv.values
for g,tt in F[F.setup.isin(TR)].groupby('group'):
    keep=set(FT.setup[FT.group!=g]); pm,pv=hier_prior(rec[rec.index.isin(keep)],FT[FT.setup.isin(keep)],tt,cfg['taus'])
    mu0[pm.index]=pm.values; v0[pv.index]=pv.values
mu=mu0.reindex(F.setup).values+apply_sources(F,model); v=v0.reindex(F.setup).values
a,b=P['probit_k0']; p0=norm.cdf(a+b*mu)
win5,_,_=live_update(F,mu,v,5,30,P['live']['sd_day'],P['live']['drift'])
has5=F['e5_avg'].notna().values
a5,b5=P['probit_k5']; p5=np.where(has5,norm.cdf(a5+b5*win5),np.nan)
lab=np.where(p0>=P['t_good'],'GOOD',np.where(p0>=P['t_mid'],'MIXED','BAD'))
out=pd.DataFrame(dict(setup=F.setup,p_good=np.round(p0,4),pred_label=lab,pred_avg_r=np.round(mu,4),uses_live_sessions=0,
    pred_label_t50=np.where(p0>=0.5,'GOOD','BAD'),p_good_k5=np.round(p5,4),pred_avg_r_k5=np.where(has5,np.round(win5,4),np.nan),
    split=F.setup.map(sp.set_index('setup').split),side=F.side))
out.to_csv(os.path.join(HERE,'predictions.csv'),index=False)
print(out.groupby(['split','pred_label']).size()); print(out.groupby('split')[['p_good','pred_avg_r','p_good_k5']].describe().T.round(3))
