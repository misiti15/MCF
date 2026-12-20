"""b2_replay_anchor: live first-k record + Session replay on/before day k (replay R minus 0.05R haircut =
measured optimism ~0.03 + 0.02), replay trades weighted 0.5, shrunk toward the TRAIN future median with kappa = 400
trades; tier from predicted avg R w/o best day = pred avg - TRAIN median (avg - w/o best) gap.
Settings frozen from family-grouped CV inside TRAIN (cv.py; 90 configs per k). Educational only - not financial advice.

Usage: python predict.py [inputs_dir] [out_dir]
Writes predictions_k15.csv / predictions_k20.csv (setup, pred_tier, pred_avg_r, p_remove, p_leverage) and
predictions_long.csv (setup, k, W, tier, pred_avg) for scripts/score.py.
"""
import sys, numpy as np, pandas as pd
from scipy.stats import norm

INP = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/shared'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/b2_replay_anchor'
KAPPA, W_RP, HAIRCUT = 400.0, 0.5, 0.05
# frozen from TRAIN pseudo-labels (TRAIN groups' open lots, future = live sessions k+1..min(have, W))
FIT = {(15, 33): dict(mu=-0.1305, gap=0.0904, sd=0.2061), (15, 35): dict(mu=-0.1364, gap=0.0895, sd=0.2081),
       (20, 33): dict(mu=-0.1419, gap=0.0944, sd=0.2292), (20, 35): dict(mu=-0.1416, gap=0.0934, sd=0.2330)}
FIT[(15, 28)] = FIT[(15, 33)]; FIT[(20, 28)] = FIT[(20, 33)]


def predict(I, k, W):
    f = FIT[(k, W)]
    rn = I.rp_n.fillna(0).astype(float) * W_RP
    ra = (I.rp_avg - HAIRCUT).fillna(0.0)
    n = I.lv_n.astype(float) + rn
    anchor = (I.lv_n * I.lv_avg + rn * ra) / n
    pa = f['mu'] + n / (n + KAPPA) * (anchor - f['mu'])
    pw = pa - f['gap']
    tier = np.where(pw <= -0.05, 'REMOVE', np.where((pw > 0.03) & (pa > 0), 'LEVERAGE', 'CONTINUE'))
    p_remove = norm.cdf((-0.05 - pw) / f['sd'])
    p_lev = 1 - norm.cdf((0.03 - pw) / f['sd'])
    return pd.DataFrame({'setup': I.setup, 'pred_tier': tier, 'pred_avg_r': pa.round(4),
                         'p_remove': np.round(p_remove, 3), 'p_leverage': np.round(p_lev, 3)})


long = []
for k in (15, 20):
    I = pd.read_csv(f'{INP}/inputs_k{k}.csv')
    predict(I, k, 33).to_csv(f'{OUT}/predictions_k{k}.csv', index=False)
    for W in (28, 33, 35):
        p = predict(I, k, W)
        long.append(pd.DataFrame({'setup': p.setup, 'k': k, 'W': W, 'tier': p.pred_tier, 'pred_avg': p.pred_avg_r}))
pd.concat(long).to_csv(f'{OUT}/predictions_long.csv', index=False)
print('written', OUT)
