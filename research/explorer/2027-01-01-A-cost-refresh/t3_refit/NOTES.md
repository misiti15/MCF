Educational only — not financial advice

# A22 cost refresh — track T3: the ONE refit (2027-01-01)

Research only. Every number is **Live (paper, run 1)**, 10 journals, costs in. Nothing is adopted here: the frozen
LIVE-L cells (`research/primshorts_1126/cells_live.json`) stay the cost model until the owner decides otherwise.
Code `refit.py` (run once; its rules were written into the file before the run), full numbers `refit_result.json`.

## Result in short
- **The refit is "better" by the pre-registered rule.** Fitted on 12-02..12-16 (11 sessions, 7,175 trades) and scored
  once on 12-17..12-31 (10 sessions, 4,890 trades), next to the frozen cells on the same trades:

| | frozen LIVE-L | refit | rule |
|---|---|---|---|
| pooled E (predicted minus realised, R per trade) | **-0.0146R** (range -0.0199 .. -0.0087, session t -3.3) | **+0.0033R** (range -0.0034 .. +0.0107, t +0.5) | pooled abs. error not larger: **met** |
| mean abs. error over the primary cells (trade-weighted) | **0.0156R** | **0.0093R** | falls >= 25%: **met (-40%)** |

- Realised cost in the scoring half was 0.126R per trade; frozen cells charge 0.112R, the refit 0.130R.
- **How firm:** not very. The range of the fall is 3% .. 63%; it reaches 25% in 62% of the bootstrap draws and the refit
  has the lower mean abs. error in 97% of them. Pooled abs. error is not larger in 93% of draws. One holdout of 10
  sessions, 8 of them in the holiday weeks 12-21..12-31 (half-day 12-24 included; A11(d) treats the whole half as
  holiday time). Ranges come from 21 date clusters and are somewhat too narrow.
- **Where the gain is: stop exits.** Frozen cells under-charge every stop cell in the scoring half by 0.036R to 0.048R
  (20-50, 50-100, 100+; ranges exclude zero). The refit removes that and **overshoots**: 50-100|stop +0.034R
  (range +0.012 .. +0.061, which would itself be a MISS by the study's cell rule, on the over-charging side) and
  100+|stop +0.018R (+0.006 .. +0.034). Stop costs were higher in the first half of December than in the second.
- 11 of the 13 scored primary cells are closer with the refit. Worse: 10-20|market (+0.004R -> +0.012R) and the long
  side (-0.001R -> +0.013R; the refit has no side term). Short side: -0.030R -> -0.008R.
- Because the rule is met, an all-TEST refit was written: **`cells_candidate_UNVALIDATED.json`**. It has **no
  out-of-sample score** (all 21 TEST sessions are inside its fit). It is a proposal input only.

## Holdout by cell (holdout.csv; scoring half 12-17..12-31; E < 0 = backtests under-charge)
| cell | n fit half | n scored | realised R | E frozen (range) | E refit (range) | closer? |
|---|---|---|---|---|---|---|
| POOLED | 7,175 | 4,890 | 0.126 | -0.015 (-0.020 .. -0.009) | +0.003 (-0.003 .. +0.011) | yes |
| 5-10 market | 134 | 143 | 0.143 | -0.023 (-0.038 .. -0.007) | +0.008 (-0.005 .. +0.019) | yes |
| 10-20 market | 285 | 252 | 0.095 | +0.004 (-0.014 .. +0.022) | +0.012 (-0.005 .. +0.030) | no |
| 20-50 stop | 480 | 336 | 0.168 | -0.036 (-0.049 .. -0.022) | +0.009 (-0.007 .. +0.030) | yes |
| 20-50 market | 811 | 719 | 0.090 | -0.010 (-0.023 .. -0.000) | -0.002 (-0.015 .. +0.008) | yes |
| 20-50 target | 398 | 142 | 0.072 | +0.028 (+0.009 .. +0.048) | +0.018 (-0.000 .. +0.038) | yes |
| 50-100 stop | 476 | 323 | 0.169 | -0.038 (-0.058 .. -0.014) | **+0.034 (+0.012 .. +0.061)** | yes (barely) |
| 50-100 market | 789 | 729 | 0.102 | -0.011 (-0.024 .. +0.004) | +0.002 (-0.012 .. +0.017) | yes |
| 50-100 target | 433 | 139 | 0.116 | -0.003 (-0.016 .. +0.006) | +0.002 (-0.012 .. +0.014) | yes |
| 100+ stop | 828 | 474 | 0.188 | -0.048 (-0.062 .. -0.033) | +0.018 (+0.006 .. +0.034) | yes |
| 100+ market | 1,373 | 1,125 | 0.123 | -0.003 (-0.026 .. +0.021) | -0.002 (-0.025 .. +0.023) | yes |
| 100+ target | 701 | 271 | 0.115 | +0.010 (+0.003 .. +0.018) | -0.006 (-0.013 .. +0.003) | yes |
| long | 3,675 | 2,629 | 0.108 | -0.001 (-0.014 .. +0.017) | +0.013 (+0.001 .. +0.031) | no |
| short | 3,500 | 2,261 | 0.148 | -0.030 (-0.051 .. -0.011) | -0.008 (-0.030 .. +0.014) | yes |

Shown as information, not in the mean (A11c, fewer than 100 scored trades): primary cells **10-20 stop** (82 trades:
-0.046R -> -0.007R) and **10-20 target** (65: +0.017R -> +0.001R); non-primary **5-10 stop** (70: -0.090R -> -0.116R,
worse) and **5-10 target** (20: -0.016R -> -0.059R, worse). The two $5-10 cells were fitted on 78 and 59 trades and
are the refit's weak spot. No cell fell below the 50-trade fit floor, so no kind fallback was used.

With 15 cells at 90% about 1-2 ranges exclude zero by chance.

## How the rule was applied (fixed in refit.py before the run)
- Spec v1 unchanged: `build/prep.py fit()` (a / stop width in bp + b per price bucket x exit kind, cells >= 50 trades,
  own 1st / 99th percentile clip inside the fit half: -0.309R / +0.612R).
- Both models scored against realised cost clipped at the A1 frozen bounds (-0.379R / +0.608R). Share of scored
  trades at the bounds: 0.45% low, 1.06% high (fit half 0.39% / 1.03%; FIT window 1.00% / 1.00%).
- "Mean abs. error over the primary cells" = trade-weighted over the A4 primary cells with >= 100 scored trades:
  13 of the 15 (11 price x kind cells + long + short). On the 11 price x kind cells alone (sides count the same
  trades again): 0.0166R -> 0.0078R, **-53%** (range 9% .. 57%; >= 25% in 80% of draws). Same answer both ways.
- Ranges: session-clustered bootstrap, the 21 TEST dates resampled, seed 20270101, 2,000 draws, 5th / 95th percentile;
  the scoring half uses the scoring dates inside each draw; the same draws for both models and for their difference.
  "t" = t of the per-session mean E (10 sessions).
- A11(a): `t1_headline/verdict.json` (PROMISING) existed before this code ran; the run waited for it.
- Sanity: the refit's in-sample error on its own fit half is +0.0005R (not exactly zero only because of the two clips).

## [added] All-TEST refit next to the frozen cells (cells_compare.csv) — no verdict
Cost in R at each cell's FIT-window median stop width (a and b trade off, so compare the prediction, not a or b alone).

| cell | frozen a / b / n | all-TEST a / b / n | frozen R | all-TEST R | change | first half R | second half R |
|---|---|---|---|---|---|---|---|
| 5-10 stop | 25.65 / 0.043 / 494 | 40.25 / 0.000 / 148 | 0.159 | 0.181 | +0.023 | 0.127 | 0.240 |
| 5-10 market | 23.86 / 0.014 / 451 | 29.13 / 0.013 / 277 | 0.104 | 0.123 | +0.019 | 0.124 | 0.129 |
| 5-10 target | 15.02 / 0.001 / 493 | 5.54 / 0.042 / 79 | 0.069 | 0.068 | -0.002 | 0.056 | (20 trades, no fit) |
| 10-20 stop | 15.17 / 0.016 / 1,037 | 20.14 / 0.027 / 249 | 0.102 | 0.142 | +0.040 | 0.138 | 0.148 |
| 10-20 market | 15.44 / 0.014 / 793 | 17.46 / 0.007 / 537 | 0.076 | 0.078 | +0.002 | 0.085 | 0.067 |
| 10-20 target | 4.63 / 0.053 / 1,005 | 11.79 / -0.005 / 228 | 0.082 | 0.070 | -0.012 | 0.072 | 0.067 |
| 20-50 stop | 6.76 / 0.042 / 2,661 | 6.63 / 0.079 / 816 | 0.103 | 0.139 | +0.035 | 0.137 | 0.144 |
| 20-50 market | 7.67 / 0.020 / 1,892 | 7.31 / 0.033 / 1,530 | 0.068 | 0.079 | +0.010 | 0.078 | 0.079 |
| 20-50 target | 1.22 / 0.090 / 2,714 | 1.88 / 0.071 / 540 | 0.102 | 0.089 | -0.013 | 0.094 | 0.075 |
| 50-100 stop | 4.43 / 0.061 / 2,939 | 4.40 / 0.115 / 799 | 0.111 | 0.165 | **+0.054** | 0.173 | 0.153 |
| 50-100 market | 4.93 / 0.039 / 2,118 | 4.21 / 0.058 / 1,518 | 0.078 | 0.091 | +0.013 | 0.088 | 0.097 |
| 50-100 target | 1.91 / 0.090 / 2,914 | 4.31 / 0.065 / 572 | 0.115 | 0.120 | +0.006 | 0.122 | 0.118 |
| 100+ stop | 3.31 / 0.092 / 4,340 | 5.83 / 0.112 / 1,302 | 0.129 | 0.176 | **+0.048** | 0.179 | 0.173 |
| 100+ market | 5.83 / 0.049 / 3,850 | 4.64 / 0.062 / 2,498 | 0.092 | 0.096 | +0.004 | 0.086 | 0.114 |
| 100+ target | 1.93 / 0.104 / 4,430 | 5.12 / 0.055 / 972 | 0.125 | 0.110 | -0.014 | 0.109 | 0.115 |
| fallback stop | 4.55 / 0.075 / 11,471 | 5.70 / 0.107 / 3,314 | 0.119 | 0.163 | +0.044 | 0.162 | 0.164 |
| fallback market | 5.97 / 0.044 / 9,104 | 5.28 / 0.055 / 6,360 | 0.084 | 0.090 | +0.006 | 0.085 | 0.097 |
| fallback target | 2.14 / 0.089 / 11,556 | 4.75 / 0.054 / 2,391 | 0.111 | 0.103 | -0.008 | 0.103 | 0.102 |

- **Pattern:** stops cost **+0.035R to +0.054R** more than the frozen cells say (above $10), market exits +0.00R to
  +0.02R more, targets about 0.01R **less** (except 50-100). On the TEST trades' own prices and widths the all-TEST
  refit charges +0.0143R per trade more than frozen on average (mean abs. change 0.021R).
- The all-TEST cells rest on far fewer trades than the frozen ones: 12,065 vs 32,131 (targets 2,391 vs 11,556).
- This file is identical, cell for cell, to T4's `t4_backtest_move/cells_candidate_T4_UNVALIDATED.json`.

## [added] How stable are the refit coefficients (first half 12-02..12-16 vs second half 12-17..12-31) — no verdict
- **The cost level per cell is fairly stable; a and b on their own are not.** At the FIT median width the two halves
  differ by 0.018R on average over the 14 cells fitted in both halves (0.011R without 5-10 stop), 13 of 14 within
  0.03R. Largest: 5-10 stop 0.127R vs 0.240R (78 and 70 trades), then 100+ market +0.028R, 50-100 stop -0.021R,
  20-50 target -0.019R, 10-20 market -0.017R.
- The slope a fell in 11 of 14 cells from the first to the second half (ratio 0.28 to 1.30; 100+ market 7.40 -> 2.09,
  50-100 market 6.18 -> 2.27) while b rose, so the split between "width-dependent" and "flat" cost is not pinned down
  by two weeks of data. No slope changed sign between the halves (one first-half slope is negative: 5-10 target, 59 trades).
- On the TEST trade mix, second-half cells minus first-half cells = +0.0002R per trade on average, 0.021R mean
  absolute per trade: the halves agree on the total and disagree trade by trade about as much as the refit differs
  from the frozen cells (0.021R). That is the main reason to call the candidate unvalidated.
- The stop cells are the stable part of the story: both halves put stops at 0.137R to 0.179R (above $10) against
  0.102R to 0.129R frozen.

## Configurations
1 planned and scored: the one refit (A13 config 3). **[added], never scored, no verdict:** 2 more fits of the same
spec for coefficients only (all-TEST; second half). Total fits 3. No second spec, no tuning, no extra features, no re-run
(the script ran once; the "13 price x kind cells only" line is a reporting cut written into the script beforehand).
No setup record is cited, so no per-setup table (avg R w/o best day, best-day share, day t) applies.

## Limits to keep in view
- The parity gate failed its strict reading in one non-primary cell (5-10 stop, 0.002R); this track ran on the
  coordinator's instruction, as T1 did.
- Rule changes inside the window: 12-02 ARENA (1R halved, one rulebook, seat moves), 12-03 halt scale, 12-20 one-pool
  judging (no cost effect). Both halves are after ARENA.
- Stop cells hold 3.5x more trailing-stop (holdtr) stops than the fit window, and the kept ones are a selected 64%
  (builder note). T1's [added] cut says stops without that family miss by about the same (-0.045R vs -0.046R), so the
  family is not the cause, but the refit inherits the same selection.
- With moved stops kept (T1's A9 bound, one direction only) the frozen cells' pooled miss goes to about zero; the
  refit was not re-run on that set (it would be a second configuration).
- File name: the task text asked for `cells_live_refit_candidate.json`; AMENDMENTS A11(e) is binding and names it
  `cells_candidate_UNVALIDATED.json`, so that name was used.

## What can be used, next step
The useful, repeatable finding is narrow: **stop exits cost about 0.04R to 0.05R more than LIVE-L charges** in both
halves of December, and a same-spec refit on two weeks of data already halves the cell error two weeks later. A
proposal could offer the candidate as a side-by-side "LIVE-L December" sensitivity for 2-year backtests (never a
replacement) and re-score it once on January sessions before anyone leans on it; the $5-10 cells need more trades first.

## Files
`refit.py`, `holdout.csv`, `cells_compare.csv`, `refit_result.json`, `cells_candidate_UNVALIDATED.json`, `NOTES.md`.
