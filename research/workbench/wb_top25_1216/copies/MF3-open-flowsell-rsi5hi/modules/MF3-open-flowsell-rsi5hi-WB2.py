# WORKBENCH VARIANT MF3-open-flowsell-rsi5hi-WB2 (research only, not enabled in any account)
# parent: MF3-open-flowsell-rsi5hi (research/primitives/marcoflow/MF-open-flowsell-rsi5hi.py); WB-TOP25-1216 copy, parts: SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0); 2026-12-16
# Next: scored under docs/RESEARCH_RULES.md (split check + 2-year backtest). Educational only - not financial advice.
"""MF-open-flowsell-rsi5hi - MarcoFlow rule stack 'slot-open+flow-sell+rsi5-high' re-scored on the setup lab (short, t1s1).
Source: MarcoFlow StrategyReview recommendations (best Wilson LB 66.9, 34 signals, signal-level only).
Lab (1c/side): train exp_r +0.0258R (n 560, day-t 0.34), valid exp_r +0.2587R (n 133, day-t 2.75),
valid at production cost (+1bps/side, +2c stops, no extended-tier surcharge) +0.1908R.
Research finalist only: NOT live until the lead's locked-holdout scoring and the backlog/ledger process.
Educational only - not financial advice."""
import numpy as np

SIDE = "short"
GEOM = "t1s1"
LAYERS = [
    "heat <= -30 (a MarcoFlow bearish heat signal; direction = sign of heat)",
    "bar close 09:50-10:55 ET (MarcoFlow slot-open 9:30-11, lab starts 09:50)",
    "buyPressure < -0.25 (signed volume, 19 bars; MarcoFlow flow-sell)",
    "RSI(5) > 70 (MarcoFlow rsi5-high)",
]


def mask(df) -> np.ndarray:
    heat = df["heat"].to_numpy(dtype=float)
    tod = df["tod"].to_numpy(dtype=float)
    buyPressure = df["buyPressure"].to_numpy(dtype=float)
    rsi5 = df["rsi5"].to_numpy(dtype=float)
    rsi = df["rsi"].to_numpy(dtype=float)
    with np.errstate(invalid="ignore"):
        return (heat <= -30) & (tod >= 950) & (tod < 1100) & (buyPressure < -0.25) & (rsi5 > 70)


# ---- Workbench layer (MF3-open-flowsell-rsi5hi-WB2, WB-TOP25-1216; added by hand: the spawn CLI cannot express a new gate layer) ----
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
