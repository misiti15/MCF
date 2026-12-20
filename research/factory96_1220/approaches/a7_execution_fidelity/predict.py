"""a7_execution_fidelity - F96 vetting predictor (research only; Educational only - not financial advice).

Score = side-specific. SHORTS: ridge regression of 15-session live avg R (LR8, TRAIN setups only) on five
EXECUTION-FIDELITY measures from the first <= 5 live sessions (no P/L used as an input):
  rate_dev   |log(live trades/session / backtest-or-screen trades/day)|      (e5_rate_vs_bt)
  slip       median entry slippage bps                                      (e5_slip_bps_med)
  cost_r     LR8 cost per trade in R                                         (e5_cost_r)
  flat_share share of trades closed by the end-of-day flatten (neither stop nor target)
  nsym       distinct symbols per trade
LONGS: TRAIN long mean (fidelity and backtest showed no stable signal for longs in grouped CV).
Reads shared/features.csv (+ shared/live_lots_open.parquet for the two lot-derived measures and TRAIN-only
y15 labels; TEST setups there are already cut at 5 active days). Writes predictions.csv next to this script.
Run with --cv to print grouped-CV metrics on TRAIN.
"""
import sys, os, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
S='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/f96/shared'
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'predictions.csv')
FID=['rate_dev','e5_slip_bps_med','e5_cost_r','fx_flat_share','fx_nsym_per_trade']
LAM=3.0; W_LAB=15

f=pd.read_csv(S+'/features.csv').set_index('setup')
sp=pd.read_csv(S+'/split.csv').set_index('setup')
L=pd.read_parquet(S+'/live_lots_open.parquet',columns=['strategy','symbol','date','exit_reason','r'])
rows={}
for s,g in L.groupby('strategy'):
    ds=sorted(g.date.unique()); e=g[g.date.isin(ds[:5])]
    r=dict(fx_flat_share=(e.exit_reason=='flatten').mean(), fx_nsym_per_trade=e.symbol.nunique()/len(e),
           k_used=min(5,len(ds)))
    if len(ds)>=W_LAB and sp.loc[s,'split']=='TRAIN':
        r['y']=g[g.date.isin(ds[:W_LAB])].r.mean()
        w=g[g.date.isin(ds[:W_LAB])]; dsum=w.groupby('date').r.sum(); dn=w.groupby('date').size(); b=dsum.idxmax()
        r['y_good']=int((dsum.sum()-dsum[b])/(dn.sum()-dn[b])>0)
    rows[s]=r
m=f.join(pd.DataFrame.from_dict(rows,orient='index')).join(sp[['split']])
m['rate_dev']=np.log(m.e5_rate_vs_bt.clip(0.05,20)).abs()
# a setup with < 5 sessions uses its e_k for the largest k available
for k in (4,3,2,1):
    for c,src in [('rate_dev',None),('e5_slip_bps_med',f'e{k}_slip_bps_med'),('e5_cost_r',f'e{k}_cost_r')]:
        if src is None:
            v=np.log(m[f'e{k}_rate_vs_bt'].clip(0.05,20)).abs()
        else: v=m[src]
        m[c]=m[c].fillna(v)

def fit_predict(tr,te):
    out=pd.Series(np.nan,index=te.index)
    for side in ['short','long']:
        a=tr[(tr.side==side)&tr.y.notna()]; b=te[te.side==side]; base=a.y.mean()
        if side=='long': out[b.index]=base; continue
        aa=a.dropna(subset=FID); mu=aa[FID].mean(); sd=aa[FID].std().replace(0,1)
        X=np.c_[np.ones(len(aa)),((aa[FID]-mu)/sd).values]; lam=np.eye(X.shape[1])*LAM; lam[0,0]=0
        w=np.linalg.solve(X.T@X+lam,X.T@aa.y.values)
        p=w[0]+((b[FID]-mu)/sd).fillna(0).values@w[1:]  # missing measure -> TRAIN mean (z=0)
        out[b.index]=pd.Series(p,index=b.index).fillna(base)
    return out,

def calib(tr_pred,tr_y,target_rate):
    # 1-feature logistic (Newton) of y_good on predicted avg, intercept shifted to target base rate
    x=tr_pred.values; y=tr_y.values.astype(float); b=np.zeros(2)
    for _ in range(50):
        z=b[0]+b[1]*x; p=1/(1+np.exp(-z)); W=p*(1-p)+1e-9
        H=np.array([[W.sum(),(W*x).sum()],[(W*x).sum(),(W*x*x).sum()]])+np.eye(2)*1e-3
        g=np.array([(y-p).sum(),((y-p)*x).sum()]); b=b+np.linalg.solve(H,g)
    lo,hi=-10,10
    for _ in range(60):
        c=(lo+hi)/2; r=(1/(1+np.exp(-(c+b[1]*x)))).mean()
        lo,hi=(c,hi) if r<target_rate else (lo,c)
    return lambda q:1/(1+np.exp(-((lo+hi)/2+b[1]*q)))

def label(p_good,pred):
    return np.where(p_good>=0.5,'GOOD',np.where((p_good>=0.2)|(pred>-0.03),'MIXED','BAD'))

TR=m[m.split=='TRAIN']
if '--cv' in sys.argv:
    from scipy.stats import spearmanr
    lab=pd.read_csv(S+'/labels_train.csv').set_index('setup')
    groups=TR.group.values; ug=np.unique(groups); perm=np.random.default_rng(7).permutation(ug)
    fold=pd.Series([dict(zip(perm,np.arange(len(perm))%6))[g] for g in groups],index=TR.index)
    P=pd.Series(np.nan,index=TR.index); PG=P.copy()
    for k in range(6):
        tr=TR[fold!=k]; te=TR[fold==k]; p=fit_predict(tr,te)[0]; P[te.index]=p
        ptr=fit_predict(tr,tr)[0]; ok=tr.y_good.notna()
        cal=calib(ptr[ok],tr.y_good[ok],0.118); PG[te.index]=cal(p)
    d=TR.join(lab[['w25_avg','w25_good','w30_avg','w30_good','w25_verdict','w30_verdict']]).assign(P=P,PG=PG)
    for W in (25,30):
        x=d[d[f'w{W}_good'].notna()]; call=(x.PG>=0.5).astype(int); g=x[f'w{W}_good']==1
        lbl=label(x.PG.values,x.P.values)
        print(f'W{W} n={len(x)} acc={(call==x[f"w{W}_good"]).mean():.3f} always-BAD={1-g.mean():.3f} '
              f'bal={0.5*(call[g].mean()+(1-call[~g]).mean()):.3f} recallGOOD={call[g].mean():.2f} '
              f'rejprec={(1-x[f"w{W}_good"][call==0]).mean():.3f} rho={spearmanr(x.P,x[f"w{W}_avg"])[0]:.3f} '
              f'MAE={(x.P-x[f"w{W}_avg"]).abs().mean():.3f} 3cls={(lbl==x[f"w{W}_verdict"].values).mean():.3f} '
              f'maxPG={x.PG.max():.2f} top20%goodrate={x[x.PG>=x.PG.quantile(.8)][f"w{W}_good"].mean():.2f}')
        print('   labels',pd.Series(lbl).value_counts().to_dict(),'truth',x[f'w{W}_verdict'].value_counts().to_dict())
    sys.exit()

P=fit_predict(TR,m)[0]; ptr=P[TR.index]; ok=TR.y_good.notna()
cal=calib(ptr[ok],TR.y_good[ok],0.118); PG=cal(P)
out=pd.DataFrame({'setup':m.index,'p_good':np.round(PG.values,4),'pred_label':label(PG.values,P.values),
                  'pred_avg_r':np.round(P.values,4),'uses_live_sessions':m.k_used.fillna(0).astype(int).values})
out.to_csv(OUT,index=False); print('wrote',OUT,len(out)); print(out.pred_label.value_counts().to_dict())
