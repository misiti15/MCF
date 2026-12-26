"""Market-adjusted R per lot and the "how many sessions until we can tell" arithmetic (Kestrel KQ-09 / KQ-06;
research/kestrel/fable_review_1226).

Market-adjusted R answers "did the setup pick well, or did the market just move its way?":

    market R = side x beta x (SPY % move over the lot's own holding window / 100) x entry / |entry - stop|
    adjusted R = R after costs - market R

It differs from BETA1 "Avg R ex-market" (mcf/analytics/market_beta.py), which fits one in-sample slope per setup and
reports an intercept: here every LOT is adjusted with a beta known before the session (default 1.0), so lots can be
pooled by day, side, family or account and the day-to-day swing of a one-sided book shrinks (Live 12-02..12-24: daily
long-vs-short link -0.87 raw, -0.37 adjusted; sessions needed to see +0.05R per lot on one side ~120 -> ~15-20).

A measurement only: it is not a hedge, never changes which trades are taken and is not a promotion rule.
Educational only - not financial advice.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from mcf.analytics.market_beta import spy_moves
from mcf.analytics.robust import day_t


def market_r(trades: pd.DataFrame, spy_pct, beta=1.0) -> pd.Series:
    """The market's part of each lot's R. `trades` needs side (+1 / -1), entry and stop; `spy_pct` is SPY's % move over
    each lot's entry->exit window (mcf.analytics.market_beta.spy_moves); `beta` a number or a per-lot series (NaN -> 1)."""
    risk = (trades["entry"].astype(float) - trades["stop"].astype(float)).abs()
    lev = trades["entry"].astype(float) / risk.where(risk > 0)
    b = pd.Series(beta, index=trades.index, dtype=float).fillna(1.0) if not np.isscalar(beta) else float(beta)
    return trades["side"].astype(float) * b * pd.Series(spy_pct, index=trades.index, dtype=float) / 100.0 * lev


def adjusted_r(trades: pd.DataFrame, spy: pd.DataFrame | None, r_col: str = "r", beta=1.0) -> pd.DataFrame:
    """`trades` with `spy_pct`, `mkt_r` and `r_adj` added. Lots without SPY bars for their window get NaN in all three
    (leave them out; never treat them as zero market move)."""
    out = trades.copy()
    out["spy_pct"] = spy_moves(out, spy)
    out["mkt_r"] = market_r(out, out["spy_pct"], beta)
    out["r_adj"] = out[r_col].astype(float) - out["mkt_r"]
    return out


def day_stats(lots: pd.DataFrame, col: str = "r", day_col: str = "date") -> dict:
    """Per-lot average with the day-clustered figures every review shows (rule 38) plus the spread of the per-day mean,
    which is what decides how long a verdict takes."""
    x = lots[[day_col, col]].dropna()
    if not len(x):
        return {"n": 0, "days": 0, "avg": None, "day_t": None, "sd_day_mean": None}
    means = x.groupby(day_col)[col].mean()
    sd = float(means.std(ddof=1)) if len(means) > 1 else None
    return {"n": int(len(x)), "days": int(len(means)), "avg": float(x[col].mean()),
            "day_t": day_t(means.tolist()) if len(means) > 2 else None, "sd_day_mean": sd}


def sessions_needed(sd_day_mean: float, edge: float, t: float = 2.0, active_rate: float = 1.0) -> int | None:
    """Sessions until an average edge of `edge` R per lot reaches a day-clustered t of `t`, given the standard deviation
    of the per-day mean R and the share of sessions the record is active. None when the inputs cannot give an answer."""
    if not (sd_day_mean and sd_day_mean > 0 and edge and edge > 0 and 0 < active_rate <= 1):
        return None
    return int(math.ceil((t * sd_day_mean / edge) ** 2 / active_rate))


def detectable_edge(sd_day_mean: float, sessions: float, t: float = 2.0, active_rate: float = 1.0) -> float | None:
    """The smallest average edge (R per lot) that reaches t after `sessions` sessions: the honest error bar of a record."""
    days = sessions * active_rate if sessions and 0 < active_rate <= 1 else 0
    if not (sd_day_mean and sd_day_mean > 0 and days > 0):
        return None
    return float(t * sd_day_mean / math.sqrt(days))
