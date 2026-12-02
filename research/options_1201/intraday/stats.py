"""Per-config statistics for the intraday options study.  Educational only - not financial advice."""
import numpy as np
import pandas as pd
import idlib as L

L.load_spreads()


def add_returns(T, rules, stress=1.5, open_mult=1.5):
    """return columns (net % of premium) from stored prices.  hs = half of the measured full spread for the name x
    DTE bucket x target delta, x stress; entries before 10:00 (g < 30) pay open_mult x more on the entry side; LMT
    fills pay no entry half spread; $0.05 per contract per side."""
    spr = np.array([L.SPREAD[(n, b, f"{d:.1f}")] for n, b, d in zip(T.name, T.dte_b, T.dl)]) / 200.0
    hs_out = spr * stress
    hs_in = spr * stress * np.where(T.g < 30, open_mult, 1.0) * T.pay_in
    cost_in = T.mid0 * (1 + hs_in) + L.FEE
    for r in rules:
        T[r] = (T["x_" + r] * (1 - hs_out) - L.FEE) / cost_in - 1
    return T


def summ(T, col):
    """T: trades of one config (one row per trade); col: return column. Headline = trades whose exit filled on a
    real bar (fb_col == 0)."""
    x = T[T["fb_" + col] == 0] if ("fb_" + col) in T else T
    n = len(x)
    if n < 3:
        return dict(n=n)
    r = x[col].astype(float)
    m, t = L.clustered_t(r, x.date)
    day = r.groupby(x.date).sum()
    wk = r.groupby(pd.to_datetime(x.date).dt.to_period("W")).sum()
    tot = r.sum()
    best = day.idxmax()
    wo = r[x.date != best]
    return dict(n=n, days=int(day.size), mean=m, t=t, med=float(r.median()), win=float((r > 0).mean()),
                green_days=float((day > 0).mean()), green_weeks=float((wk > 0).mean()), weeks=int(wk.size),
                best_day_share=float(day.max() / tot) if tot > 0 else np.nan, mean_wo_best=float(wo.mean()),
                fb_share=float(1 - n / len(T)) if len(T) else np.nan,
                long_n=int((x.side > 0).sum()), long_mean=float(r[x.side > 0].mean()) if (x.side > 0).any() else np.nan,
                short_n=int((x.side < 0).sum()), short_mean=float(r[x.side < 0].mean()) if (x.side < 0).any() else np.nan)


def vs_random(S, R, col):
    s = S[S["fb_" + col] == 0]; r = R[R["fb_" + col] == 0]
    g, t = L.gap_t(s[col], s.date, r[col], r.date)
    return dict(rand_n=len(r), rand_mean=float(r[col].mean()) if len(r) else np.nan, gap=g, gap_t=t)
