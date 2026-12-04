# WORKBENCH VARIANT CWT12-flag-s1-long-WB1 (research only, not enabled in any account)
# parent: CWT12-flag-s1-long (research/bdi/cwt/live/CWT12-flag-s1-long.py); WB-TOP30-1204 copy, parts: SPY from open against the trade (short: SPY >= 0; long: SPY <= 0); 2026-12-04
# Next: scored under docs/RESEARCH_RULES.md (split check + 2-year backtest). Educational only - not financial advice.
"""Testing 2 (owner-directed forward test, 2026-10-12): Spike-Pullback Flag Breakout.
Educational only - not financial advice. Did NOT pass the gates (open-history result in verify.json / NOTES.md).

Source: CWT package B, configuration B4-partb-k1-t05s1-full (id 212), research/bdi/cwt/test_b/.
09:50-15:00: a 1-ATR push off the open, a 30-50% pullback that stays above VWAP, then the first close above the push high; buy.
Exit: t05s1 (R = 0.25 x daily ATR, flat 15:55) via LabStrategy. Window in config/account_testing2.yaml: [950, 1500].
Signal code: cwt_live_lib.py (ports of the scored rules). Parity: verify.py / verify_a.py -> verify.json.
"""
import cwt_live_lib as L

SIDE = "long"
GEOM = "t05s1"
LAYERS = ["B4-partb-k1-t05s1-full"]


def mask(df):
    return L.b4b(df, s=1.0)


import numpy as np  # noqa: E402 (Workbench layer)


# ---- Workbench layer (CWT12-flag-s1-long-WB1, WB-TOP30-1204; added by hand: the spawn CLI cannot express a new gate layer) ----
def _wb_dow(df):
    import pandas as _wb_pd
    if "date" in df:
        return _wb_pd.to_datetime(df["date"]).dt.dayofweek.to_numpy()
    return _wb_pd.DatetimeIndex(df.index).dayofweek.to_numpy()


def _wb_ind(df, name):
    from mcf.research.arena.indicators import compute as _wb_compute
    return _wb_compute(df, names=[name], context=False)[name].to_numpy(dtype=np.float32).astype(float)


_wb_parent_mask = mask


def mask(df):
    m = np.asarray(_wb_parent_mask(df), dtype=bool)
    with np.errstate(invalid="ignore"):
        m &= ((df["spy_fo"].to_numpy(dtype=float) if "spy_fo" in df else np.full(len(df), np.nan)) <= 0.0)
    return m


LAYERS = list(globals().get("LAYERS", [])) + ['new layer: spy_fo <= 0.0']
