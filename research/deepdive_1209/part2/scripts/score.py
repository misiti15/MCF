"""Score a gate (pandas query on the shared feature columns) for study-set setups on FIT / VALIDATE (2-year backtest)
and LIVE (11-02..12-08, Live). Never mixes sources: one row per (setup, source/split). Remedies view: per setup BASE vs GATED.
  python score.py --gate "vwap_dist_pct > 0" [--setups L3-gap-slope-fromopen-FD,...] [--book] [--out file.csv]
--book keeps only book_proxy_ok backtest rows (price>=5, ETB shorts, cost filter 0.15R, <=3 signals/symbol/day).
Locked block absent from the pack. Educational only - not financial advice."""
import argparse, sys, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/dd1209/scout/code')
from mcf.analytics.robust import day_t
PK = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/pack'

def stats(g):
    if not len(g):
        return dict(n=0)
    day = g.groupby('date').r_lr8.sum(); n = len(g); tot = g.r_lr8.sum(); b = day.idxmax()
    wob = g.loc[g.date != b, 'r_lr8'].mean() if day.size > 1 else np.nan
    t2 = day.nlargest(2).index; wo2 = g.loc[~g.date.isin(t2), 'r_lr8'].mean() if day.size >= 3 else np.nan
    dt = day_t(g.groupby('date').r_lr8.mean().to_numpy()) if day.size > 2 else np.nan
    return dict(n=n, sessions=day.size, total_r=round(tot, 2), avg_r=round(tot / n, 4), avg_r_wo_best_day=round(wob, 4),
                best_day_share=round(day.max() / tot, 3) if tot > 0 else np.nan, avg_r_wo_top2=round(wo2, 4), day_t=round(dt, 2) if dt == dt else np.nan)

def load(book):
    bt = pd.read_csv(PK + '/bt_trades.csv.gz', low_memory=False)
    bt = bt[bt.sim_split.isin(['FIT', 'VALIDATE'])]
    if book:
        bt = bt[bt.book_proxy_ok]
    lv = pd.read_csv(PK + '/live_trades.csv.gz', low_memory=False)
    lv = lv[(lv.window == 'LIVE_OOS_1102_1208') & lv.dup_first]
    lv['sim_split'] = 'LIVE'
    return pd.concat([bt, lv], ignore_index=True, sort=False)

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--gate', required=True); a.add_argument('--setups'); a.add_argument('--book', action='store_true'); a.add_argument('--out')
    o = a.parse_args()
    X = load(o.book)
    if o.setups:
        X = X[X.setup.isin(o.setups.split(','))]
    keep = X.eval(o.gate).fillna(False).astype(bool)   # NaN feature -> gated out (conservative)
    rows = []
    for (s, sp), g in X.groupby(['setup', 'sim_split']):
        k = keep.loc[g.index]
        b, q = stats(g), stats(g[k])
        rows.append(dict(setup=s, split=sp, source='Live' if sp == 'LIVE' else '2-year backtest', **{f'base_{x}': v for x, v in b.items()},
                         **{f'gate_{x}': v for x, v in q.items()}, kept_share=round(k.mean(), 3),
                         d_avg_r=round(q.get('avg_r', np.nan) - b.get('avg_r', np.nan), 4) if q.get('n') else np.nan,
                         d_total_r=round(q.get('total_r', 0) - b.get('total_r', 0), 2)))
    R = pd.DataFrame(rows)
    pd.set_option('display.width', 250)
    print(R[['setup', 'split', 'base_n', 'base_avg_r', 'gate_n', 'gate_avg_r', 'gate_avg_r_wo_best_day', 'gate_day_t', 'd_avg_r', 'd_total_r']].to_string(index=False))
    for sp in ('FIT', 'VALIDATE', 'LIVE'):
        z = R[R.split == sp]
        print(sp, 'setups improved avg R:', int((z.d_avg_r > 0).sum()), 'worse:', int((z.d_avg_r < 0).sum()),
              'sum dR improved', round(z.loc[z.d_total_r > 0, 'd_total_r'].sum(), 1), 'sum dR worse', round(z.loc[z.d_total_r < 0, 'd_total_r'].sum(), 1))
    if o.out:
        R.to_csv(o.out, index=False)
    print('Educational only - not financial advice.')
