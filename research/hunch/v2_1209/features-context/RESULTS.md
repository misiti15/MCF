# Hunch swarm - track FEATURES-CONTEXT (cross-sectional / market context) - RESULTS

Educational only - not financial advice. Research only: no orders, Hunch output must not drive trading.
Source: "2-year cache replay" (pack bars3 + pack/load1m.py 1-min SIP). Target M1 unchanged (next 3-min bar close >
bar b close, ties = 0). Scored only with pack/evaluate.py on DEV (2025-09-02..2026-11-10, 301 sessions, 7,245,499
guesses, 200 symbols, 100% label coverage). HOLDOUT never read. Locked block never read.
Pre-registration: PREREG.md (C0-C4 + amendment 1 written before any DEV score). Post-hoc configs are marked (ph).

## Configurations tried: 10 (5 pre-registered + 5 post hoc), all scored and reported
Walk-forward: refit at the first DEV session and every 20 sessions, on the last <= 250 prior sessions
(TRAIN + earlier DEV), uniform subsample <= 1.0M rows, frozen in between. No other horizon was tried.

| config | hit | base | edge pp | day-t | days >0 | logloss | LL skill | Brier skill | ECE | cov 100% | 50% | 20% | 10% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline pooled:logreg (live p_pooled) | 51.236% | 51.094% | +0.142 | 1.61 | 53% | 0.69473 | -0.263% | -0.345% | 0.0221 | 51.24 (+0.14) | 52.02 (+0.58) | 52.74 (+0.81) | 53.06 (+0.86) |
| baseline ticker:logreg (live p_own) | 51.402% | 51.094% | +0.308 | 3.64 | 62% | 0.69420 | -0.186% | -0.251% | 0.0242 | 51.40 (+0.31) | 52.31 (+0.77) | 53.43 (+1.10) | 54.40 (+1.25) |
| baseline pooled:gbt | 51.439% | 51.094% | +0.345 | 3.86 | 61% | 0.69246 | +0.065% | +0.090% | 0.0016 | 51.44 (+0.34) | 52.42 (+0.36) | 53.32 (+0.10) | 53.78 (+0.05) |
| C0 HGB, 26 current inputs | 51.341% | 51.094% | +0.247 | 2.54 | 60% | 0.69307 | -0.024% | -0.031% | 0.0095 | 51.34 (+0.25) | 52.07 (+0.32) | 52.74 (+0.14) | 52.93 (+0.01) |
| C1 HGB + set A | 51.489% | 51.094% | +0.395 | 3.62 | 67% | 0.69285 | +0.008% | +0.012% | 0.0094 | 51.49 (+0.39) | 52.34 (+0.51) | 53.15 (+0.58) | 53.66 (+0.73) |
| C2 HGB + A + B | 51.727% | 51.094% | +0.634 | 5.99 | 69% | 0.69252 | +0.056% | +0.079% | 0.0091 | 51.73 (+0.63) | 52.74 (+0.95) | 53.76 (+0.90) | 54.42 (+0.92) |
| C3 HGB + A + B + P | 51.736% | 51.094% | +0.642 | 6.54 | 73% | 0.69252 | +0.056% | +0.077% | 0.0150 | 51.74 (+0.64) | 52.86 (+1.20) | 54.34 (+1.76) | 55.65 (+2.12) |
| C4 logreg, 26 + A + B | 51.868% | 51.094% | +0.774 | 9.65 | 76% | 0.69210 | +0.116% | +0.161% | 0.0034 | 51.87 (+0.77) | 52.99 (+1.03) | 54.11 (+1.11) | 54.80 (+1.17) |
| C4a (ph) logreg, 26 + A + index 1-min only | 51.664% | 51.094% | +0.570 | 7.30 | 70% | 0.69235 | +0.081% | +0.112% | 0.0031 | 51.66 (+0.57) | 52.68 (+0.68) | 53.57 (+0.58) | 54.04 (+0.53) |
| C4b (ph) logreg, 26 current inputs only (control) | 51.438% | 51.094% | +0.344 | 6.12 | 67% | 0.69253 | +0.055% | +0.076% | 0.0021 | 51.44 (+0.34) | 52.35 (+0.28) | 53.12 (+0.19) | 53.42 (+0.22) |
| **C5 (ph) logreg, 26 + A + B + P (ticker one-hot)** | **51.968%** | 51.094% | **+0.874** | **9.54** | 76% | 0.69176 | +0.166% | +0.229% | 0.0059 | 51.97 (+0.87) | 53.19 (+1.45) | 54.68 (+1.68) | 55.94 (+1.58) |
| E1 (ph) mean(C3, C4) | 51.968% | 51.094% | +0.874 | 9.52 | 79% | 0.69165 | +0.182% | +0.250% | 0.0046 | 51.97 (+0.87) | 53.26 (+1.33) | 54.88 (+1.64) | 56.25 (+1.84) |
| E2 (ph) mean(C3, C5) | 51.957% | 51.094% | +0.864 | 8.98 | 78% | 0.69161 | +0.188% | +0.257% | 0.0067 | 51.96 (+0.86) | 53.25 (+1.48) | 54.93 (+1.89) | 56.44 (+2.10) |

Coverage cells: accuracy % (edge vs the covered subset's OWN majority class, pp). Base = always "down/not-up".

## Chosen config: C5 (post hoc) - logistic regression on current inputs + context sets A, B, P
- Why: highest single-model edge and day-t, best-calibrated of the strong ones (ECE 0.006), linear, ~1 us/row.
  E1 ties it (edge +0.8744 vs +0.8738 pp; day-t 9.52 vs 9.54; better log loss 0.69165 vs 0.69176). Under the strict
  pre-registered tie-break (log loss) E1 would win by 0.0001; I recommend C5 for simplicity (one model, no trees) and
  list E1 / E2 as finalists. All three are post hoc -> the holdout is the real test.
- Stability (C5, DEV): first half +0.88 pp (t 5.9), second half +0.88 pp (t 8.0); every quarter positive
  (2025Q3 +0.85, Q4 +1.08, 2026Q1 +0.59, Q2 +1.04, Q3 +0.90, Q4-to-11-10 +0.72); worst day -5.5 pp; 147/200
  symbols beat their own majority class (median +0.63 pp); every time-of-day bucket positive (t 3.0..7.2, best
  12:03-14:00 +1.03 pp).
- Coverage (C5): 100% 51.97% (+0.87 vs subset majority), 50% 53.19% (+1.45, t 15.7), 20% 54.68% (+1.68, t 16.4),
  10% 55.94% (+1.58, t 13.5). Part of the high-confidence accuracy is tie-aware abstention on low-priced names (the
  subset base rises to 54.4% at 10%), but the edge over that subset's own majority stays +1.4..+1.7 pp.
- vs the best baseline (pooled:gbt +0.345 pp, t 3.86): +0.53 pp more edge, ~2.5x the day-t, log-loss skill
  +0.166% vs +0.065%. vs live p_pooled: +0.73 pp.

## Attribution (all logistic, same protocol)
- C4b current 26 inputs, offline refit logreg: +0.344 (= the GBT baseline; the live online SGD is +0.14 -> the
  learner/protocol alone is worth ~+0.2 pp and fixes calibration: LL skill -0.26% -> +0.055%)
- + set A (bar-level context) + index last-minute returns (C4a): +0.570 (+0.23)
- + own last-minute return and its beta residual (C4): +0.774 (+0.20) - this part borders the microstructure track
- + tick/price level + ticker intercept (C5): +0.874 (+0.10) - borders the ties track
- Trees (HGB) were worse than logistic on the same inputs (C2 +0.63 vs C4 +0.77): the signal is mostly linear and
  the 250-round HGB over-fits (C0 below the depth-2 GBT baseline).
TRAIN-only single-feature check (Spearman with next return): strongest were m1_resid -0.047, peer_resid1 -0.038,
resid1 -0.035, xs_z_resid1 -0.034, xs_rank1 -0.032 (vs raw ret1 -0.020) => residual (beta/peer-adjusted)
REVERSAL is ~2x the raw reversal; index/peer last-minute returns are positive lead-lag (+0.021). Leveraged-ETF flow
proxies were near zero (-0.007).

## Runtime / live fit (Hunch cadence = one guess per 3 min for 200 names)
- Per cycle: context features for 200 names ~0.1 ms (cross-sections, residuals); C5 predict for 200 rows ~0.7 ms
  (measured, 1 thread). Rolling 20-session betas / correlations vs 23 ETFs: once per day before the open (< 1 s).
- Refit: ~20-30 s on 1.0M rows every 20 sessions, offline (outside the cycle; can be done in the nightly job).
- Needs at decision time: the last 1-min bar of bar b for each name + SPY/QQQ/peer ETFs (live Hunch already builds
  3-min bars from 1-min bars) and the cross-section of all 200 names at the same close.
- Dependencies: numpy, pandas (already), scikit-learn (NEW: LogisticRegression; HistGradientBoosting only for the
  E1/E2 alternates) and scipy (sparse ticker one-hot; comes with scikit-learn).

## Files
- PREREG.md, build_ctx.py (feature builder -> ctx/<col>.parquet, label-row order), track.py (CONFIGS, fit/proba,
  predict(train_df, test_df, config="C5")), wf.py (walk-forward), runall.sh, eval/ (evaluate.py outputs for every
  config), pred/ (DEV predictions for C2, C3, C4, C5, E1).
- Caveats: survivorship (today's universe); context betas use 3-min log returns over 20 prior sessions; the
  peer ETF is chosen by prior correlation (may switch day to day); own_m1 / tick features overlap other tracks.
