import sys, glob, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/dd1209/scout/code')
from mcf.analytics.robust import day_t
PK = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/pack'
def stats(d, r):
    """d: dates, r: R values. one-source stats."""
    g = pd.DataFrame({'date': d, 'r': r}).dropna()
    if not len(g): return dict(n=0)
    day = g.groupby('date').r.sum(); n = len(g); tot = g.r.sum(); b = day.idxmax()
    wob = g.loc[g.date != b, 'r'].mean() if day.size > 1 else np.nan
    t2 = day.nlargest(2).index; wo2 = g.loc[~g.date.isin(t2), 'r'].mean() if day.size >= 3 else np.nan
    dt = day_t(g.groupby('date').r.mean().to_numpy()) if day.size > 2 else np.nan
    return dict(n=n, sessions=int(day.size), total_r=round(tot, 2), avg_r=round(tot / n, 4), wob=round(wob, 4),
                bds=round(day.max() / tot, 3) if tot > 0 else np.nan, wo2=round(wo2, 4), day_t=round(float(dt), 2) if dt == dt else np.nan,
                worst_day=round(day.min(), 2))
def load_sims(d):
    o = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(d + '/b3_*.parquet'))], ignore_index=True)
    bk = pd.read_csv(PK + '/bt_trades.csv.gz', usecols=['setup', 'symbol', 'date', 'tod', 'book_proxy_ok'], low_memory=False)
    bk['date'] = bk.date.astype(str); bk['symbol'] = bk.symbol.astype(str)
    o = o.merge(bk, on=['setup', 'symbol', 'date', 'tod'], how='left')
    assert o.book_proxy_ok.notna().all()
    return o[o.book_proxy_ok.astype(bool)]
