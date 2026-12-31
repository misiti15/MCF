# Educational only — not financial advice
"""Educational only — not financial advice

KH-08 loader for the session table.  Research only.

    from load_kh08 import load, COLS
    d = load()                 # DEV + PURGE complete; HOLDOUT rows carry the 09:50 facts but NO target and NO
                               # persistence lag (those are blank).  This is what analysts A / B / C use.
    d = load(holdout=True)     # ONLY for the one holdout script, after FROZEN.md is committed: fills the HOLDOUT
                               # targets and lags from build/holdout_targets.csv.

One row per good session, sorted by date.  `split` = DEV / PURGE / HOLDOUT; `block8` = DEV-fit / DEV-innerpurge /
DEV-score / PURGE / HOLDOUT; `tier` = 2y (2-year history bars) / live (Live session bars).
"""
from __future__ import annotations

import json
import os

import pandas as pd

BUILD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build")
COLS = json.load(open(os.path.join(BUILD, "columns.json"))) if os.path.exists(os.path.join(BUILD, "columns.json")) else {}


def load(holdout: bool = False) -> pd.DataFrame:
    d = pd.read_csv(os.path.join(BUILD, "sessions.csv"))
    assert d.session.min() > "2025-02-28" and d.session.max() <= "2026-12-23"
    if holdout:
        h = pd.read_csv(os.path.join(BUILD, "holdout_targets.csv")).set_index("session")
        d = d.set_index("session")
        m = d.split == "HOLDOUT"
        assert list(d.index[m]) == list(h.index)
        for c in h.columns:
            d[c] = d[c].astype(float)
            d.loc[m, c] = h[c].astype(float)
        d = d.reset_index()
    return d.sort_values("session").reset_index(drop=True)


# model inputs per target (PREREG section 5): 34 with VIXY, 32 without
def model_inputs(target: str = "T1", vixy: bool = True) -> list[str]:
    k = {"T1": "1", "T2": "2", "T3": "3", "T4": "4"}[target]
    c = target == "T2"                       # T2 models: P and A facts on common stocks
    P = [f"y{k}_l1", f"y{k}_m5", f"y{k}_m20"]
    A = [x + ("_c" if c else "") for x in ("a20", "or20_med", "rvol20_med", "rvol20_sh2", "fo20_sd")]
    G = ["gap_n3", "gap_sd"]
    I = ["spy_absgap", "spy_absret20", "spy_or20", "spy_atr_pct", "spy_tr_prev", "spy_tr5", "spy_ret_prev",
         "qqq_or20", "qqq_absret20"] + (["vixy_absgap", "vixy_absret20"] if vixy else [])
    B = ["br_oneside"]
    U = ["ln_nelig"]
    C = ["dow_tue", "dow_wed", "dow_thu", "dow_fri", "month_end", "month_first", "opex_fri", "first_fri", "fomc",
         "after_gap_day", "earn_season"]
    return P + A + G + I + B + U + C
