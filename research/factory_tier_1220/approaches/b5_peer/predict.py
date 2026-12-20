"""b5_peer predictor (frozen config chosen by family-grouped CV inside TRAIN; see NOTES.md / cv_summary.json).

Reads ft2/shared/inputs_k15.csv and inputs_k20.csv (+ TRAIN live lots for the peers' futures, + split.csv), writes
predictions_k15.csv / predictions_k20.csv: one row per setup per future window W in {28, 33, 35}:
  setup, k, W, pred_tier, pred_avg_r, p_remove, p_leverage  (+ tier / pred_avg aliases for scripts/score.py, split, peers)
Peers = TRAIN setups from OTHER groups only (a setup never sees its own group / twins); TEST rows never use other TEST
rows. Never opens ft2/shared/LOCKED. Educational only - not financial advice.
"""
import sys
import pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/b5_peer')
from peerlib import S, TIERS, card, eligible, peer_futures, predict_row

O = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/b5_peer'
CFG = dict(K=3, feats='rec_bt', bt=1, side_pen=0.0, fam_pen=0.0, pool='ext', minfut=8, wt='uni', rule='vote', own=0.3, alpha=1.0)  # FROZEN = cv_grid cfg 75

for k in (15, 20):
    I = pd.read_csv(f'{S}/inputs_k{k}.csv').set_index('setup')
    T = I[I.split == 'TRAIN']
    X = card(I, CFG, ref=T)
    Pk = peer_futures(k)
    rows = []
    for W in (28, 33, 35):
        for s in I.index:
            P = eligible(Pk, W, pd.concat([T, I.loc[[s]]]) if s not in T.index else T, s, CFG)
            prior = {t: (P.fut_tier == t).mean() for t in TIERS}
            r = predict_row(s, X, I, P, CFG, prior)
            rows.append(dict(setup=s, k=k, W=W, pred_tier=r['tier'], pred_avg_r=round(r['pred_avg'], 4),
                             p_remove=round(r['p_remove'], 3), p_leverage=round(r['p_leverage'], 3),
                             p_continue=round(r['p_continue'], 3), pred_wo_best=round(r['pred_wo'], 4),
                             tier=r['tier'], pred_avg=round(r['pred_avg'], 4), split=I.loc[s, 'split'], peers=r['peers']))
    pd.DataFrame(rows).to_csv(f'{O}/predictions_k{k}.csv', index=False)
    print('wrote', k, len(rows))
