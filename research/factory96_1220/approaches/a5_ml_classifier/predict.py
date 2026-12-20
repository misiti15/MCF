"""a5_ml_classifier final predictor (frozen 2026-12-20 from nested leave-family-out CV inside TRAIN).
Model: E3 feature set (pre-live backtest/replay/parent/deflation priors + early-live e1..e3), standardised,
L2 logistic regression C=1.0 class_weight=balanced -> p_good; Ridge(alpha=3) -> pred_avg_r.
Trained on TRAIN setups only (aux label from live_lots_open: first min(N,30) active days, N>=15).
Never reads LOCKED/. Educational only - not financial advice."""
import sys, os, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression, Ridge
from common import S, aux_labels, build_X

P0=['short','is_fd','bt_avg','bt_t','bt_have','rp_avg','rp_have','par_avg','defl_t','short_bt']
EL=['e_avg','e_wo_best','e_gross_avg','e_cost_r','e_win','e_tps','e_day_t']
COLS=P0+EL
T_GOOD, T_BAD = 0.44, 0.20   # from TRAIN OOF (top ~20% / ~70% quantiles of p)

def main(out=None):
    f=pd.read_csv(S+'/features.csv')
    X,k=build_X(f,'E3')
    a=aux_labels()
    D=a.merge(pd.concat([f[['setup']],X[COLS]],axis=1),on='setup')
    clf=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),
                      LogisticRegression(C=1.0,class_weight='balanced',max_iter=2000)).fit(D[COLS].values,D.aux_good.values)
    reg=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),Ridge(alpha=3.0)).fit(D[COLS].values,D.aux_avg.values)
    p=clf.predict_proba(X[COLS].values)[:,1]
    lab=np.where(p>=T_GOOD,'GOOD',np.where(p<T_BAD,'BAD','MIXED'))
    o=pd.DataFrame(dict(setup=f.setup,p_good=p.round(4),pred_label=lab,
                        pred_avg_r=reg.predict(X[COLS].values).round(4),uses_live_sessions=k.clip(0,3).astype(int)))
    out=out or os.path.join(os.path.dirname(os.path.abspath(__file__)),'predictions.csv')
    o.to_csv(out,index=False); print('wrote',out,len(o),o.pred_label.value_counts().to_dict())

if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else None)
