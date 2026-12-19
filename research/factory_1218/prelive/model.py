"""FAC1218 prelive: leave-one-family-out models of live avg R w/o best day and P(live avg R > 0). Report only.
Educational only - not financial advice."""
import numpy as np, pandas as pd, warnings
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
W = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/work'
F = pd.read_csv(W + '/prelive/features.csv')
s2 = pd.read_csv(W + '/bt_vs_live/setups.csv').drop_duplicates('setup')[['setup', 'geom']].rename(columns={'geom': 'g2'})
F = F.merge(s2, on='setup', how='left')
F.loc[F.geom == 'other', 'geom'] = F.loc[F.geom == 'other', 'g2'].fillna('other')
F.loc[~F.geom.isin(['t1s1', 't05s1', 'hold', 'holdtr']), 'geom'] = 'other'
F['short'] = (F.side == 'short').astype(float)
F['w_lo'] = F.w_lo.fillna(F.w_lo.median()); F['w_len'] = F.w_len.fillna(F.w_len.median())
F['open_win'] = (F.w_lo <= 60).astype(float)          # entries start by 10:30
F['late_win'] = (F.w_lo >= 210).astype(float)         # entries start 13:00 or later
for g in ['t05s1', 'hold', 'holdtr', 'other']: F['geom_' + g] = (F.geom == g).astype(float)  # base t1s1
for r in ['GEN', 'FD', 'WB']: F['route_' + r] = (F.route == r).astype(float)                # base LAB/LEGACY
F['log_freq'] = np.log10(F.pre_freq.clip(lower=0.05)); F['freq_na'] = F.pre_freq.isna().astype(float)
F['bt_na'] = F.bt_avg_2xcost.isna().astype(float)
F['par_shr'] = (F.par_n / (F.par_n + 50) * F.par_avg).fillna(0.0)
import os
F['y'] = F.live_avg if os.environ.get('TGT') == 'avg' else F.live_wo_best; F['ypos'] = (F.live_avg > 0).astype(int)

SETS = {
    'A side': ['short'],
    'B design': ['short', 'open_win', 'late_win', 'w_len', 'geom_t05s1', 'geom_hold', 'geom_holdtr', 'geom_other', 'refire',
                 'log_adv', 'g_spy', 'g_qqq', 'g_breadth', 'g_prefilter', 'time_stop', 'mech_fail', 'mech_gap', 'mech_vwap',
                 'mech_revert', 'mech_mom', 'mech_flow', 'route_GEN', 'route_FD', 'route_WB'],
}
SETS['C design+freq'] = SETS['B design'] + ['log_freq', 'freq_na']
SETS['D +backtest'] = SETS['C design+freq'] + ['bt_avg_2xcost', 'bt_cost', 'bt_na', 'bt_x_short']
SETS['E +parent'] = SETS['D +backtest'] + ['par_shr', 'has_parent']
SETS['S small (side,open,freq,bt,parent)'] = ['short', 'open_win', 'log_freq', 'freq_na', 'bt_avg_2xcost', 'bt_cost', 'bt_na', 'bt_x_short', 'par_shr']
SETS['F2 small no-bt'] = ['short', 'open_win', 'log_freq', 'freq_na', 'route_GEN', 'par_shr']

def prep(tr, te, cols):
    tr, te = tr.copy(), te.copy()
    for d in (tr, te):
        for c in ['log_freq', 'bt_avg_2xcost', 'bt_cost']:
            d[c] = d[c].astype(float)
    for c in ['log_freq', 'bt_avg_2xcost', 'bt_cost']:          # impute with TRAIN mean only
        m = tr[c].mean(); m = 0.0 if m != m else m
        tr[c] = tr[c].fillna(m); te[c] = te[c].fillna(m)
    for d in (tr, te): d['bt_x_short'] = d['bt_avg_2xcost'] * d['short']
    X, Z = tr[cols].values.astype(float), te[cols].values.astype(float)
    mu, sd = X.mean(0), X.std(0); sd[sd == 0] = 1
    return (X - mu) / sd, (Z - mu) / sd

def cv(cols, alpha=10.0, C=0.3, groups='fgroup', df=F):
    pr, pp = np.full(len(df), np.nan), np.full(len(df), np.nan)
    for g in df[groups].unique():
        te = (df[groups] == g).values; tr = ~te
        if cols:
            X, Z = prep(df[tr], df[te], cols)
            pr[te] = Ridge(alpha=alpha).fit(X, df.y[tr]).predict(Z)
            yt = df.ypos[tr]
            pp[te] = (LogisticRegression(C=C, max_iter=2000).fit(X, yt).predict_proba(Z)[:, 1] if yt.nunique() > 1 else yt.mean())
        else:
            pr[te] = df.y[tr].mean(); pp[te] = df.ypos[tr].mean()
    return pr, pp

def score(pr, pp, df=F, nb=1000, seed=0):
    y, yp = df.y.values, df.ypos.values
    e, e0 = (pr - y) ** 2, (-0.10 - y) ** 2
    rng = np.random.default_rng(seed); idx = rng.integers(0, len(y), (nb, len(y)))
    sk = 1 - e[idx].mean(1) / e0[idx].mean(1)
    q = pr >= np.quantile(pr, 0.75)
    b0 = ((yp.mean() - yp) ** 2).mean()                     # Brier of the in-sample base rate (generous to baseline)
    return dict(mae=np.abs(pr - y).mean(), rmse=np.sqrt(e.mean()), skill_vs_m010=1 - e.mean() / e0.mean(),
                skill_ci=f'[{np.quantile(sk, .025):+.2f}, {np.quantile(sk, .975):+.2f}]',
                rho=spearmanr(pr, y)[0], top25_live_wo=y[q].mean(), top25_live_avg=df.live_avg.values[q].mean(),
                top25_pos=yp[q].mean(), bot25_live_avg=df.live_avg.values[pr <= np.quantile(pr, 0.25)].mean(),
                auc=roc_auc_score(yp, pp), brier=((pp - yp) ** 2).mean(), brier_base=b0,
                brier_skill=1 - ((pp - yp) ** 2).mean() / b0)

out = []
e0 = (-0.10 - F.y); out.append(dict(model='M0 everything = -0.10R (C3-BAR2 prior)', mae=e0.abs().mean(), rmse=np.sqrt((e0 ** 2).mean()), skill_vs_m010=0.0))
pr, pp = cv([]); out.append(dict(model='M1 constant = train mean', **score(pr, pp)))
preds = {}
for name, cols in SETS.items():
    for a in (3.0, 10.0, 30.0):
        pr, pp = cv(cols, alpha=a)
        out.append(dict(model=f'{name} (ridge a={a:g})', **score(pr, pp)))
        if a == 10.0: preds[name] = (pr, pp)
R = pd.DataFrame(out); R.to_csv(W + '/prelive/cv_lofo' + os.environ.get('TGT', '') + '.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
print(R.round(3).to_string())

# alt grouping: GEN by run date, others by family group (more folds) - robustness
F['fold2'] = np.where(F.fgroup == 'GEN', 'GEN' + F.setup.str[4:10], F.fgroup)
alt = []
for name in ['B design', 'C design+freq', 'D +backtest', 'S small (side,open,freq,bt,parent)', 'F2 small no-bt']:
    pr, pp = cv(SETS[name], groups='fold2'); alt.append(dict(model=name + ' [folds: GEN run-date + family]', **score(pr, pp)))
pr, pp = cv([], groups='fold2'); alt.append(dict(model='M1 const [alt folds]', **score(pr, pp)))
A = pd.DataFrame(alt); A.to_csv(W + '/prelive/cv_altfolds' + os.environ.get('TGT', '') + '.csv', index=False); print(A.round(3).to_string())

# per held-out family: does the best model beat -0.10 inside each family?
best = 'S small (side,open,freq,bt,parent)'
pr, pp = preds[best]; F['pred_wo'] = pr; F['pred_ppos'] = pp
fam = F.groupby('fgroup').apply(lambda d: pd.Series(dict(n=len(d), live_wo=d.y.mean(), pred=d.pred_wo.mean(),
        mse_model=((d.pred_wo - d.y) ** 2).mean(), mse_m010=((-0.10 - d.y) ** 2).mean(),
        rho=spearmanr(d.pred_wo, d.y)[0] if len(d) > 4 else np.nan, pos=d.ypos.mean(), ppos=d.pred_ppos.mean())))
fam.to_csv(W + '/prelive/per_family.csv'); print(fam.round(3).to_string())

# interpretable coefficients (full data, standardized) for the small model and design model
for name in [best, 'C design+freq']:
    X, _ = prep(F, F, SETS[name]); m = Ridge(alpha=10).fit(X, F.y); lg = LogisticRegression(C=0.3, max_iter=2000).fit(X, F.ypos)
    co = pd.DataFrame(dict(feature=SETS[name], ridge_coef_per_sd=m.coef_, logit_coef_per_sd=lg.coef_[0])).sort_values('ridge_coef_per_sd')
    co.to_csv(W + f'/prelive/coef_{name.split()[0]}.csv', index=False); print(name, 'intercept', round(m.intercept_, 3)); print(co.round(3).to_string())

# univariate: each pre-live feature vs live w/o best day and live avg (Spearman, bootstrap CI)
rng = np.random.default_rng(1); uni = []
F['bt_x_short'] = F.bt_avg_2xcost * F.short
for c in sorted(set(sum(SETS.values(), [])) | {'scr_avg', 'scr_t', 'scr_valid', 'scr_score', 'scr_overlap', 'scr_excess', 'par_avg', 'pre_freq', 'w_lo'}):
    d = F[[c, 'y', 'live_avg']].dropna()
    if d[c].nunique() < 2 or len(d) < 15: continue
    bs = [spearmanr(*d.iloc[i][[c, 'y']].values.T)[0] for i in rng.integers(0, len(d), (500, len(d)))]
    uni.append(dict(feature=c, n=len(d), rho_wo=spearmanr(d[c], d.y)[0], ci=f'[{np.nanquantile(bs, .025):+.2f}, {np.nanquantile(bs, .975):+.2f}]',
                    rho_avg=spearmanr(d[c], d.live_avg)[0],
                    mean_wo_if1=d.y[d[c] == 1].mean() if set(d[c].unique()) <= {0, 1} else np.nan,
                    mean_wo_if0=d.y[d[c] == 0].mean() if set(d[c].unique()) <= {0, 1} else np.nan))
U = pd.DataFrame(uni).sort_values('rho_wo'); U.to_csv(W + '/prelive/univariate.csv', index=False); print(U.round(3).to_string())

# within GEN: do screen scores help? (leave-one-run-date-out)
G = F[F.fgroup == 'GEN'].copy()
_pr,_pp = cv([], groups='fold2', df=G.reset_index(drop=True)); print('WITHIN-GEN const', score(_pr,_pp,df=G.reset_index(drop=True)))
for name, cols in {'GEN design': ['short', 'open_win', 'late_win', 'geom_hold', 'geom_holdtr', 'g_spy', 'g_qqq', 'g_breadth', 'log_freq', 'freq_na'],
                   'GEN design+screen': ['short', 'open_win', 'late_win', 'geom_hold', 'geom_holdtr', 'g_spy', 'g_qqq', 'g_breadth', 'log_freq', 'freq_na', 'scr_avg', 'scr_t', 'scr_overlap']}.items():
    G2 = G.copy()
    for c in ['scr_avg', 'scr_t', 'scr_overlap']: G2[c] = G2[c].fillna(G2[c].mean())
    pr, pp = cv(cols, groups='fold2', df=G2.reset_index(drop=True))
    s = score(pr, pp, df=G2.reset_index(drop=True)); print('WITHIN-GEN', name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()})
    pd.DataFrame([dict(model=name, **s)]).to_csv(W + f'/prelive/gen_{name.split()[1]}.csv', index=False)
F.drop(columns=['g2']).to_csv(W + '/prelive/features_with_oos_pred.csv', index=False)
