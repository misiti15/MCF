import pandas as pd, numpy as np, json
from scipy.stats import spearmanr, binomtest
F='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/f96/'
S=F+'shared/'
A={'a1':'a1_ceiling','a2':'a2_recentwindow_bt','a3':'a3_replay_extended','a4':'a4_hier_bayes','a5':'a5_ml_classifier',
   'a6':'a6_robustness_feats','a7':'a7_execution_fidelity','a8':'a8_regime_match','a9':'a9_reject_rules'}
P={k:pd.read_csv(F+v+'/predictions.csv').set_index('setup') for k,v in A.items()}
idx=P['a1'].index
# ensembles (pre-registered)
comp=['a1','a2','a5','a6','a7','a8']
R=pd.concat({k:P[k].p_good.reindex(idx).rank(pct=True) for k in comp},axis=1)
e1=R.mean(axis=1)
q90,q50=e1.quantile(.9),e1.quantile(.5)
def mk(label,score,tier=None):
    return pd.DataFrame({'p_good':score,'pred_label':label})
E1=mk(np.where(e1>=q90,'GOOD',np.where(e1<=q50,'BAD','MIXED')),e1)
a9rej=P['a9'].tier.reindex(idx).isin(['REJECT_0','REJECT_5'])
a2g=P['a2'].pred_label.reindex(idx)=='GOOD'; a8g=P['a8'].pred_label.reindex(idx)=='GOOD'
E2=mk(np.where(a9rej,'BAD',np.where(a2g,'GOOD','MIXED')), np.where(a9rej,0,0.5)+0.5*P['a2'].p_good.reindex(idx).rank(pct=True))
E3=mk(np.where(a9rej|(e1<=q50),'BAD',np.where(a2g&a8g,'GOOD','MIXED')), np.where(a9rej,0,1)*e1)
for n,E in (('E1',E1),('E2',E2),('E3',E3)): E.index=idx; P[n]=E; E.to_csv(n+'_predictions.csv')
# reject flag per approach (BAD calls; a9 = tiers)
def rej(k):
    p=P[k]; return (p.pred_label=='BAD')
LT=pd.read_csv(S+'LOCKED/labels_test.csv').set_index('setup')
LR=pd.read_csv(S+'labels_train.csv').set_index('setup')
f=pd.read_csv(S+'features.csv').set_index('setup')[['is_fd','side']]
rng=np.random.default_rng(20261220)
rows=[]
def score(k,L,W,tag):
    p=P[k]; x=L[L[f'w{W}_good'].notna()].join(p[['p_good','pred_label']])
    n=len(x)
    if n==0: return None
    y=x[f'w{W}_good'].astype(int).values; g=(x.pred_label=='GOOD').values.astype(int); r=(x.pred_label=='BAD').values
    c=(y==g); acc=c.mean(); triv=(y==0).mean()
    gr=g[y==1].mean() if y.sum() else np.nan; br=(1-g[y==0]).mean()
    bal=np.nanmean([gr,br]) if y.sum() else np.nan
    rp=(y[r]==0).mean() if r.any() else np.nan
    rho=spearmanr(x.p_good,x[f'w{W}_avg']).correlation if n>2 else np.nan
    bs=[];bd=[];br_=[]
    for _ in range(4000):
        i=rng.integers(0,n,n); bs.append(c[i].mean()); bd.append(c[i].mean()-(y[i]==0).mean())
        if n>2:
            rr=spearmanr(x.p_good.values[i],x[f'w{W}_avg'].values[i]).correlation; br_.append(rr)
    bt=binomtest(int(c.sum()),n)
    ci=bt.proportion_ci(method='exact')
    d=dict(approach=k,split=tag,panel=f'W{W}',n=n,n_good=int(y.sum()),acc=acc,trivial=triv,gap=acc-triv,
           acc_ci_boot=f'{np.percentile(bs,2.5):.2f}-{np.percentile(bs,97.5):.2f}',acc_ci_exact=f'{ci.low:.2f}-{ci.high:.2f}',
           gap_ci=f'{np.percentile(bd,2.5):+.2f}..{np.percentile(bd,97.5):+.2f}',bal_acc=bal,good_recall=gr,
           n_good_calls=int(g.sum()),rej_prec=rp,rej_cov=r.mean(),n_rej=int(r.sum()),rho=rho,
           rho_ci=(f'{np.nanpercentile(br_,2.5):+.2f}..{np.nanpercentile(br_,97.5):+.2f}' if br_ else ''),
           meets96=bool(acc>=0.96 and (bal>0.5 if not np.isnan(bal) else False) and (gr>0 if not np.isnan(gr) else False)))
    rows.append(d); return d
for k in list(A)+['E1','E2','E3']:
    for W in (30,40,25): score(k,LT,W,'TEST')
    for W in (30,25): score(k,LR[LR.split=='TRAIN'],W,'TRAIN_insample')
T=pd.DataFrame(rows); T.to_csv('scores_all.csv',index=False)
pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
print(T[['approach','split','panel','n','n_good','acc','trivial','acc_ci_exact','gap_ci','bal_acc','good_recall','n_good_calls','rej_prec','rej_cov','rho','rho_ci','meets96']].round(3).to_string())
# reject precision vs coverage curves (score ordering) on TEST W30, W25 and TRAIN W30/W25 in-sample
cur=[]
for k in ['a2','a7','a8','a9','E1','E2','E3','a1']:
    for tag,L in (('TEST',LT),('TRAIN_insample',LR[LR.split=='TRAIN'])):
        for W in (30,25):
            x=L[L[f'w{W}_good'].notna()].join(P[k][['p_good']]).sort_values('p_good')
            y=x[f'w{W}_good'].astype(int).values
            for m in range(1,len(x)+1):
                cur.append(dict(approach=k,split=tag,panel=f'W{W}',cov=m/len(x),n_rej=m,prec=(y[:m]==0).mean(),base=(y==0).mean()))
pd.DataFrame(cur).to_csv('reject_curves.csv',index=False)
# per-setup TEST table
x=LT[['side','sessions_total','w25_good','w25_avg','w30_good','w30_avg','w40_good','w40_avg']].join(f[['is_fd']])
for k in list(A)+['E1','E2','E3']: x[k]=P[k].pred_label.reindex(x.index)
x.to_csv('test_calls.csv'); print(x[x.w30_good.notna()|x.w40_good.notna()].to_string())
print('E1 thresholds',q90,q50)
