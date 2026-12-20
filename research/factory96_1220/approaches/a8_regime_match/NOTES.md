# a8_regime_match — regime-matched 2-year backtest as a vetting score (F96 swarm, 2026-12-20)

*Educational only - not financial advice.* Research only: no config / rule / setup change, no orders, no commits.
Locked block 2024-11-01..2025-02-28 never read (asserted in code; those dates were also dropped from the market bars).
LOCKED/ never opened. Fit and tuned on TRAIN only (labels_train.csv + TRAIN-only W15/W20 panels from a2).

## The idea in one line
Weight each 2-year backtest day by how much its market state looks like the state the setup is about to trade in,
then score the setup on that weighted backtest, and check whether this predicts its first 15-40 live sessions.

## Data
- **2-year backtest rerun 12-18** (factory_1218 engine), per-trade list copied by a2 (`../a2_recentwindow_bt/bt_trades.parquet`),
  aggregated here to setup-day rows (`bt_days.parquet`). 125 of 294 setups covered (fixed-target geoms only). Only days
  strictly before the setup's live_start are used, so every score is point-in-time. Engine production costs, not LR8.
- **Market state**: Alpaca daily bars (GET only) for SPY, QQQ, IWM, RSP, VIXY, TLT, 2024-06..2026-12-18 (`daily_etf.csv`).
  Prior-state features (known before the open, shifted 1 day): SPY 20d trend (close / SMA20), 20d return, 20d
  realised vol, VIX proxy (VIXY vs its 60d mean), breadth proxies (RSP/SPY and IWM/SPY 20d relative), 20d avg |gap|.
  Same-day descriptors (to bucket backtest days): SPY up/down close, high/low range vs trailing median.
- Note: the live period (Oct-Dec 2026) was a choppier, higher-vol, slightly down-trend regime vs the backtest average
  (SPY 20d vol 0.19 vs 0.15, 80% high-range days, trend -1.1% vs +0.5%).

## What I tried (configurations counted: 70)
1. **Simple version (owner's ask):** backtest avg R split by SPY up / down day (each bucket shrunk to the overall avg by
   30 trades), recombined with the up-day share of the last 20 or 60 sessions before live, or 50/50. Plus a 4-bucket
   version (up/down x high/low range). 5 point-in-time scores.
2. **Kernel regime matching:** Gaussian weight on the distance between each backtest day's prior-state vector and the
   target state (state at live start, or mean of the last 10 sessions), 2 feature sets (trend+vol; all 7), 3 bandwidths,
   avg and w/o best day = 24 scores.
3. **Oracle ceiling (NOT point-in-time, diagnostic only):** same weighting but using the regime mix of the setup's actual
   live label days = 6 scores. Base (unweighted) avg / w/o best day = 2. Univariate screen total 37.
4. **Regime kernel x recency decay** (half-life 60/120/250 backtest sessions) = 9 scores (+ a2's 120-session window and
   whole-history score as references).
5. **Model grid** (leave-one-group-out CV inside TRAIN, groups = twin/copy groups): 4 scores x 2 mappings (fixed
   haircut 0.067R, or per-side line fitted on W15 with slope shrunk x0.5) x 3 live blends (none, empirical-Bayes blend with
   the first 5 live sessions k=150 / 400 trades) = 24. Hard call threshold chosen inside each fold for balanced accuracy on W15.
   Selection rule fixed before looking: mean CV Spearman rho over W15/W20/W25.

## Univariate results (TRAIN, Spearman rho with window avg R; mean over W15/W20/W25)
| score | mean rho | shorts W25 | longs W25 |
|---|---|---|---|
| whole backtest, w/o best day (base) | 0.18 | 0.43 | -0.18 |
| SPY up/down split, last-20 mix | 0.11 | 0.44 | -0.13 |
| 4-bucket up/down x range, last-60 mix | 0.09 | 0.39 | -0.20 |
| kernel trend+vol, h=0.5, last-10 target, w/o best day (best pure regime) | 0.21 | 0.60 | -0.24 |
| ORACLE kernel using the actual live days (not PIT) | 0.20 | 0.54 | -0.12 |
| kernel x recency decay (half-life 60) | 0.31 | 0.72 | -0.03 |
| a2's plain 120-session recent window (reference) | 0.39 | 0.66 | -0.16 |

Plain words:
- The **simple up/down-day recombination does not help** - it is slightly worse than the plain backtest. Setups'
  up-day vs down-day backtest splits are too noisy to carry information, even shrunk.
- **Kernel matching on SPY trend + volatility helps a little** (rho 0.18 -> 0.21), all of it on shorts.
- **Even knowing the actual live regime in advance (oracle) does not beat the point-in-time version.** So the regime
  mix is not what separates backtest from live; matching it better cannot fix the gap.
- **Recency beats regime.** Adding time decay lifts rho to 0.31, but a2's plain "last 120 backtest sessions" (0.39)
  is still better. Most of what looks like "regime" is simply "recent".
- **Longs: nothing works** (rho about -0.2 to 0 for every variant), as in factory_1218 / a2.

## CV results of the chosen config (TRAIN, grouped CV, backtest-covered setups)
Chosen by the pre-set rule among regime configs: **kernel(trend+vol, h=0.5) x decay(half-life 60), w/o best day,
per-side line, blended with the first 5 live sessions (k=150 trades)**.

| panel | n | GOOD | rho | AUC | accuracy | always-BAD | balanced acc | GOOD recall | reject precision |
|---|---|---|---|---|---|---|---|---|---|
| W15 | 71 | 6 | 0.49 | 0.77 | 62% | 92% | 0.72 | 5/6 | 97% |
| W20 | 52 | 5 | 0.52 | 0.85 | 65% | 90% | 0.72 | 4/5 | 97% |
| W25 | 37 | 3 | 0.44 | 0.71 | 54% | 92% | 0.60 | 2/3 | 95% |
| W30 | 14 | 2 | 0.28 | 0.79 | 50% | 86% | 0.71 | 2/2 | 100% |

Backtest-only (0 live sessions) version, same score with fixed haircut: W25 rho 0.36, AUC 0.73, accuracy 68% (always-BAD 92%),
balanced 0.67, recall 2/3. Reference a2 120-window + 5 live (k=400): W25 rho 0.42, AUC 0.79, accuracy 68%, balanced 0.67.
In-sample check on TRAIN W25 / W30 (not a selection step): accuracy 64% / 59% vs always-BAD 93% / 88%.

## Verdict on the 96% goal
**Not reached, and not close.** Every rule that ever calls GOOD lands far *below* the trivial always-BAD baseline on raw
accuracy (50-68% vs 86-92%), because GOOD setups are 5-12% of the panels and each GOOD found costs several false GOODs.
Regime matching is a modest **ranking** improvement over the raw whole-history backtest (mostly for shorts) and keeps
reject precision at 95-100%, but it is beaten by a plain recency window and does not beat the trivial baseline as a
96% pass/fail gate. The oracle result says why: the live-vs-backtest gap is not about which market regimes are mixed in.

## Files
- `predict.py` - reads shared/features.csv, computes the frozen regime score from `bt_days.parquet` + `daily_etf.csv`,
  applies `params.json`, writes `predictions.csv` (main, up to 5 live sessions; uses_live_sessions = largest k <= 5 available)
  and `predictions_live0.csv` (backtest only, uses_live_sessions = 0). Extra columns bt_covered, regime_score.
  pred_label: GOOD if pred_avg_r >= frozen threshold (live5 -0.157R, live0 -0.070R; balanced-accuracy optimum on TRAIN W15),
  MIXED within 0.03R below, else BAD. **Uncovered setups (169) are never GOOD** (side prior, p_good capped 0.05).
  The threshold is tuned for balanced accuracy, so it calls GOOD often (57 of 294) and raw accuracy will be low by design.
- `score_lib.py` (frozen score), `regime_lib.py` (all regime variants), `fetch_daily.py`, `build_scores.py`, `uni.py`,
  `combo.py`, `cv.py`, `fit_final.py`; tables `regime_scores.csv`, `combo_scores.csv`, `univariate_train.csv`,
  `univariate_combo.csv`, `cv_results.csv`.

## Caveats
- Panels are tiny and nested (W30: 14 covered setups, 2 GOOD); the chosen config is the best of 24 on the same CV, so CV is optimistic.
- Nearly all labelled setups started live in October 2026, so they share one "target regime"; the regime weight
  mostly changes *how each setup's own backtest days are weighted*, and cannot be tested across different live regimes yet.
- The first 5 live sessions sit inside the label window (mechanical overlap in the live-blend numbers).
- Rule changes inside the label windows: LR8 basis 11-12, BRAKE-BURST 11-23, ARENA-U2 -2R daily stop 12-02, HALT-SCALE 12-03,
  account moves 12-15 / 12-17. Backtest costs are engine production costs, not LR8; borrow not modelled.
- Breadth/VIX are ETF proxies (RSP, IWM, VIXY), not true breadth or VIX. Daily bars use the session close (the
  system's 09:50 anchor is not modelled at daily resolution).
- 2-year backtest is a non-live source (SRCV1 weight 0): usable for queue order / early rejection, never toward live minimums.
