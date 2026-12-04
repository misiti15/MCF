# WORKBENCH VARIANT RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4-WB1 (research only, not enabled in any account)
# parent: RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 (research/workbench/RW5-heat30-flowsell-rsi5pop-gapdn-short-FD/modules/RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4.py); WB-TOP30-1204 copy, parts: entry on the trade side of VWAP (short below VWAP; long above); 2026-12-04
# Next: scored under docs/RESEARCH_RULES.md (split check + 2-year backtest). Educational only - not financial advice.
# WORKBENCH VARIANT RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 (UPDAY W-Y4; owner "SPYEXIT build yes" 2026-11-16)
# = WB3 unchanged (this mask is WB3's, byte for byte below this header) + exit once SPY has risen +0.40% since entry
#   (config `spy_exit_pct: 0.40`, runner/engine). Evidence research/workbench/UPDAY/RW5-heat30-flowsell-rsi5pop-gapdn-short-FD/
#   RESULTS.md (W-Y4). Educational only - not financial advice.
"""RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB3 - Workbench copy (Mechanic 2026-11-16) of RW5-heat30-flowsell-rsi5pop-gapdn-short-FD: combo: SPY since 09:50 <= +0.20% gate + cost/R <= 0.15 + entry window starts 10:15.
Display name: "Gap-Down Pop Fade (all day) — WB3: SPY-since-09:50 gate 0.20% + stop cost <= 15% of 1R + start 10:15". Research only until deployed by the Workbench rules (RESULTS.md). Parent text follows.
RW5-heat30-flowsell-rsi5pop-gapdn-short-FD - FULL-DAY version of RW5-heat30-flowsell-rsi5pop-gapdn-short (owner decision 2026-10-09: full-day versions
first, then identify time frames that may be better; Testing account).
Source module: research/bdi/rework1008/modules/RW5-heat30-flowsell-rsi5pop-gapdn-short.py (copied; logic identical except the removed clause).
Removed: `(tod >= 950) & (tod <= 1100)` - the clause that limited WHEN the rule may fire (source module window 950-1100
ET bar close; source YAML window [950, 1100]).
Kept: every other condition, side, exit geometry and LAYERS (time layer replaced by the full-day note).
Run with min_adv 95000000 and window [950, 1500] (bar close ET).
Check: research/bdi/fullday/verify.json (this mask AND the source window == the source mask, open history).
Source docstring (provenance only - its results describe the WINDOWED rule, not this one):
    RW5-heat30-flowsell-rsi5pop-gapdn-short - BDI rule-18 rework 2026-10-08 (research/bdi/rework1008). bearish heat <= -30, net selling, RSI(5) pop, gap-down.
    Lineage: MF3 / MF5. Side short, exit t1s1 (R = 0.25 x daily ATR, exit by 15:55). Indicators on 5-minute bars.
    Source ran with min_adv 95000000 and window [950, 1100] (bar close ET).
    Lab (train 06-30..08-25 / valid 08-26..09-15, production haircut): train +0.102R t 1.06 n 147;
    valid +0.273R t 2.13 n 52. NOT scored on the locked holdouts. Research finalist only, not live.
    Educational only - not financial advice.
Educational only - not financial advice."""
import numpy as np
import pandas as pd

SIDE = "short"
GEOM = "t1s1"
SPY_MAX_SINCE_0950 = 0.2   # percent; None = no gate
LAYERS = [
    "MarcoFlow heat <= -30 (bearish)",
    "buyPressure < -0.15 (net selling)",
    "RSI(5) > 80",
    "gapped down at the open",
    "stop-exit round-trip cost (2 x (1c + 1 bp) + 2c) <= 0.15 of 1R (Workbench WB3)",
    "skip when SPY is up more than +0.20% since the 09:50 bar close (needs context: [spy_fo]) (Workbench WB3)",
    "bar close 10:15-15:00 ET (YAML window [1015, 1500])",
]


def seg_key(df):
    if "symbol" in df and "date" in df:
        return (df["symbol"].astype(str) + "|" + df["date"].astype(str)).to_numpy()
    if isinstance(df.index, pd.DatetimeIndex):        # live frame: one segment per session date
        return np.asarray(df.index.date).astype(str)
    return np.zeros(len(df), int)


def mask(df) -> np.ndarray:
    def col(k):
        return df[k].to_numpy(dtype=float)

    rsi5 = col('rsi5')
    gap = col('gap')
    heat = col('heat')
    bp = col('buyPressure')
    tod = col('tod')
    with np.errstate(invalid="ignore"):
        base = (heat <= -30) & (bp < -0.15) & (rsi5 > 80) & (gap < 0)
    base = base & (((2 * (0.01 + col('close') * 1e-4) + 0.02) / (0.25 * col('atr_d'))) <= 0.15)   # WB: stop-exit cost <= 0.15R
    if "spy_fo" not in df.columns:                  # fail safe: no market context, no signal
        return np.zeros(len(df), bool)
    x = pd.DataFrame({"tod": tod, "seg": seg_key(df)})
    fo = df["spy_fo"].to_numpy(float)
    fo950 = pd.Series(np.where(tod == 950, fo, np.nan)).groupby(x.seg.values).transform("first").to_numpy(float)
    since = ((1 + fo / 100) / (1 + fo950 / 100) - 1) * 100   # SPY % change since the 09:50 bar close (owner rule: after 09:50)
    base = base & (since <= SPY_MAX_SINCE_0950)              # NaN (no 09:50 row) -> False
    return base


import numpy as np  # noqa: E402 (Workbench layer)


# ---- Workbench layer (RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4-WB1, WB-TOP30-1204; added by hand: the spawn CLI cannot express a new gate layer) ----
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
        m &= (_wb_ind(df, "vwap_atr") < 0.0)
    return m


LAYERS = list(globals().get("LAYERS", [])) + ['new layer: vwap_atr < 0.0']
