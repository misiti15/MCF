"""Live record helpers (LR8 R after costs from lots.parquet). Educational only - not financial advice."""
import sys, json, math
import pandas as pd


def rec(t):
    if not len(t):
        return dict(n=0)
    day = t.groupby("date").r.agg(["sum", "count", "mean"]).sort_index()
    n = len(t); tot = float(t.r.sum()); best = day["sum"].idxmax()
    rest = day.drop(best); top2 = day["sum"].sort_values(ascending=False).index[:2]
    r2 = day.drop(top2)
    m = day["mean"]; dt = None
    if len(m) > 2 and m.std(ddof=1) > 0:
        dt = float(m.mean() / (m.std(ddof=1) / math.sqrt(len(m))))
    return dict(n=n, days=int(len(day)), first=day.index[0], last=day.index[-1], total=round(tot, 2), avg=round(tot / n, 4),
                wo_best=round(float(rest["sum"].sum() / rest["count"].sum()), 4) if len(rest) else None,
                best_day=best, best_r=round(float(day["sum"].max()), 2),
                best_share=round(float(day["sum"].max() / tot), 2) if tot > 0 else None,
                day_t=round(dt, 2) if dt is not None else None,
                wo_top2=round(float(r2["sum"].sum() / r2["count"].sum()), 4) if len(r2) else None,
                last10=round(float(day["sum"].tail(10).sum()), 2), last5=round(float(day["sum"].tail(5).sum()), 2),
                green=round(float((day["sum"] > 0).mean()), 2), worst_r=round(float(day["sum"].min()), 2),
                win=round(float((t.r > 0).mean()), 3),
                big_days=[(d, round(float(v), 1)) for d, v in day["sum"].items() if v >= 10])
