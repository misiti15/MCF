"""b6_bands frozen decision bands (chosen by family-grouped leave-one-group-out CV inside TRAIN, balanced-recall objective).
Reads inputs_k15.csv / inputs_k20.csv, writes predictions_k15.csv / predictions_k20.csv
(setup, pred_tier, pred_avg_r, p_remove, p_leverage) and preds_score.csv (setup,k,W,tier,pred_avg for scripts/score.py).
Each row is predicted from its OWN input row only; band calibration (pred_avg, p_*) comes from TRAIN labels only.
Educational only - not financial advice."""
import sys, numpy as np, pandas as pd
S='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/shared'
OUT='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/b6_bands'
# pred_avg_r = TRAIN median future avg R of the band (band with < 3 TRAIN setups: LEVERAGE borrows CONTINUE's).
# The bands, in plain words:
#  k=15: keep (CONTINUE) only if the 2-year replay sample, without its best day, is >= -0.30R/trade; otherwise REMOVE
#        (no 2-year replay = REMOVE). LEVERAGE if that holds AND live day-t over sessions 1-15 > 1 AND live avg R w/o top 2 days > 0.
#  k=20: keep (CONTINUE) only if the 2-year backtest rerun t-stat >= -2 (no backtest rerun = REMOVE); LEVERAGE as above
#        with the backtest condition.
#  The early live record (avg R w/o best day) did NOT earn a place: every CV-chosen threshold on it was "ignore it".
RULES={15:dict(col='rp2y_wo_best',Y=-0.30,Z=1.0),20:dict(col='bt18_bt_t',Y=-2.0,Z=1.0)}
def call(I,k):
    r=RULES[k]; v=I[r['col']].to_numpy(float); ok=~np.isnan(v)&(v>=r['Y'])
    lev=ok&(I.lv_day_t.to_numpy(float)>r['Z'])&(I.lv_wo_top2.to_numpy(float)>0)
    return np.where(~ok,'REMOVE',np.where(lev,'LEVERAGE','CONTINUE'))
def main(inputs_dir=S):
    A=pd.read_csv(f'{OUT}/aug_train_labels.csv'); allp=[]
    for k in (15,20):
        tr=A[A.k==k].set_index('setup').join(pd.read_csv(f'{S}/inputs_k{k}.csv').set_index('setup').drop(columns=['group']),rsuffix='_i')
        tb=call(tr,k); cal={}
        for b in ('REMOVE','CONTINUE','LEVERAGE'):
            m=tb==b; n=int(m.sum()); t=tr.tier[m]
            cal[b]=dict(avg=float(tr.fut_avg[m].median()) if n>=3 else (cal['CONTINUE']['avg'] if b=='LEVERAGE' and 'CONTINUE' in cal else float(tr.fut_avg.median())),
                        p_remove=((t=='REMOVE').sum()+1)/(n+3), p_leverage=((t=='LEVERAGE').sum()+1)/(n+3))
        I=pd.read_csv(f'{inputs_dir}/inputs_k{k}.csv')
        p=call(I,k)
        P=pd.DataFrame(dict(setup=I.setup,pred_tier=p,pred_avg_r=[cal[x]['avg'] for x in p],
                            p_remove=[cal[x]['p_remove'] for x in p],p_leverage=[cal[x]['p_leverage'] for x in p]))
        P.to_csv(f'{OUT}/predictions_k{k}.csv',index=False)
        for W in (28,33,35):
            allp.append(pd.DataFrame(dict(setup=P.setup,k=k,W=W,tier=P.pred_tier,pred_avg=P.pred_avg_r)))
        print(k,P.pred_tier.value_counts().to_dict(),{b:round(c['avg'],3) for b,c in cal.items()})
    pd.concat(allp).to_csv(f'{OUT}/preds_score.csv',index=False)
if __name__=='__main__':
    main(*sys.argv[1:])
