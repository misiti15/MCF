"""b1_shrink frozen predictor (FT2). Educational only - not financial advice.

Prediction of a setup's FUTURE avg R per trade (live sessions k+1..33) from its first k live sessions:
    pred_avg = w * trim_k + (1 - w) * prior,   w = days / (days + (0.61 / 0.04)^2)   (~6% at 15 sessions, ~8% at 20)
    trim_k  = avg R per trade over the first k sessions with the best AND the worst session left out (robust live stat)
    prior   = side line on the 2-year backtest rerun (bt18_bt_avg): a_side + b_side * bt (b >= 0), capped at +0.05R;
              side average of TRAIN futures when there is no backtest.  Fitted on TRAIN setups only (k = 15 rows,
              used for both k), never on TEST rows.
    pred_wo = pred_avg + delta (TRAIN median of future [w/o best day - avg]); tier = pre-registered cut on (pred_avg, pred_wo).
    p_remove = P(future w/o best <= -0.05), p_leverage = P(future w/o best > +0.03), normal with the CV residual sd.
Chosen by leave-one-group-out CV inside TRAIN (304 configurations: 5 priors x 5 live stats x 6 tau x 2 k + 4 k20 checks).
Reads only shared/inputs_k{k}.csv, shared/split.csv and shared/live_lots_open_k{k}.parquet (never LOCKED/).
"""
import numpy as np, pandas as pd
from scipy.stats import norm

SH = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/shared'
OUT = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/b1_shrink'
SIG, TAU, MINF, FIT_K = 0.61, 0.04, 8, 15
RESID_SD = {15: 0.158, 20: 0.212}   # CV residual sd of future w/o-best-day (research_k20pool.py)


def wo_top(s, c, k):
    if len(s) <= k:
        return np.nan
    o = np.argsort(-s, kind='stable')[:k]; n = c.sum() - c[o].sum()
    return (s.sum() - s[o].sum()) / n if n > 0 else np.nan


def rec(g):
    d = g.groupby('date').r.agg(['size', 'sum']).sort_index()
    s = d['sum'].to_numpy(float); c = d['size'].to_numpy(float); avg = s.sum() / c.sum()
    if len(s) >= 5:
        keep = np.argsort(s)[1:-1]; trim = s[keep].sum() / c[keep].sum()
    else:
        trim = avg
    return dict(n=int(c.sum()), days=len(s), avg=avg, wo=wo_top(s, c, 1), trim=trim)


def tier(avg, wo):
    if not (wo == wo):
        wo = avg
    return 'REMOVE' if wo <= -0.05 else ('LEVERAGE' if (wo > 0.03 and avg > 0) else 'CONTINUE')


def train_rows():
    sp = pd.read_csv(f'{SH}/split.csv').set_index('setup')
    L = pd.read_parquet(f'{SH}/live_lots_open_k{FIT_K}.parquet')
    I = pd.read_csv(f'{SH}/inputs_k{FIT_K}.csv').set_index('setup')
    rows = []
    for s, g in L.groupby('strategy'):
        if sp.split.get(s) != 'TRAIN':
            continue
        ds = sorted(g.date.unique())
        if len(ds) < FIT_K + MINF:
            continue
        f = rec(g[g.date.isin(ds[FIT_K:33])])
        rows.append(dict(setup=s, side=I.side.get(s), bt=I.bt18_bt_avg.get(s), f_avg=f['avg'], f_wo=f['wo']))
    return pd.DataFrame(rows)


def fit(tr):
    side_m = tr.groupby('side').f_avg.mean().to_dict(); allm = tr.f_avg.mean(); coefs = {}
    for side in ('short', 'long'):
        d = tr[(tr.side == side) & tr.bt.notna()]
        if len(d) >= 4 and d.bt.std() > 0:
            b, a = np.polyfit(d.bt, d.f_avg, 1); coefs[side] = (float(a), float(max(b, 0.0)))
    delta = float((tr.f_wo - tr.f_avg).median())
    return dict(side_m=side_m, allm=float(allm), coefs=coefs, delta=delta)


def prior(m, side, bt):
    if side in m['coefs'] and bt == bt:
        a, b = m['coefs'][side]; return min(a + b * bt, 0.05)
    return m['side_m'].get(side, m['allm'])


def main():
    m = fit(train_rows())
    print('fitted prior', m)
    kap = (SIG / TAU) ** 2
    for k in (15, 20):
        I = pd.read_csv(f'{SH}/inputs_k{k}.csv').set_index('setup')
        L = pd.read_parquet(f'{SH}/live_lots_open_k{k}.parquet')
        out = []
        for s, r in I.iterrows():
            g = L[L.strategy == s]; ds = sorted(g.date.unique())[:k]
            if len(ds) < k:
                continue
            a = rec(g[g.date.isin(ds)])
            w = a['days'] / (a['days'] + kap)
            pr = prior(m, r.side, r.bt18_bt_avg)
            pa = w * a['trim'] + (1 - w) * pr; pw = pa + m['delta']; sd = RESID_SD[k]
            out.append(dict(setup=s, k=k, split=r.split, side=r.side, live_trim=a['trim'], live_avg=a['avg'], live_w=w,
                            prior=pr, pred_avg_r=pa, pred_wo=pw, pred_tier=tier(pa, pw),
                            p_remove=norm.cdf((-0.05 - pw) / sd), p_leverage=1 - norm.cdf((0.03 - pw) / sd)))
        P = pd.DataFrame(out)
        P[['setup', 'pred_tier', 'pred_avg_r', 'p_remove', 'p_leverage', 'k', 'split', 'side', 'live_trim', 'live_avg',
           'live_w', 'prior', 'pred_wo']].to_csv(f'{OUT}/predictions_k{k}.csv', index=False)
        # scorer format (same call for every window W)
        pd.concat([P.assign(W=W)[['setup', 'k', 'W', 'pred_tier', 'pred_avg_r']].rename(
            columns={'pred_tier': 'tier', 'pred_avg_r': 'pred_avg'}) for W in (28, 33, 35)]).to_csv(
            f'{OUT}/preds_score_k{k}.csv', index=False)
        print(k, len(P), P.pred_tier.value_counts().to_dict())


if __name__ == '__main__':
    main()
