"""a3_replay_extended - REPLAY AS SYNTHETIC LIVE (variant: replay-as-substitute, NOT point-in-time).
Reads f96/shared/features.csv (setup list, side) + this folder's replay_record.csv (Session replay 11-17..12-18:
aslive cache as traded + this study's Graveyard set replay) + params.json (frozen on TRAIN). Writes predictions.csv.
Score = house shrinkage (C3-BAR2: n/(n+150) * x + 150/(n+150) * -0.10) of the replay's avg R w/o best day after a
haircut (measured replay optimism ~+0.02..0.05R -> 0.04R). GOOD if score > 0. No live session is used (0).
Setups with no replay record fall back to the base rate (BAD, p = TRAIN base rate, avg = TRAIN mean).
Educational only - not financial advice."""
import json, math, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
SH = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/f96/shared'
P = json.load(open(os.path.join(HERE, 'params.json')))
f = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else os.path.join(SH, 'features.csv'), usecols=['setup', 'side'])
rp = pd.read_csv(os.path.join(HERE, 'replay_record.csv'))
fc = pd.read_csv(os.path.join(SH, 'features_concurrent.csv'),
                 usecols=['setup', 'label_w25_share_after_1117', 'label_w30_share_after_1117', 'label_w40_share_after_1117'])
d = f.merge(rp, on='setup', how='left').merge(fc, on='setup', how='left')
k, prior, hc = P['k'], P['prior'], P['haircut']
n = d['rp_n'].fillna(0).astype(float)
has = (n >= P['min_trades'])
wob = (d['rp_wo_best'] - hc).where(d['rp_wo_best'].notna(), d['rp_avg'] - hc)
score = np.where(has, n / (n + k) * wob.fillna(prior) + k / (n + k) * prior, np.nan)
avg_s = np.where(has, n / (n + k) * (d['rp_avg'] - hc).fillna(prior) + k / (n + k) * prior, np.nan)
a, b = P['platt_a'], P['platt_b']
p = np.where(has, 1 / (1 + np.exp(-(a + b * np.nan_to_num(score)))), P['base_rate'])
lab = []
for i in range(len(d)):
    if not has[i]:
        lab.append('BAD'); continue
    if score[i] > 0 and (d['rp_day_t'].iloc[i] if pd.notna(d['rp_day_t'].iloc[i]) else 0) > 0.5:
        lab.append('GOOD')
    elif score[i] <= 0 and avg_s[i] <= 0:
        lab.append('BAD')
    else:
        lab.append('MIXED')
out = pd.DataFrame(dict(setup=d['setup'], p_good=np.round(p, 4), pred_label=lab,
                        pred_avg_r=np.round(np.where(has, avg_s, P['mean_avg']), 4), uses_live_sessions=0,
                        replay_trades=n.astype(int), replay_sessions=d['rp_cfg_sessions'].fillna(0).astype(int),
                        replay_src=d['rp_src'].fillna('none (base-rate fallback)'),
                        label_w25_overlap=d['label_w25_share_after_1117'], label_w30_overlap=d['label_w30_share_after_1117'],
                        variant='replay-as-substitute (Session replay 11-17..12-18; NOT point-in-time; may overlap label windows)'))
out.to_csv(os.path.join(HERE, 'predictions.csv'), index=False)
print('wrote', len(out), 'rows; GOOD', (out.pred_label == 'GOOD').sum(), 'MIXED', (out.pred_label == 'MIXED').sum(),
      'with replay', int(has.sum()), '| Educational only - not financial advice.')
