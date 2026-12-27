"""Market-adjusted R per lot and the "how many sessions until we can tell" arithmetic (Kestrel KQ-09 / KQ-06;
research/kestrel/fable_review_1226).

Market-adjusted R answers "did the setup pick well, or did the market just move its way?":

    market R = side x beta x (SPY % move over the lot's own holding window / 100) x entry / |entry - stop|
    adjusted R = R after costs - market R

It differs from BETA1 "Avg R ex-market" (mcf/analytics/market_beta.py), which fits one in-sample slope per setup and
reports an intercept: here every LOT is adjusted with a beta known before the session, so lots can be pooled by day,
side, family or account and the day-to-day swing of a one-sided book shrinks.

Beta (corrected 2026-12-27): per symbol, point in time. `point_in_time_beta` fits the stock's 5-minute returns on SPY's
over PRIOR sessions only (never the lot's own day), shrinks the fit halfway to a prior and bounds it to -4..+4. The prior
is `prior_beta`: the signed nominal leverage for known leveraged / inverse ETFs (`ETF_BETA`: TQQQ / SPXL +3, SQQQ / SPXS
-3, SH -1, ...), 1.0 for everything else. A symbol without enough prior bars gets its prior (`lot_betas`). The first
version defaulted every lot to 1.0 and its research tool clipped the fit to 0..3 around 1.0, so inverse ETFs got 0 and
3x ETFs about 2: the market part had the wrong sign or size on those lots.

"Sessions needed" (corrected 2026-12-27) is sized for 80% power at a two-sided 5% test by default (multiplier
z_alpha + z_power = 1.96 + 0.84 = 2.80); the first version used t = 2, which is only a ~50% chance of seeing a real
edge of that size. Units: `edge` and `sd_day_mean` are both in R per lot averaged within a session (the per-day mean R,
sessions weighted equally, which is what the day-clustered t tests). With a flat per-lot edge the expected per-day mean
equals the per-lot edge, so no conversion by lots per day is needed; `sd_day_mean` already carries the lots-per-day
averaging. Do not feed it the sd of daily R SUMS.

A measurement only: it is not a hedge, never changes which trades are taken and is not a promotion rule.
Educational only - not financial advice.
"""
from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np
import pandas as pd

from mcf.analytics.market_beta import spy_moves
from mcf.analytics.robust import day_t

# Signed nominal daily leverage of known leveraged / inverse ETFs, used as the beta prior vs SPY. Broad-index funds
# track SPY closely (Nasdaq / small-cap ones run a little above their leverage vs SPY); sector, commodity and
# single-stock funds are rougher (their underlying's own beta is not 1), so for them the prior mainly fixes the SIGN
# and order of size and the point-in-time fit does the rest. Volatility products (UVXY, VXX, ...) are left out on
# purpose: no fixed leverage to SPY; their fit (bounded -4..+4, shrunk to 1.0) carries the sign.
ETF_BETA: dict[str, float] = {
    # S&P 500
    "SSO": 2.0, "SPUU": 2.0, "SPXL": 3.0, "UPRO": 3.0, "SH": -1.0, "SPDN": -1.0, "SDS": -2.0, "SPXS": -3.0, "SPXU": -3.0,
    # Nasdaq-100
    "QLD": 2.0, "TQQQ": 3.0, "PSQ": -1.0, "QID": -2.0, "SQQQ": -3.0,
    # Dow
    "DDM": 2.0, "UDOW": 3.0, "DOG": -1.0, "DXD": -2.0, "SDOW": -3.0,
    # Russell 2000
    "UWM": 2.0, "TNA": 3.0, "URTY": 3.0, "RWM": -1.0, "TWM": -2.0, "TZA": -3.0, "SRTY": -3.0,
    # sectors (rough)
    "SOXL": 3.0, "SOXS": -3.0, "USD": 2.0, "TECL": 3.0, "TECS": -3.0, "ROM": 2.0, "FAS": 3.0, "FAZ": -3.0,
    "LABU": 3.0, "LABD": -3.0, "ERX": 2.0, "ERY": -2.0, "DPST": 3.0, "NAIL": 3.0, "CURE": 3.0, "WEBL": 3.0, "WEBS": -3.0,
    # single stocks (rough: 2x the stock, stock beta taken as 1)
    "NVDL": 2.0, "NVDU": 2.0, "NVDD": -1.0, "NVDQ": -2.0, "TSLL": 2.0, "TSLR": 2.0, "TSLQ": -1.0, "TSLZ": -2.0,
    "MSTU": 2.0, "MSTX": 2.0, "MSTZ": -2.0, "AMDL": 2.0, "CONL": 2.0, "AAPU": 2.0, "AMZU": 2.0, "METU": 2.0,
    "GGLL": 2.0, "MSFU": 2.0, "PLTU": 2.0,
}

BETA_BOUNDS = (-4.0, 4.0)


def prior_beta(symbol) -> float:
    """The beta used when no point-in-time fit exists, and the target the fit is shrunk to: signed nominal leverage for
    known leveraged / inverse ETFs, else 1.0."""
    return float(ETF_BETA.get(str(symbol or "").upper(), 1.0))


def point_in_time_beta(returns_by_day: dict, day: str, lookback: int = 10, min_sessions: int = 3,
                       min_obs: int = 150, shrink: float = 0.5, market: str = "SPY",
                       bounds: tuple = BETA_BOUNDS) -> dict:
    """{symbol: beta} known before session `day`. `returns_by_day` maps 'YYYY-MM-DD' -> DataFrame of 5-minute log
    returns (one column per symbol, incl. `market`); only sessions strictly before `day` are used (the last
    `lookback` of them, at least `min_sessions`). Each fit = shrink x prior + (1 - shrink) x OLS slope, then bounded.
    Symbols with fewer than `min_obs` paired returns are left out (use `lot_betas` for the fallback)."""
    prior = sorted(d for d in returns_by_day if str(d) < str(day))[-lookback:]
    if len(prior) < min_sessions:
        return {}
    r = pd.concat([returns_by_day[d] for d in prior])
    if market not in r.columns:
        return {}
    m = r[market]
    out = {}
    for c in r.columns:
        x = r[c]
        k = x.notna() & m.notna()
        if c == market or k.sum() < min_obs:
            continue
        v = float(m[k].var())
        if not v > 0:
            continue
        slope = float(np.cov(x[k], m[k])[0, 1] / v)
        out[c] = float(np.clip(shrink * prior_beta(c) + (1 - shrink) * slope, *bounds))
    return out


def lot_betas(symbols, estimates: dict | None = None) -> pd.Series:
    """Per-lot beta: the point-in-time estimate where there is one, else `prior_beta` (leverage map, else 1.0)."""
    s = pd.Series(symbols)
    est = estimates or {}
    return pd.Series([float(est[x]) if x in est and np.isfinite(est[x]) else prior_beta(x) for x in s],
                     index=s.index, dtype=float)


def market_r(trades: pd.DataFrame, spy_pct, beta=None) -> pd.Series:
    """The market's part of each lot's R. `trades` needs side (+1 / -1), entry and stop; `spy_pct` is SPY's % move over
    each lot's entry->exit window (mcf.analytics.market_beta.spy_moves). `beta`: a number, a per-lot series (NaN ->
    that lot's `prior_beta` if `trades` has `symbol`, else 1.0), or None = `prior_beta` per symbol (1.0 without a
    `symbol` column)."""
    risk = (trades["entry"].astype(float) - trades["stop"].astype(float)).abs()
    lev = trades["entry"].astype(float) / risk.where(risk > 0)
    fallback = (lot_betas(trades["symbol"]).set_axis(trades.index) if "symbol" in trades.columns
                else pd.Series(1.0, index=trades.index))
    if beta is None:
        b = fallback
    elif np.isscalar(beta):
        b = float(beta)
    else:
        b = pd.Series(beta, index=trades.index, dtype=float).fillna(fallback)
    return trades["side"].astype(float) * b * pd.Series(spy_pct, index=trades.index, dtype=float) / 100.0 * lev


def adjusted_r(trades: pd.DataFrame, spy: pd.DataFrame | None, r_col: str = "r", beta=None) -> pd.DataFrame:
    """`trades` with `spy_pct`, `mkt_r` and `r_adj` added. Lots without SPY bars for their window get NaN in all three
    (leave them out; never treat them as zero market move). `beta` as in `market_r`."""
    out = trades.copy()
    out["spy_pct"] = spy_moves(out, spy)
    out["mkt_r"] = market_r(out, out["spy_pct"], beta)
    out["r_adj"] = out[r_col].astype(float) - out["mkt_r"]
    return out


def day_stats(lots: pd.DataFrame, col: str = "r", day_col: str = "date") -> dict:
    """Per-lot average with the day-clustered figures every review shows (rule 38) plus the per-day mean and its
    spread (R per lot averaged within a session), which is what decides how long a verdict takes. `avg` weights lots,
    `avg_day_mean` weights sessions (the number the day t and `sessions_needed` are about)."""
    x = lots[[day_col, col]].dropna()
    if not len(x):
        return {"n": 0, "days": 0, "avg": None, "avg_day_mean": None, "day_t": None, "sd_day_mean": None}
    means = x.groupby(day_col)[col].mean()
    sd = float(means.std(ddof=1)) if len(means) > 1 else None
    return {"n": int(len(x)), "days": int(len(means)), "avg": float(x[col].mean()), "avg_day_mean": float(means.mean()),
            "day_t": day_t(means.tolist()) if len(means) > 2 else None, "sd_day_mean": sd}


def z_multiplier(power: float = 0.8, z_alpha: float = 1.96) -> float:
    """z_alpha + z_power: 1.96 + 0.84 = 2.80 at the default 80% power (power 0.5 gives 1.96, the old t = 2 rule)."""
    if not 0 < power < 1:
        raise ValueError("power must be between 0 and 1")
    return float(z_alpha + NormalDist().inv_cdf(power))


def sessions_needed(sd_day_mean: float, edge: float, power: float = 0.8, z_alpha: float = 1.96,
                    active_rate: float = 1.0) -> int | None:
    """Sessions until a true edge of `edge` R per lot (per-day mean, see module notes) is seen at a two-sided 5% day-
    clustered test with probability `power`, given the sd of the per-day mean R and the share of sessions the record
    is active: ((z_alpha + z_power) x sd / edge)^2 / active_rate. None when the inputs cannot give an answer."""
    if not (sd_day_mean and sd_day_mean > 0 and edge and edge > 0 and 0 < active_rate <= 1):
        return None
    return int(math.ceil((z_multiplier(power, z_alpha) * sd_day_mean / edge) ** 2 / active_rate))


def detectable_edge(sd_day_mean: float, sessions: float, power: float = 0.8, z_alpha: float = 1.96,
                    active_rate: float = 1.0) -> float | None:
    """The smallest true edge (R per lot, per-day mean) that `sessions` sessions find with probability `power` at a
    two-sided 5% test: the honest error bar of a record."""
    days = sessions * active_rate if sessions and 0 < active_rate <= 1 else 0
    if not (sd_day_mean and sd_day_mean > 0 and days > 0):
        return None
    return float(z_multiplier(power, z_alpha) * sd_day_mean / math.sqrt(days))
