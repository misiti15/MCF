# WORKBENCH VARIANT CWT05-flush-m05-v5-long-WB2 (research only, not enabled in any account)
# parent: CWT05-flush-m05-v5-long (research/bdi/cwt/live/CWT05-flush-m05-v5-long.py); WB-TOP30-1204 copy, parts: QQQ from open on the trade's side; 2026-12-04
# Next: scored under docs/RESEARCH_RULES.md (split check + 2-year backtest). Educational only - not financial advice.
"""Testing 2 (owner-directed forward test, 2026-10-12): Panic Flush Reversal (5x volume).
Educational only - not financial advice. Did NOT pass the gates (open-history result in verify.json / NOTES.md).

Source: CWT package B, configuration B5-m0.5-v5-Dnone-t05s1-full (id 244), research/bdi/cwt/test_b/.
09:50-15:00: a 0.5-ATR drop in 30 minutes to a new low of day with a 5x volume bar, then the first bar closing above the prior bar's high; buy.
Exit: t05s1 (R = 0.25 x daily ATR, flat 15:55) via LabStrategy. Window in config/account_testing2.yaml: [950, 1500].
Signal code: cwt_live_lib.py (ports of the scored rules). Parity: verify.py / verify_a.py -> verify.json.
"""
import cwt_live_lib as L

SIDE = "long"
GEOM = "t05s1"
LAYERS = ["B5-m0.5-v5-Dnone-t05s1-full"]


def mask(df):
    return L.b5(df, m=0.5, v=5)


import numpy as np  # noqa: E402 (Workbench layer)


# ---- Workbench layer (CWT05-flush-m05-v5-long-WB2, WB-TOP30-1204; added by hand: the spawn CLI cannot express a new gate layer) ----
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
        m &= ((df["qqq_fo"].to_numpy(dtype=float) if "qqq_fo" in df else np.full(len(df), np.nan)) >= 0.0)
    return m


LAYERS = list(globals().get("LAYERS", [])) + ['new layer: qqq_fo >= 0.0']
