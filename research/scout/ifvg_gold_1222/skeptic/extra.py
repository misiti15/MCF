"""Baselines, slippage, regime, claim check, power for primary config P. Educational only - not financial advice."""
import numpy as np, pandas as pd, json, datetime as dt
import bt
from bt import *

P = ('wick', 'close', 0.0, 'A', 'wick', 3)
out = {}
base = run(P)
out['P'] = stats(base)
out['P_opt'] = stats(run(P, optimistic=True))
for ex in (1, 2):
    out[f'P_extra{ex}tick'] = stats(run(P, extra=ex))
# gross (no costs): recompute R with zero slip/comm
g = []
for _, r in base.iterrows():
    risk = r.risk; side = r.side
    bt.COMM, bt.TICK_SLIP = 0, 0
g = None
# zero-cost variant via monkeypatch
oldT = bt.TICK
def resolve0(sess, i_start, side, entry_sig, stop, extra, optimistic=False, entry_min=False):
    risk = abs(entry_sig - stop); tgt = rnd(entry_sig + side * risk); e = end_ts(sess); a = s1i[sess][1]
    for k in range(i_start, a + 1):
        if T1[k] > e: k -= 1; break
        hs = (l1[k] <= stop) if side > 0 else (h1[k] >= stop)
        ht = (h1[k] >= tgt) if side > 0 else (l1[k] <= tgt)
        if hs: return -1.0, 'L', 0
        if ht: return 1.0, 'W', 0
    return side * (c1[min(k, a)] - entry_sig) / risk, 'T', 0
gross = [resolve0(r.sess, r.i_start, r.side, r.entry, r.stop, 0)[0] for _, r in base.iterrows()]
out['P_gross_touch_fill'] = dict(avgR=float(np.mean(gross)), win=float(np.mean(np.array(gross) > 0)))

# cost anatomy at median risk
mr = base.risk.median()
w = (mr - 0.1 - 0.1) / mr; l = -(mr + 0.1 + 0.1 + 0.1) / mr
out['cost'] = dict(median_risk_pts=mr, win_R=w, loss_R=l, breakeven_win=-l / (w - l),
                   mean_cost_R=float((base.R.values - np.sign(base.R.values)).mean()))
# claim check: 66.7% win, PF 1.69 -> avgwin/avgloss
out['claim'] = dict(PF_if_exact_1to1=0.667 / 0.333, implied_win_over_loss=1.69 * 0.333 / 0.667,
                    implied_avgR_if_loss_is_1R=0.667 * (1.69 * 0.333 / 0.667) - 0.333)

# per year / side
base['yr'] = pd.to_datetime(base.sess).dt.year
out['by_year'] = {int(y): stats(d) for y, d in base.groupby('yr')}
out['by_side'] = {int(s): stats(d) for s, d in base.groupby('side')}
out['by_entry_hour'] = {int(h): dict(n=len(d), avgR=d.R.mean()) for h, d in base.groupby(base.t.dt.hour)}
out['risk_by_year'] = base.groupby('yr').risk.median().to_dict()
out['recent_2026_10_12'] = stats(base[pd.to_datetime(base.sess) >= '2026-10-01'])
out['last_250'] = stats(base.tail(250))

# same entries, direction removed
rng = np.random.default_rng(7)
same = {}
for lab, f in (('always_long', lambda s: 1), ('always_short', lambda s: -1)):
    rr = [resolve(r.sess, r.i_start, f(r.side), r.entry, r.entry - f(r.side) * r.risk, 0)[0] for _, r in base.iterrows()]
    same[lab] = np.array(rr)
    out['same_entry_' + lab] = dict(avgR=float(np.mean(rr)), n=len(rr))
# coin-flip at 18:00 bar close with that day's risk
cf = {1: [], -1: []}
for _, r in base.iterrows():
    a = s15[r.sess][0]
    e = C[a]; i0 = np.searchsorted(T1, T15[a] + np.timedelta64(15, 'm'))
    for sd in (1, -1):
        cf[sd].append(resolve(r.sess, i0, sd, e, rnd(e - sd * r.risk), 0)[0])
out['coin_18_long'] = float(np.mean(cf[1])); out['coin_18_short'] = float(np.mean(cf[-1]))

# random entry baseline: 200 draws per day
NREP = 200
draws = np.zeros((NREP, len(base)))
for j, (_, r) in enumerate(base.iterrows()):
    a, b = s15[r.sess]
    dl = deadline_ts(r.sess, 3)
    cand = [i for i in range(a, b + 1) if T15[i] + np.timedelta64(15, 'm') <= dl]
    for q in range(NREP):
        i = cand[rng.integers(len(cand))]; sd = 1 if rng.random() < .5 else -1
        e = C[i]; i0 = np.searchsorted(T1, T15[i] + np.timedelta64(15, 'm'))
        draws[q, j] = resolve(r.sess, i0, sd, e, rnd(e - sd * r.risk), 0)[0]
means = draws.mean(1)
out['random'] = dict(mean=float(means.mean()), p5=float(np.percentile(means, 5)), p95=float(np.percentile(means, 95)),
                     P_percentile=float((means < base.R.mean()).mean() * 100))

# regime: trailing 20-session close-to-close return known at entry
closes = m15.groupby('sess').close.last()
ret20 = closes.pct_change(20).shift(1)
base['reg'] = base.sess.map(lambda s: ret20.get(s, np.nan))
base['regime'] = np.where(base.reg > .03, 'up', np.where(base.reg < -.03, 'down', 'flat'))
out['regime'] = {}
for (rg, sd), d in base.groupby(['regime', 'side']):
    out['regime'][f'{rg}_{"long" if sd > 0 else "short"}'] = dict(n=len(d), avgR=d.R.mean())
for rg, d in base.groupby('regime'):
    out['regime'][rg] = stats(d)
# detrended: P minus drift-only same-entry component (side * always_long avg in same regime)
base['al'] = same['always_long']
dr = base.R - base.side * base.al
out['P_minus_drift_same_entry'] = dict(avg=float(dr.mean()), t=float(dr.mean() / dr.std() * np.sqrt(len(dr))))
# power
sd = base.R.std()
out['power_days_for_0.1R'] = float(((1.96 + 0.84) * sd / 0.1) ** 2)
out['power_days_for_0.05R'] = float(((1.96 + 0.84) * sd / 0.05) ** 2)
# poster's sample: ~3 months of 1/day ~ 60 trades: sd of mean
out['se_60_trades'] = float(sd / np.sqrt(60))
# what fraction of random 60-day windows with P show >=66.7% win and PF>=1.69
r = base.R.values
hits = sum(1 for i in range(len(r) - 60) if (r[i:i + 60] > 0).mean() >= .667 and r[i:i + 60][r[i:i+60]>0].sum() / -r[i:i+60][r[i:i+60]<0].sum() >= 1.69)
out['P_60day_windows_matching_claim_pct'] = hits / (len(r) - 60) * 100
rd = draws[0]
hits = sum(1 for i in range(len(rd) - 60) if (rd[i:i + 60] > 0).mean() >= .667)
out['random_60day_windows_win>=66.7_pct'] = hits / (len(rd) - 60) * 100
base.to_csv(bt.OUT + 'P_trades.csv', index=False)


def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (np.floating, float)): return round(float(o), 4)
    if isinstance(o, (np.integer,)): return int(o)
    return o
json.dump(clean(out), open(bt.OUT + 'extra.json', 'w'), indent=1)
print(json.dumps(clean(out), indent=1))
