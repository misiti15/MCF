"""B12 shared code: pile-up events, SPY paths, day-clustered statistics. Educational only - not financial advice.
Env: B12_DATA = folder made by fetch.py + fires.py, MCF_ROOT = trunk checkout."""
import os
from pathlib import Path
import numpy as np, pandas as pd
from fires import rules, slot
DATA = Path(os.environ["B12_DATA"]); D0 = pd.Timestamp("2020-01-01")
HALF = {"2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
BAD = {"2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"}
def date(day): return str((D0 + pd.Timedelta(days=int(day))).date())
def period(d): return "FIT" if d < "2023" else "CHECK" if d < "2024-11-01" else "RECENT"
def bars(rg):
    """one row per 5-minute bar close 09:50..15:00: breadth, breadth_open, spy_fo, qqq_fo, names above each floor, average stock's later move"""
    T = pd.read_parquet(DATA / f"bars_{rg}.parquet"); T["date"] = T.day.map({d: date(d) for d in T.day.unique()}); T["period"] = T.date.map(period)
    return T[~T.date.isin(HALF | BAD)].reset_index(drop=True)
def piles(rg, nmin=50):
    """one row per (rule, day, bar) with at least nmin first fires. minute = minutes after midnight of the bar close; fresh = not the rule's first window bar"""
    z = np.load(DATA / f"fires_{rg}.npz"); R = rules(); k = (z["s"].astype(np.int64) * 5000 + z["day"]) * 63 + z["bar"]; u, n = np.unique(k, return_counts=True); m = n >= nmin
    e = pd.DataFrame(dict(s=u[m] // 63 // 5000, day=u[m] // 63 % 5000, bar=u[m] % 63, n=n[m])); e["date"] = e.day.map({d: date(d) for d in e.day.unique()}); e = e[~e.date.isin(HALF | BAD)].reset_index(drop=True)
    for c in ("side", "lo", "adv", "mech", "src", "id", "geom"): e[c] = [R[i][c] for i in e.s]
    e["minute"] = 590 + 5 * e.bar; e["fresh"] = e.bar != slot(e.lo); e["period"] = e.date.map(period); return e
