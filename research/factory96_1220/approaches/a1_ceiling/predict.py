"""a1_ceiling contender: side prior + short 2-year-backtest prior + light shrink toward the first <=5 live sessions.
Reads only shared/features.csv; parameters frozen from TRAIN (cv.py, config bt+K500+sd0.08). Writes predictions.csv.
Educational only - not financial advice."""
import sys, numpy as np, pandas as pd
from scipy.stats import norm
S = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/f96/shared/features.csv'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/f96/a1_ceiling/predictions.csv'
# frozen from full-TRAIN fit (TRAIN setups with >= 15 active days, whole live record avg R after LR8 costs)
SIDE_MEAN = {'long': -0.1597, 'short': -0.1723}
BT_A, BT_B, BT_CAP = -0.1356, 0.9264, 0.05   # shorts with a 2-year backtest: -0.136 + 0.93 x bt avg (bt clipped +-0.5), capped +0.05
K = 500.0                                  # live weight w = n/(n+K) over the first <= 5 active days
SD_POST = 0.08                             # remaining uncertainty about the true edge (R/trade)
# P(avg R w/o best day > 0 over 40 sessions | true edge mu), simulated from TRAIN day structures (retest.py)
MU = np.array([-0.4, -0.375, -0.35, -0.325, -0.3, -0.275, -0.25, -0.225, -0.2, -0.175, -0.15, -0.125, -0.1, -0.075, -0.05, -0.025, 0.0, 0.025, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2, 0.225, 0.25, 0.275, 0.3, 0.325, 0.35, 0.375, 0.4]); PG = np.array([0.004, 0.0067, 0.0113, 0.01, 0.0107, 0.0167, 0.0267, 0.0273, 0.0307, 0.044, 0.05, 0.0807, 0.0987, 0.14, 0.1753, 0.2753, 0.354, 0.498, 0.6, 0.698, 0.7513, 0.8187, 0.846, 0.9007, 0.9227, 0.9433, 0.9607, 0.9727, 0.9807, 0.986, 0.9907, 0.988, 0.9933])
F = pd.read_csv(S)
m = F.side.map(SIDE_MEAN).astype(float).values
ok = ((F.side == 'short') & F.bt18_bt_avg.notna()).values
m = np.where(ok, np.minimum(BT_A + BT_B * F.bt18_bt_avg.clip(-0.5, 0.5).fillna(0).values, BT_CAP), m)
used = np.zeros(len(F), int); n = np.zeros(len(F)); e = np.zeros(len(F))
for k in (5, 4, 3, 2, 1):
    c = (used == 0) & F[f'e{k}_n'].notna().values & (F[f'e{k}_n'].fillna(0).values > 0)
    used[c] = k; n[c] = F.loc[c, f'e{k}_n'].values; e[c] = F.loc[c, f'e{k}_avg'].values
w = n / (n + K); m = (1 - w) * m + w * e
z = np.linspace(-3, 3, 25); wz = norm.pdf(z); wz /= wz.sum()
p = np.array([np.sum(wz * np.interp(mm + SD_POST * z, MU, PG)) for mm in m])
lab = np.where(p >= 0.5, 'GOOD', np.where(p >= 0.15, 'MIXED', 'BAD'))
pd.DataFrame(dict(setup=F.setup, p_good=p.round(4), pred_label=lab, pred_avg_r=m.round(4), uses_live_sessions=used)).to_csv(OUT, index=False)
print('wrote', OUT, len(F), pd.Series(lab).value_counts().to_dict())
