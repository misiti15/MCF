"""Required robustness columns for every row of this study (WW-CLUSTER): n, total, avg R, avg R w/o best day,
avg R w/o top 2 days, day-clustered t (mcf/analytics/robust.py day_t of per-session mean R), best-day share, days.
Educational only - not financial advice."""
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from mcf.analytics.robust import day_t, wo_top_days  # noqa: E402


def rstats(t, col="r"):
    if t is None or not len(t):
        return dict(n=0, days=0, total=0.0, avg=None, wo_best=None, wo_top2=None, day_t=None, best_share=None, worst_day=None)
    g = t.groupby("date")[col].agg(["size", "sum", "mean"])
    days = {str(d): [int(r["size"]), float(r["sum"])] for d, r in g.iterrows()}
    tot = float(t[col].sum())
    best = g["sum"].idxmax()
    rest = t[t.date != best]
    return dict(n=int(len(t)), days=int(len(g)), total=round(tot, 2), avg=round(float(t[col].mean()), 4),
                wo_best=round(float(rest[col].mean()), 4) if len(rest) else None,
                wo_top2=None if wo_top_days(days, 2) is None else round(wo_top_days(days, 2), 4),
                day_t=round(day_t(g["mean"].tolist()), 2) if len(g) > 2 else None,
                best_share=round(float(g["sum"].max() / tot), 2) if tot > 0 else None,
                worst_day=round(float(g["sum"].min()), 2))
