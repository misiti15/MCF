"""Full cards (n, avg, w/o best day, w/o top-2 days, best-day share, day t, worst day, total) per leg for parent and copies
from scored/<parent>.parquet, plus verdict (evalx rule) and Tier. Usage: cards.py SCORED_DIR prereg.json out.json"""
import json, math, sys, glob
import pandas as pd, numpy as np
def card(t):
    if t is None or not len(t): return dict(n=0)
    d = t.groupby("date").r.sum(); best = d.idxmax(); top2 = d.nlargest(2).index
    tot = t.r.sum()
    dt = d.mean() / (d.std(ddof=1) / math.sqrt(len(d))) if len(d) > 2 and d.std() > 0 else None
    r = lambda x: None if x is None or (isinstance(x, float) and not np.isfinite(x)) else round(float(x), 4)
    return dict(n=int(len(t)), days=int(len(d)), avg=r(t.r.mean()), wo=r(t[t.date != best].r.mean()) if (t.date != best).any() else None,
                wo2=r(t[~t.date.isin(top2)].r.mean()) if (~t.date.isin(top2)).any() else None,
                best_share=r(d.max() / tot) if tot > 0 else None, day_t=r(dt), worst=r(d.min()), total=r(tot),
                win=r((t.r > 0).mean()))
def verdict(p, c, min_n=10):
    if not c.get("n"): return "FAIL (no trades)"
    if c["n"] < min_n: return f"FAIL (only {c['n']} trades: no evidence)"
    a, b = p["avg"], c["avg"]
    meets = b >= a - 0.01 or (a > 0 and b >= 0.95 * a)
    wo_ok = p.get("wo") is None or c.get("wo") is None or c["wo"] >= p["wo"] - max(0.02, 0.10 * abs(p["wo"]))
    w_ok = c["worst"] >= p["worst"] - max(0.02, 0.10 * abs(p["worst"]))
    return "PASS" if (meets and wo_ok and w_ok) else "FAIL" + ("" if meets else " avgR") + ("" if wo_ok else " w/o-best") + ("" if w_ok else " worst-day")
