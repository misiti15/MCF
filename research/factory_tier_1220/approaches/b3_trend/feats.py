"""b3_trend shape features: computed from a setup's live lots over its first k live sessions only.
Educational only - not financial advice."""
import numpy as np, pandas as pd

S = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/shared'


def wo_top(daydf, k=1):
    """robust.wo_top_days: avg R/trade with the k best sessions (by total R; ties by date) left out."""
    if len(daydf) <= k:
        return np.nan
    d = daydf.reset_index().sort_values(['sum', 'date'], ascending=[False, True])
    rest = d.iloc[k:]
    return rest['sum'].sum() / rest['size'].sum() if rest['size'].sum() > 0 else np.nan


def tier(avg, wo):
    if not (wo == wo):
        wo = avg
    if not (avg == avg):
        return np.nan
    if wo <= -0.05:
        return 'REMOVE'
    if wo > 0.03 and avg > 0:
        return 'LEVERAGE'
    return 'CONTINUE'


def shape(h, k):
    """h: lots of the first k sessions (sorted by date). Returns shape features."""
    d = h.groupby('date').r.agg(['size', 'sum', 'mean']).sort_index()
    d['cost'] = h.assign(c=h.r_multiple - h.r).groupby('date').c.mean()
    n = len(h); tot = h.r.sum()
    out = {}
    out['avg'] = tot / n
    out['wo_best'] = wo_top(d[['size', 'sum']], 1)
    out['wo_top2'] = wo_top(d[['size', 'sum']], 2)
    # trend: last 5 sessions vs first k-5 (per trade)
    a = d.iloc[:k - 5]; b = d.iloc[k - 5:]
    first = a['sum'].sum() / a['size'].sum(); last = b['sum'].sum() / b['size'].sum()
    out['first_avg'] = first; out['last5_avg'] = last; out['trend'] = last - first
    # slope of daily mean R over session index (per session), clipped daily means
    dm = d['mean'].clip(-1.5, 1.5).values
    x = np.arange(len(dm)); out['slope'] = float(np.polyfit(x, dm, 1)[0]) if len(dm) > 2 else 0.0
    # drawdown of cumulative session R, expressed per trade (R lost peak-to-trough / trades)
    cum = d['sum'].cumsum().values; peak = np.maximum.accumulate(np.r_[0, cum])[1:]
    dd = float((peak - cum).max())
    out['dd_per_trade'] = dd / n
    out['dd_share_k'] = float(np.argmax(peak - cum)) / max(len(cum) - 1, 1)  # where the deepest point sits (0=start,1=end)
    out['in_dd_end'] = float((peak[-1] - cum[-1]) / n)  # still under water at day k, per trade
    # consistency
    out['green'] = float((d['sum'] > 0).mean())
    out['green_last5'] = float((b['sum'] > 0).mean())
    out['worst_day_pt'] = float(d['sum'].min() / d['size'].mean())  # worst day in "typical days" of trades
    out['day_sd'] = float(dm.std())
    out['day_t'] = float(dm.mean() / (dm.std() / np.sqrt(len(dm)))) if dm.std() > 0 else 0.0
    out['best_share_pos'] = float(d['sum'].max() / tot) if tot > 0 else 1.0
    # trades/session stability
    tps = d['size'].values
    out['log_tps'] = float(np.log(tps.mean()))
    out['tps_cv'] = float(tps.std() / tps.mean())
    out['tps_drift'] = float(np.log(b['size'].mean() / a['size'].mean()))
    # cost drift
    out['cost'] = float((h.r_multiple - h.r).mean())
    out['cost_drift'] = float(b['cost'].mean() - a['cost'].mean()) if b['cost'].notna().any() and a['cost'].notna().any() else 0.0
    out['gross_avg'] = float(h.r_multiple.mean())
    return out


def load_lots(k):
    L = pd.read_parquet(S + f'/live_lots_open_k{k}.parquet')
    L['date'] = L.date.astype(str).str[:10]
    return L.sort_values(['date', 'entry_time'])


def future(g, ds, k, W):
    f = g[g.date.isin(ds[k:W])]
    d = f.groupby('date').r.agg(['size', 'sum'])
    avg = f.r.sum() / len(f) if len(f) else np.nan
    wo = wo_top(d, 1)
    return dict(fut_n=len(f), fut_days=len(d), fut_avg=avg, fut_wo=wo, fut_tier=tier(avg, wo))
