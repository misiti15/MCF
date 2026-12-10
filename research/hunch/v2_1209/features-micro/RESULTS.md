# Hunch swarm, MICROSTRUCTURE / BAR FEATURES track: results

*Educational only - not financial advice. Research only: Hunch output does not drive orders.*

**Source:** 2-year cache replay (the pack's bars3 file plus 1-min SIP bars read through `load1m`). The HOLDOUT was never read. Every number below is on DEV (2025-09-02..2026-11-10: 301 sessions, 7,245,499 guesses, 200 symbols) and comes from `pack/evaluate.py`.

**Target:** unchanged M1. Will the next 3-min bar close above this bar's close? A tie counts as 0. The majority class is DOWN, and the base rate is 51.094%.

**Pre-registration:** written to `PREREG.md` before any DEV scoring.

## Answer in one line

The chosen model is **p13**: the average of a regularized GBT and a pooled logistic regression, both on 43 microstructure / bar inputs. Against the current Hunch:

| metric | p13 | current Hunch, best re-walked learner | live `p_pooled` |
|---|---|---|---|
| DEV hit | **51.96%** | 51.44% (pooled GBT) | 51.24% |
| edge over base 51.09% | **+0.87 pp** | +0.34 pp | +0.14 pp |
| day-clustered t | **8.6** (72% of days positive) | 3.9 | 1.6 |
| log-loss skill | **+0.21%** | +0.07% | -0.26% |
| Brier skill | **+0.29%** | | |
| ECE | **0.0035** | | |

Coverage-accuracy for p13 (edge against the covered subset's own majority class in brackets):

| coverage | p13 | best baseline, ticker logreg |
|---|---|---|
| 100% | 51.96 | 51.40 |
| 50% | 53.29 (+1.50) | 52.31 (+0.77) |
| 20% | 55.24 (+2.03) | 53.43 (+1.10) |
| 10% | 56.83 (+1.96) | 54.40 (+1.25) |

## What carries the edge

Effects found on TRAIN, by feature quintile:
- **Short-term reversal of the last trade price (bid-ask bounce):**
  - the bar's return (z0)
  - the last 1-min return inside the bar (`m_last_z`)
  - the close's location in the bar range (CLV)
  - the close versus the bar's own VWAP (`cbv_z`)

  On each of these, the top quintile goes up next bar about 3-5 pp less often than the bottom quintile.
- **Tick / tie structure:** `tick_sig` and the trailing tie rate (`tie10`). Tie-heavy names have a 9% tie rate in their top quintile, which pushes the "not up" answer.
- **Panel lead-lag:** the cross-sectional mean return of the 200 names in the same bar (`xs_r0`) is positive for the next bar of each name.

The edge is not only a tie artefact:
- On **non-tie rows**, p13 hits 51.29% against a 50.11% majority: **+1.18 pp**. The baseline ticker logreg gets +0.75 pp and the baseline GBT +0.76 pp.
- The mean signed next-bar move per guess is +0.32 bp, and +0.98 bp on the top-10% confidence guesses (the baselines get +0.19 and +0.46). These moves are far below trading costs. They are reported only to show the guesses are directional and not tie-only; this is not a trading claim.

The edge is stable through time:
- Every DEV quarter is between +0.72 and +1.15 pp.
- DEV-a (to 2026-03-31) is +0.84 pp (t 5.5); DEV-b is +0.89 pp (t 6.8).
- By time of day, 12:03-15:00 is strongest (+1.06 / +1.14 pp) and 09:51-10:30 is weakest (+0.55 pp, t 1.9).
- 153 of 200 symbols have a positive edge.

## Configurations tried (all counted)

There were 3 TRAIN-only screens and 12 DEV-scored configs.

**TRAIN screens** (inner split: first 120 TRAIN sessions to fit, last 38 to validate; GBT, 2M rows, 300 rounds):

| screen | edge | log-loss skill | hit at 10% coverage |
|---|---|---|---|
| micro + 1-min | +1.34 pp | +0.37% | 58.5% |
| micro | +1.07 pp | +0.29% | |
| H26 (the current 26 inputs) | +0.54 pp | -0.02% | |

- A 4th screen (micro + 1-min + H26) was stopped to save CPU and was not scored.
- A permutation-importance step was killed by the out-of-memory killer and was not used.

**DEV walk-forward:** refit every 40 sessions on the trailing 240 sessions. TRAIN plus earlier DEV only; no look-ahead.

| config | pre-reg? | hit | edge | day-t | logloss skill | ECE | DEV-a edge | DEV-b edge | 100 / 50 / 20 / 10% coverage (own-base edge) |
|---|---|---|---|---|---|---|---|---|---|
| BASE pooled_logreg (live p_pooled) | | 51.236 | +0.14 | 1.61 | -0.26% | 0.022 | +0.06 | +0.22 | 51.24 / 52.02 (+0.58) / 52.74 (+0.81) / 53.06 (+0.86) |
| BASE ticker_logreg (live p_own) | | 51.402 | +0.31 | 3.64 | -0.19% | 0.024 | +0.34 | +0.28 | 51.40 / 52.31 (+0.77) / 53.43 (+1.10) / 54.40 (+1.25) |
| BASE pooled_gbt | | 51.439 | +0.34 | 3.86 | +0.07% | 0.002 | +0.31 | +0.38 | 51.44 / 52.42 (+0.36) / 53.32 (+0.10) / 53.78 (+0.05) |
| c1 LR micro | yes | 51.775 | +0.68 | 7.27 | +0.16% | 0.003 | +0.63 | +0.73 | 51.77 / 52.98 (+1.18) / 54.78 (+1.54) / 56.03 (+0.94) |
| c2 GBT H26 only | yes | 51.250 | +0.16 | 1.61 | -0.08% | 0.013 | +0.03 | +0.27 | 51.25 / 51.94 (+0.25) / 52.54 (+0.08) / 52.75 (-0.20) |
| c3 GBT micro | yes | 51.644 | +0.55 | 5.45 | +0.09% | 0.011 | +0.53 | +0.57 | 51.64 / 52.70 (+1.08) / 54.14 (+1.62) / 55.38 (+1.91) |
| c5 GBT micro+1min | yes | 51.775 | +0.68 | 6.49 | +0.12% | 0.010 | +0.70 | +0.66 | 51.78 / 52.94 (+1.36) / 54.49 (+2.03) / 55.81 (+2.38) |
| c6 GBT micro+1min+H26 | yes | 51.730 | +0.64 | 5.85 | +0.07% | 0.012 | +0.58 | +0.69 | 51.73 / 52.81 (+1.19) / 54.17 (+1.64) / 55.12 (+1.66) |
| v7 = c5, lr 0.04, 300 rounds, min leaf 5000 | yes | 51.827 | +0.73 | 6.89 | +0.17% | 0.008 | +0.71 | +0.76 | 51.83 / 53.06 (+1.38) / 54.80 (+2.12) / 56.40 (+2.53) |
| v8 = c5, window 120 | yes | 51.669 | +0.58 | 5.57 | +0.03% | 0.015 | +0.51 | +0.64 | 51.67 / 52.75 (+1.17) / 54.05 (+1.66) / 54.98 (+1.76) |
| v9 = c5, 63 leaves, lr 0.05 | yes | 51.742 | +0.65 | 6.14 | +0.10% | 0.012 | +0.67 | +0.62 | 51.74 / 52.90 (+1.34) / 54.43 (+2.00) / 55.75 (+2.28) |
| c11 LR micro+1min | **post-hoc** | 51.928 | +0.83 | 8.72 | +0.18% | 0.003 | +0.78 | +0.89 | 51.93 / 53.16 (+1.38) / 54.80 (+1.46) / 56.11 (+0.86) |
| p12 blend c5 + c11 | **post-hoc** | 51.932 | +0.84 | 8.36 | +0.20% | 0.004 | +0.84 | +0.83 | 51.93 / 53.23 (+1.47) / 55.09 (+1.96) / 56.62 (+1.95) |
| **p13 blend v7 + c11 (CHOSEN)** | **post-hoc** | **51.962** | **+0.87** | **8.64** | **+0.21%** | 0.004 | +0.84 | +0.89 | **51.96 / 53.29 (+1.50) / 55.24 (+2.03) / 56.83 (+1.96)** |
| p14 = p13 + walk-forward Platt (cfg 10) | yes | 51.966 | +0.87 | 9.25 | +0.21% | 0.003 | +0.86 | +0.89 | 51.97 / 53.32 (+1.39) / 55.24 (+1.72) / 56.83 (+1.55) |

Notes on the table:
- c2 uses the same GBT engine as the micro configs but only the current 26 inputs, and it stays at +0.16 pp. **The gain comes from the inputs, not the learner.**
- Adding H26 to the micro inputs (c6) slightly hurts.
- **Finalists:** c5, v7, c11, p13, p14. Their prediction files are in `preds/`.
- **Selection** was on DEV-a. p13 and p12 tie on DEV-a (+0.84); p13 is better on full DEV and on coverage. p14 is equal on hit and slightly better calibrated, but it adds a stage, and its own-base edge at 20% and 10% coverage is lower. **p13 is chosen for simplicity.**
- **Honesty flag:** c11, p12 and p13 were added after seeing c1's DEV result, so DEV is not a clean test for them. The Ship agent's single HOLDOUT score is the real test. The pre-registered winner was v7 (+0.73 pp, t 6.9), or p14 if config 10 counts as the final.

## Chosen config: p13

- **Inputs (43):** `micro_features.MICRO` (39) plus `M1MIN` (4).
  - AC: z0..z3, r0_bp, r1_bp, z10, zopen, xs_r0, xs_r1, resid0
  - SHAPE: clv0, clv1, body, wicks, rng_sig, cbv_bp, cbv_z, at_hi, at_lo
  - VOL: lv_tod, lv_ew, ldv, flow5, clvflow5
  - VWAP: vwap_z
  - TICK: tick_bp, tick_sig, tie10, d05, d10, d100, on_round
  - SEAS: b, dow
  - RV: sig_bp, dayrng_sig, rv10_sig
  - M1MIN (last 1-min bar inside the 3-min bar): return in sigma units, CLV, volume share, number of minutes traded
- **Models:**
  - (a) sklearn HistGradientBoosting: 300 rounds, lr 0.04, 31 leaves, min leaf 5000, l2 1, 1M-row subsample.
  - (b) logistic regression: median/IQR scaling, clip ±5, NaN set to 0, C = 0.1, 2M-row subsample.
  - p_up is the mean of the two.
- **Cadence:** refit every 40 sessions on the trailing 240.
- **Final frozen model:** fitted on the 240 sessions 2025-11-26..2026-11-10, in `final/gbt_final.npz` and `final/lr_final.npz`. The numpy GBT scorer matches sklearn to 1e-16.

## Runtime and dependencies

**Runtime per prediction cycle** (200 symbols, measured under shared-CPU load):
- Feature build, recomputing the whole 13-session warm-up window: 8.5-9.6 s. Doing it incrementally would be much faster.
- Scoring the GBT and LR in numpy: 0.03 s.

Hunch's cadence is one guess per 3-min bar (180 s), so this fits easily. The offline refit every 40 sessions takes about 1 min (sklearn).

**Dependencies:**
- **Live scoring:** numpy and pandas only. They are already MCF dependencies; the scorer is `npgbt.py` plus `LRModel`.
- **Refitting:** needs scikit-learn, which is **not** in pyproject today. It runs offline, as a research job or the nightly job. Alternatively, the GBT could be refit with the repo's own `learners.GBT`, but that was not tested here.
- **Data:** live needs the 1-min bars inside each 3-min bar, which Hunch already builds its bars from. It also needs the 200-name panel at the same bar close, for `xs_r0` and `resid0`.

## Files

All in `/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/hu/features-micro/`:
- **Pre-registration and the reusable track:**
  - `PREREG.md`
  - `track.py`: `build_features(bars3, m1)`, `predict(train_df, test_df) -> p_up`, `fit_gbt`, `LRModel`, `Frozen`.
- **Feature and model code:**
  - `micro_features.py`: the feature code.
  - `npgbt.py`: the numpy tree scorer.
- **Research scripts:**
  - `build.py`: builds the research feature matrix `data/micro.npy` (float16, 0.9 GB, about 4 min to rebuild; may be deleted).
  - `wf.py`: walk-forward and screens.
  - `posthoc.py`: blend and Platt.
  - `split_summary.py`
  - `fit_final.py`
  - `check_consistency.py`: confirms that the live `build_features` on a 13-session window reproduces the research matrix (maximum relative difference 0.2%, which is float16 rounding).
- **For the Ship agent:**
  - `ship_predict.py`: scores the frozen p13 on HOLDOUT labels; needs a 1-min loader covering the holdout. Not run by this track.
  - It was dry-run on the last 3 DEV sessions: 0 missing rows, and 99.6% of guesses on the same side as the research matrix (the differences are float16).
- **Outputs:**
  - `eval/`: evaluate.py outputs for every config.
  - `preds/`: DEV predictions for the finalists.

## Caveats

- **Survivorship:** the universe is today's liquid names.
- **Bid-ask bounce:** a large part of the signal is bounce in last-trade closes. It is a real feature of the M1 label, but it is not money that can be made at the bar close.
- **Confidence on tie-heavy names:** the logistic part's most confident 1-5% are mostly tie-heavy, low-priced names. At 1% coverage the subset's own base is 64.9% and p13 is only +0.07 pp over it.
- **Selection:** the chosen blend is post-hoc (see the honesty flag above).
- **Other horizons:** not explored. The M1 3-min label was kept throughout.
