# A6 — backtest robustness ("shape, not average") — F96 swarm, 2026-12-20

*Educational only - not financial advice.* Research only: no config / rule / setup change, no orders, nothing committed.

## Question
Does the SHAPE of a setup's 2-year backtest (how robust it is) predict its live record better than the backtest's
average, and can it reach the owner's 96% vetting target?

## Data used
- 2-year backtest trade lists from factory_1218 (`fac1218/work/bt_vs_live/bt/sig_*.parquet`, production costs in,
  125 fixed-target setups, data 2024-10-01..2026-10-05). The locked block 2024-11..2025-02 is absent (asserted). SPY day
  type came from history2y daily.parquet with the locked dates filtered out.
- Labels: `labels_train.csv` and the TRAIN live lots only. LOCKED/ was never opened. Selection used a wider TRAIN
  target with more setups: avg R over the first 20 (and up to 30) active days, for 71 TRAIN setups with backtest
  coverage and >= 15 active days. It was also checked on days 6-30, which have no overlap with early-live.

## Robustness features built (rob_feats.csv, 125 setups)
- avg R without the top 1, top 2 and top 5 days
- avg R without the top 5 symbols, the top-5-symbol share of R, symbol HHI
- quarter sign consistency (share of quarters positive, min and median quarter)
- 2025 vs 2026
- SPY up / flat / down day split (open-to-close terciles): min and number of positive buckets
- early vs late entry time
- day-block bootstrap: 10th percentile of avg R and P(avg > 0)
- avg R at 2x cost, win rate, skew
- probabilistic and deflated Sharpe (trials = the GEN screen trial count, else the setups in the group)
- sibling "plateau" = mean w/o-top-2 of the other setups in the same group

A real parameter-neighbourhood plateau (re-running perturbed configs) was NOT computed. It needs new engine runs, so
the group siblings stand in for it.

## Results (TRAIN, Spearman vs live avg R; n = 71: 42 shorts, 29 longs)
| score | first 20 days, all | days 6-30, all | days 6-30, shorts | days 6-30, longs |
|---|---|---|---|---|
| backtest avg R (baseline) | 0.09 | 0.13 | 0.34 | -0.17 |
| avg w/o top-2 days | 0.21 | 0.21 | 0.44 | -0.14 |
| bootstrap 10th pct | 0.20 | 0.21 | 0.43 | -0.10 |
| **ROB = rank mean (w/o-top-2, boot10, sibling plateau)** | - | **0.24** | **0.48** | -0.10 |
| consistency (quarters, SPY split, time of day, w/o top symbols) | 0.02 | 0.03 | 0.20 | -0.10 |
| deflated Sharpe | 0.13 | 0.03 | 0.16 | -0.21 |
| ridge on 12 features, CV grouped by family | -0.02..0.16 | 0.05..0.15 | 0.25 | -0.29..-0.43 |
| early-live e5 w/o best day (5 live sessions) | 0.43* | **0.01** | 0.04 | 0.02 |

\* The 0.43 overlaps the label window: e5 is days 1-5 of the target. Out of that overlap (days 6-30), 5 live sessions
add nothing.

Group-bootstrap 95% CIs are wide: about ±0.25 for n = 42 (cv_results.csv).

### Plain findings
1. **Shape beats average, for shorts only.** Taking out the best 1-2 days, or using the day-bootstrap lower bound,
   lifts the short-side rank correlation from about 0.34 to about 0.45. The sibling plateau adds a little (0.48).
2. **"Consistency" checks did not help.** These were quarter sign agreement, SPY day split, time-of-day split, w/o top
   symbols and the deflated Sharpe. The min-quarter avg R was even negatively related (-0.37 on W25).
3. **Longs: no backtest feature predicted live** (all near 0 or negative; only win rate +0.36..+0.49, an unreliable
   one-off from a screen of about 40 features).
4. **GOOD detection fails.** Only 3 TRAIN setups with backtest coverage are W25-GOOD. Under every robustness score they
   rank at the 30th-70th percentile, never at the top. The calibrated P(GOOD) stays at or below 0.13 for every setup,
   so the frozen rule calls **every TRAIN and TEST panel setup BAD**. Its accuracy therefore equals the trivial
   always-BAD baseline: TRAIN W25 0.932 = 0.932, W30 0.882 = 0.882, W40 1.0 = 1.0. Balanced accuracy is 0.5 and GOOD
   recall is 0.
5. 96% at 40 sessions: not reachable and not measurable with this approach or this panel. As a ranking / triage
   input for shorts, the robust backtest score is useful (rho about 0.45). As a pass/fail vetting gate, it is not.

## Frozen rule (predict.py, 0 live sessions)
- ROB = mean percentile rank of (backtest avg R w/o top-2 days, day-bootstrap 10th percentile, sibling plateau).
- pred_avg_r = side mean (short -0.165, long -0.159) + (shorts only) 0.2465 x (ROB - 0.5). The slope is half the
  fitted 0.493, for shrinkage.
- p_good = logistic(side intercept + small slope).
- label: GOOD if p >= 0.5 (never happens), MIXED if pred_avg_r > -0.06 (6 setups), else BAD.
- Setups without a backtest get their side mean.

## Configurations tried
16 composite / model configs (C0-C14, plus ridge at 2 alphas), 1 frozen final (C13, chosen on TRAIN). On top of that,
a univariate screen of 40 features x 3 sides x 4 targets. Selection happened on the same TRAIN data the CV numbers come
from, so the 0.48 is mildly optimistic.

## Caveats
- Rule changes inside the label windows: LR8 11-12, BRAKE-BURST 11-23, ARENA-U2 12-02, HALT-SCALE 12-03, account
  moves 12-15 / 12-17.
- Backtest coverage is 125 fixed-target setups. Hold / holdtr / S geometries and classic setups are not covered.
- predict.py ranks over all 125 backtested setups, while the CV ranked TRAIN setups only (a small scale difference).
- Files: build_rob.py, explore.py, cv.py, cv2.py, fit.py, predict.py, rob_feats.csv, univariate.csv,
  cv_results.csv, predictions.csv.
