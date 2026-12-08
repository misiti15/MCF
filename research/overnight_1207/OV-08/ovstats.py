"""Shared stats for OV-07 / OV-08 (uses mcf.analytics.robust.day_t). Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/wt_ov_NEWDATA")
from mcf.analytics.robust import day_t


def summ(r, dates, hit=None):
    r = np.asarray(r, float); dates = np.asarray(dates)
    ok = ~np.isnan(r); r, dates = r[ok], dates[ok]
    if len(r) == 0:
        return {"n": 0}
    s = pd.Series(r).groupby(dates)
    dsum, dmean = s.sum(), s.mean()
    tot = float(r.sum()); best = dsum.idxmax()
    top2 = dsum.sort_values().index[-2:]
    out = {"n": int(len(r)), "days": int(len(dsum)), "avg_r": round(float(r.mean()), 4), "total_r": round(tot, 1),
           "day_t": round(day_t(dmean.values), 2),
           "avg_wo_best_day": round(float(r[dates != best].mean()), 4) if len(dsum) > 1 else None,
           "avg_wo_top2_days": round(float(r[~np.isin(dates, top2)].mean()), 4) if len(dsum) > 2 else None,
           "best_day_share": round(float(dsum.max()) / tot, 3) if tot > 0 else None,
           "win_rate": round(float((r > 0).mean()), 3)}
    return out
