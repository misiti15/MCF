"""Shared ground truth for the accel tracks (2026-12-22). Read-only helpers; pandas + numpy only.
Educational only - not financial advice.

    import sys; sys.path.insert(0, "<this folder>"); import truth
    ss, tr = truth.load()                  # setup_sessions.csv, trades.csv (Live, run 1, LR8 R after costs)
    v = truth.verdicts()                   # verdicts.csv (eventual verdict on the FULL live record)
    sp = truth.split()                     # split.json (by-setup 70/30 + out-of-time cutoff)
    rec = truth.record(tr[tr.date < "2026-12-02"])   # recompute the same stats on any slice
    truth.verdict_of(rec)                  # apply the same firm rule to a slice (e.g. a track's early read)
"""
from __future__ import annotations

import json
import math
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_ACTIVE, MIN_TRADES = 15, 30          # reps gate (C3-ROT / FOOTRACE: 15 active days AND 30 trades)
OOT_CUTOFF = "2026-12-02"                # ARENA rulebook start (rule change: 1R=0.125%, -2R per-setup stop everywhere)


def _p(name):
    return os.path.join(HERE, name)


def load(extra: bool = False):
    """(setup_sessions, trades); extra=True also returns whatif_trades, shadow_trades, shadow_sessions."""
    ss = pd.read_csv(_p("setup_sessions.csv"))
    tr = pd.read_csv(_p("trades.csv"))
    if not extra:
        return ss, tr
    return ss, tr, pd.read_csv(_p("whatif_trades.csv")), pd.read_csv(_p("shadow_trades.csv")), pd.read_csv(_p("shadow_sessions.csv"))


def day_t(means) -> float:
    """Day-clustered t (mirrors mcf/analytics/robust.day_t): mean of per-session mean R / its standard error."""
    x = [float(v) for v in means]
    n = len(x)
    if n <= 2:
        return 0.0
    m = sum(x) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1))
    return 0.0 if not sd > 0 else m / (sd / math.sqrt(n))


def record(trades: pd.DataFrame) -> pd.DataFrame:
    """Per-setup record from trade rows (columns setup, date, r): trades, active sessions, total/avg R, avg R w/o best
    day, best-day share, avg R w/o top 2 days, day-clustered t, shrunk estimate (C3-BAR2: n/(n+150)avg + 150/(n+150)(-0.10))."""
    rows = []
    for s, g in trades.groupby("setup"):
        d = g.groupby("date")["r"].agg(["sum", "size"]).sort_values("sum", ascending=False)
        n, tot = int(d["size"].sum()), float(d["sum"].sum())
        avg = tot / n if n else float("nan")
        wo1 = (tot - d["sum"].iat[0]) / (n - d["size"].iat[0]) if len(d) > 1 else float("nan")
        wo2 = (tot - d["sum"].iloc[:2].sum()) / (n - d["size"].iloc[:2].sum()) if len(d) > 2 else float("nan")
        share = d["sum"].iat[0] / tot if tot > 0 else float("nan")
        rows.append({"setup": s, "trades": n, "active": len(d), "total_r": round(tot, 4), "avg_r": round(avg, 4),
                     "avg_r_wo_best": round(wo1, 4), "avg_r_wo_top2": round(wo2, 4), "best_day_share": round(share, 4),
                     "day_t": round(day_t((d["sum"] / d["size"]).tolist()), 3),
                     "shrunk": round(n / (n + 150) * avg + 150 / (n + 150) * -0.10, 4),
                     "first": g["date"].min(), "last": g["date"].max()})
    return pd.DataFrame(rows)


def verdict_of(rec: pd.DataFrame, min_active: int = MIN_ACTIVE, min_trades: int = MIN_TRADES) -> pd.Series:
    """Firm verdict: reps (>= 15 active AND >= 30 trades) then GOOD = avg>0 & w/o best>0 & day t>1;
    BAD = avg<=0 & w/o best<=0; else UNDECIDED. Below the reps -> NO_REPS."""
    reps = (rec.active >= min_active) & (rec.trades >= min_trades)
    good = (rec.avg_r > 0) & (rec.avg_r_wo_best > 0) & (rec.day_t > 1)
    bad = (rec.avg_r <= 0) & (rec.avg_r_wo_best <= 0)
    out = np.where(~reps, "NO_REPS", np.where(good, "GOOD", np.where(bad, "BAD", "UNDECIDED")))
    return pd.Series(out, index=rec.index)


def verdicts() -> pd.DataFrame:
    return pd.read_csv(_p("verdicts.csv"))


def split() -> dict:
    with open(_p("split.json")) as f:
        return json.load(f)


def by_setup(df: pd.DataFrame, part: str = "test", col: str = "setup") -> pd.DataFrame:
    """Rows of df whose setup is in the by-setup 'fit' or 'test' part (setups not in split.json -> dropped)."""
    sp = split()["by_setup"]
    return df[df[col].isin(set(sp[part]))]


def out_of_time(df: pd.DataFrame, part: str = "test", col: str = "date") -> pd.DataFrame:
    """'fit' = sessions before OOT_CUTOFF, 'test' = on/after it."""
    c = split()["out_of_time"]["cutoff"]
    return df[df[col] < c] if part == "fit" else df[df[col] >= c]
