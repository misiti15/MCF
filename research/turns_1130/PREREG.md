# TURNS_1130 — which indicators call the turn? (pre-registration)

*Educational only — not financial advice. Research only: no setup, exit, config, account, assignment or ledger change.*

Owner question (2026-11-29): after a stock or ETF has stretched down (or up), which point-in-time indicators, over many
repetitions, say "it will swing back" rather than "it will keep going"? Market-agnostic: stocks, ETFs and leveraged ETFs
together. Written and committed **before any outcome is looked at**. Nothing below is changed after scoring starts.

## Prior work this builds on (not redone)
- Direction is a coin flip at 09:50 (MOVEHUNT 49%, GAPNEWS 0/13 at 48-51% OOS, PMDIR fails). This study asks a narrower
  question: direction *after a stretch*, conditioned on reversal indicators.
- drop_rebound_1116: SPY first-hour drop + 0.5% rebound trigger adds nothing over random entries on the same days.
- IDXDIP / QQQOPEN: index open-dip family flat (t 0.11). UPDAY SQZ (VWAP reclaim after gap-down) −0.095R.
- Costs (LIVE-L, primshorts_1126) are about 0.10-0.13R per lot at normal stops; EDGEHUNT: a cell needs a stable gross of
  about 0.10-0.15R at wide stops. So every result is given gross, after LIVE-L cost, and as "does the hit rate clear
  the cost-break-even hit rate".

## Data and splits
- 1-minute RTH bars: `data/cache_hist/1Min` (1,226 symbols, 2024-09-16..2026-11-04) for FIT / CHECK;
  `data/cache_fresh/1Min` (469 symbols, 2022-10-03..2024-09-13) for T2. Daily bars are built from the same minute files
  (RTH only), so both clocks share one universe.
- FIT = 2024-10-01..2024-10-31 + 2025-03-01..2025-09-30 (all selection happens here). CHECK = 2025-10-01..2026-11-04.
  T2 = 2023-01-03..2024-09-13. EARLY: no single-stock minute data, so not available. **Locked block
  2024-11-01..2025-02-28 is filtered at load (pyarrow) and asserted absent on every output.**
- Universe per symbol-day: prior-20-session RTH dollar volume (adv20) ≥ $20M, prior close ≥ $5, daily ATR14 (prior 14
  sessions) available, full session (first bar 09:30, ≥ 70 five-minute bars; half days dropped).
- Class tag (information only): stock / ETF / leveraged-or-inverse ETF, from `data/universe.csv` names.
- Survivorship: the cache symbol lists were built from liquid names at cache-build time, so delisted names are missing.
  Reported as a caveat, not corrected.

## Events (point in time, one per symbol-day per direction, no lookahead)
**Clock I (intraday, 5-minute bars aggregated from 1-minute).**
- DOWN stretch: the first 5-minute bar whose close time is 10:00..14:30 and whose close ≤ H_run − 1.0 × ATR14, where
  H_run = highest high of the session so far (09:30 through this bar).
- UP stretch (mirror): first bar with close ≥ L_run + 1.0 × ATR14 (L_run = lowest low so far).
- Entry reference e = open of the next 1-minute bar after the event bar closes.
- **Turn label (primary):** with m = 0.5 × ATR14, y = 1 if price moves m in the turn direction (up for DOWN events,
  down for UP events) before it moves m against, scanning 1-minute bars from entry to 15:55; a bar touching both counts
  as "against" (conservative); y = 0 for "against first" or "neither by 15:55". The three-way split is reported too.
- Forward returns in the turn direction from e to the close of the bar at +15 / +30 / +60 minutes (bp and ATR units).
- **Label trade (LT):** enter at e in the turn direction, stop m against, target m with, else exit at the 15:55 close.
  R = move / m minus LIVE-L cost (`calib_live.predict_R`, kind stop / target / market). The cost-break-even hit rate is
  reported next to every hit rate.

**Clock D (daily, information only: the trade would be held overnight, outside the intraday system).**
- DOWN stretch: session close ≤ HH10 − 2.0 × ATR14 (HH10 = highest high of the last 10 sessions incl. today), first day
  of an episode (the prior session did not qualify). UP mirror with LL10 + 2.0 × ATR14.
- Entry e = next session open. y = 1 if +1.0 × ATR14 (turn direction) is reached before −1.0 × ATR14 within 5 sessions
  (daily highs/lows; both on one day = against). Forward 1 / 3 / 5-session close returns. LT = ±1 ATR bracket, else the
  day-5 close, LIVE-L costs. Events whose 5-day window crosses a data gap (locked block, cache seam) are dropped.

**Mirror rule.** UP events are scored by reflecting prices (p' = K − p for a constant K above every price), so every
indicator is computed by the same code in the "pro-turn" orientation; volume is unchanged; gap and relative strength are
negated. Linear indicators (RSI, VWAP, MACD, Bollinger, stochastic, wicks, swing points) are exact mirrors this way.

## Indicators (computed only from bars up to and including the event bar)
Clock I uses 5-minute bars (indicator state continuous across sessions within a symbol); clock D uses daily bars.
| # | Name | Definition |
|---|---|---|
| 1-3 | rsi2, rsi5, rsi14 | Wilder RSI on closes |
| 4 | rsi5_turn | rsi5 now − rsi5 one bar earlier |
| 5 | vwap_dist | (close − session VWAP) / ATR (clock D: the event day's own session VWAP) |
| 6 | vwap_reclaim | 1 if a close crossed above VWAP in the last 3 bars (clock D: close > session VWAP) |
| 7 | vol_tod | bar volume / median volume of the same 5-minute slot over the prior 20 sessions (clock D: day volume / prior-20-day median) |
| 8 | vol3_tod | last 3 bars' volume / sum of their prior-20-session slot medians (clock D: 3 days vs 3 × median) |
| 9 | upvol6 | share of volume on up bars (close > open) in the last 6 bars (clock D: last 5 days) |
| 10 | lwick | (min(open, close) − low) / (high − low) of the event bar |
| 11 | engulf | 1 if bullish engulfing (up bar after a down bar, body covers the prior body) |
| 12 | higher_low | 1 if the last 2 bars made no new low below the earlier swing low (clock D: low > prior low) |
| 13 | brk3 | 1 if close > highest high of the prior 3 bars (clock D: close > prior day's high) |
| 14 | macd_turn | MACD(12,26,9) histogram now − one bar earlier, / ATR |
| 15 | bb_pctb | Bollinger(20, 2) %B |
| 16 | bb_reentry | 1 if prior close < lower band and this close > lower band |
| 17 | stoch_k | stochastic %K(14) |
| 18 | stoch_cross | 1 if %K crosses above %D(3) on this bar |
| 19 | stretch_atr | (H_run − close) / ATR (clock D: (HH10 − close) / ATR) |
| 20 | speed | bars since H_run (clock D: sessions since HH10) |
| 21 | tod | event minute after 09:30 (clock I only) |
| 22 | rs_spy | stock return from the open − SPY return from the open at the event bar, % (clock D: 5-day return − SPY's) |
| 23 | gap | open / prior close − 1 |
| 24 | dist_open | (close − session open) / ATR (clock I only) |

That is 24 × 2 = 48 single tests on clock I and 22 × 2 = 44 on clock D.

## Scoring (FIT first; CHECK and T2 once)
- **Orientation** of each indicator (higher = more turn, or lower = more turn) is fixed on FIT by the sign of its rank
  correlation with y. All CHECK / T2 numbers use the FIT orientation.
- Per indicator, split and direction: oriented AUC; day-clustered t of the rank correlation with y; turn rate by FIT-cut
  quintiles (top quintile hit rate vs base rate = "lift"); monotonic = bucket rates rank-correlate ≥ 0.9 with the bucket
  order; LT R after LIVE-L for the top quintile; FIT / CHECK / T2 sign agreement; share of months with the right sign;
  stocks vs ETFs vs leveraged ETFs (information).
- **Study bar for "this indicator calls the turn":** oriented AUC > 0.50 on CHECK and on T2, and pooled CHECK + T2
  day-clustered t ≥ **4.29** (= max(1.5, sqrt(2 ln N)), N ≈ 9,890 cumulative configs). Holm (family-wise 0.05, two-sided)
  over the 92 single tests is reported alongside. "Clears costs" = top-quintile LT R after LIVE-L > 0 on CHECK and T2.
- **Combinations** (4 = 2 clocks × 2 directions): an L2 logistic regression (C = 1, standardised) on at most 6 indicators
  chosen by forward selection on FIT (5-fold by day, FIT only), and a depth-3 tree (min leaf 2% of FIT) on the same
  candidates. Both frozen after FIT. CHECK / T2 once: AUC, calibration by decile, Brier score, and the LT R after LIVE-L
  of the events with predicted p ≥ the FIT 80th percentile (day-clustered t, best-day share, avg w/o best day,
  per month). 8 configs.
- **One-big-day check** on every R figure: avg R without the best session and its share of total R (`1 day` at ≥ 50%).

## Setups (clock I only; at most 4; chosen on FIT and frozen in Addendum A before CHECK / T2 are read)
- Per event, bars k = 0..12 after the stretch bar (60 minutes) are stored with their indicator state. A setup's trigger
  is a turn condition on those indicators; the entry is the first bar k (0..12) where it fires, at the next 1-minute open.
- Geometry fixed now: stop = the swing extreme since H_run (DOWN: session low; UP: session high) beyond by 0.10 × ATR,
  widened to at least 0.25 × ATR from entry; target 2R; else exit at the 15:55 close. LIVE-L costs (LR8 alongside).
- Control: on the same events, entry at a uniformly random k in 0..12 with the same geometry, 500 draws.
- **Pass (all needed):** mean LIVE-L R > 0 on CHECK and on T2, each n ≥ 100; pooled OOS day-clustered t ≥ 2.50
  (Bonferroni 0.05 / 4); ≥ 95th percentile of the random-k control on both splits; best-session share < 50% and avg R
  w/o best day > 0 on both. Lineage bar 4.29 reported for context. Survivors go to `research/backlog.jsonl` as ideas
  with a forward-shadow spec; nothing goes live.

## Config count
92 single-indicator tests + 8 combination models + ≤ 4 setups ≈ 104. Cumulative ≈ 9,790 → ≈ 9,894.

## Self-check planned
Adversarial pass on the top findings: lookahead in each indicator (bar alignment, next-bar entry), survivorship,
overlapping events (one per symbol-day per direction; same-day market clustering handled by day-clustered t),
multiple testing, and whether a "turn" signal is just a wider/narrower stop or time-of-day in disguise.

*Educational only — not financial advice.*
