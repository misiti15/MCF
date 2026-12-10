# Hunch swarm - track REGIME / TIME-OF-DAY SPECIALISATION + CALIBRATION - RESULTS (DEV only)

*Educational only - not financial advice. Research only: Hunch output must not drive orders.*

- **Source:** 2-year cache replay (pack labels / features / bars3), TRAIN and DEV only. The HOLDOUT was never read.
- **DEV:** 2025-09-02..2026-11-10, 301 sessions, 7,245,499 guess slots, 200 symbols. Everything is scored with
  pack/evaluate.py.
- **Pre-registration:** PREREG.md (plus addendum 1, disclosed).

## Verdict (short)
- **Regime specialisation does not help.**
  - Separate slopes per time-of-day bucket (S1), volatility regime (S2) or SPY 09:50 day-type (S3), or all three
    (S4), all score at or below the plain model (R0).
  - Regime inputs added to LightGBM (GR) also score below the same model without them (G0).
  - The more the model specialises, the worse it does on DEV. S4 is the worst: +0.365 pp edge against R0's +0.507.
- **Calibration fixes the probabilities but costs hit rate.**
  - Rolling Platt (C1) brings ECE down from 0.0039 to 0.0012 and gives the best log-loss skill (+0.106%), but the edge
    drops to +0.44 pp.
  - Isotonic (C2) and Platt per time-of-day bucket (C3) are worse on edge, and they also flatten the confident tail.
- **Correcting for base-rate drift hurts.**
  - Chasing the market-wide up-share of the last ~30 bars (D1a, half-life 30 steps) cuts the edge in half (+0.26 pp).
    Bars mean-revert across the whole universe, so a recent up-run predicts the opposite.
  - Slower versions are near-neutral to slightly negative: D1b (~5-session half-life) +0.48 pp, D2 (per-symbol shift
    over 20 sessions) +0.46 pp.
- **Chosen: R0** (selection rule: highest DEV edge with log-loss skill > 0 and day-t > 2).
  - What it is: a batch logistic model on the 26 live inputs plus 5 time-of-day dummies and a per-symbol intercept.
  - Training: refit every 20 sessions on the last 250 sessions, using a 1M-row subsample with L2 strength 1e-6.
  - Result: 51.60% hit vs 51.09% base, **+0.51 pp edge, day-t 6.2**. That is 3.6 times live p_pooled's edge (+0.14,
    t 1.6), and its probabilities beat a constant guess.
  - Overlap with other tracks: R0 is essentially the same model as the models-track L1 (+0.58 pp with a 2M-row
    sample), so it is not a new model. This track's contribution is the evidence that regime splits, calibration
    and drift layers do NOT add to it.

## All DEV configurations (13 scored + 8 TRAIN-only lam checks = 21 configurations)
The 8 TRAIN-only checks: 4 lam values x 2 designs.

Column notes:
- Coverage cells (the 50%, 20% and 10% columns) read: hit (edge against the subset's own majority, b = the subset's
  base, t = day-clustered t).
- The time-of-day edges cover the buckets 09:51-10:30 / 10:33-12:00 / 12:03-14:00 / 14:03-15:00 / 15:03-15:51.

| config | hit | base | edge pp | day-t | days>0 | LL skill % | ECE | DEV-a / DEV-b edge | 50% | 20% | 10% | time-of-day edges |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **R0** base logistic | 51.601 | 51.094 | **+0.507** | 6.25 | 68% | +0.101 | 0.0039 | 0.43 / 0.58 | 52.62 (+0.67, b 52.0, t 9.1) | 53.87 (+0.49, b 53.4, t 8.2) | 55.02 (+0.35, b 54.7, t 6.3) | +.44 +.34 +.66 +.62 +.37 |
| S1 + TOD3 slopes | 51.593 | 51.094 | +0.499 | 5.93 | 67% | +0.099 | 0.0045 | 0.48 / 0.52 | 52.61 (+0.63) | 53.89 (+0.57) | 55.07 (+0.62, t 7.0) | +.33 +.33 +.66 +.73 +.28 |
| G0 LightGBM F26+sym | 51.577 | 51.094 | +0.483 | 5.08 | 68% | +0.086 | 0.0099 | 0.42 / 0.54 | 52.62 (+0.90, b 51.7, t 9.4) | 53.90 (+0.94, b 53.0, t 9.6) | 55.13 (+0.85, b 54.3, t 7.8) | +.19 +.41 +.63 +.62 +.35 |
| R0+D1b drift 5-sess | 51.576 | 51.094 | +0.482 | 5.99 | 65% | +0.097 | 0.0044 | 0.39 / 0.57 | 52.61 (+0.67) | 53.82 (+0.52) | 54.96 (+0.38) | +.33 +.26 +.65 +.63 +.44 |
| R0+D2 per-symbol shift | 51.549 | 51.094 | +0.455 | 5.48 | 66% | +0.096 | 0.0064 | 0.32 / 0.58 | 52.52 (+0.69) | 53.86 (+0.65) | 55.04 (+0.55) | +.27 +.28 +.66 +.49 +.42 |
| R0+C1 rolling Platt | 51.534 | 51.094 | +0.441 | 6.11 | 70% | **+0.106** | **0.0012** | 0.35 / 0.52 | 52.57 (+0.50) | 53.83 (+0.35) | 54.99 (+0.29) | +.37 +.22 +.57 +.60 +.41 |
| R0+C2 rolling isotonic | 51.529 | 51.094 | +0.435 | 5.54 | 66% | +0.107 | 0.0016 | 0.32 / 0.54 | 52.55 (+0.48) | 53.79 (+0.13) | 54.92 (+0.06) | +.34 +.18 +.59 +.60 +.41 |
| S3 + day-type slopes | 51.525 | 51.094 | +0.431 | 4.91 | 66% | +0.085 | 0.0054 | 0.38 / 0.48 | 52.48 (+0.57) | 53.67 (+0.45) | 54.77 (+0.34) | +.36 +.31 +.56 +.54 +.27 |
| S2 + vol-regime slopes | 51.523 | 51.094 | +0.429 | 5.39 | 64% | +0.091 | 0.0052 | 0.37 / 0.49 | 52.53 (+0.62) | 53.81 (+0.48) | 54.98 (+0.34) | +.19 +.28 +.53 +.65 +.40 |
| GR LightGBM + regime inputs | 51.513 | 51.094 | +0.419 | 4.03 | 68% | +0.071 | 0.0104 | 0.29 / 0.54 | 52.50 (+0.77) | 53.81 (+0.77) | 55.01 (+0.62) | +.07 +.32 +.60 +.50 +.36 |
| X1 = R0+D1b+C1 | 51.513 | 51.094 | +0.419 | 6.05 | 66% | +0.104 | 0.0014 | 0.33 / 0.50 | 52.55 (+0.46) | 53.83 (+0.32) | 54.98 (+0.25) | +.30 +.19 +.57 +.56 +.41 |
| R0+C3 Platt per TOD3 | 51.477 | 51.094 | +0.383 | 5.15 | 68% | +0.101 | 0.0022 | 0.29 / 0.47 | 52.48 (+0.49) | 53.85 (+0.42) | 54.96 (+0.36) | +.05 +.21 +.58 +.58 +.27 |
| S4 all regime slopes | 51.459 | 51.094 | +0.365 | 4.05 | 64% | +0.062 | 0.0080 | 0.37 / 0.36 | 52.39 (+0.55) | 53.62 (+0.49) | 54.76 (+0.51) | +.22 +.23 +.47 +.66 +.15 |
| R0+D1a drift 30 steps | 51.355 | 51.094 | +0.261 | 3.32 | 51% | +0.005 | 0.0122 | 0.16 / 0.36 | 52.18 (+0.58) | 53.16 (+0.58) | 54.05 (+0.42) | +.41 +.32 +.17 +.40 +.09 |
| *baseline* live p_pooled | 51.236 | 51.094 | +0.142 | 1.61 | 53% | -0.263 | 0.0221 | 0.06 / 0.22 | 52.02 (+0.58) | 52.74 (+0.81) | 53.06 (+0.86) | |
| *baseline* live p_own | 51.402 | 51.094 | +0.308 | 3.64 | 62% | -0.186 | 0.0242 | 0.34 / 0.28 | 52.31 (+0.77) | 53.43 (+1.10) | 54.40 (+1.25) | |
| *baseline* replay GBT | 51.439 | 51.094 | +0.345 | 3.86 | 61% | +0.065 | 0.0016 | 0.31 / 0.38 | 52.42 (+0.36) | 53.32 (+0.10) | 53.78 (+0.05) | |

Notes on the table:
- The DEV-a / DEV-b split is 2025-09..2026-03 / 2026-04..2026-11-10. Both halves are row-weighted daily edges.
- The TRAIN lam checks are in lamcheck.log.
  - R0: lam 1e-6, 1e-5, 1e-4 and 1e-3 give val log loss 0.691474 / 0.691475 / 0.691489 / 0.691710, so 1e-6 was
    chosen.
  - S4: the same grid gives 0.691768 / 0.691763 / 0.691754 / 0.691891, so 1e-4 was chosen.
  - Early warning: S4 was already worse than R0 on TRAIN validation.
- Addendum 1: the layers were run on R0 before S2-S4/G0/GR were finished. R0 then became B* under the selection
  rule, so these are exactly the pre-registered layer runs.
- X1 combines the best calibration layer (C1) and the best drift layer (D1b).

## Reading of the coverage curve (abstain when not confident)
- **R0:** at 20% / 10% coverage, hit is 53.9% / 55.0%. Most of that rise is the subset's own base climbing to 53.4% /
  54.7%: these are tie-heavy, low-priced names. The edge against the subset's own majority is +0.49 / +0.35 pp.
- **G0 (LightGBM)** has the best confident tail of this track: +0.94 / +0.85 pp at 20% / 10%, with t 9.6 / 7.8.
- **Calibration layers shrink the tail.** C2 isotonic falls to +0.06 pp at 10%, because its flat steps destroy the
  ranking. Do not calibrate before ranking for abstention. If a display probability is needed, calibrate afterwards
  with Platt (C1).
- The abstain-target track's "top-K per bar by direction confidence" reaches +2.3 pp at 20%. That is the better tool
  for abstention.

## What was learned (for the Ship decision)
1. **Time of day matters for how much edge there is, not for which slopes to use.**
   - The edge sits at 12:03-15:00 in every model.
   - Separate per-bucket slopes add variance and no accuracy. The shared model plus 5 time-of-day dummies is enough.
2. **The SPY 09:50 day-type and the intraday volatility regime carry no exploitable change in next-bar slopes.** This
   held both as linear interactions and as GBT inputs.
3. **The base-rate drift is real, but it mean-reverts at the bar level.**
   - Following it (D1a) is harmful.
   - Slow drift corrections are neutral to slightly negative.
   - The best handling is none, beyond the per-symbol intercept refit every 20 sessions.
4. **Calibration choice.**
   - The current live logistic models are badly calibrated (log-loss skill -0.19 to -0.26%, ECE 0.022-0.024).
   - The batch-refit logistic (R0) is already close to calibrated: ECE 0.0039, positive skill.
   - Rolling Platt makes it near-perfect (ECE 0.0012) at a cost of 0.07 pp of hit. So a calibrated display p_up is
     cheap, but the guess side should come from the uncalibrated model.

## Runtime / dependencies
- **R0 (chosen):**
  - Fit about 30 s per refit on 1M rows (4 shared CPUs). Retraining is offline after the close, every 20 sessions.
  - Predict: 1.9 ms per 3-min cycle of 200 rows using track.py (1.4 us/row in the walk-forward). That fits Hunch's
    3-min cadence easily.
  - Dependencies: numpy, pandas, scipy (L-BFGS). No new packages.
- **G0:** about 160 s per fit and 12 us/row to predict (2.5 ms per cycle). Needs lightgbm, which is not in the repo
  today.
- **C1 Platt layer:** a 2-parameter fit per session on the previous 20 sessions' predictions takes under 1 s.
- **D1 drift layer:** O(1) per step.

## Files
- PREREG.md: pre-registration and addendum.
- prep.py: regime variables, written to cache/regime.npz.
- rc.py: shared loader / design / logistic code.
- lamcheck.py and lamcheck.log: TRAIN-only lam selection.
- wf.py: logistic walk-forward.
- wf_gbt.py: LightGBM walk-forward.
- layers.py: calibration and drift layers.
- ev.sh: scoring wrapper.
- table.py: summary table. Its output is table.csv.
- track.py: the reusable `predict(train_df, test_df) -> p_up`. CONFIG is set to R0, and there is a `regime_columns()`
  helper for the S-designs.
- validate_track.py: matches the R0 walk-forward code to within 5.5e-4 in p (99.84% same side) and times a
  200-row cycle.
- Kept predictions: pred/R0_DEV.csv.gz, pred/G0_DEV.csv.gz, pred/R0+C1_DEV.csv.gz and cache/P_R0.npy / P_G0.npy.
  The other configurations' predictions were deleted for disk space and can be regenerated from the scripts.
- eval/: all evaluate.py outputs.
