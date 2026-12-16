# WORKBENCH VARIANT RW6-ns2-up3-short-FD-WB3 (research only, not enabled in any account)
# parent: RW6-ns2-up3-short-FD (research/bdi/fullday/RW6-ns2-up3-short-FD.py); WB-TOP25-1216 copy, parts: SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) + day range so far <= 1.2 daily ATR; 2026-12-16
# Next: scored under docs/RESEARCH_RULES.md (split check + 2-year backtest). Educational only - not financial advice.
"""RW6-ns2-up3-short-FD - FULL-DAY version of RW6-ns2-up3-short (owner decision 2026-10-09: full-day versions
first, then identify time frames that may be better; Testing account).
Source module: research/bdi/rework1008/modules/RW6-ns2-up3-short.py (copied; logic identical except the removed clause).
Removed: `(tod >= 950) & (tod <= 1130)` - the clause that limited WHEN the rule may fire (source module window 950-1130
ET bar close; source YAML window [950, 1130]).
Kept: every other condition, side, exit geometry and LAYERS (time layer replaced by the full-day note).
Run with min_adv 95000000 and window [950, 1500] (bar close ET).
Check: research/bdi/fullday/verify.json (this mask AND the source window == the source mask, open history).
Source docstring (provenance only - its results describe the WINDOWED rule, not this one):
    RW6-ns2-up3-short - BDI rule-18 rework 2026-10-08 (research/bdi/rework1008). NS2 with the move-from-open floor raised from 2% to 3%.
    Lineage: NS2-sma50break-overbought-short. Side short, exit t1s1 (R = 0.25 x daily ATR, exit by 15:55). Indicators on 5-minute bars.
    Source ran with min_adv 95000000 and window [950, 1130] (bar close ET).
    Lab (train 06-30..08-25 / valid 08-26..09-15, production haircut): train +0.098R t 0.78 n 217;
    valid +0.203R t 2.34 n 45. NOT scored on the locked holdouts. Research finalist only, not live.
    Educational only - not financial advice.
Educational only - not financial advice."""
import numpy as np

SIDE = "short"
GEOM = "t1s1"
LAYERS = [
    "close crosses above the 5-min SMA50 on this bar",
    "stock up > 3% from the open",
    "RSI(14) >= 60",
    "full day: bar close 09:50-15:00 ET (YAML window [950, 1500])",
]


def mask(df) -> np.ndarray:
    def col(k):
        return df[k].to_numpy(dtype=float)

    def prev(x):
        p = np.r_[np.nan, x[:-1]]
        if "symbol" in df and "date" in df:     # offline frames hold many symbol-days: no carry-over
            key = df["symbol"].astype(str).to_numpy() + "|" + df["date"].astype(str).to_numpy()
            p[np.r_[True, key[1:] != key[:-1]]] = np.nan
        return p

    rsi = col('rsi')
    sma50 = col('sma50_dist_pct')
    fo = col('fromOpen')
    tod = col('tod')
    p_sma50 = prev(sma50)
    with np.errstate(invalid="ignore"):
        return (sma50 > 0) & (p_sma50 <= 0) & (fo > 3) & (rsi >= 60)


# ---- Workbench layer (RW6-ns2-up3-short-FD-WB3, WB-TOP25-1216; added by hand: the spawn CLI cannot express a new gate layer) ----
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
        m &= ((df["spy_fo"].to_numpy(dtype=float) if "spy_fo" in df else np.full(len(df), np.nan)) >= 0.0)
        m &= (_wb_ind(df, "day_range_atr") <= 1.2)
    return m


LAYERS = list(globals().get("LAYERS", [])) + ['new layer: spy_fo >= 0.0', 'new layer: day_range_atr <= 1.2']
