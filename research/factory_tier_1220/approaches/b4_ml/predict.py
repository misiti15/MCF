"""b4_ml predict: regularised multinomial logistic / shallow gradient boosting / ridge-then-threshold, one config per
(k, W) chosen by family-grouped 5-fold CV inside TRAIN (max hit rate, tie -> smaller avg R error), refit on all TRAIN
rows, then predict every row of inputs_k15.csv / inputs_k20.csv.
Writes predictions_k15.csv / predictions_k20.csv (primary W = 33; one row per setup) and preds_score.csv
(setup,k,W,tier,pred_avg for W in 28/33/35, the score.py format), plus chosen_configs.json.
Educational only - not financial advice. Never reads shared/LOCKED/."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/b4_ml')
from common import *

OUT = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/b4_ml'
ALLF = sorted(set(sum(FEATS.values(), [])))
G = grid()


def select(D):
    ug = sorted(D.group.unique()); rng = np.random.default_rng(20261220); perm = rng.permutation(len(ug))
    fold = {ug[j]: i % 5 for i, j in enumerate(perm)}; f = D.group.map(fold).to_numpy()
    best = None
    for c in G:
        t = np.empty(len(D), object); a = np.zeros(len(D))
        for q in range(5):
            te = f == q; tr = ~te
            Xtr, med = X_of(D[tr], ALLF); Xte, _ = X_of(D[te], ALLF, med); cols = FEATS[c['fs']]
            tt, _, _, pa = fit_predict(c, Xtr[cols], D.y[tr], D.y_avg[tr], D.y_wob[tr], Xte[cols]); t[te] = tt; a[te] = pa
        key = (round((t == D.y.to_numpy()).mean(), 6), -np.abs(a - D.y_avg.to_numpy()).mean())
        if best is None or key > best[0]: best = (key, c)
    return best


rows, chosen = [], {}
for k in (15, 20):
    I = load_inputs(k)
    for W in (33, 35, 28):
        L = ext_labels(k, W)
        D = I.loc[I.index.intersection(L.index)].join(L); D = D[D.split == 'TRAIN']
        (hr, nmae), c = select(D)
        chosen[f'k{k}_w{W}'] = dict(cfg=cfg_name(c), cv5_hit=hr, cv5_mae=-nmae, n_train=len(D), tiers=D.y.value_counts().to_dict())
        Xtr, med = X_of(D, ALLF); Xall, _ = X_of(I, ALLF, med); cols = FEATS[c['fs']]
        t, pr, pl, pa = fit_predict(c, Xtr[cols], D.y, D.y_avg, D.y_wob, Xall[cols])
        for s, a, b, d, e in zip(I.index, t, pa, pr, pl):
            rows.append(dict(setup=s, k=k, W=W, tier=a, pred_avg=b, p_remove=d, p_leverage=e, split=I.loc[s, 'split']))
        print(k, W, chosen[f'k{k}_w{W}'], pd.Series(t).value_counts().to_dict(), flush=True)
P = pd.DataFrame(rows)
P[['setup', 'k', 'W', 'tier', 'pred_avg']].to_csv(f'{OUT}/preds_score.csv', index=False)
for k in (15, 20):
    q = P[(P.k == k) & (P.W == 33)].rename(columns={'tier': 'pred_tier', 'pred_avg': 'pred_avg_r'})
    q[['setup', 'k', 'W', 'pred_tier', 'pred_avg_r', 'p_remove', 'p_leverage', 'split']].to_csv(f'{OUT}/predictions_k{k}.csv', index=False)
json.dump(chosen, open(f'{OUT}/chosen_configs.json', 'w'), indent=1, default=str)
