# SWARM_1207 lane F - MCF signal likelihood: pre-registration

Educational only - not financial advice. Research only: no orders, no config / ledger / assignment changes, no live
filter (STOP2 guardrail: any filter found here is a report for the owner, never applied).
Written and pushed BEFORE any score is computed. Evaluation standard: research/swarm_1207/harness/STANDARD.md.

## Question
At the moment an MCF setup fires a signal, do point-in-time conditions tell us how likely that signal is to win?
If a likelihood score is built, is it calibrated (does a predicted 70% win ~70%), and is trading only its top bucket
positive after LR8 costs?

## Signals (events) and windows
- Bench signals = every walked trade of the 58 WB-TOP30 roster setups from the round-5 bench engine (pockets_1205
  feat files; r5lib / evalx / bench10, no new simulator, ENG1-A), labelled "2-year backtest"-type bench replay.
  - **T3** (mine) 2021-01-04..2022-12-30; **T2** (confirm) 2023-01-03..2024-09-13;
  - **X** (check) bench replay 2024-10-01..2026-10-08 minus the locked block 2024-11-01..2025-02-28 (filtered before load).
- **LIVE** (extra check, Live source, never mixed with bench numbers): paper trades (runs.kind='paper') from the 10
  journals, 2026-10-06..2026-12-03 (1-minute bars end 12-03), skipped rows dropped, risk > 0, timestamps normalised
  to ET (mixed ET / UTC formats; a naive stamp is accepted only if it parses as ET RTH).
- All features are recomputed by ONE feature function from 1-minute bars that START before the signal minute
  (harness load_1min caches; live uses the X cache), so bench and live features are identical in definition.

## Outcomes (per signal)
- **hit1R** (primary, used for selection): from the entry minute onward, price touches entry + 1R (R = the setup's own
  |entry - stop|) before entry - 1R, by the 15:55 bar. Same-bar tie = miss; neither touched = miss. Independent of
  the setup's own target (some targets are < 1R).
- **win** (secondary, counted as a second outcome): the trade's own final R after LR8 costs > 0.
- Payoff always shown: the trade's own final R after LR8 costs (setup exits; avg, total, day t, w/o best day,
  w/o top 2 days, best-day share); and LIVE-L R for live. Options view: side-signed entry -> 15:55 move in ATR
  against the chooser-cube break-evens (0.50 delta, 2/3/7 DTE, same-day hold), approximate.

## Base rate, lift, z (signal version of the harness rules)
- base = the signal's own setup hit rate in that window (setup-matched), averaged over the cell's events; lift = hit - base.
  This makes every lift a WITHIN-setup lift (a cell cannot win by merely picking better setups).
- z_dm: per event residual = hit - setup base; minus the mean residual of ALL signals that date (day-matched);
  averaged per day; t over days. Classification = harness `classify` (T3 z_dm >= deflated bar and n >= 100;
  T2 and X checks: n >= 100, >= 30 days, same sign, |lift| >= 0.05, z_dm >= 2 same sign). LIVE is reported as an
  extra check column (n >= 100, same sign, lift >= 0.05 same sign) but is not part of the harness verdict.

## Families (features side-aligned: positive = in the trade's direction)
Quantile cells = 5 quintiles + bottom decile + top decile (7 cells), thresholds fixed on T3 and reused unchanged.

| # | family | feature(s) | cells | mechanism |
|---|---|---|---|---|
| F01 | time since open | k = minutes since 09:30 | 0-30,30-60,60-120,120-240,240+ (5) | early tape is noisy and costlier; late signals have less room to reach 1R |
| F02 | own path today | (px - open)/ATR x side | 7 | a stock already running with the trade has momentum / less fuel left |
| F03 | gap context | (open - prior close)/ATR x side | 7 | gap fills vs gap-and-go change follow-through |
| F04 | VWAP distance | (px - VWAP)/ATR x side | 7 | stretched from VWAP = mean-reversion pull against the trade |
| F05 | opening-range place | (px - OR mid)/OR width x side, OR = 09:30-10:00, k >= 30 only | 7 | breakouts beyond the OR vs inside-range chop |
| F06 | range position | place in today's range, aligned (long: pos, short: 1-pos) | 7 | entering at the far end of the range in the trade's direction vs the near end |
| F07 | time since extremes | minutes since the extreme WITH the trade; minutes since the extreme AGAINST it | 2 x 7 | a fresh extreme = live momentum; a fresh opposite extreme = the trade fights it |
| F08 | last-30-min momentum | 30-min return / ATR x side | 7 | short-term thrust behind or against the entry |
| F09 | relative volume | volume so far / 10-day mean by the same minute | 7 | busy names move further (SIZE effects passed in earlier waves) |
| F10 | ATR regime | ATR14 / price | 7 | low-ATR names cannot pay their costs (pockets_1205 ATR% < 2% remedy candidate) |
| F11 | range expansion | today's range so far / ATR | 7 | a day that already used its range has less left |
| F12 | price bucket | entry price <10,10-20,20-50,50-100,100-250,250+ | 6 | cents-based costs and tick size; $10-20 within-setup lift in pockets_1205 |
| F13 | liquidity | 20-day mean dollar volume | 7 | thin names = worse fills, more noise |
| F14 | stop width | risk / ATR | 7 | tight stops get hit by noise; wide stops are hard to reach 1R |
| F15 | SPY state | SPY return from open (%) x side | 7 | trades with the index tide vs against it |
| F16 | SPY last 30 min | SPY 30-min return (%) x side | 7 | short-term index thrust |
| F17 | sector / relative strength | sector ETF from open x side; stock minus SPY from open x side | 2 x 7 | sector tide; idiosyncratic strength |
| F18 | crowding | prior signals of the same setup today (0,1,2-4,5+); prior signals of ALL setups today (7) | 4 + 7 | a flood of signals = one market-wide bet, correlated losers |
| F19 | setup recent form | setup mean final R over its prior 5 traded sessions; its prior-5-session hit1R rate | 2 x 7 | setup regimes persist (hot/cold hands) - or not |
| F20 | symbol recent behaviour | earlier signals on the symbol today, any setup (0,1,2+); outcome of the latest CLOSED earlier signal on the symbol within 5 sessions (win / loss / none) | 3 + 3 | names that just paid or just stopped out repeat / revert |
| F21 | prior day | prior-day return / ATR x side | 7 | yesterday's direction continues or reverses |

Single cells: 21 continuous features x 7 + categorical (5 + 6 + 4 + 3 + 3) = 168 per scope; scopes = all signals,
longs only, shorts only -> **504 cells x 2 outcomes = 1,008 configs**.

## Layers (stacked conditions)
- **L1 pairs:** the 10 best single cells by T3 |z_dm| on hit1R (distinct features), all 45 pairwise ANDs (scope =
  the narrower of the two), x 2 outcomes = **90 configs**.
- **L2 stack count:** number of those top-10 cells (favourable direction only) a signal meets: 0, 1, 2, 3+ -> 4 cells
  x 2 outcomes = **8 configs**.

## Likelihood score (calibration)
- M1 logistic regression (all features above, T3-quantile-clipped and standardised, no setup identity) and M2
  HistGradientBoosting (max_depth 3, 200 iterations, learning rate 0.05, min leaf 200), both fit on T3 only, target hit1R.
- Reported on T2 / X / LIVE: calibration by predicted-probability decile (predicted vs actual), AUC, and the top
  quintile / top decile as cells (hit, lift, final R after LR8 costs, per-setup improve / worse counts) = 2 models x
  2 cuts x 2 outcomes = **8 configs**.

## Count and bar
Total = 1,008 + 90 + 8 + 8 = **1,114 configs**; deflated bar = sqrt(2 ln 1,114) = 3.74. Any extra run is added to
this count in the report.

## Per-setup effects (owner's remedies rule)
For every non-NOISE cell and the score's top bucket: per setup with >= 10 in-cell trades, in-cell avg final R vs the
setup's avg; counts improved / worse and mean gain / loss, per window.

## Not tested (data limits)
Spread at signal time exists only in live journals (no bench equivalent): reported as live-only information, not a
family. News filters: no history before 2026-04-29.
