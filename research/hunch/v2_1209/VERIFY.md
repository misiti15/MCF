# Hunch swarm: skeptic verification (DEV only)

Educational only - not financial advice. Research only: nothing here drives orders.

- **Source:** 2-year cache replay.
- **DEV window:** 2025-09-02..2026-11-10, 301 sessions, 7,245,499 guesses, 200 symbols.
- **Not touched:** the HOLDOUT and the locked block were never read. Nothing in /home/user/MCF was changed.
- **Scripts:** verify/align.py, verify/analyze.py and verify/extra.py. Full numbers are in verify/verify_results.json and verify/analyze.log. CMB2 was scored with pack/evaluate.py into verify/eval/.

## Method
I re-scored every track finalist from its saved DEV predictions with an independent vectorised scorer, and scored the combined candidate with pack/evaluate.py. I did not re-fit the models from track.py: the CPU and RAM on the shared box would not allow it. To make up for that, I read each track's walk-forward and feature code for look-ahead.

## Checks that apply to every track
- **Base rate.** DEV's ex-post majority is DOWN, at 51.094%. That matches the TRAIN majority (up share 48.81%), so the majority class known before the bar is the same one. Day-t is a paired comparison against always-DOWN on the same rows. The evaluator uses the ex-post majority, which is the harder bar, so nothing is inflated.
- **Placebo.** I took each symbol's prediction from the previous day at the same bar. This keeps the model's lean toward DOWN but breaks the timing. The edge turns negative:
  - p13: -0.35 pp, t -3.8
  - C5: -0.39 pp
  - CMB4: -0.20 pp
  
  So the edge does not come from leaning toward the majority class.
- **Look-ahead in the code:**
  - 1-min bars are start-stamped, and bar b covers minutes 3b..3b+2 (mcf.hunch.data.bars3). Both tracks take the last minute as `mins % 3 == 2`, the minute that ends exactly at the bar close. The bar's own close equals that minute's close, so the alignment is consistent.
  - Cross-sectional inputs (the panel mean, ranks, the equal-weight universe and SPY/peer residuals) use bar b of other symbols. That bar closes at the same timestamp, so this is allowed under the pack rule (bars closing at or before ts).
  - Betas, correlations, peer choice, volume-by-time-of-day norms and tie10 use prior sessions only (`roll_prior`, `.shift(1)` at the day level).
  - The walk-forward fits use sessions strictly before s0. The O1 online learner updates on the previous step's labels only, and those are known at the current close.
  - No leak was found.
- **Selection bias.** About 110 configs were tried across all tracks, plus 7 combinations and 3 abstention variants of mine.
  - Bonferroni at N ≈ 120 needs a day-t above about 3.6. Every finalist is far above that.
  - **Split-half selection:** I picked the best of 7 candidates on DEV-a (to 2026-03-31) and measured it on DEV-b, then did the reverse. Both directions picked CMB2, and it was also the best on the other half. There is no measurable winner's curse at this level.
  - The post-hoc picks were checked against what was pre-registered. PRE2, the mean of the two tracks' pre-registered winners (v7 + C4), gets +1.031 pp, against +1.079 pp for CMB2. Post-hoc picking added at most about 0.05 pp (paired t 2.1).
- **Bid-ask bounce.** The edge holds on rows without ties and on moves of 5 bp or more, so it is not just ties. But the mean signed next move is only 0.3-0.45 bp per guess. That is accuracy on this label, not a tradable edge.
- **Live latency (caveat).** Live Hunch writes guesses 35 s or more after the bar close (LAG_S), and counts any guess written within 180 + 35 s as live. A bounce-type edge built on the last minute decays quickly, so live hit rates may come in below the replay.

## Track verdicts (corrected DEV numbers; edge vs the 51.094% base)

### features-micro: SURVIVES
- **Reproduced:** p13 hits 51.962%, edge +0.868 pp, day-t 8.64, log-loss skill +0.211%. 153 of 200 symbols are positive. DEV-a +0.84, DEV-b +0.89. Non-tie edge +1.18. Dropping the best 5% of days leaves +0.69 pp.
- **Pre-registered winner:** v7 at +0.733 pp (t 6.9). p13 beats v7 by +0.135 pp (t 5.7), but p13 is post hoc.

### features-context: SURVIVES
- **Reproduced:** C5 hits 51.968%, edge +0.874 pp, day-t 9.54, log-loss skill +0.166%. DEV-a +0.82, DEV-b +0.92. Non-tie edge +1.21. Worst day -5.5 pp.
- **Pre-registered winner:** C4 at +0.774 pp (t 9.65). C5 is post hoc and beats C4 by +0.10 pp (t 4.3).
- **p13 vs C5:** a tie (-0.003 pp, t -0.05). The two are only partly correlated (logit corr 0.61).

### models: SURVIVES, as the protocol lesson only
- **Reproduced:** E6 at +0.685 pp, t 7.89.
- **Beaten by both feature tracks:** C5 - E6 = +0.19 pp (t 3.4) and p13 - E6 = +0.18 pp (t 3.9).
- **What holds up:** "batch refit plus a per-symbol intercept beats the live online learners". R0 beats live p_own by +0.20 pp (t 4.2), and the components (L1, G9, O1) reproduce exactly.
- **Not recommended as the final model:** E6 adds LightGBM for less edge than the feature tracks.

### abstain-target: PARTIAL
- **Modelling claims: REFUTED as the best guesser.**
  - C2 at 100% coverage: +0.572 pp, t 5.96, below both feature tracks (C2 - E6 = -0.11 pp, t -2.7).
  - DEV-a +0.42 vs DEV-b +0.72, so it is the least stable track.
- **A6 abstention claim: SURVIVES as reported.** Top 40 per bar by |p_dir - 0.5| reproduces exactly: 53.02% vs a subset base of 50.74%, +2.28 pp, t 14.9.
  - Its raw accuracy is lower than ranking a better model. CMB2 top-40 per bar hits 55.38% (subset base 53.32%, +2.06 pp, t 23.6).
  - A6 wins on edge vs the subset's own majority. CMB2 wins on hit rate and on t.
- **Lessons kept:**
  - Rank per bar (top-K per bar), not globally.
  - Do not trust the 1-5% coverage tail: at 1% the subset base is 64.7% and the edge is +0.10 pp.

### regime-calib: SURVIVES (null result)
- **Reproduced:** R0 at +0.507 pp, t 6.25. Regime splits, calibration layers and drift layers all fail.
- **Calibration:** CMB2 is already calibrated (ECE 0.0023), so no Platt layer is needed.

## Combined candidate: CMB2 (recommended)
p_up = sigmoid(mean(logit p13, logit C5)). It uses equal weights, with no weight fitted on DEV. The code is combined/track.py; its self-test matches the verified predictions to 1e-7.

| DEV | hit | base | edge pp | day-t | LL skill | Brier skill | ECE | days > 0 |
|---|---|---|---|---|---|---|---|---|
| **CMB2** | **52.172** | 51.094 | **+1.079** | **11.53** | **+0.241%** | +0.332% | 0.0023 | 78% |
| LIN2 (c11 + C5, no trees) | 52.152 | 51.094 | +1.058 | 11.65 | +0.220% | | | 79% |
| PRE2 (v7 + C4, pre-registered parts) | 52.125 | 51.094 | +1.031 | 11.27 | +0.227% | | | 77% |
| CMB4 (+E6 +C2) | 52.093 | 51.094 | +1.000 | 10.82 | +0.221% | | | 81% |
| STACK (walk-forward weights on 4) | 52.122 | 51.094 | +1.028 | 11.03 | +0.238% | | | 80% |
| p13 alone | 51.962 | 51.094 | +0.868 | 8.64 | +0.211% | | | 72% |
| C5 alone | 51.968 | 51.094 | +0.874 | 9.54 | +0.166% | | | 76% |
| live p_own | 51.402 | 51.094 | +0.308 | 3.64 | -0.186% | | | 62% |
| live p_pooled | 51.236 | 51.094 | +0.142 | 1.61 | -0.263% | | | 53% |

- **Against each part alone:**
  - CMB2 - p13 = +0.210 pp (t 5.9); CMB2 - C5 = +0.206 pp (t 6.3).
  - Adding E6 and C2 hurts: CMB4 - CMB2 = -0.079 pp (t -2.8).
  - Fitting stacking weights adds nothing: STACK - CMB4 = +0.03 pp (t 1.2).
- **Stability:**
  - DEV-a +1.05, DEV-b +1.11.
  - Every quarter is between +0.87 and +1.32.
  - Every time-of-day bucket is positive: +0.93 / +0.97 / +1.28 / +1.13 / +0.85 pp, t 3.2-9.6.
  - 161 of 200 symbols are positive.
  - Dropping the 20 best symbols leaves +0.82 pp (t 8.8). Dropping the best 5% of days leaves +0.91 pp.
  - Worst day -6.6 pp.
- **Coverage, global by |p - 0.5| (pack/evaluate.py):**

  | coverage | hit | subset base | edge | t |
  |---|---|---|---|---|
  | 100% | 52.17 | 51.09 | +1.08 | 11.5 |
  | 50% | 53.58 | 51.86 | +1.72 | 19.0 |
  | 20% | 55.44 | 53.51 | +1.93 | 21.4 |
  | 10% | 56.96 | 55.28 | +1.67 | 18.4 |
  | 5% | 58.71 | 57.59 | +1.11 | 12.1 |
  | 1% | 64.82 | 64.72 | +0.10 | 2.2 |

  Per bar, the top 40 give 55.38 (+2.06) and the top 20 give 56.84 (+1.96).
- **What it costs:**
  - Two feature builders: the micro build takes about 9 s per cycle for 200 names; the context build is in the milliseconds.
  - Two offline refits that need scikit-learn, which is a new offline-only dependency. Scoring is numpy only.
  - LIN2 drops the trees at -0.02 pp (t 1.0) and is the simpler fallback.
- **Post-hoc flag:** combining was decided after seeing DEV. PRE2, built from pre-registered parts only, gets +1.03, so the gain does not depend on the post-hoc picks. The HOLDOUT is the real test.

## For the Ship agent
1. Score the frozen p13 (features-micro/final/*.npz, via ship_predict.py, with a 1-min loader that covers the holdout days).
2. Fit C5 once on the 250 sessions before 2026-11-11. This needs build_ctx.py extended to the holdout bars and 1-min data.
3. Combine the two with combined/track.py `combine()`, then score once with evaluate.py `--ship`. Also score top-K per bar (K = 40 / 20) via `guess_mask_topk`.
