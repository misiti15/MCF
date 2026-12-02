# STEADY_1201 / model — pre-registration (committed before any CHECK or T2 row is built or scored)

Educational only — not financial advice. Research only: no config or trading changes; Alpaca market-data GET only.

## Question
The owner's "steady setup": can a FROZEN multi-feature model (instead of hand-picked rules), scanning a liquid
universe every 5 minutes, pick fixed-bracket intraday trades, long and short, whose after-cost R is positive day after
day, in any market (up / down / flat SPY days), at a useful frequency?

Settled context (not redone): turns_1130 (speed / stretch / volume predict big moves, AUC 0.73-0.77, not direction;
8 frozen models lost −0.05..−0.14R in their top 20 %), ultimate_1119 (regime dependence), solo_1130, pileup_1130,
lockin_1130, options_1201. The wall is costs (~0.10-0.13R per lot under LIVE-L). This study's difference: the label
IS the after-cost R of a fixed bracket, so the model is trained to pick where gross edge beats cost (wide stops,
volatile-enough names) rather than to call direction in general.

## Data
- Universe (`universe.py` → `universe.json`, built before this file, FIT data only): symbols with 1-minute bars in
  BOTH caches (445 after dropping leveraged/inverse ETFs), price ≥ $10, ranked by median daily dollar volume over FIT
  days; top 150 + SPY, QQQ, IWM, DIA and the 10 SPDR sector ETFs = 164 symbols.
- 1-minute RTH bars: `cache_fresh` (T2), `cache_hist` (FIT, CHECK to 2026-11-04) and a GET fetch of 2026-11-05..11-27
  (`fetch_extra.py`, SIP, split-adjusted). Days with < 350 minutes (half days) dropped. Missing minutes flat at the last close.
- Splits: FIT = 2024-10 + 2025-03..09; CHECK = 2025-10-01..2026-11-27; T2 = 2023-01-03..2024-09-13.
  Locked block 2024-11-01..2025-02-28 is filtered at load and asserted absent in every script.
- Decision points: every 5-minute bar close 09:50..15:00 (63 per symbol-day). Entry = decision-bar close (LIVE-L
  measures entry slippage from that price). Bracket walked on 1-minute bars from the next minute.

## Features (30, point-in-time: only bars up to and including the decision bar; `build.py`)
rsi2, rsi5, rsi14 (5-min closes); vwap_dist, vwap_slope (3 bars) in ATR5; ema20_dist ("stretch"), ema9_slope (3 bars),
ema50_slope (6 bars) in ATR5; macd_h / ATR5; bb_pctb (20, 2σ); vol_tod, vol3_tod (vs the same slot's mean over the
prior 20 sessions, min 5); upvol6 (up-bar volume share, 6 bars); range_pos (in today's range so far); day_range_atr;
gap, prev_ret, day_ret (in daily ATR14 of prior days); spy_day, spy_30m, spy_vwap, qqq_day; rs_day, rs_30m (vs SPY);
tod (slot); atr5_bps; noise_bps (mean 1-minute high-low over the last 20 minutes = spread / noise proxy); speed3, speed1
(in ATR5); is_etf. ATR5 = mean 5-minute true range over the last 14 bars. Indicators run continuously across days
within a contiguous data segment (reset after the locked-block gap).

## Labels: two pre-registered fixed brackets, each long and short (4 labels)
| Bracket | Stop | Target | Time stop |
|---|---|---|---|
| BA | 1.0 × ATR5 | 1.5R | 60 minutes or 15:55, whichever first |
| BB (cost-aware wide) | max(2.0 × ATR5, 0.5 % of price) | 1.0R | 60 minutes or 15:55 |
Stop first when one minute touches both; a gap through the stop fills at the minute open; through the target, at the
target. Net R = gross R − LIVE-L cost (`research/primshorts_1126/cells_live.json`, `calib_live.predict_R`:
a / stop-width-bps + b by price bucket × exit kind; so cost scales with stop width). Price ≥ $5 required.

## Models (`train.py`, FIT only)
- Time split inside FIT: train = 2024-10 + 2025-03..07; internal validation = 2025-08..09 (no label crosses a day).
- One model per bracket × direction × type (8 fitted models):
  - **HGB**: sklearn HistGradientBoostingRegressor(max_iter 300, learning_rate 0.05, max_leaf_nodes 31,
    min_samples_leaf 2000, l2 1.0, no early stopping, random_state 0) on net R clipped to [−3, 3].
  - **LR**: LogisticRegression(C 0.1) on net R > 0; features median-imputed, winsorised at train 1/99 %, standardised.
- No hyper-parameter search. Frozen after training (models.pkl + frozen.json, committed before CHECK/T2 are built).

## Threshold and trade rule (frozen)
- Score threshold = the (1 − q) quantile of the pooled long+short validation scores of that bracket × type,
  q ∈ {0.5 %, 0.1 %}. An absolute threshold (not a same-day rank, which would need later bars of the day).
- At each decision bar in time order: per symbol take the higher-scoring direction if its score ≥ threshold; skip a
  symbol whose previous trade has not exited (exit minute ≥ current decision minute); take at most 2 new trades per
  decision bar (highest scores) and at most 20 per day across the market.
- **Configs: 2 brackets × 2 model types × 2 thresholds = 8.** Every one is reported. Cumulative ≈ 10,161 → ≈ 10,169.

## Pass bar (owner's goal in numbers) — must hold on BOTH CHECK and T2 for a config to pass
1. Net R per trade > 0 with day-clustered t ≥ 2.5 (Bonferroni over 8 configs, two-sided 5 %, would be ≈ 2.73; reported).
2. ≥ 60 % green days (of days with a trade) and ≥ 70 % green weeks (weeks with a trade).
3. Positive net R in ≥ 75 % of calendar months.
4. Mean net R > 0 on up, down and flat SPY days separately (SPY open→close > +0.3 %, < −0.3 %, else flat).
5. One-big-day share (best day's R / total R) < 20 %.
6. Beats a random-entry control: model mean net R > the 95th percentile of 200 random books that take, for each
   model trade, the same decision bar and direction in a uniformly random universe symbol with a valid label.
   (A random-direction variant is reported for information.)

## Reported regardless
Feature importance (HGB permutation importance on validation; LR coefficients), green-day / week rates, trades per day,
R per trade by SPY day type, by month, long vs short, gross vs cost, avg R without the best day, FIT-validation
numbers (in-sample for threshold choice; context only).

## Self-check to run
Lookahead (features vs label window; threshold not a same-day rank), overlapping labels (one open trade per symbol,
day-clustered t), survivorship (universe chosen on FIT liquidity among names cached in both eras — flatters T2;
disclosed), multiple testing (8 configs here, cumulative ≈ 10,169).
