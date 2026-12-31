"""Copy of the beta helpers of mcf/analytics/madj.py (commit 4a6cc13eb, PR #345), which is not on the research branch.
Verbatim: ETF_BETA, prior_beta, point_in_time_beta, lot_betas. Nothing else of the module is used here.
A measurement only (KQ-09): not a hedge, not a rule. Educational only - not financial advice.
"""

import math
from statistics import NormalDist

import numpy as np
import pandas as pd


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
