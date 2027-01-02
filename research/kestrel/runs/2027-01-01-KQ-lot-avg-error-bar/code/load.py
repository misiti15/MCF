"""KQ-20 shared loader (nothing scored here). Educational only - not financial advice.

    import sys; sys.path.insert(0, "<run folder>/code"); from load import window, regular_sizes, lots
    n, T, Q, dates = window("W-ALL")        # int64, float64, float64 arrays in date order; list of dates
Source of every figure: Live (journal run 1, kind paper), R after LR8 costs, arena pool (graveyard == 0).
Rule-change note: the ARENA rulebook (session 2026-12-02) is inside W-ALL and W-KQ02.
"""
import hashlib
import os

import numpy as np
import pandas as pd

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
SHA_SESSIONS = "768795d37cbecc22177759a19172d157f634b80d4c151782218b10c8f0746fba"
SHA_LOTS = "b2729cb54665381837b8e08976c3b4645a051068cf8e303de04bc8ff851e0262"
EXPECT = {"W-ALL": (61, 32905), "W-PRE": (40, 24865), "W-POST": (21, 8040), "W-KQ02": (57, 31831)}
GIANT = "2026-11-25"


def _sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def sessions():
    p = os.path.join(DATA, "sessions.csv")
    assert _sha(p) == SHA_SESSIONS, "sessions.csv changed"
    return pd.read_csv(p)


def window(w):
    """(n, T, Q, dates) of one window, date order. W-KQ02 comes from KQ-02's own lots file (anchors only)."""
    s = sessions()
    s = s[s.window == w].sort_values("date")
    D, N = EXPECT[w]
    assert len(s) == D and int(s.n.sum()) == N
    return s.n.to_numpy(np.int64), s["T"].to_numpy(float), s.Q.to_numpy(float), s.date.tolist()


def regular_sizes():
    """The 60 W-ALL arena session lot counts other than 11-25, date order (made-up cells 5-8; counts only)."""
    s = sessions()
    s = s[(s.window == "W-ALL") & (s.date != GIANT)].sort_values("date")
    x = s.n.to_numpy(np.int64)
    assert len(x) == 60 and abs(x.mean() - 510.45) < 0.005
    return x


def lots():
    """Slim arena lot rows, 61 sessions: date, acct, id, strategy, side_lbl, arena_era, r (5 decimals)."""
    p = os.path.join(DATA, "arena_lots.csv.gz")
    assert _sha(p) == SHA_LOTS, "arena_lots.csv.gz changed"
    return pd.read_csv(p)
