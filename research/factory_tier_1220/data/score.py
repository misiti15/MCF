"""FT2 scorer: tier hit rate (all setups and within each true tier), avg R error (MAE), rank correlation, each vs the
B1/B2/B3 comparison bars, with bootstrap-by-setup 95% CIs and an exact binomial CI on the hit rate.

Educational only - not financial advice.

Usage
  python score.py --labels ../labels_train.csv --inputs-dir .. [--pred my_preds.csv] [--name myapproach] [--target fut|full]
  predictions CSV: setup, k, W, tier (REMOVE / CONTINUE / LEVERAGE), pred_avg (predicted avg R/trade; optional)
Without --pred it scores only the baselines. Approach agents run it on TRAIN (or their own CV folds); the synthesis
agent runs it ONCE with --labels ../LOCKED/labels_test.csv.
"""
import argparse, json, math, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy.stats import spearmanr, beta

TIERS = ('REMOVE', 'CONTINUE', 'LEVERAGE')
B_SEED = 20261220
NBOOT = 2000


def cp(x, n, a=0.05):
    if n == 0:
        return (np.nan, np.nan)
    lo = beta.ppf(a / 2, x, n - x + 1) if x > 0 else 0.0
    hi = beta.ppf(1 - a / 2, x + 1, n - x) if x < n else 1.0
    return (float(lo), float(hi))


def metrics(true_t, pred_t, true_avg, pred_avg):
    hit = (true_t == pred_t)
    out = dict(n=int(len(hit)), hits=int(hit.sum()), hit_rate=float(hit.mean()) if len(hit) else np.nan)
    for t in TIERS:
        m = true_t == t
        out[f'hit_in_{t}'] = float(hit[m].mean()) if m.any() else np.nan
        out[f'n_true_{t}'] = int(m.sum())
        out[f'n_pred_{t}'] = int((pred_t == t).sum())
    ok = ~(np.isnan(true_avg) | np.isnan(pred_avg))
    out['mae_avg'] = float(np.abs(true_avg[ok] - pred_avg[ok]).mean()) if ok.any() else np.nan
    if ok.sum() >= 3 and np.nanstd(pred_avg[ok]) > 0:
        out['rank_corr'] = float(spearmanr(pred_avg[ok], true_avg[ok]).correlation)
    else:
        out['rank_corr'] = np.nan
    return out


def boot(true_t, pred_t, true_avg, pred_avg):
    rng = np.random.default_rng(B_SEED); n = len(true_t); res = {'hit_rate': [], 'mae_avg': [], 'rank_corr': []}
    for _ in range(NBOOT):
        i = rng.integers(0, n, n)
        m = metrics(true_t[i], pred_t[i], true_avg[i], pred_avg[i])
        for k in res:
            res[k].append(m[k])
    return {k + '_ci': [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))] if np.isfinite(v).any() else [np.nan, np.nan]
            for k, v in ((k, np.array(v, float)) for k, v in res.items())}


def score_one(lab, k, W, pred, target='fut'):
    """lab: labels frame; pred: frame indexed by setup with tier, pred_avg. Panel = setups with >= W sessions."""
    p = lab[lab[f'panel{W}'] == 1]
    tcol = f'k{k}_w{W}_fut_tier' if target == 'fut' else f'w{W}_full_tier'
    acol = f'k{k}_w{W}_fut_avg' if target == 'fut' else f'w{W}_full_avg'
    p = p[p[tcol].notna()]
    idx = [s for s in p.index if s in pred.index]
    true_t = p.loc[idx, tcol].to_numpy(); pred_t = pred.loc[idx, 'tier'].to_numpy()
    true_avg = p.loc[idx, acol].to_numpy(float)
    pred_avg = pred.loc[idx, 'pred_avg'].to_numpy(float) if 'pred_avg' in pred else np.full(len(idx), np.nan)
    m = metrics(true_t, pred_t, true_avg, pred_avg)
    m['missing_predictions'] = int(len(p) - len(idx))
    m['hit_rate_exact_ci'] = list(cp(m['hits'], m['n']))
    m.update(boot(true_t, pred_t, true_avg, pred_avg))
    m['meets_96'] = bool(m['n'] > 0 and m['hit_rate'] >= 0.96)
    return m


def baselines(lab, inputs_dir, k, W, train_lab=None):
    """B1 record so far; B2 most common tier (from TRAIN labels) + TRAIN median future avg; B3 C3-BAR2 shrunk score."""
    I = pd.read_csv(f'{inputs_dir}/inputs_k{k}.csv').set_index('setup')
    tl = train_lab if train_lab is not None else lab
    tp = tl[(tl[f'panel{W}'] == 1)]
    mode = tp[f'k{k}_w{W}_fut_tier'].value_counts().idxmax()
    med = float(tp[f'k{k}_w{W}_fut_avg'].median())
    B = {}
    B['B1_record_so_far'] = pd.DataFrame({'tier': I.b1_tier, 'pred_avg': I.b1_pred_avg})
    B['B2_most_common_tier'] = pd.DataFrame({'tier': mode, 'pred_avg': med}, index=I.index)
    B['B3_c3bar2_shrunk'] = pd.DataFrame({'tier': I.b3_tier, 'pred_avg': I.b3_pred_avg})
    return B, mode, med


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--labels', required=True); ap.add_argument('--train-labels', default=None)
    ap.add_argument('--inputs-dir', required=True); ap.add_argument('--pred'); ap.add_argument('--name', default='approach')
    ap.add_argument('--target', default='fut'); ap.add_argument('--out')
    a = ap.parse_args()
    lab = pd.read_csv(a.labels).set_index('setup')
    tl = pd.read_csv(a.train_labels).set_index('setup') if a.train_labels else None
    pr = pd.read_csv(a.pred) if a.pred else None
    res = []
    for k in (15, 20):
        for W in (33, 35, 28):
            B, mode, med = baselines(lab, a.inputs_dir, k, W, tl)
            cand = dict(B)
            if pr is not None:
                q = pr[(pr.k == k) & (pr.W == W)].set_index('setup')
                if len(q):
                    cand[a.name] = q
            for nm, pred in cand.items():
                m = score_one(lab, k, W, pred, a.target)
                res.append(dict(model=nm, k=k, W=W, target=a.target, b2_tier=mode, b2_avg=med, **m))
    R = pd.DataFrame(res)
    cols = ['model', 'k', 'W', 'n', 'hits', 'hit_rate', 'hit_rate_exact_ci', 'hit_rate_ci', 'hit_in_REMOVE', 'hit_in_CONTINUE',
            'hit_in_LEVERAGE', 'n_true_REMOVE', 'n_true_CONTINUE', 'n_true_LEVERAGE', 'mae_avg', 'mae_avg_ci', 'rank_corr', 'rank_corr_ci', 'meets_96']
    pd.set_option('display.width', 300); pd.set_option('display.max_columns', 40)
    print(R[cols].to_string(index=False, float_format=lambda x: f'{x:.3f}'))
    if a.out:
        R.to_csv(a.out, index=False)


if __name__ == '__main__':
    main()
