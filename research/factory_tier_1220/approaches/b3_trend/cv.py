"""Family-grouped CV inside TRAIN for the b3_trend shape model. Educational only - not financial advice."""
import sys, itertools, json
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/b3_trend')
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from feats import S, shape, future, tier, load_lots

SPLIT = pd.read_csv(S + '/split.csv').set_index('setup')
TRAIN = set(SPLIT[SPLIT.split == 'TRAIN'].index)

LEVEL = ['avg', 'wo_best']
SHAPE = ['trend', 'slope', 'dd_per_trade', 'in_dd_end', 'green', 'green_last5', 'worst_day_pt', 'day_sd', 'day_t',
         'tps_cv', 'tps_drift', 'log_tps', 'cost', 'cost_drift', 'best_share_pos']
SHAPE_SMALL = ['trend', 'dd_per_trade', 'in_dd_end', 'green', 'worst_day_pt', 'tps_cv', 'cost_drift']
FSETS = {'level': LEVEL, 'shape': SHAPE_SMALL, 'level+shape_small': LEVEL + SHAPE_SMALL, 'level+shape_all': LEVEL + SHAPE,
         'none': []}


def build_rows(k, kks, min_fut, Wcap=33):
    L = load_lots(k); rows = []
    for s, g in L.groupby('strategy'):
        if s not in TRAIN:
            continue
        ds = sorted(g.date.unique())
        for kk in kks:
            if len(ds) < kk + min_fut:
                continue
            h = g[g.date <= ds[kk - 1]]
            r = dict(setup=s, group=SPLIT.loc[s, 'group'], kk=kk, nses=len(ds), short=int(g.side.iloc[0] == 'short'))
            r.update(shape(h, kk))
            r.update(future(g, ds, kk, min(Wcap, len(ds))))
            for W in (28, 33, 35):
                if len(ds) >= W and kk == k:
                    f = future(g, ds, kk, W); r[f'w{W}_avg'] = f['fut_avg']; r[f'w{W}_wo'] = f['fut_wo']; r[f'w{W}_tier'] = f['fut_tier']
            rows.append(r)
    return pd.DataFrame(rows)


def clipf(X):
    return X.clip(-3, 3)


class Ridge:
    def __init__(self, cols, alpha):
        self.cols, self.alpha = cols, alpha

    def fit(self, D, y, w):
        self.mu = D[self.cols].mean() if self.cols else pd.Series(dtype=float)
        self.sd = D[self.cols].std().replace(0, 1) if self.cols else pd.Series(dtype=float)
        X = self._x(D); W = np.diag(w / w.mean())
        n_f = X.shape[1]; P = self.alpha * np.eye(n_f); P[0, 0] = 0
        self.b = np.linalg.solve(X.T @ W @ X + P, X.T @ W @ y)
        return self

    def _x(self, D):
        if not self.cols:
            return np.ones((len(D), 1))
        Z = clipf(((D[self.cols] - self.mu) / self.sd).fillna(0)).values
        return np.c_[np.ones(len(D)), Z]

    def predict(self, D):
        return self._x(D) @ self.b


def fit_predict(tr, te, cols, alpha, ycap=0.6):
    w = np.sqrt(tr.fut_days.values.astype(float))
    cols = cols + (['short'] if cols else [])
    mw = Ridge(cols, alpha).fit(tr, tr.fut_wo.clip(-ycap, ycap).fillna(tr.fut_avg).values, w)
    ma = Ridge(cols, alpha).fit(tr, tr.fut_avg.clip(-ycap, ycap).values, w)
    return mw.predict(te), ma.predict(te), mw


def cv(D, k, cols, alpha):
    """leave-one-group-out over TRAIN groups; predictions only for kk == k rows."""
    out = []
    for gname in D.group.unique():
        te = D[(D.group == gname) & (D.kk == k)]
        if not len(te):
            continue
        tr = D[D.group != gname]
        pw, pa, _ = fit_predict(tr, te, cols, alpha)
        t = te[['setup', 'group', 'nses', 'fut_avg', 'fut_wo', 'fut_tier'] + [c for c in te if c.startswith('w')]].copy()
        t['pred_wo'] = pw; t['pred_avg'] = pa
        out.append(t)
    P = pd.concat(out)
    P['pred_tier'] = [tier(a, w) for a, w in zip(P.pred_avg, P.pred_wo)]
    return P


def summarize(P, tcol, acol):
    m = P[tcol].notna()
    p = P[m]
    hit = (p.pred_tier == p[tcol])
    res = dict(n=int(m.sum()), hit=float(hit.mean()))
    for t in ('REMOVE', 'CONTINUE', 'LEVERAGE'):
        mm = p[tcol] == t
        res[f'in_{t}'] = f'{int(hit[mm].sum())}/{int(mm.sum())}'
    res['mae'] = float((p.pred_avg - p[acol]).abs().mean())
    res['rho'] = float(spearmanr(p.pred_avg, p[acol]).correlation) if p.pred_avg.std() > 0 else np.nan
    return res


if __name__ == '__main__':
    results = []; nconf = 0
    for k in (15, 20):
        datas = {}
        for dname, kks, mf in (('exact_mf6', [k], 6), ('exact_mf8', [k], 8), ('pooled_mf6', [k - 3, k, k + 3], 6)):
            datas[dname] = build_rows(k, kks, mf)
        for dname, D in datas.items():
            for fname, cols in FSETS.items():
                for alpha in ([0] if not cols else [3, 10, 30, 100]):
                    nconf += 1
                    P = cv(D, k, cols, alpha)
                    r = dict(k=k, data=dname, fset=fname, alpha=alpha, n_train_rows=len(D))
                    for lab, tc, ac in (('all', 'fut_tier', 'fut_avg'), ('w33', 'w33_tier', 'w33_avg'), ('w28', 'w28_tier', 'w28_avg'),
                                        ('w35', 'w35_tier', 'w35_avg')):
                        if tc in P:
                            for kk2, v in summarize(P, tc, ac).items():
                                r[f'{lab}_{kk2}'] = v
                    results.append(r)
    R = pd.DataFrame(results)
    R.to_csv('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/b3_trend/cv_results.csv', index=False)
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
    print(R[['k', 'data', 'fset', 'alpha', 'n_train_rows', 'all_n', 'all_hit', 'all_in_CONTINUE', 'all_in_LEVERAGE', 'all_mae', 'all_rho',
             'w33_hit', 'w33_in_CONTINUE', 'w33_in_LEVERAGE', 'w33_mae', 'w33_rho', 'w28_hit', 'w28_mae', 'w28_rho']].to_string())
    print('configs', nconf)
