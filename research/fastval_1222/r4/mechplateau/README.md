# Round 4 MECHPLATEAU: judge a new setup by pooled evidence (mechanism posterior + neighbour plateau)

Educational only — not financial advice. Research only. No orders, config, setups or exits were touched, and the locked block 2024-11-01..2025-02-28 was never read. Costs are LR8 throughout.

## Verdict: NOT VIABLE (pre-registered pass test FAILED)

- **Pass test.** Population: POP-P scored rows stacked over k, target T1, 45 rows, 9 winners.
  - Combination (v): AUC 0.664. Own live record (i): AUC 0.535.
  - dAUC +0.13 on point estimate. The day-clustered bootstrap gives a mean of +0.06 with a 95% CI of [-0.33, +0.42], which **includes 0**.
  - False-PASS: 0.194 for (v) against 0.167 for (i), so (v) is **higher**. Both legs fail.
  - The setup-clustered bootstrap also includes 0: [-0.19, +0.44].
- **Secondary test.** Mechanism posterior (iii) vs (i) on POP-M: 228 rows, 34 winners. AUC 0.513 vs 0.514, dAUC CI [-0.18, +0.11]. Mechanism pooling adds nothing.
- **Why.** Generator setups barely share mechanisms. At k=0 only 14.5% of GEN rows have a sibling in the same mechanism (46% for non-GEN). There are 143 GEN setups across 133 mechanisms. The only level with variance is mechanism-within-family, with τ² ≈ 0.017 in December. Family and side are flat, so the posterior is close to the grand mean: low false-PASS (0.03) but no ranking power.
- **Best signal: the plateau (iv).** NB_MED is the median avg R of about 20 one-step neighbours over 3 pre-D sessions.
  - POP-P scored: AUC 0.664 and Spearman 0.31 against later avg R. At k=0 on all judged rows: AUC 0.686.
  - The sample is tiny and the CI includes 0.
  - Its false-PASS is high (0.44), because a positive neighbourhood often comes from 1-3 lucky days.
  - Other plateau shapes are not better than chance: share > 0 (AUC 0.54), slope (0.52), curvature (0.57), rank (0.39), isolation (0.47).

## Funnel (k=0, POP-P all judged: 33 setups, 5 later winners, base loser rate 84.8%)

Requires the owner's yes before any use: rule-26 guardrail (early-kill verdicts) and testing-admission item.

| screen | rejected | R freed (later live, LR8) | slots freed | winners missed |
|---|---|---|---|---|
| kill everything | 33 | 106.2 | 154 | 5 |
| (v) <= -0.10 | 18 | 159.7 | 92 | 1 |
| (v) <= -0.05 | 21 | 125.5 | 105 | 3 |
| (iv) <= -0.10 | 10 | 59.6 | 44 | 1 |
| (iii) <= -0.10 | 27 | 69.9 | 131 | 5 |

- The (v) <= -0.10 screen would have missed GEN-261205-16: later avg 0.245, avg w/o best day 0.303, best-day share 59%, day t 1.78. That one is a real-looking winner.
- On POP-M (161 rows at k=0), the mechanism screens miss winners at almost the rate of kill-everything. Example: (iii) <= -0.10 rejects 133 and misses 19 of 23.
- The funnel looks attractive on 33 setups, but it rests on the same failed test. Do not adopt it.

## Speed (engine: FASTSIG v1.1 lone-setup live-path replay, P1 pricing, LR8)

- 1,950 neighbour-session runs: 33 setups × about 19.7 neighbours × 3 sessions.
- Per candidate per session, for the whole neighbourhood: **62 CPU-s** and 219 s wall. The box was under load 14-19.
- Scaling: 60 sessions ≈ 62 CPU-min per candidate. 3 sessions ≈ 3 CPU-min.
- Exactness checks:
  - Vectorised keep-set path against the per-symbol mask loop: set-identical on 2 setups × 18-26 neighbours (exactness_vec.txt).
  - Fast path against slow path: identical, but only on 1 trade (exactness_fastpath.txt).
  - The gap-prefilter fast path was added after 55 of 99 groups and was **not separately verified**.
- Coverage: 5 of 33 setups had 0 neighbour trades in the window. 6 more had only 1 neighbour counted, so (iv) was missing or weak there.

## Configurations counted (all reported)

- 8 predictors (i, i0, ii, iii, iiiL, iiiT, iv, v) × 4 kappa values = 32 calibration configs. Selection used GEN rows with D <= 12-03 only (287 rows, base T1 13.9%).
- 7 plateau statistics.
- 3 funnel thresholds × 5 screens.
- 2 SE rules (Addendum C floor vs the original rule i0).
- 3 targets (T1, T2, T3).
- About 650 neighbour definitions.
- Addenda A-E were all written before scoring.
  - Correction to Addendum D: only **GEN-261125-03** used a 5-session quantile reference, not "the first 2 setups".

## Bars restated as forward-verdict accuracy

The replay-fidelity bars (>= 98% match, <= 2% extra trades, R bias ±0.01) do not apply here: this method predicts verdicts and does not reproduce trades.

As a verdict predictor:
- Best AUC 0.66 on 45 rows, no CI separation.
- Brier: (iv) 0.232 and (v) 0.201, against 0.185 for (i).
- None of the forward bars pass.

## Files

- PREREG.md (with addenda A-E)
- rowsM.parquet, rows_scored.parquet
- plateau.csv, data/nb_stats.parquet, data/nb_lots.parquet
- results.json, forward_table.csv, funnel.csv, speed.json
- Scripts: mech.py, rows.py, nb_lib.py, nb_drive.py, plateau.py, score.py
- Frame stores, code snapshot and raw trade files are deleted.

## Suggested next direction

- The plateau is the only part with a hint of signal (AUC about 0.66-0.69 at k=0 on 33 setups).
- It needs about 3-5 times more judged GEN setups before it can separate from noise.
- Rerunning it later on a larger POP-P is cheap: about 3 CPU-min per candidate.
- Mechanism pooling should be dropped for GEN until the generator reuses mechanisms.
