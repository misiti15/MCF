"""b3_trend frozen predictor (FT2). Educational only - not financial advice.

Reads inputs_k15.csv / inputs_k20.csv (setup list, k_date, split) and the matching *_open_k{k} live lots, computes each
setup's record over its first k live sessions, fits the frozen model on TRAIN setups only (rows: each TRAIN setup with
>= k+6 live sessions; target = its future record k+1..min(33, sessions)), and writes predictions_k{k}.csv
(setup, split, pred_tier, pred_avg_r, pred_wo_best, p_remove, p_leverage) plus preds_score_k{k}.csv (setup,k,W,tier,pred_avg
for scripts/score.py, the same call for W = 28 / 33 / 35).

Frozen config (chosen by leave-one-family-out CV inside TRAIN, 128 configurations tried, see NOTES.md):
  data = exact k, min 6 future sessions; features = LEVEL (avg R, avg R w/o best day) + side; ridge alpha = 100 on
  standardised features clipped at +-3; targets clipped at +-0.6; weights sqrt(future sessions); intercept moved to the
  median training residual. The shape features (trend, drawdown, consistency, trades/session stability, cost drift)
  did NOT survive CV, so the frozen model does not use them (they are still computed and written for reference).
Tier = pre-registered thresholds on (pred_avg_r, pred_wo_best). p_remove / p_leverage = normal approximation with the
CV residual sd of the w/o-best-day prediction.
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np, pandas as pd
from scipy.stats import norm
from feats import S, shape, future, tier, load_lots
from cv import Ridge, LEVEL, SHAPE

ALPHA = 100; MIN_FUT = 6; YCAP = 0.6
COLS = LEVEL + ['short']
RESID_SD = {15: None, 20: None}  # filled from TRAIN CV residuals below


def rows_for(k):
    I = pd.read_csv(f'{S}/inputs_k{k}.csv')
    L = load_lots(k); G = dict(tuple(L.groupby('strategy')))
    feats, train = [], []
    for _, r in I.iterrows():
        g = G[r.setup]; h = g[g.date <= r.k_date]
        assert h.date.nunique() == k, r.setup
        f = dict(setup=r.setup, split=r.split, group=r.group, short=int(r.side == 'short'))
        f.update(shape(h, k)); feats.append(f)
    for s, g in G.items():  # training rows: TRAIN setups only (their open lots are the full record to 12-18)
        sp = I.loc[I.setup == s, 'split']
        if not len(sp) or sp.iloc[0] != 'TRAIN':
            continue
        ds = sorted(g.date.unique())
        if len(ds) < k + MIN_FUT:
            continue
        f = dict(setup=s, group=I.loc[I.setup == s, 'group'].iloc[0], short=int(g.side.iloc[0] == 'short'))
        f.update(shape(g[g.date <= ds[k - 1]], k)); f.update(future(g, ds, k, min(33, len(ds))))
        train.append(f)
    return pd.DataFrame(feats), pd.DataFrame(train)


def fit(tr):
    w = np.sqrt(tr.fut_days.values.astype(float))
    yw = tr.fut_wo.clip(-YCAP, YCAP).fillna(tr.fut_avg).values; ya = tr.fut_avg.clip(-YCAP, YCAP).values
    mw = Ridge(COLS, ALPHA).fit(tr, yw, w); ma = Ridge(COLS, ALPHA).fit(tr, ya, w)
    sw = np.median(yw - mw.predict(tr)); sa = np.median(ya - ma.predict(tr))
    return lambda D: (mw.predict(D) + sw, ma.predict(D) + sa)


def cv_sd(tr):
    res = []
    for gname in tr.group.unique():
        te = tr[tr.group == gname]; f = fit(tr[tr.group != gname])
        pw, _ = f(te); res += list(te.fut_wo.clip(-YCAP, YCAP).fillna(te.fut_avg).values - pw)
    return float(np.std(res))


def main():
    for k in (15, 20):
        X, tr = rows_for(k)
        f = fit(tr); sd = cv_sd(tr)
        pw, pa = f(X)
        out = X[['setup', 'split']].copy()
        out['pred_avg_r'] = pa; out['pred_wo_best'] = pw
        out['pred_tier'] = [tier(a, w) for a, w in zip(pa, pw)]
        out['p_remove'] = norm.cdf((-0.05 - pw) / sd)
        out['p_leverage'] = 1 - norm.cdf((0.03 - pw) / sd)
        for c in ('trend', 'dd_per_trade', 'in_dd_end', 'green', 'worst_day_pt', 'tps_cv', 'tps_drift', 'cost_drift'):
            out['shape_' + c] = X[c].values  # reference only, not used by the frozen model
        out = out[['setup', 'split', 'pred_tier', 'pred_avg_r', 'p_remove', 'p_leverage', 'pred_wo_best'] +
                  [c for c in out if c.startswith('shape_')]]
        out.to_csv(f'{HERE}/predictions_k{k}.csv', index=False)
        sc = pd.concat([out.assign(k=k, W=W) for W in (28, 33, 35)])
        sc.rename(columns={'pred_tier': 'tier', 'pred_avg_r': 'pred_avg'})[['setup', 'k', 'W', 'tier', 'pred_avg']] \
            .to_csv(f'{HERE}/preds_score_k{k}.csv', index=False)
        print(f'k={k}: {len(out)} setups predicted, {len(tr)} TRAIN fit rows, CV resid sd {sd:.3f}, tiers',
              out.pred_tier.value_counts().to_dict(), 'pred_avg range', round(pa.min(), 3), round(pa.max(), 3))


if __name__ == '__main__':
    main()
