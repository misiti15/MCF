# WORKBENCH VARIANT L3-gap-slope-lowdist-FD-WB7 (research only, not enabled in any account)
# parent: L3-gap-slope-lowdist-FD (research/bdi/fullday/L3-gap-slope-lowdist-FD.py); WB-TOP30-1204 copy, parts: stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) + SPY from open against the trade (short: SPY >= 0; long: SPY <= 0); 2026-12-04
# Next: scored under docs/RESEARCH_RULES.md (split check + 2-year backtest). Educational only - not financial advice.
"""L3-gap-slope-lowdist-FD - FULL-DAY version of L3-gap-slope-lowdist (owner decision 2026-10-09: full-day versions
first, then identify time frames that may be better; Testing account).
Source module: research/primitives/layering/finalists/L3-gapV1+sma20slopepctD10+distlodatrV19-short-W4-t1s1.py (copied; logic identical except the removed clause).
Removed: `(c('tod') >= 1300) & (c('tod') < 1430)` - the clause that limited WHEN the rule may fire (source module window 1300-1430
ET bar close; source YAML window [1300, 1430]).
Kept: every other condition, side, exit geometry and LAYERS (time layer replaced by the full-day note).
Run with min_adv 0 and window [950, 1500] (bar close ET), prefilter 'gap_le:-2.6573517322540283' (as the source).
Check: research/bdi/fullday/verify.json (this mask AND the source window == the source mask, open history).
Source docstring (provenance only - its results describe the WINDOWED rule, not this one):
    L3-gapV1+sma20slopepctD10+distlodatrV19-short-W4-t1s1 - layered setup (layering stage, research/primitives/layering).
    Side short, exit t1s1. Lab (1c/side): train exp_r +0.3314R (n 175, day-t 3.01), valid exp_r +0.3811R (n 33, day-t 3.36),
    valid at approx production cost +0.3572R.
    Research finalist only: NOT live until the lead's locked-holdout scoring and the backlog/ledger process.
    Educational only - not financial advice.
Educational only - not financial advice."""
import numpy as np

SIDE = "short"
GEOM = "t1s1"
LAYERS = [
    "gap <= -2.657 (V1)",
    "0.3724 < sma20_slope_pct (D10)",
    "0.7817 < dist_lod_atr <= 0.9765 (V19)",
    "full day: bar close 09:50-15:00 ET (YAML window [950, 1500])",
]


def mask(df) -> np.ndarray:
    def c(k):
        return df[k].to_numpy(dtype=float)

    with np.errstate(invalid="ignore"):
        return (((c('gap') <= -2.6573517322540283))
                & ((c('sma20_slope_pct') > 0.37244729995727527))
                & ((c('dist_lod_atr') > 0.7816761255264282) & (c('dist_lod_atr') <= 0.9764953255653381)))


import numpy as np  # noqa: E402 (Workbench layer)


# ---- Workbench layer (L3-gap-slope-lowdist-FD-WB7, WB-TOP30-1204; added by hand: the spawn CLI cannot express a new gate layer) ----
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
        m &= (_wb_ind(df, "fromOpen_atr") >= 0.5)
        m &= ((df["spy_fo"].to_numpy(dtype=float) if "spy_fo" in df else np.full(len(df), np.nan)) >= 0.0)
    return m


LAYERS = list(globals().get("LAYERS", [])) + ['new layer: fromOpen_atr >= 0.5', 'new layer: spy_fo >= 0.0']
