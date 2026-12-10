# ABSTAIN-TARGET track: results (DEV only)

*Educational only - not financial advice. Research only: Hunch output must not drive orders. Source: 2-year cache
replay (pack labels / features / bars3, plus 1-min SIP through load1m), TRAIN + DEV only. The HOLDOUT was never read.
All numbers are DEV (2025-09-02..2026-11-10, 301 sessions, 7,245,499 guess slots, 200 symbols), scored with
pack/evaluate.py. The extra horizon diagnostics come from hz.py, which reproduces evaluate.py exactly on C2.*

## Verdict
- **Best config: C2 DECOMP + A6 abstention.**
  - The model is P(tie) x P(up | not tie): two LightGBM models on the 26 live inputs plus 5 tick/price extras, refit
    every 60 sessions on all earlier data.
  - The abstention rule (A6) is applied at each 3-min bar: guess only the K symbols whose direction model is most
    confident (largest |p_dir - 0.5|), and abstain on the rest.
- **At 20% coverage (K = 40 of 200 per bar):**
  - hit **53.02%** against that subset's own majority base of 50.74%, so the edge is **+2.28 pp**.
  - day-clustered t = 14.9, and 83% of days have a positive edge.
  - 200 symbols are used, and the top 10 symbols take only 10% of the guesses.
  - Every time-of-day bucket is positive.
- **At 10% coverage (K = 20):** hit 53.80% vs base 50.88%, edge +2.92 pp, t 17.5.
- **At 100% coverage:** C2 is 51.67% vs base 51.09%, edge +0.57 pp, t 5.96. The current live models (p_pooled /
  p_own) score +0.14 / +0.31 pp.
- **Why the gain is real direction skill:** the base inside the covered rows stays near 50.7-50.9%. The baseline's
  "confident" subsets have a base that climbs to 52.4-54.5%, because they are full of tie-heavy cheap names.
- **Target design:**
  - Splitting ties from direction (C2) beats the direct M1 target (C1) slightly at 100%, and clearly on direction
    skill: 51.19% vs 50.91% on non-tie rows.
  - Training direction only on cost-sized moves (C3, |ret| >= 5 bp) is worse everywhere, even on those cost-sized
    moves.
  - Platt calibration (C4) fixes calibration (ECE 0.0059 -> 0.0021) but weakens the confident tail. Use it only if a
    calibrated p_up is needed for display.
- **Horizon:**
  - The next 1 minute (H1) is the most predictable. Top-40-by-direction gives hit 54.47% vs 51.59%, edge +2.88 pp,
    t 20.5.
  - But H1 needs the guess to be written within seconds of the bar close. With Hunch's cadence (a GitHub job every
    3 min, guesses written after the bar closes) it is not usable as it stands. It is reported, not recommended.
  - 5-min and 6-min horizons are clearly weaker than 3-min (edge +0.28 / +0.26 pp at 100%). **Keep the 3-min M1 bar.**

## Configurations tried (all counted)
- **TRAIN-only boosting rounds:** 3 configs (150 / 300 / 600). 150 was chosen on TRAIN validation log loss:
  0.69086 / 0.69102 / 0.69178.
- **DEV model / target configs (7):**
  - C1 M1-direct, C2 DECOMP, C3 COST (5 bp), C4 DECOMP + trailing Platt
  - H1 / H5 / H6: DECOMP on 1 / 5 / 6-minute horizon labels
- **Abstention policies on C2 (6 policies, 23 coverage points):**
  - A1: global |p_up - 0.5|, 6 points
  - A2: top-K per bar by |p_up - 0.5|, 4 points
  - A3: global |p_dir - 0.5|, 3 points
  - A4: causal trailing-20-day threshold, 3 points
  - A5: (1 - p_tie)·|p_dir - 0.5|, 3 points
  - A6: top-K per bar by |p_dir - 0.5|, 4 points. A6 was added post hoc after A1-A5 were seen; it is flagged in
    PREREG.md.
- **Reference:** A2 on the baseline ticker:logreg (live p_own), 4 points.
- **Diagnostics:** A6 at K = 40 / 20 on C3, H1, H5 and H6 (8 points). "Move hit" (direction accuracy on non-tie rows,
  |ret| >= 5 bp and >= 10 bp) for C1, C2, C3 and 3 baselines.
- **Totals:** 10 model configs and 7 abstention policies (38 policy x coverage points incl. the reference), plus
  diagnostics.
- **Process changes:**
  - The refit step changed from 30 to 60 sessions for runtime, before any DEV score was seen. CPU was shared, and fits
    took 170-700 s.
  - C4 was redefined as calibration on its own trailing out-of-sample predictions, also before scoring.
  - Both changes are recorded in PREREG.md.

## Finalists at 100% coverage (DEV, M1 label unless stated)
| config | hit | base | edge pp | day-t | days>0 | logloss skill | Brier skill | ECE |
|---|---|---|---|---|---|---|---|---|
| baseline pooled:logreg (live p_pooled) | 51.236 | 51.094 | +0.14 | 1.61 | 53% | -0.26% | -0.35% | 0.022 |
| baseline ticker:logreg (live p_own) | 51.402 | 51.094 | +0.31 | 3.64 | 62% | -0.19% | -0.25% | 0.024 |
| baseline pooled:gbt (replay) | 51.439 | 51.094 | +0.34 | 3.86 | 61% | +0.07% | +0.09% | 0.002 |
| C1 M1-direct | 51.649 | 51.094 | +0.556 | 5.63 | 69% | +0.118% | +0.162% | 0.0054 |
| **C2 DECOMP** | **51.667** | 51.094 | **+0.573** | 5.96 | 67% | +0.121% | +0.166% | 0.0059 |
| C3 COST 5bp | 51.584 | 51.094 | +0.490 | 4.78 | 64% | +0.063% | +0.086% | 0.0107 |
| C4 DECOMP + Platt | 51.643 | 51.094 | +0.550 | 6.64 | 72% | +0.123% | +0.169% | 0.0021 |
| H1 (label: close 1 min after decision > close; ties 0) | 52.775 | 52.125 | +0.650 | 9.04 | 74% | +0.382% | +0.518% | 0.0048 |
| H5 (5 min) | 51.101 | 50.821 | +0.281 | 2.14 | 57% | +0.025% | +0.035% | 0.0086 |
| H6 (6 min = bar b+2 close) | 51.067 | 50.805 | +0.262 | 1.91 | 56% | +0.011% | +0.015% | 0.0082 |

**Direction skill on non-tie rows** (guess = p_dir > 0.5, or p_up > 0.5 for models without a direction head; the base
is about 50.1%):
| model | hit | edge | day-t |
|---|---|---|---|
| baseline gbt | 50.87% | +0.76 | 5.5 |
| baseline ticker:logreg | 50.86% | +0.75 | 6.3 |
| C1 | 50.91% | +0.80 | 6.5 |
| **C2** | **51.19%** | **+1.08** | **10.9** |
| C3 | 51.10% | +0.99 | 9.4 |

On rows with |ret| >= 5 bp: C2 p_dir 51.33% (+1.28 pp, t 9.8), C3 51.25%, baseline gbt 51.11%.

## Coverage-accuracy (DEV, M1 label). Each cell is hit / edge vs the covered subset's own majority / day-t
| policy (on C2 unless stated) | 100% | 50% | 20% | 10% | 5% |
|---|---|---|---|---|---|
| baseline ticker:logreg, global | 51.40 / +0.31 / 3.6 | 52.31 / +0.77 | 53.43 / +1.10 | 54.40 / +1.25 | |
| baseline ticker:logreg, top-K per bar (A2 ref) | | 52.29 / +0.75 / 8.6 | 53.49 / +1.13 / 12.3 | 54.57 / +1.25 / 12.4 | 55.95 / +1.43 / 12.8 |
| baseline gbt, global | 51.44 / +0.34 / 3.9 | 52.42 / +0.36 / 4.7 | 53.32 / +0.10 / 1.2 | 53.78 / +0.05 / 0.6 | |
| A1 global abs(p_up - 0.5) | 51.67 / +0.57 / 6.0 | 52.73 / +1.03 / 10.0 | 54.03 / +0.99 / 8.3 | 54.98 / +0.66 / 5.1 | 56.34 / +0.30 / 2.5 |
| A2 top-K per bar, abs(p_up - 0.5) | | 52.79 / +1.08 / 11.1 | 54.23 / +1.31 / 13.7 | 55.54 / +1.28 / 12.6 | 57.19 / +1.15 / 11.7 |
| A3 global abs(p_dir - 0.5) | | 52.07 / +1.08 / 7.9 | 52.64 / +1.90 / 10.4 | 52.84 / +2.17 / 10.0 | |
| A4 causal trailing threshold (realized 49.7 / 19.8 / 9.9%) | | 52.76 / +1.05 / 10.1 | 54.04 / +0.98 / 8.0 | 55.04 / +0.73 / 5.4 | |
| A5 global (1 - p_tie)·abs(p_dir - 0.5) | | 52.03 / +1.09 / 7.9 | 52.56 / +1.95 / 10.6 | 52.69 / +2.28 / 10.4 | |
| **A6 top-K per bar, abs(p_dir - 0.5)** | | **52.11 / +1.20 / 9.4** | **53.02 / +2.28 / 14.9** | **53.80 / +2.92 / 17.5** | **54.66 / +3.37 / 18.7** |
| A6 on C3 COST | | | 52.95 / +2.10 / 13.7 | 53.69 / +2.73 / 16.5 | |
| A6 on H1 (1-min label) | | | 54.47 / +2.88 / 20.5 | 55.69 / +3.89 / 24.8 | |
| A6 on H5 (5-min label) | | | 51.83 / +1.61 / 8.2 | 52.37 / +2.23 / 10.9 | |
| A6 on H6 (6-min label) | | | 51.82 / +1.31 / 6.4 | 52.26 / +1.68 / 7.9 | |

For the A6 rows: K = 100 / 40 / 20 / 10 per bar, which is 50.1 / 20.0 / 10.0 / 5.0% coverage.

How to read this:
- **A2 and A4 give the highest raw hit** (54.0-55.5%). But that subset's own base rises to 53-54%, so roughly half
  the "accuracy" is the not-up/tie majority on cheap names.
- **A6 gives the most real skill per guess.** Its subset is direction-balanced (base about 50.7-51.3%; 52.9% of
  guesses are "up" while 49.3% of outcomes were up). Its edge is 2-3x the baseline's, and its day-t is the highest.
- **A6 is causal by construction.** It ranks within the current bar only, so it needs no threshold history and has a
  fixed coverage.
- **A4 shows that a trailing threshold works.** Its realized coverage hits the target, and its edges match A1 ex post.

**A6 K = 40 detail (eval/C2_decomp_topkdir40_*):**
- **By time of day:** 09:51-10:30 +1.27 pp (t 2.9), 10:33-12:00 +1.82 (6.3), 12:03-14:00 +2.97 (12.7),
  14:03-15:00 +2.69 (7.4), 15:03-15:51 +1.83 (5.1).
- **By symbol:** 75% of symbols have a positive edge vs their own majority.
- **Days:** the worst day has an edge of -8.4 pp, on about 4,800 guesses.
- **Log loss and calibration:** log-loss skill in the subset is +0.39%, ECE 0.0065.

## Best config (for the Ship agent): C2 DECOMP + A6 (K = 40, or 20)
- **Model.** LightGBM binary, with these parameters: num_leaves 31, lr 0.05, 150 rounds, min_data_in_leaf 2000,
  feature_fraction 0.8, bagging 0.5, L2 10, max_bin 63.
  - Model 1 targets tie: next close == close.
  - Model 2 targets up and is trained on non-tie rows only.
  - p_up = (1 - p_tie)·p_dir. The guess is p_up > 0.5.
  - Abstention: top-K per bar by |p_dir - 0.5|.
- **Inputs.**
  - The 26 live Hunch inputs (mcf.hunch.data.ALL_FEATURES).
  - tod_bucket.
  - logpx = log(close_b).
  - tick_atr = 0.01 / (close_b · atr_pct / 100), i.e. one cent in ATR units.
  - tie20 = the share of the last 20 same-day 3-min bars whose close was unchanged.
  - rng_ticks = bar b's high-low range in cents, capped at 200.
  - All are computed from bars <= b.
- **Training.** All earlier sessions, uniformly subsampled to 2.0M rows, seeds 7 and 8. For the holdout: one fit on
  all TRAIN+DEV through 2026-11-10. This is the same as the last walk-forward refit, which trained on 10.96M rows
  subsampled to 2M.
- **Code.** abstain-target/track.py:
  - `predict(train_df, test_df, return_parts=True) -> (p_up, p_tie, p_dir)`
  - `guess_mask_topk(p_dir, ts, k)`
  - `add_extras(bars3)`, checked against the cache at a max difference of 3e-6
- **DEV predictions:** pred/C2_decomp_DEV.csv.gz (all rows) and pred/C2_decomp_{pup,ptie,pdir}.npy (labels DEV row
  order).
- **Runtime.**
  - Prediction for one 200-symbol cycle takes 0.04-0.07 s for both models, so it fits easily inside the 3-min cadence.
  - A refit takes 4-9 min for the two models on 2 shared cores. Do it offline (weekly or every ~60 sessions), not in
    the intraday job.
  - Dependencies: lightgbm >= 4 (4.7.0 used), numpy, pandas. sklearn is needed only for the C4 calibration.

## Caveats
- **Post-hoc choice.** A6 was added after A1-A5 were seen, so its DEV edge carries some selection optimism. But A3 and
  A5 (pre-registered, global ranking by the same p_dir) already gave +1.90 / +1.95 pp at 20%. The holdout is the real
  test.
- **Survivorship.** The universe is today's liquid names.
- **Not a trading result.** Hit rates are next-bar direction only, with no costs. A 53% next-3-min hit is not a
  trading edge after spread and costs.
- **H1 is offline only.** It is better offline but needs sub-second publishing. Do not switch the live horizon to it
  without a latency check.
- **Configuration counts** are listed above. Every finalist is reported.
