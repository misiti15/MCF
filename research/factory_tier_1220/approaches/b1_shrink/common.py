"""b1_shrink shared helpers. Educational only - not financial advice."""
import numpy as np, pandas as pd

SH = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/shared'


def wo_top(daysum, daycnt, k):
    if len(daysum) <= k:
        return np.nan
    o = np.argsort(-daysum, kind='stable')[:k]
    n = daycnt.sum() - daycnt[o].sum(); t = daysum.sum() - daysum[o].sum()
    return t / n if n > 0 else np.nan


def rec(g):
    """stats of a lot frame (r = LR8 R/trade). session = active day."""
    if not len(g):
        return dict(n=0, days=0, avg=np.nan, wo=np.nan, wo2=np.nan, trim=np.nan, dmean=np.nan, t=np.nan)
    d = g.groupby('date').r.agg(['size', 'sum']).sort_index()
    s = d['sum'].to_numpy(float); c = d['size'].to_numpy(float); m = s / c
    n = c.sum(); avg = s.sum() / n
    # trimmed session record: drop best and worst session by total R, trade-weighted
    if len(s) >= 5:
        o = np.argsort(s); keep = o[1:-1]
        trim = s[keep].sum() / c[keep].sum()
    else:
        trim = avg
    t = m.mean() / (m.std(ddof=1) / np.sqrt(len(m))) if len(m) > 2 and m.std(ddof=1) > 0 else 0.0
    return dict(n=int(n), days=len(s), avg=avg, wo=wo_top(s, c, 1), wo2=wo_top(s, c, 2), trim=trim,
                dmean=m.mean(), t=t)


def tier(avg, wo):
    if not (wo == wo):
        wo = avg
    if wo <= -0.05:
        return 'REMOVE'
    if wo > 0.03 and avg > 0:
        return 'LEVERAGE'
    return 'CONTINUE'


def first_k(L, k):
    """{setup: rec over its first k live sessions} for setups with >= k sessions."""
    out = {}
    for s, g in L.groupby('strategy'):
        ds = sorted(g.date.unique())
        if len(ds) < k:
            continue
        out[s] = rec(g[g.date.isin(ds[:k])])
    return pd.DataFrame(out).T
