# Hunch swarm - track REGIME / TIME-OF-DAY SPECIALISATION + CALIBRATION - PRE-REGISTRATION

Written 2026-12-10 (~10:00 UTC) BEFORE any DEV scoring by this track. Educational only - not financial advice.
Research only: nothing here drives orders. Source label for every number: "2-year cache replay" (pack labels /
features / bars3). HOLDOUT never read. Locked block absent from the pack.

## Target / scoring
M1 exactly as the pack (next 3-min bar close > bar b close; ties = 0). Scored only with pack/evaluate.py --split DEV.

## Regime variables (all known at the close of bar b; computed from pack bars3, SPY rows only)
- TOD3: early = b <= 19 (09:51-10:30), midday = 20 <= b <= 108, last hour = b >= 109 (15:00-15:51).
- DAYTYPE (SPY 09:50 tag): r = SPY close(b=6, 09:51) / SPY open(b=0) - 1. up if r > +0.15%, down if r < -0.15%,
  else flat. Constant for the day from 09:51 on (first guess slot is b=6, so always known).
- VOLREG: v = SPY realized vol of 3-min close-to-close returns over today's bars 0..b (std x sqrt(130)), divided by
  the median full-day SPY realized vol of the previous 20 sessions (prior sessions only). 3 levels by terciles of v
  on TRAIN rows (thresholds fixed from TRAIN).

## Base learner (custom batch logistic, numpy + scipy L-BFGS)
Inputs F26 (features_hunch), z-scored with training-window mean/sd, clip +-5, NaN -> 0; + 5 time-of-day dummies
(evaluate.py buckets) + per-symbol intercept. Loss = mean log loss + lam/2 * ||w||^2 (intercepts included).
Walk-forward: refit at session (DEV start - 20) and every K = 20 sessions after, on the last W = 250 sessions
strictly before the refit session, uniform subsample of at most 1.0M rows (seed 0); frozen until the next refit.
The 20 pre-DEV sessions are predicted only to feed the calibration / drift layers (never scored).

lam is chosen on TRAIN only (fit on the first 120 TRAIN sessions, validate log loss on the last 38), grid
{1e-6, 1e-5, 1e-4, 1e-3}, separately for R0 and S4 (the smallest and the largest design); S1-S3 use S4's lam.

## DEV configurations (each scored and reported)
Specialisation (interaction terms = shared slopes + per-level deviations, so L2 shrinks toward the shared model):
- R0  base: F26 + tod5 + symbol intercept (this track's control, ~ models-track L1)
- S1  R0 + F26 x TOD3 deviations + TOD3 dummies
- S2  R0 + F26 x VOLREG deviations + VOLREG dummies
- S3  R0 + F26 x DAYTYPE deviations + DAYTYPE dummies
- S4  R0 + all three deviation sets
- G0  LightGBM (binary, lr 0.05, 200 trees, num_leaves 31, min_data_in_leaf 2000, ff 0.8, bagging 0.8/1, l2 1,
      seed 0) on F26 + symbol categorical, same walk-forward (control for GR)  [compute permitting; reported either way]
- GR  G0 + regime inputs (TOD3 code, DAYTYPE r numeric, VOLREG v numeric)  [compute permitting]
Calibration layers, applied to B* = best of R0/S1-S4/G0/GR by the selection rule below (own OOS predictions only):
- C1  Platt (logit(p) -> a + b*logit(p)) refit each session on the previous 20 sessions' predictions + outcomes
- C2  isotonic regression, same rolling 20-session window
- C3  Platt per TOD3 bucket, same rolling window
Base-rate drift layers on B*:
- D1a online global intercept shift: shift = logit(EWMA ybar) - logit(EWMA pbar) over all rows whose outcomes are
      known (steps <= t-1), EWMA half-life 30 steps (intraday drift)
- D1b same with half-life 605 steps (~5 sessions)
- D2  per-symbol intercept shift from the previous 20 sessions (logit(ybar_s) - logit(pbar_s)), updated daily
Combination:
- X1  B* + best calibration layer + best drift layer (by the selection rule), stacked (drift first, then calibration
      fitted on the drifted predictions)

Count: 4 TRAIN lam checks x 2 designs = 8 TRAIN configs; up to 14 DEV configs (R0, S1-S4, G0, GR, C1-C3, D1a, D1b,
D2, X1).

## Selection rule (fixed now)
Chosen = highest DEV edge (hit - base) among configs with DEV log-loss skill > 0 and day-t > 2; ties within 0.03 pp
broken by log-loss skill. Also reported for all: coverage 100/50/20/10% (with subset base), ECE, DEV-a (2025-09..
2026-03) / DEV-b (2026-04..2026-11-10) edge, per-TOD edge, fit time and per-cycle predict time.

## ADDENDUM 1 (2026-12-10 ~11:05 UTC, after scoring R0 and S1 only; before any layer was scored)
For wall-clock reasons (S2-S4, G0, GR still running) the six layers C1, C2, C3, D1a, D1b, D2 are ALSO run on R0 now
(6 extra DEV configs, counted). If B* turns out to be R0 these are the pre-registered layer runs; otherwise they are
reported as extra configs and the layers are re-run on B* as pre-registered. Selection rule unchanged.
Observed so far (disclosed): R0 edge +0.507 pp, S1 +0.499 pp.
