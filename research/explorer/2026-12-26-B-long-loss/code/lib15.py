"""B15 statistics. Educational only - not financial advice."""
import os
from pathlib import Path
import numpy as np, pandas as pd
RES = Path(__file__).parents[1] / "results"; PART = ["market", "group", "pick", "fill", "cost"]
EXCL = ["2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16", "2026-11-27", "2026-12-24"]      # fault days and half days (B8/B14 list): sensitivity only
def load(full=True):
    x = pd.read_pickle(Path(os.environ["B15"]) / "lots.pkl"); x["arena"] = x.date >= "2026-12-02"; x["trading"] = x["fill"] - x.cost; return x[x.split_ok].reset_index(drop=True) if full else x
def stat(v, day):
    """per-lot mean with day-clustered t, mean of day means with its t, without best day / top 2 days, best-day share (n/a if total <= 0)"""
    v, day = np.asarray(v, float), np.asarray(day); ok = np.isfinite(v); g = pd.Series(v[ok]).groupby(day[ok]).agg(["sum", "size", "mean"]); T, N, G = g["sum"], g["size"], len(g); a = T.sum() / N.sum(); e = T - a * N
    se = np.sqrt((e ** 2).sum() * G / max(G - 1, 1)) / N.sum(); o = T.sort_values(ascending=False).index; wo = lambda k: (T.sum() - T[o[:k]].sum()) / (N.sum() - N[o[:k]].sum()) if G > k else np.nan; m = g["mean"]
    return dict(n=int(N.sum()), days=G, avg=a, se=se, t=a / se if se > 0 else np.nan, eq_day=m.mean(), day_t=m.mean() / (m.std(ddof=1) / G ** .5) if G > 1 else np.nan, wo_best=wo(1), wo_top2=wo(2), best_share=T.max() / T.sum() if T.sum() > 0 else np.nan, total=T.sum())
def flip_p(v, day, B=20000, seed=15):
    """two-sided p for mean 0: whole days' centred-at-zero totals get random signs (null imposed)"""
    s = pd.Series(np.asarray(v, float)).groupby(np.asarray(day)).sum().to_numpy(); w = np.random.default_rng(seed).choice([-1., 1.], (B, len(s))) @ s; return (1 + (np.abs(w) >= abs(s.sum()) - 1e-12).sum()) / (B + 1)
def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); q = np.empty(len(p)); q[o] = np.minimum(1, np.maximum.accumulate(p[o] * (len(p) - np.arange(len(p))))); return q
