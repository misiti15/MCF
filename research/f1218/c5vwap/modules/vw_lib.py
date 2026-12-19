# C5-VWAP shared helpers (F1218 swarm, PREREG.md in ../; research only, not enabled in any account).
# Educational only - not financial advice.
"""Point-in-time helpers for the VWAP-loss variants. Every value uses only the current and earlier 5-minute bars of the
same symbol-session. a7 / a7_stop come unchanged from research/bdi/cwt/live/cwt_live_lib.py (the CWT09 parent's code)."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_REL = "research/bdi/cwt/live/cwt_live_lib.py"
_ROOTS = [q for q in Path(__file__).resolve().parents if (q / _REL).exists()]
ROOT = _ROOTS[0]
sys.path.insert(0, str(ROOT / "research/bdi/cwt/live"))
import cwt_live_lib as CW  # noqa: E402

LEV = frozenset(json.loads((ROOT / "research/ultimate_1119/modules/ULT-26_symbols.json").read_text())["LEV"])
ANCHOR = 950


def col(df, k):
    return df[k].to_numpy(dtype=float)


def keys(df):
    day = df["date"].astype(str).to_numpy() if "date" in df else pd.DatetimeIndex(df.index).strftime("%Y-%m-%d").to_numpy()
    if "symbol" in df:
        day = df["symbol"].astype(str).to_numpy() + "|" + day
    return day.astype(object)


def seg(df):
    k = keys(df)
    return np.cumsum(np.r_[True, k[1:] != k[:-1]]) - 1 if len(k) else np.zeros(0, int)


def prev_in_seg(x, sg):
    p = np.r_[np.nan, np.asarray(x, float)[:-1]]
    if len(sg):
        p[np.r_[True, sg[1:] != sg[:-1]]] = np.nan
    return p


def prior_any(b, sg):
    """True when b was True on an EARLIER bar of the same symbol-session."""
    cm = pd.Series(np.asarray(b, bool)).groupby(sg).cummax().to_numpy(bool)
    p = prev_in_seg(cm.astype(float), sg)
    return p == 1.0


def spy_since(df):
    if "spy_fo" not in df.columns:
        return np.full(len(df), np.nan)
    fo, tod = col(df, "spy_fo"), col(df, "tod")
    a = pd.Series(np.where(tod == ANCHOR, fo, np.nan)).groupby(seg(df)).transform("first").to_numpy(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return ((1 + fo / 100) / (1 + a / 100) - 1) * 100


def _tod_mult(tod):
    return np.where(tod < 935, 3.8, np.where(tod < 950, 2.1, np.where(tod < 1030, 1.4, 1.0)))


def house_intake(df):
    """price >= $10, |gap| < 20%, daily ATR known, LR8 stop-out cost_r <= 0.10 (R = 0.25 x daily ATR)."""
    px, atr, tod = col(df, "close"), col(df, "atr_d"), col(df, "tod")
    with np.errstate(invalid="ignore", divide="ignore"):
        one = 0.01 + px * 1e-4
        cost_r = (one * _tod_mult(tod) + one + 0.02) / (0.25 * atr)
        return (px >= 10) & (np.abs(col(df, "gap")) < 20) & (atr > 0) & (cost_r <= 0.10)


def not_lev(df):
    if "symbol" not in df.columns:
        return np.ones(len(df), bool)
    return ~np.isin(df["symbol"].astype(str).to_numpy(), list(LEV))


def first_hit(m, df):
    hit = np.flatnonzero(m)
    out = np.zeros(len(m), bool)
    if len(hit):
        k = keys(df)[hit]
        out[hit[np.r_[True, k[1:] != k[:-1]]]] = True
    return out


def vwap(df):
    return col(df, "close") / (1 + col(df, "vwapDistPct") / 100)


def first_hour_high(df):
    tod, h = col(df, "tod"), col(df, "high")
    return pd.Series(np.where(tod <= 1030, h, np.nan)).groupby(seg(df)).transform("max").to_numpy(float)


def a7(df, gap):
    return np.asarray(CW.a7(df, gap, 1), bool)


def a7_stop(f, i):
    return CW.a7_stop(f, i)


def rand_pick(df, p, salt=""):
    """deterministic pseudo-random row pick (hash of symbol|date|tod|salt) with probability p (random-entry controls)."""
    k = pd.Series(keys(df)).astype(str) + "|" + df["tod"].astype(int).astype(str).to_numpy() + salt
    h = pd.util.hash_pandas_object(k, index=False).to_numpy()
    return (h % 100000) < int(p * 100000)
