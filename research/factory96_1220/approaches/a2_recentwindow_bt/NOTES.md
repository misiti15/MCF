# a2_recentwindow_bt — recent-window 2-year backtest as a vetting score (F96 swarm, 2026-12-20)

*Educational only - not financial advice.* Research only: no config / rule / setup change, no orders, no commits.
Locked block 2024-11-01..2025-02-28 never read (asserted in code). LOCKED/ never opened. Fit and tuned on TRAIN only.

## The idea in one line
Instead of a setup's whole 2-year backtest average, score it on only the most recent N backtest sessions before its
first live day (a "regime-near" window), take a haircut for the known backtest-to-live gap, and see whether that
predicts how the setup does over its first 15-40 live sessions.

## Data used
- **2-year backtest rerun 12-18** trade list (factory_1218 engine, `bt/sig_*.parquet`, copied here as
  `bt_trades.parquet`, 1.29M trades, 125 fixed-target setups, net of the engine's production costs). Only days
  **strictly before each setup's live_start** are used, so it is point-in-time. Calendar = 443 backtest sessions.
- Labels: `labels_train.csv` (W25/W30/W40) plus extra TRAIN-only panels W10/W15/W20 rebuilt from
  `live_lots_open.parquet` with the same definitions (my W25 recompute matches the shared labels exactly).
- Coverage limit: only 125 of 294 setups have this backtest (no hold/holdtr/S geoms, heat, classic, symbol lists).
  Uncovered setups get the side prior and are never called GOOD.
- No new backtest run was needed: every labelled setup started live in October 2026 and the trade list runs to
  2026-10-30. Setups that started after 10-30 get a window ending 10-30 (slightly stale).

## What I tried (configurations counted)
- Univariate screen: 22 features (window N = 20/40/60/80/120/160/250/all, stats avg / w/o best day / day t, plus the
  bt18 summary columns) x 4 panels x 3 side cuts. 160 and 250 were added after the first look to check the trend.
- Model grid, leave-one-group-out CV inside TRAIN (groups = twin/copy groups): 16 scores (8 windows x avg or
  w/o best day) x 2 mappings (fixed haircut 0.067R = replay optimism 0.02 + shadow fill gap 0.047; or a per-side line
  fitted on the W15 panel, slope shrunk) x 4 live blends (none, or empirical-Bayes blend with the first 5 live
  sessions, k = 50 / 150 / 400 trades) = **128 configurations**. Selection criterion fixed before looking: mean CV
  Spearman rho over W15/W20/W25. Hard call: GOOD if the predicted avg R is above a threshold picked inside each fold
  to maximise balanced accuracy on W15.
- Total: 128 model configurations + the 22-feature screen (~150).

## CV results (TRAIN, grouped CV, backtest-covered setups only)
| config | live sessions | W15 rho | W20 rho | W25 rho | W30 rho (n=14) | W25 AUC | W25 accuracy (always-BAD) | W25 balanced acc | W25 GOOD recall |
|---|---|---|---|---|---|---|---|---|---|
| **120-session window, w/o best day, blend k=400** (chosen) | 5 | 0.53 | 0.58 | 0.47 | 0.28 | 0.80 | 75.7% (91.9%) | 0.72 | 2 of 3 |
| 120-session window, w/o best day, fixed haircut | 0 | 0.42 | 0.44 | 0.30 | 0.21 | 0.76 | 64.9% (91.9%) | 0.81 | 3 of 3 |
| whole 2-year (before live), blend k=400 | 5 | 0.39 | 0.42 | 0.28 | 0.55 | 0.85 | 56.8% (91.9%) | 0.77 | 3 of 3 |
| whole 2-year (before live), fixed haircut | 0 | 0.11 | 0.19 | 0.25 | 0.57 | 0.74 | 70.3% (91.9%) | 0.53 | 1 of 3 |

W15 panel: 71 setups / 6 GOOD; W20: 52 / 5; W25: 37 / 3; W30: 14 / 2 (panels are nested, not independent).
Reject precision (predicted not-GOOD that really were not GOOD): 96-100% for the chosen configs, but always-BAD gets
92% on its own.

## What it means (plain English)
1. **The recent-window idea partly holds, for shorts only.** With no live sessions, the last ~120 backtest sessions
   before live rank shorts' early live results noticeably better than the whole 2-year average (short rho 0.54-0.66
   vs 0.20-0.43 on W15-W25). For longs, neither window says anything useful (rho about -0.2 to +0.3, flips by panel).
   Very short windows (20-40 sessions) are too noisy; 120 was the sweet spot, 160-250 fade back toward the full 2-year.
2. **It does not hold at 30 sessions** on the tiny W30 panel (14 setups): there the full 2-year average ranks better
   (0.57 vs 0.21). With 14 setups and 2 GOOD this could go either way; it is a warning, not a verdict.
3. **96% is not reachable with this approach.** Every rule that ever says GOOD scores *below* the always-BAD baseline
   on raw accuracy (CV 65-83% vs 90-92%; even in-sample 86% vs 93% at W25). The score is useful for **ranking and
   rejecting** (AUC ~0.75-0.9, reject precision 96-100%), not as a 96%-accurate pass/fail gate. Getting a GOOD call
   right costs several wrong ones because GOOD is rare (5-9%).
4. Adding the first 5 live sessions helps the ranking a bit (W25 rho 0.30 -> 0.47), but those 5 sessions are inside
   the label window, so part of that gain is mechanical overlap.
5. Selection bias: the chosen config is the best of 128 on the same CV, so its CV numbers are optimistic. The
   pre-declared 120-session window was also the top 0-live config, which is mildly reassuring.

## Files
- `predict.py` - reads shared/features.csv, recomputes the windowed backtest features from `bt_trades.parquet`
  (point-in-time per live_start), applies frozen `params.json`, writes `predictions.csv` (main: 120-session window
  w/o best day + up to 5 live sessions, uses_live_sessions = sessions actually available, 0-5) and
  `predictions_live0.csv` (backtest only, uses_live_sessions = 0). Extra column `bt_covered`.
- `rwlib.py` (window features, wo_best/day_t, live-window labels), `build_feats.py`, `uni.py`, `cv.py`,
  `fit_final.py`; outputs `rw_features.csv`, `labels_train_ext.csv`, `univariate_train.csv`, `cv_configs.csv`.
- pred_label: GOOD if predicted avg R > frozen threshold (live5 -0.138R, live0 -0.083R, chosen for balanced accuracy
  on W15 TRAIN); MIXED within 0.03R below; BAD otherwise. Uncovered setups are never GOOD.

## Caveats
Rule changes inside the label windows (LR8 basis 11-12, BRAKE-BURST 11-23, ARENA-U2 -2R daily stop 12-02,
HALT-SCALE 12-03, account moves 12-15/12-17) mix into the live labels. Backtest costs are the engine's production
costs, not re-costed to LR8; the fixed haircut / fitted line absorbs the average gap only. Borrow cost was not
modelled separately (no per-symbol borrow data in the trade list). 2-year backtest is a non-live source (SRCV1
weight 0): this score is for queue ordering / early rejection, never toward live minimums.
