"""KQ-02 analyst B (analytic route) - shared helpers. Source: Live, R after LR8 costs. Reads data/ only.
Educational only - not financial advice."""
import os
import numpy as np
import pandas as pd

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RUN, "data")
RES = os.path.join(RUN, "results")
WIN = {"ALL": ("2026-10-06", "2026-12-24"), "PRE": ("2026-10-06", "2026-12-01"), "POST": ("2026-12-02", "2026-12-24")}
POPS = {"arena": 0, "graveyard": 1}
NOTE = ("Rule-change note: ARENA rulebook from session 12-02 (1R = 0.125% of equity, -2R per-setup daily stop, one "
        "rulebook) - W-ALL pools two regimes; LR8 costs re-costed on one basis for the whole window.")


def load_lots():
    L = pd.read_csv(os.path.join(DATA, "lots.csv.gz"),
                    usecols=["date", "graveyard", "arena_era", "setup", "family", "family_group", "origin", "side",
                             "r", "r_adjb", "dup"])
    return L


def popwin(L, pop, w):
    a, b = WIN[w]
    return L[(L.dup == 0) & (L.graveyard == POPS[pop]) & (L.date >= a) & (L.date <= b)]


def unit_mask(Y, cls, key):
    if cls == "BOOK":
        return np.ones(len(Y), bool)
    if cls == "SIDE":
        return (Y.side == key).values
    if cls == "ORIGIN_SIDE":
        o, s = key.split("|")
        return ((Y.origin == o) & (Y.side == s)).values
    if cls == "FG":
        return (Y.family_group == key).values
    if cls == "FG_SIDE":
        f, s = key.split("|")
        return ((Y.family_group == f) & (Y.side == s)).values
    if cls == "SETUP":
        return (Y.setup == key).values
    raise ValueError(cls)


# ---- Student t two-sided p and quantile without scipy (regularised incomplete beta, continued fraction) ----
def _betacf(a, b, x):
    from math import fabs
    MAXIT, EPS, FPMIN = 500, 3e-16, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if fabs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = FPMIN if fabs(d) < FPMIN else d
        c = 1.0 + aa / c
        c = FPMIN if fabs(c) < FPMIN else c
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = FPMIN if fabs(d) < FPMIN else d
        c = 1.0 + aa / c
        c = FPMIN if fabs(c) < FPMIN else c
        d = 1.0 / d
        de = d * c
        h *= de
        if fabs(de - 1.0) < EPS:
            break
    return h


def betainc(a, b, x):
    from math import lgamma, exp, log
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * log(x) + b * log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_p2(t, df):
    """two-sided p of a t statistic with df degrees of freedom"""
    if not np.isfinite(t) or df <= 0:
        return np.nan
    return betainc(df / 2.0, 0.5, df / (df + t * t))


def t_crit(df, alpha=0.05):
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_p2(mid, df) > alpha:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def band(ir):
    if not np.isfinite(ir):
        return "n/a"
    return "inflated" if ir >= 1.15 else "grey" if ir >= 1.10 else "honest" if ir >= 0.90 else "conservative"
