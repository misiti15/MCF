# Hunch swarm - track MODELS (model families, cadence, window) - RESULTS

Educational only - not financial advice. Research only: nothing here drives orders.
Source: **2-year cache replay** (pack labels / features_hunch / bars3; SIP 1-min cache), **DEV split only**
(2025-09-02..2026-11-10, 301 sessions, 7,245,499 guesses, 200 symbols; 100% label coverage for every config).
HOLDOUT never read. Locked block absent from the data. Scored only with `pack/evaluate.py`.
Target unchanged: M1 = next 3-min bar close > bar b close (ties = 0). DEV base rate 51.094% (majority = DOWN).

## What was tried (count)
24 model configs + 1 reference (R1), all pre-registered in PREREG.md before scoring (18 original; addenda 1-3
add L4-L6, E4, E5, E6 and are disclosed as post-hoc, written after seeing earlier DEV scores).
Every config is reported below. G5 (LightGBM refit daily, 301 refits) was NOT run: under the shared-CPU load a
refit took 30-300 s (=> 3-25 h); the cadence question is answered by L4 (logistic weekly) and G4 (LightGBM weekly).

Walk-forward for batch models: refit at DEV start and every K sessions (default 20) on the last W sessions
(default 250) before the refit, uniform subsample <= 2.0M rows (seed 0), frozen until the next refit.
Online models: live protocol (update on the previous 3-min step, then predict), started at TRAIN start.

## Full DEV table (sorted by edge). Edge = hit - base (pp). Coverage cells: hit% (edge vs the covered subset's own majority)

| config | what | hit | edge | day-t | days>0 | logloss skill | ECE | DEV-a edge | DEV-b edge | 50% | 20% | 10% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **E6** | **mean logit G9 + L6 + O1 (CHOSEN)** | **51.780** | **+0.686** | **7.89** | 72% | **+0.147%** | **0.0018** | +0.60 | +0.77 | 52.93 (+0.94) | 54.29 (+0.70) | 55.61 (+0.53) |
| E5 | mean logit G2 + L6 + O1 | 51.766 | +0.672 | 7.65 | 73% | +0.147% | 0.0024 | +0.59 | +0.75 | 52.90 (+0.94) | 54.29 (+0.77) | 55.54 (+0.58) |
| E1 | mean logit G2 + L6 | 51.740 | +0.646 | 6.91 | 71% | +0.134% | 0.0041 | +0.55 | +0.74 | 52.82 (+0.94) | 54.17 (+0.85) | 55.36 (+0.63) |
| E4 | mean logit L1 + O1 (numpy only) | 51.709 | +0.615 | 7.70 | 69% | +0.123% | 0.0024 | +0.56 | +0.66 | 52.75 (+0.75) | 54.06 (+0.55) | 55.25 (+0.41) |
| E4_track | E4 re-walked through track.py (check) | 51.698 | +0.604 | 7.47 | 69% | +0.122% | 0.0025 | +0.55 | +0.66 | 52.74 (+0.75) | 54.06 (+0.57) | 55.27 (+0.43) |
| L6 | batch logistic, W = all | 51.684 | +0.590 | 7.41 | 70% | +0.105% | 0.0032 | +0.53 | +0.65 | 52.68 (+0.71) | 53.90 (+0.47) | 54.99 (+0.35) |
| L1 | batch logistic L2 (z-scored 26 inputs + tod + symbol intercept), K20 W250 | 51.678 | +0.584 | 7.15 | 70% | +0.110% | 0.0029 | +0.50 | +0.66 | 52.69 (+0.72) | 53.89 (+0.49) | 54.99 (+0.33) |
| L4 | L1 refit weekly (K = 5) | 51.660 | +0.566 | 6.99 | 69% | +0.109% | 0.0028 | +0.48 | +0.65 | 52.67 (+0.68) | 53.91 (+0.46) | 55.07 (+0.33) |
| G9 | LightGBM regularized (15 leaves, min leaf 10k, lr .03, 500 trees) + symbol cat | 51.656 | +0.562 | 5.60 | 68% | +0.116% | 0.0074 | +0.44 | +0.67 | 52.71 (+0.91) | 54.15 (+1.04) | 55.42 (+0.99) |
| G8 | G2 with W = all | 51.630 | +0.536 | 5.40 | 69% | +0.073% | 0.0101 | +0.41 | +0.65 | 52.62 (+0.89) | 53.87 (+0.95) | 55.01 (+0.91) |
| O1 | online logistic, AdaGrad + forgetting scaler + per-ticker intercepts | 51.604 | +0.510 | 6.11 | 66% | +0.105% | 0.0046 | +0.46 | +0.55 | 52.64 (+0.71) | 53.93 (+0.63) | 55.16 (+0.55) |
| G2 | LightGBM (31 leaves, min leaf 2000, lr .05, 300 trees) + symbol cat, K20 W250 | 51.602 | +0.508 | 4.96 | 67% | +0.076% | 0.0102 | +0.42 | +0.59 | 52.61 (+0.92) | 53.92 (+1.07) | 55.03 (+0.99) |
| E2 | G2 + daily per-symbol intercept shift | 51.585 | +0.491 | 4.90 | 69% | +0.061% | 0.0121 | +0.37 | +0.60 | 52.58 (+0.91) | 53.85 (+1.06) | 55.07 (+0.99) |
| G3 | G2 + price level (log close, tick/ATR) | 51.582 | +0.488 | 4.80 | 67% | +0.085% | 0.0101 | +0.36 | +0.61 | 52.63 (+0.95) | 53.94 (+1.10) | 55.08 (+1.08) |
| L2 | logistic on 10-quantile-binned inputs ("GAM-lite") | 51.573 | +0.479 | 5.24 | 64% | +0.085% | 0.0070 | +0.45 | +0.51 | 52.49 (+0.69) | 53.77 (+0.60) | 55.00 (+0.38) |
| L3 | L2 refit weekly | 51.563 | +0.470 | 5.11 | 63% | +0.086% | 0.0067 | +0.42 | +0.51 | 52.50 (+0.68) | 53.75 (+0.56) | 54.97 (+0.30) |
| E3 | G2 + daily global Platt recalibration | 51.561 | +0.467 | 5.60 | 71% | +0.114% | 0.0027 | +0.34 | +0.58 | 52.57 (+0.65) | 53.88 (+0.71) | 55.10 (+0.75) |
| L5 | L1 with W = 60 | 51.500 | +0.406 | 4.78 | 65% | +0.090% | 0.0051 | +0.37 | +0.44 | 52.46 (+0.59) | 53.69 (+0.46) | 54.93 (+0.36) |
| O2 | online logistic on binned inputs | 51.490 | +0.396 | 4.39 | 62% | +0.055% | 0.0105 | +0.31 | +0.48 | 52.45 (+0.70) | 53.59 (+0.62) | 54.78 (+0.57) |
| G7 | G2 with W = 120 | 51.362 | +0.269 | 2.61 | 62% | -0.069% | 0.0165 | +0.12 | +0.41 | 52.18 (+0.53) | 53.20 (+0.57) | 54.15 (+0.64) |
| G6 | G2 with W = 60 | 51.365 | +0.271 | 2.42 | 59% | -0.266% | 0.0231 | +0.35 | +0.20 | 52.16 (+0.54) | 52.82 (+0.42) | 53.38 (+0.37) |
| G1 | LightGBM without the symbol id | 51.312 | +0.218 | 2.12 | 59% | -0.033% | 0.0107 | +0.09 | +0.33 | 52.10 (+0.38) | 52.84 (+0.25) | 52.93 (+0.10) |
| G4 | G2 refit weekly (K = 5) | 51.595 | +0.501 | 4.95 | 67% | +0.081% | 0.0100 | +0.42 | +0.57 | 52.62 (+0.90) | 53.93 (+1.05) | 55.08 (+0.98) |
| G5 | G2 refit daily | NOT RUN (compute) | | | | | | | | | | |
| R1 (ref) | per-symbol trailing 20-session up-rate, no features | 51.016 | -0.078 | -1.11 | 50% | +0.055% | 0.0063 | | | 51.77 (+0.07) | 53.20 (+0.08) | 54.78 (+0.08) |
| baseline | current pooled GBT (replay only) | 51.439 | +0.345 | 3.86 | 61% | +0.065% | 0.0016 | | | 52.42 (+0.36) | 53.32 (+0.10) | 53.78 (+0.05) |
| baseline | current per-ticker logreg (= live p_own) | 51.402 | +0.308 | 3.64 | 62% | -0.187% | 0.0242 | | | 52.31 (+0.77) | 53.43 (+1.10) | 54.40 (+1.25) |
| baseline | current pooled logreg (= live p_pooled) | 51.236 | +0.142 | 1.61 | 53% | -0.263% | 0.0221 | | | 52.02 (+0.58) | 52.74 (+0.81) | 53.06 (+0.86) |
| baseline | same_last | 49.106 | -1.988 | -17.5 | 14% | | | | | | | |

DEV-a = 2025-09-02..2026-03-31, DEV-b = 2026-04-01..2026-11-10 (n-weighted edge vs the overall DOWN majority).

## Chosen: E6 (selection rule from PREREG: highest DEV edge with log-loss skill > 0 and day-t > 2)
E6 = sigmoid(mean(logit p_G9, logit p_L6, logit p_O1)), all on the 26 current Hunch inputs + time-of-day + symbol id.
- hit 51.780% vs base 51.094% => **edge +0.686 pp, day-t 7.89, 72% of days edge > 0**; worst day -8.5 pp, median day +0.75 pp.
- log loss 0.69189 vs constant 0.69291 (**skill +0.147%**; live p_pooled / p_own are negative), Brier skill +0.202%,
  **ECE 0.0018** (decile gaps all within +-0.005: p_up is now a usable, calibrated confidence).
- Coverage (abstain on the least confident; raw hit / subset base / edge / day-t):
  100%: 51.78 / 51.09 / +0.69 / 7.9 | 50%: 52.93 / 51.98 / +0.94 / 12.1 | 20%: 54.29 / 53.59 / +0.70 / 11.3 |
  10%: 55.61 / 55.08 / +0.53 / 10.1 | 5%: 57.21 / 56.95 / +0.27 / 5.4 | 1%: 61.95 / 61.91 / +0.04 / 1.8.
  As in the baseline, raw accuracy at low coverage is mostly the subset's own (DOWN-heavy) base rate; the best
  edge over the subset's base is at 50% coverage (+0.94 pp, t 12.1).
- Time of day (edge vs DOWN, day-t): 09:51-10:30 +0.36 (1.3) | 10:33-12:00 +0.45 (2.6) | 12:03-14:00 +0.92 (7.6) |
  14:03-15:00 +0.94 (4.7) | 15:03-15:51 +0.51 (2.4).
- Stable: DEV-a +0.60 pp, DEV-b +0.77 pp. 151 of 200 symbols beat their own majority.
- Paired daily hit difference (same rows): E6 - live p_own (ticker logreg) **+0.38 pp, t 8.4**; E6 - live p_pooled
  +0.54 pp, t 7.8; E6 - baseline GBT +0.34 pp, t 7.8; E6 - E4 +0.07 (t 2.8); E6 - E5 +0.015 (t 1.0, a tie);
  E6 - G9 +0.13 (t 3.5); E6 - L6 +0.10 (t 3.4).
- The edge is real direction, not tie artefacts: on rows with no tie E6 hits 50.95% vs base 50.11%; by symbol
  tie-rate tercile the edge is +1.39 pp (low-tie, liquid names, ties 0.6%), +0.66 pp (middle), 0.00 pp (tie-heavy,
  ties 5.3%). Prices >= $20: +0.72 pp. E6 guesses UP 33% of the time.

Finalists (all reported): E6, E5, E1, E4 (numpy-only), L6/L1, G9, O1.

## What the track learned
1. **The live learners are the weak point, not the inputs.** On the same 26 inputs, a plain batch L2 logistic
   refit every 20 sessions (L1, +0.58 pp) is 4x the live pooled SGD (+0.14) and 2x live p_own (+0.31), and its
   probabilities are calibrated (ECE 0.003 vs 0.022-0.024).
2. **Symbol identity is essential** (G1 without it: +0.22 pp, negative log-loss skill) but a symbol prior alone has no
   edge (R1 -0.08): it is the per-symbol offset combined with the inputs that works.
3. **Long training windows win; refit cadence does not matter.** Logistic: W60 +0.41 < W250 +0.58 ~ all +0.59;
   weekly refit +0.57 (no gain). LightGBM weekly (G4) +0.50 vs 20-session G2 +0.51 (paired diff -0.005 pp, t -0.2). LightGBM windows: W60 +0.27, W120 +0.27 (the baseline GBT's window), W250 +0.51, all +0.54.
4. **Trees need strong regularization** (G9 +0.56 vs G2 +0.51; G2 over-confident, ECE 0.010). Price-level features
   (G3) and binned/non-linear logistic (L2/L3/O2) did not help.
5. **Different families make different mistakes**: averaging logits of trees + batch linear + online linear (E6)
   adds +0.10-0.13 pp over the best single model with t > 3, and gives the best calibration.
6. Recalibration on its own (E2 per-symbol shift, E3 Platt) does not add accuracy; E3 fixes G2's calibration only.

## Runtime (live cadence = one cycle per 3-min bar, ~200 rows)
- Per cycle: G9 predict ~3-7 ms, L1 predict < 1 ms, O1 predict + update < 1 ms => **< 10 ms per cycle**.
- Offline refit (every 20 sessions, after the close): L1 Newton/IRLS in numpy 2-40 s; G9 LightGBM 30-180 s on
  2M rows (2 threads; the high end under the shared-CPU load of this run). O1 is online (no refit).
- Memory: refit < 2.5 GB at 2M rows (can subsample further).

## Dependencies
- E6: numpy, pandas, **lightgbm >= 4** (tested 4.7.0; not in MCF's pyproject today). L1 uses a numpy Newton solver
  (matches sklearn LogisticRegression(C=1) to 7e-5; sklearn/scipy not needed).
- E4 (L1 + O1, numpy + pandas only) is the no-new-dependency fallback: +0.615 pp, t 7.7, log-loss skill +0.123%, ECE 0.0024.

## Files
- track.py: `predict(train_df, test_df, config="E6")` (also "E4", "L1", "G9", "O1"); classes L1Model, G9Model,
  OnlineO1 (+ run_online) for live use. validate_track.py re-walked DEV through track.py for E4 (+0.604 vs +0.615
  scored; differences = subsample and O1 warm-up over 250 sessions instead of from TRAIN start).
- cache/ was deleted to save disk (1.3 GB): `python build.py` rebuilds it (~5 min) before any re-run.
- wf.py (batch walk-forward), online.py (O1/O2), ens.py (E1-E3), ref_sym.py (R1), common.py, build.py (cache).
- eval/<name>_*.{json,csv}: evaluate.py outputs for every config; table.csv; PREREG.md.
- pred/E6_DEV.csv.gz (chosen), E4_DEV.csv.gz, G9_DEV.csv.gz, L1_DEV.csv.gz, O1_DEV.csv.gz (+ .npy components G2, L6, E1, E5).

## For the Ship agent
Fit E6 for the HOLDOUT (2026-11-11..12-09) exactly like the DEV walk-forward: G9 and L6 fitted once on sessions
before 2026-11-11 (G9: last 250 sessions, <= 2M rows, seed 0; L6: all prior sessions, <= 2M rows, seed 0), frozen
for the 20 holdout sessions; O1 continues online through the holdout (update on the previous step only).
Average the three logits. Score once with `evaluate.py --ship`.
