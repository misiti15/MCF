"""Score pre-registered screens S0..S6 (PREREG.md). Fit part -> thresholds/models; test part scored once.
Educational only - not financial advice."""
import os, sys, json
import numpy as np, pandas as pd
from scipy.stats import fisher_exact
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth")
import truth
F = pd.read_csv(H + '/features.csv')
v = truth.verdicts()[['setup', 'verdict', 'trades', 'avg_r', 'seat_sessions_testing']]
D = F.merge(v, on='setup')
ss, _ = truth.load()
st = ss[(ss.account != 'graveyard') & (ss.seated == 1)].groupby('setup').agg(seat=('seated', 'size'), r_test=('r', 'sum'))
D = D.join(st, on='setup'); D[['seat', 'r_test']] = D[['seat', 'r_test']].fillna(0)
D['vd'] = D.verdict.isin(['BAD', 'GOOD', 'UNDECIDED']); D['bad'] = D.verdict == 'BAD'
fit, test = D[D.part == 'fit'].copy(), D[D.part == 'test'].copy()
# ---- thresholds / models from FIT only
cost_thr = fit.bt_cost.dropna().quantile(0.67)
gen_med = fit[fit.fgroup == 'GEN'].scr_valid.dropna().median()
FEAT = ['short', 'late', 'open', 'hold', 'holdtr', 'g_prefilter', 'refire', 'bt_cost', 'bt_avg_2xcost', 'sib_avg']
def X(df, ref):
    out = pd.DataFrame(index=df.index)
    out['short'] = (df.side == 'short').astype(float); out['late'] = df.late.fillna(0); out['open'] = df.open.fillna(0)
    out['hold'] = (df.geom == 'hold').astype(float); out['holdtr'] = (df.geom == 'holdtr').astype(float)
    out['g_prefilter'] = df.g_prefilter.fillna(0); out['refire'] = df.refire.fillna(0)
    for c in ('bt_cost', 'bt_avg_2xcost', 'sib_avg'):
        out[c] = df[c].fillna(ref[c].median()); out[c + '_na'] = df[c].isna().astype(float)
    return out
def ridge_fit(Xf, y, a=10.0):
    mu, sd = Xf.mean(), Xf.std().replace(0, 1); Z = ((Xf - mu) / sd).values
    Z1 = np.c_[np.ones(len(Z)), Z]; I = np.eye(Z1.shape[1]); I[0, 0] = 0
    w = np.linalg.solve(Z1.T @ Z1 + a * I, Z1.T @ y.values)
    return lambda Xn: np.c_[np.ones(len(Xn)), ((Xn - mu) / sd).values] @ w
tr5 = fit[fit.trades >= 30]
# grouped 5-fold OOF on FIT
groups = sorted(tr5.group.unique()); rng = np.random.RandomState(20261222); rng.shuffle(groups)
fold = {g: i % 5 for i, g in enumerate(groups)}
oof = pd.Series(np.nan, index=tr5.index)
for k in range(5):
    a, b = tr5[tr5.group.map(fold) != k], tr5[tr5.group.map(fold) == k]
    m = ridge_fit(X(a, a), a.avg_r); oof[b.index] = m(X(b, a))
s5_thr = oof.median()
M = ridge_fit(X(tr5, tr5), tr5.avg_r)
oof_rho = pd.Series(oof).corr(tr5.avg_r, method='spearman')
def screens(df, oos_pred):
    long_ = df.side == 'long'
    R = {}
    R['S1_SIDE'] = long_
    R['S2_BT_SIDE'] = long_ | ((df.side == 'short') & (df.bt_avg <= 0))
    R['S3_COST'] = df.bt_cost > cost_thr
    R['S4_SIBLING'] = (df.sib_n >= 100) & (df.sib_avg <= -0.10)
    R['S5_MODEL'] = pd.Series(oos_pred, index=df.index) < s5_thr
    R['S6_GEN_SCREEN'] = (df.fgroup == 'GEN') & (df.scr_valid < gen_med)
    return {k: x.fillna(False).astype(bool) for k, x in R.items()}
def table(df, R, label):
    rows = []
    vd = df[df.vd]; nb, nn = vd.bad.sum(), (~vd.bad).sum()
    for k, ref in R.items():
        ref_v = ref[vd.index]
        rb, rn = (ref_v & vd.bad).sum(), (ref_v & ~vd.bad).sum()
        p = fisher_exact([[rb, rn], [nb - rb, nn - rn]], alternative='greater')[1]
        good_ref = bool((ref_v & (vd.verdict == 'GOOD')).any())
        # secondary: all setups with >= 30 trades
        s = df[df.trades >= 30]; rs = ref[s.index]
        kept, refd = s.avg_r[~rs], s.avg_r[rs]
        diff = kept.mean() - refd.mean() if len(refd) and len(kept) else np.nan
        bs = []
        rr = np.random.RandomState(7)
        for _ in range(2000):
            kk = kept.sample(len(kept), replace=True, random_state=rr).mean() if len(kept) else np.nan
            rf = refd.sample(len(refd), replace=True, random_state=rr).mean() if len(refd) else np.nan
            bs.append(kk - rf)
        lo, hi = (np.nanpercentile(bs, 2.5), np.nanpercentile(bs, 97.5)) if len(refd) > 1 and len(kept) > 1 else (np.nan, np.nan)
        rows.append(dict(part=label, screen=k, refused_verdicted=int(ref_v.sum()), n_verdicted=len(vd),
            refused_share=round(ref_v.mean(), 3), BAD_caught=f"{rb}/{nb}", TPR=round(rb / nb, 3),
            notBAD_refused=f"{rn}/{nn}", FPR=round(rn / nn, 3), GOOD_refused=good_ref,
            bad_share_refused=round(rb / max(rb + rn, 1), 3), bad_base=round(nb / len(vd), 3), fisher_p=round(p, 4),
            seats_saved_BAD=int(df.seat[ref & df.bad].sum()), seats_lost_notBAD=int(df.seat[ref & df.vd & ~df.bad].sum()),
            seats_refused_all=int(df.seat[ref].sum()), seats_all=int(df.seat.sum()),
            liveR_testing_refused=round(df.r_test[ref].sum(), 1), liveR_testing_kept=round(df.r_test[~ref].sum(), 1),
            n30=len(s), n30_refused=int(rs.sum()), avgR_kept=round(kept.mean(), 4), avgR_refused=round(refd.mean(), 4) if len(refd) else np.nan,
            diff=round(diff, 4) if diff == diff else np.nan, diff_lo=round(lo, 4), diff_hi=round(hi, 4)))
    return pd.DataFrame(rows)
# FIT reference: S5 uses OOF where available (>=30 trades), else in-sample full-fit prediction
fit_pred = pd.Series(M(X(fit, tr5)), index=fit.index); fit_pred[oof.index] = oof
out_fit = table(fit, screens(fit, fit_pred), 'fit (thresholds chosen here; S5 out-of-fold)')
test_pred = M(X(test, tr5))
out_test = table(test, screens(test, test_pred), 'TEST (hold-out, scored once)')
out = pd.concat([out_fit, out_test]); out.to_csv(H + '/results.csv', index=False)
test.assign(s5_pred=test_pred).to_csv(H + '/test_predictions.csv', index=False)
meta = dict(cost_thr=cost_thr, gen_screen_median=gen_med, s5_thr=s5_thr, s5_oof_spearman_fit=oof_rho, n_fit30=len(tr5))
json.dump(meta, open(H + '/meta.json', 'w'), indent=1, default=float)
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
print(meta)
print(out[['part', 'screen', 'refused_share', 'BAD_caught', 'notBAD_refused', 'GOOD_refused', 'bad_share_refused', 'bad_base', 'fisher_p']].to_string())
print(out[['screen', 'seats_saved_BAD', 'seats_lost_notBAD', 'seats_refused_all', 'seats_all', 'liveR_testing_refused', 'n30', 'n30_refused', 'avgR_kept', 'avgR_refused', 'diff', 'diff_lo', 'diff_hi']].to_string())
