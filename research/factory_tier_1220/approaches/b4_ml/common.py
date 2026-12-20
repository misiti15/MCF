"""b4_ml shared helpers: extended TRAIN labels from open TRAIN lots, feature sets, model grid.
Educational only - not financial advice. Never reads shared/LOCKED/."""
import numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.ensemble import GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

SH = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/shared'
TIERS = ['REMOVE', 'CONTINUE', 'LEVERAGE']
MIN_FUT = 8  # extended labels need >= 8 future sessions


def tier(wo_best, avg):
    if wo_best <= -0.05: return 'REMOVE'
    if wo_best > 0.03 and avg > 0: return 'LEVERAGE'
    return 'CONTINUE'


def fut_stats(x, ds):
    f = x[x.date.isin(ds)]
    if len(f) == 0: return np.nan, np.nan, 0
    g = f.groupby('date').r.sum(); b = g.idxmax(); rest = f[f.date != b]
    wob = rest.r.mean() if len(rest) else np.nan
    return f.r.mean(), wob, len(f)


def ext_labels(k, W):
    """Future record k+1..min(W, available) for TRAIN setups with >= k+MIN_FUT live sessions (TRAIN groups only)."""
    sp = pd.read_csv(f'{SH}/split.csv'); tr = set(sp[sp.split == 'TRAIN'].setup)
    d = pd.read_parquet(f'{SH}/live_lots_open_k{k}.parquet', columns=['strategy', 'date', 'r'])
    d = d[d.strategy.isin(tr)]
    rows = []
    for s, x in d.groupby('strategy'):
        ds = sorted(x.date.unique())
        if len(ds) < k + MIN_FUT: continue
        fd = ds[k:W]
        a, wb, n = fut_stats(x, fd)
        if not np.isfinite(wb): continue
        rows.append(dict(setup=s, y_avg=a, y_wob=wb, y_n=n, y_days=len(fd), full_window=int(len(ds) >= W), y=tier(wb, a)))
    return pd.DataFrame(rows).set_index('setup')


def load_inputs(k):
    I = pd.read_csv(f'{SH}/inputs_k{k}.csv').set_index('setup')
    I['is_short'] = (I.side == 'short').astype(float)
    I['log_tps'] = np.log1p(I.lv_tps)
    I['has_bt'] = I.bt18_bt_avg.notna().astype(float)
    I['has_rp2y'] = I.rp2y_avg.notna().astype(float)
    I['has_rp'] = (I.rp_n.fillna(0) > 0).astype(float)
    I['rp_avg0'] = I.rp_avg.where(I.rp_n.fillna(0) >= 10)
    return I


FEATS = {
    'F1_live': ['lv_wo_best', 'lv_avg', 'lv_day_t', 'is_short'],
    'F2_live_bt': ['lv_wo_best', 'lv_avg', 'lv_day_t', 'is_short', 'bt18_bt_avg', 'has_bt', 'rp2y_avg', 'has_rp2y'],
    'F3_wide': ['lv_wo_best', 'lv_avg', 'lv_day_t', 'is_short', 'bt18_bt_avg', 'has_bt', 'rp2y_avg', 'has_rp2y',
                'lv_avg_last5', 'log_tps', 'lv_cost_r', 'lv_share_after_1202', 'lv_green', 'rp_avg0', 'has_rp'],
}


def X_of(I, cols, med=None):
    X = I[cols].astype(float).replace([np.inf, -np.inf], np.nan)
    if med is None: med = X.median()
    X = X.fillna(med).fillna(0.0)
    X = X.clip(X.quantile(0.02), X.quantile(0.98), axis=1) if False else X
    return X, med


def grid():
    g = []
    for fs in FEATS:
        for C in (0.01, 0.03, 0.1, 0.3, 1.0):
            for cw in (None, 'balanced'):
                g.append(dict(kind='logit', fs=fs, C=C, cw=cw))
        for depth in (1, 2):
            for ne in (40, 120):
                g.append(dict(kind='gbm', fs=fs, depth=depth, ne=ne))
        for alpha in (1.0, 10.0, 100.0):
            g.append(dict(kind='ridge_thr', fs=fs, alpha=alpha))
    return g


def cfg_name(c):
    return '|'.join(f'{k}={v}' for k, v in c.items())


def fit_predict(c, Xtr, ytr, yavg_tr, ywob_tr, Xte, seed=20261220):
    """Returns (pred_tier array, p_remove, p_leverage, pred_avg)."""
    # avg R regression shared by all configs: ridge on future avg (strong shrink)
    reg = make_pipeline(StandardScaler(), Ridge(alpha=c.get('alpha', 30.0)))
    reg.fit(Xtr, yavg_tr); pavg = reg.predict(Xte)
    n = len(Xte)
    if c['kind'] == 'ridge_thr':
        r2 = make_pipeline(StandardScaler(), Ridge(alpha=c['alpha'])); r2.fit(Xtr, ywob_tr); pw = r2.predict(Xte)
        t = np.array([tier(w, a) for w, a in zip(pw, pavg)])
        # pseudo-probabilities from residual sd
        sd = max(np.std(ywob_tr - r2.predict(Xtr)), 1e-3)
        from scipy.stats import norm
        prem = norm.cdf((-0.05 - pw) / sd); plev = 1 - norm.cdf((0.03 - pw) / sd)
        return t, prem, plev, pavg
    classes = sorted(set(ytr))
    if len(classes) == 1:
        return np.array([classes[0]] * n), np.full(n, float(classes[0] == 'REMOVE')), np.full(n, float(classes[0] == 'LEVERAGE')), pavg
    if c['kind'] == 'logit':
        m = make_pipeline(StandardScaler(), LogisticRegression(C=c['C'], class_weight=c['cw'], max_iter=5000))
    else:
        m = GradientBoostingClassifier(max_depth=c['depth'], n_estimators=c['ne'], learning_rate=0.05, subsample=0.8,
                                       min_samples_leaf=5, random_state=seed)
    m.fit(Xtr, ytr); P = m.predict_proba(Xte); cl = list(m.classes_)
    t = np.array(cl)[P.argmax(1)]
    prem = P[:, cl.index('REMOVE')] if 'REMOVE' in cl else np.zeros(n)
    plev = P[:, cl.index('LEVERAGE')] if 'LEVERAGE' in cl else np.zeros(n)
    return t, prem, plev, pavg
