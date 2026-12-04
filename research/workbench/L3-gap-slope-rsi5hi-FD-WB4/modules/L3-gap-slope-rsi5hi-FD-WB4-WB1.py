# WORKBENCH VARIANT L3-gap-slope-rsi5hi-FD-WB4-WB1 (research only, not enabled in any account)
# parent: L3-gap-slope-rsi5hi-FD-WB4 (research/workbench/L3-gap-slope-rsi5hi-FD/modules/L3-gap-slope-rsi5hi-FD-WB4.py); changed ONE part: window [950, 1500] -> [950, 1430]; 2026-12-04
# Next: backtest under docs/RESEARCH_RULES.md; testing arena only with the owner's yes. Educational only - not financial advice.
"""L3-gap-slope-rsi5hi-FD-WB4 - Workbench copy (Mechanic 2026-11-16) of L3-gap-slope-rsi5hi-FD: combo of WB1 + WB2 + WB3 (config X10).
Added clause(s): stop-exit round-trip cost (2 x (1c + 1 bp) + 2c) <= 0.05 of 1R (1R = 0.25 x daily ATR); sma20_slope_pct <= 1.0 (cap: no near-vertical runs); RSI(5) <= 90 (cap: no parabolic bars).
Research only until deployed by the Workbench rules (RESULTS.md). Parent text follows.

L3-gap-slope-rsi5hi-FD - FULL-DAY version of L3-gap-slope-rsi5hi (owner decision 2026-10-09: full-day versions
first, then identify time frames that may be better; Testing account).
Source module: research/primitives/layering/finalists/L3-gapV1+sma20slopepctV20+rsi5hi-short-W4-t05s1.py (copied; logic identical except the removed clause).
Removed: `(c('tod') >= 1300) & (c('tod') < 1430)` - the clause that limited WHEN the rule may fire (source module window 1300-1430
ET bar close; source YAML window [1300, 1430]).
Kept: every other condition, side, exit geometry and LAYERS (time layer replaced by the full-day note).
Run with min_adv 0 and window [950, 1500] (bar close ET), prefilter 'gap_le:-2.6573517322540283' (as the source).
Check: research/bdi/fullday/verify.json (this mask AND the source window == the source mask, open history).
Source docstring (provenance only - its results describe the WINDOWED rule, not this one):
    L3-gapV1+sma20slopepctV20+rsi5hi-short-W4-t05s1 - layered setup (layering stage, research/primitives/layering).
    Side short, exit t05s1. Lab (1c/side): train exp_r +0.2439R (n 402, day-t 4.08), valid exp_r +0.2760R (n 41, day-t 5.53),
    valid at approx production cost +0.2622R.
    Research finalist only: NOT live until the lead's locked-holdout scoring and the backlog/ledger process.
    Educational only - not financial advice.
Educational only - not financial advice."""
import numpy as np

SIDE = "short"
GEOM = "t05s1"
LAYERS = [
    "gap <= -2.657 (V1)",
    "0.5965 < sma20_slope_pct (V20)",
    "RSI(5) > 70",
    "stop-exit round-trip cost (2 x (1c + 1 bp) + 2c) <= 0.05 of 1R (1R = 0.25 x daily ATR) (Workbench WB4)",
    "sma20_slope_pct <= 1.0 (cap: no near-vertical runs) (Workbench WB4)",
    "RSI(5) <= 90 (cap: no parabolic bars) (Workbench WB4)",
    "full day: bar close 09:50-15:00 ET (YAML window [950, 1500])",
]


def mask(df) -> np.ndarray:
    def c(k):
        return df[k].to_numpy(dtype=float)

    with np.errstate(invalid="ignore"):
        return (((c('gap') <= -2.6573517322540283))
                & ((c('sma20_slope_pct') > 0.5964763522148127))
                & ((c('rsi5') > 70))
                & (((2 * (0.01 + c('close') * 1e-4) + 0.02) / (0.25 * c('atr_d'))) <= 0.05)   # WB: stop-exit cost <= 0.05R
                & ((c('sma20_slope_pct') <= 1.0))   # WB: slope cap
                & ((c('rsi5') <= 90)))   # WB: RSI(5) cap
