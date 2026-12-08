Educational only — not financial advice.

# OV-06 What did the big movers look like at 09:50? — notes (2026-12-08)

**Verdict: PASS (size only, not direction).** 25 configs (24 pre-registered + 1 descriptive stale-ATR check).
Data: stored Alpaca SIP 1-minute RTH cache (2-year backtest cache, 1,226 names) on the 22 Move Hunt sessions
2026-10-29..2026-12-03; premarket SIP 30-min bars (Alpaca GET); earnings_yf. Not Live trades: no R, no costs.
Universe ~970 names/day (ADV20 >= $95M, >= $5, ETFs out). L2 = Move Hunt anchored at 09:50 (top 25 long + 25 short by
90-min max excursion from the 09:50 price, in ATR). L1 = moves.csv catalogue (754 of 1,026 catalogue symbol-days are in
this universe). FIT = first 11 sessions, TEST = last 11.

| feature at 09:50 (top decile, TEST, L2) | lift vs base 5.2% | day t | share of movers caught |
|---|---|---|---|
| earnings react today / last night (flag) | **3.54x** (18.3%) | 3.41 | 4% |
| 09:30-09:50 range / ATR | **2.28x** (11.8%) | 4.28 | 23% |
| RVOL at 09:50 | **1.92x** | 3.54 | 19% |
| combined (range, RVOL, abs 20-min return) | 2.03x | 3.47 | 20% |
| prior-day range / ATR | 1.77x | 3.13 | |
| premarket volume / ADV | 1.75x | 2.37 | |
| VWAP distance / ATR | 1.70x | 3.26 | |
| gap / ATR, abs 20-min return / ATR | 1.65x | 3.87 / 2.71 | |
| abs gap % | 1.16x | 1.05 | |
| ATR % of price | 0.58x | -2.40 | |
| abs sector-ETF 20-min move (29% coverage) | 0.58x | -2.36 | |

- On the catalogue label (L1) the same features score higher (range/ATR 4.1x, VWAP distance 3.5x, RVOL 3.0x, earnings
  5.5x) because many catalogue moves started at 09:35, i.e. were partly visible by 09:50.
- **Caveats.** (1) Size, not direction: among L2 movers the gap sign matches the move side 54% and the 09:30-09:50 return
  sign 53%. (2) Stale ATR: with the label in % instead of ATR, range/ATR drops to 0.95x; RVOL keeps 1.51x (t 2.0),
  earnings 2.16x (t 1.4) and ATR % of price jumps to 6.4x (volatile names top any % list). So "busy vs its own normal" is
  the signal. (3) Precision stays low: ~88% of flagged names are not top movers. (4) 22 sessions only; no locked-block data.
- Consistent with SWARM_1207 (size patterns replicate, direction claims do not) and the parked in-play ideas
  mh-1029-inplay-continuation / mh-1109-inplay-compass-side (size, not direction).
- Short-float proxy not available (FINRA short volume ends 2026-10-09). Process: a decile-orientation label bug was
  fixed before reporting (mirror selection, same precision; only the combined score changed, 0.65x -> 2.03x).

Next step: backlog idea `ov06-1208-0950-size-flags-watchlist` (status idea). Any gate / size tilt on existing setups
from it is rule-26 guarded (owner must approve). Files: panel.py, premarket.py, score.py, robust_pct.py,
results_raw.json, robust_pct.json, results.json.
