Educational only — not financial advice

# KQ-01 HOLDOUT — volatility forecast vs ATR14, scored once (PREREG stage 5)

Written 2026-12-28. REPORT ONLY: forecast scoring on bars. No trade, no R, no simulator, no stop / size / setup /
config change. PROT-27 (1R = 0.25 x ATR14) is not touched. Nothing committed.
**Source of every number: 1-minute bars of the HOLDOUT, 2026-07-09..2026-12-23, 115 sessions, 1,462,733 rows
(stock x session x decision time). "Whole holdout" = BOTH bar tiers together: 2-year history bars to 2026-10-05
(62 sessions) and Live session bars from 2026-10-06 (53 sessions); each tier is also shown on its own.**
Coefficients: set P = fitted on 2025-04-01..2026-06-30 only (305 sessions, 3,580,195 rows, dev file).
No Live trade figure appears here, so no rule / config change applies to these numbers; the one break inside the
window is the bar tier (universe construction) on 2026-10-06.

**In plain words (5 lines).**
1. **PASS.** All three finalists beat ATR14 on the locked Jul-Dec 2026 data, by the pre-registered bar, even after
   ATR14 is given its own scale for each time of day. Best: the HAR blend (C24), error score 22.2% lower than
   time-scaled ATR14, better on 108 of 115 days, at all 5 decision times, in every liquidity third, in both bar tiers
   and in all 6 months. Validation said 21.1%; the holdout says 22.2%. It did not shrink.
2. The simple formula (C05, Parkinson on 5-minute bars over the last 60 minutes) is nearly as good: 19.9% lower.
   HAR's lead over it is not statistically clear on the holdout (2.9%, t 1.2). But the simple formulas give
   **nothing at 09:50** (C05 +0.4%, C11 -3.1%); HAR is the only one that works at every time.
3. Against the system's literal shape (one constant x ATR14 at all times) HAR is 39.6% better. More than half of
   that (22.3 points) is the clock alone, which needs no new estimator at all.
4. For a stop-sizing reader: with ATR14 x one constant, the coming hour's range is more than double or less than
   half the forecast in 20% of cases. Time-scaled ATR14: 12.6%. HAR: 8.5%. The middle spread narrows less
   (75th / 25th percentile 2.09 -> 1.80 -> 1.70). Better, not sharp.
5. This is a forecast result, not a stop result. Earlier work found wider stops catch no more move and tight stops
   lose to cost; nothing here tests that. The only output is a proposal to register a follow-up under the PROT-27
   change guard. Nothing is applied.

---

## 0. Read first: what was done, and four things a reader must know

- **One pass.** `code/holdout.py --mode holdout` ran once (2026-12-28 04:40-04:42Z, exit 0, no crash, no re-run;
  `results/holdout_runlog.jsonl`). It calls the two frozen scripts unchanged, then scores. Before it, the scorer
  was rehearsed on VALIDATION rows of the dev file only (`--mode dry`), where it reproduced both analysts' tables to
  6 digits (B0T 0.471378, C05 0.392076, C24 0.372141, gate t 6.67 / 11.03). No setting was changed after the
  holdout was opened.
- **Frozen-script review (no holdout data in fitting): clean.** `frozen_a.py` fits only on the file given as
  `--dev`, asserts its sessions lie in 2025-04-01..2026-06-30, and reads no target column of the panel it
  forecasts. `frozen_b.py fit` refuses a file named "holdout" and any session after 2026-06-30; `predict` reads no
  target column. Smearing factors and tercile cut points come from fitting rows only. The coefficients re-fitted
  inside the run equal the files written before the holdout was opened exactly (max difference 0.0 for both;
  `a_coefs_P.json` sha256 `d75fc4ee...778e`, `b_coefs_P.json` `9246d5ed...2692`).
- **(1) Which three finalists.** Four were handed over (C24, C23, C05, C11). The dispatch text said "at most 3 by
  validation QLIKE improvement", which read alone gives C24, C23, C05. The committed PREREG (section 7) allows one
  per family: pick 1 = lowest validation QLIKE (C24 HAR+ATR), pick 2 = best fixed formula (C05), pick 3 = the
  next-best from a family not yet picked that beats B0T (C11, Garman-Klass). I followed the PREREG.
  **Dropped: C23 (HAR without ATR14)** — same family as C24 and a statistical tie with it on validation (0.37263 vs
  0.37214, difference t 1.3). C23 was NOT scored on the holdout (its two forecast columns sit in the frozen
  script's scratch output and were never read). The verdict does not depend on this choice: C24 and C05 are in
  both readings.
- **(2) Freeze by hash, not by commit.** PREREG stage 4 says finalists, `coefs_P.json`, `cuts.json` and the holdout
  script are committed and pushed before stage 5. This task said "do not commit", so they are frozen by sha256
  instead (`results/holdout_meta.json`): `frozen_a.py` `093e6645...f6f2`, `frozen_b.py` `88ada7cc...f85a`,
  `holdout.py` `9ff9d171...07c7`, dev panel `781323a4...53bd`, holdout panel `9360160c...aff0`.
- **(3) No skeptic report was in the run folder when this ran.** The PREREG puts the skeptic (stage 3, section 10)
  before the holdout. Its checklist is still open, and its numbers win where they disagree with mine. Known open
  item from BUILD.md: the Rogers-Satchell self-test missed its band by a hair (0.9399 vs 0.94); no finalist uses
  Rogers-Satchell.
- **(4) Analyst C's disclosed slip.** ANALYST_C.md reports that one run printed three rank correlations of a
  Parkinson reading and ATR14 against the realised range on Live lots (dates inside this holdout), then removed
  them. Analysts A and B picked their finalists from validation tables only, so I see no path for it to have
  shaped the finalists; it is repeated here so the reader knows.

**INFRA check (all clear, so a verdict is allowed):** 115 scored sessions (floor 90); 4 of 124 holdout sessions not
FULL = 3.2% (limit 10%; 2026-11-27, 12-02, 12-15, 12-24); the one-tick floor binds on 0.036% of rows (limit 2%);
ATR14 reproduced (ANALYST_C.md: 99.9% of Live t1s1 lots within 3%). Purged, never scored: 2026-07-01, 07-02,
07-06, 07-07, 07-08.

Names used below. **B0** = ATR14 x one constant for all times (the system's shape). **B0T** = ATR14 with its own
scale per decision time (the gate baseline, the stricter one). **B1a** = same hour yesterday. **B1b** = same hour,
20-session mean. **B2** = ATR14 + the 09:30-09:49 opening range. QLIKE = the main error score (lower is better).
RI = how much lower the error is, in %. Gate t = the smaller of the day-clustered t and the Newey-West t.

---

## 1. Verdict (pre-registered bar, applied literally; coefficient set P; against B0T)

| condition | C24 HAR + ATR14 | C05 Parkinson 5-min, 60 min | C11 Garman-Klass 5-min, 60 min |
|---|---|---|---|
| 1. RI (QLIKE) >= 5% | 22.25% yes | 19.90% yes | 17.27% yes |
| 2. gate t >= 3.0 | 9.30 yes (day t 14.44, NW 9.30) | 7.08 yes (8.93 / 7.08) | 6.17 yes (7.91 / 6.17) |
| 3. mean d > 0 at >= 4 of 5 times | 5 of 5 yes | 5 of 5 yes (09:50 only +0.4%) | 4 of 5 yes (09:50 negative) |
| 4. mean d > 0 in every liquidity third | 3 of 3 yes | 3 of 3 yes | 3 of 3 yes |
| 5. w/o top-2 sessions > 0 and best-session share < 50% | +0.1038, 3.3% yes | +0.0893, 5.3% yes | +0.0766, 6.0% yes |
| 6. QLIKE below the literal B0 (0.6269) | 0.3790 yes | 0.3904 yes | 0.4032 yes |
| **verdict** | **PASS** | **PASS** | **PASS** |

**Study verdict = the best finalist's verdict = PASS (C24).** d = per-session loss of B0T minus the finalist's.

Second line, "includes the clock" (against the literal B0; NOT the verdict): C24 39.55% (gate t 15.2), C05 37.72%
(14.7), C11 35.68% (14.0); all six conditions hold on this line too (5 of 5 times, 3 of 3 thirds). The clock alone,
B0 -> B0T: 22.26% (gate t 18.1, better on 96.5% of days).

## 2. Levels (whole holdout, both tiers; 115 sessions; each session weighs the same; worst first)

| id | what | QLIKE (primary) | MSE log | Spearman | bias mean(y_v / h) | validation QLIKE (set F) |
|---|---|---|---|---|---|---|
| B0 | ATR14, one constant | 0.6269 | 0.2991 | 0.790 | 0.84 | 0.5973 |
| B1a | same hour yesterday | 0.5639 | 0.2559 | 0.710 | 0.94 | 0.5719 |
| B0T | ATR14, per-time scale (gate baseline) | 0.4874 | 0.2127 | 0.790 | 0.82 | 0.4714 |
| B1b | same hour, 20-session mean | 0.4610 | 0.1987 | 0.804 | 0.90 | 0.4503 |
| B2 | ATR14 + opening range | 0.4443 | 0.1937 | 0.804 | 0.83 | 0.4230 |
| C11 | Garman-Klass 5-min, last 60 min | 0.4032 | 0.1800 | 0.792 | 0.94 | 0.4060 |
| C05 | Parkinson 5-min, last 60 min | 0.3904 | 0.1740 | 0.800 | 0.94 | 0.3921 |
| **C24** | **HAR + ATR14** | **0.3790** | 0.1653 | 0.826 | 0.90 | 0.3721 |

- The order is the same as on validation. The baselines got a little worse on the holdout, the finalists held
  their level, so the gaps widened slightly.
- Bias below 1 for every series: the hours of Jul-Dec 2026 were narrower than the fitting period implied, so every
  forecast sits too high (ATR14 the most, 0.82-0.84). Worst at 13:00 (B0T 0.62, C24 0.74, C05 0.74). The level drifts
  for everyone; the finalists drift less. Floors: target on its one-tick floor 0.036% of rows; C05 / C11 input on
  its floor 0.0001% / 0.0007%; `rv_today` 0.009%.

## 3. Comparisons (per-session loss difference d = baseline - candidate; QLIKE; T = 115)

| candidate vs baseline | RI % | mean d | day t | NW5 t | gate t | RI % w/o best | RI % w/o top 2 | mean d w/o top 2 | best-session share | days better |
|---|---|---|---|---|---|---|---|---|---|---|
| **C24 vs B0T (gate)** | **22.25** | 0.1084 | 14.44 | 9.30 | **9.30** | 21.85 | 21.53 | +0.1038 | 3.3% (2026-11-05) | 93.9% |
| **C05 vs B0T (gate)** | **19.90** | 0.0970 | 8.93 | 7.08 | **7.08** | 19.24 | 18.67 | +0.0893 | 5.3% (2026-09-16) | 85.2% |
| **C11 vs B0T (gate)** | **17.27** | 0.0842 | 7.91 | 6.17 | **6.17** | 16.56 | 16.01 | +0.0766 | 6.0% (2026-09-16) | 83.5% |
| C24 vs B0 (includes the clock) | 39.55 | 0.2480 | 20.26 | 15.17 | 15.17 | 39.22 | 39.05 | +0.2424 | 2.4% | 95.7% |
| C05 vs B0 (includes the clock) | 37.72 | 0.2365 | 19.43 | 14.73 | 14.73 | 37.28 | 37.00 | +0.2295 | 2.7% | 93.9% |
| C11 vs B0 (includes the clock) | 35.68 | 0.2237 | 18.83 | 13.98 | 13.98 | 35.25 | 34.96 | +0.2168 | 2.7% | 93.0% |
| B0T vs B0 (the clock alone) | 22.26 | 0.1395 | 20.16 | 18.09 | 18.09 | 22.04 | 22.01 | +0.1367 | 2.1% | 96.5% |
| C24 vs B1b | 17.80 | 0.0821 | 9.58 | 7.62 | 7.62 | 16.70 | 16.27 | +0.0735 | 8.3% | 93.0% |
| C05 vs B1b | 15.32 | 0.0706 | 4.97 | 4.67 | 4.67 | 13.86 | 12.51 | +0.0556 | 12.1% | 71.3% |
| C11 vs B1b | 12.54 | 0.0578 | 4.12 | 3.87 | 3.87 | 11.01 | 9.65 | +0.0429 | 14.7% | 66.1% |
| C24 vs B2 (opening range) | 14.70 | 0.0653 | 15.44 | 10.53 | 10.53 | 14.52 | 14.33 | +0.0632 | 2.5% | 97.4% |
| C05 vs B2 | 12.12 | 0.0539 | 6.05 | 6.17 | 6.05 | 11.06 | 10.54 | +0.0459 | 11.0% | 83.5% |
| C11 vs B2 | 9.24 | 0.0410 | 4.68 | 4.66 | 4.66 | 8.12 | 7.56 | +0.0329 | 14.3% | 77.4% |
| B2 vs B0T | 8.85 | 0.0431 | 7.91 | 5.05 | 5.05 | 8.29 | 8.01 | +0.0387 | 7.7% | 85.2% |
| B1b vs B0T | 5.40 | 0.0263 | 3.56 | 3.14 | 3.14 | 5.16 | 4.91 | +0.0237 | 5.8% | 80.0% |
| B1a vs B0T | -15.70 | -0.0765 | -9.35 | -6.71 | -9.35 | — | — | -0.0806 | — | 17.4% |
| **C24 vs C05 (HAR vs the simple formula)** | **2.93** | 0.0115 | 1.24 | 1.28 | **1.24** | 2.28 | 1.82 | +0.0070 | 23.7% | 73.0% |
| C24 vs C11 | 6.02 | 0.0243 | 2.65 | 2.71 | 2.65 | 5.54 | 5.16 | +0.0205 | 9.7% | 81.7% |
| C05 vs C11 | 3.18 | 0.0128 | 15.77 | 17.20 | 15.77 | 3.14 | 3.10 | +0.0125 | 2.3% | 95.7% |

- Every finalist beats B2 over the whole holdout, so the lift is more than the opening range already gives. For the
  two simple formulas this is NOT true at 09:50 (section 4).
- No single day carries anything: best-session share 3-6% against B0T; without the two best days the lift is
  21.5 / 18.7 / 16.0%.
- **HAR vs the simple Parkinson formula is not settled** (2.9%, t 1.2). HAR's worst day (2026-09-16, d -0.22: its
  only clearly bad day of 7 losing days) is Parkinson's best day. HAR wins big at 09:50 and 10:30 (20.9% / 10.2%
  lower than C05); C05 is level at 13:00 and better at 11:30 and 14:30 (HAR's error is 3.8% / 11.5% higher than
  C05's there, t -1.7 / -1.1).
- The Newey-West t is lower than the plain t for HAR (9.3 vs 14.4): good and bad days come in runs. The gate used
  the lower one, as registered.

## 4. By decision time (QLIKE; 115 sessions each; about 288k-295k rows each)

| time | B0 | B0T | B2 | C24 | C05 | C11 | C24 RI vs B0T (gate t) | C05 RI (gate t) | C11 RI (gate t) |
|---|---|---|---|---|---|---|---|---|---|
| 09:50 | 0.552 | 0.392 | 0.322 | 0.308 | 0.390 | 0.404 | 21.3 (7.6) | **0.4 (0.1)** | **-3.1 (-1.1)** |
| 10:30 | 0.416 | 0.420 | 0.371 | 0.329 | 0.367 | 0.378 | 21.6 (8.7) | 12.7 (3.9) | 10.0 (3.2) |
| 11:30 | 0.565 | 0.470 | 0.439 | 0.383 | 0.369 | 0.382 | 18.6 (5.1) | 21.6 (4.9) | 18.8 (4.1) |
| 13:00 | 0.807 | 0.582 | 0.543 | 0.413 | 0.414 | 0.426 | 29.1 (11.0) | 28.9 (8.3) | 26.8 (7.9) |
| 14:30 | 0.796 | 0.572 | 0.546 | 0.460 | 0.413 | 0.427 | 19.5 (5.2) | 27.8 (4.7) | 25.4 (4.4) |

| time | C24 vs B2 RI (gate t) | C05 vs B2 | C11 vs B2 | Spearman B0T / C24 / C05 | bias B0 / B0T / C24 / C05 |
|---|---|---|---|---|---|
| 09:50 | 4.3 (3.2) | **-21.0 (-13.2)** | **-25.3 (-15.8)** | 0.813 / 0.842 / 0.778 | 1.70 / 0.88 / 0.93 / 0.93 |
| 10:30 | 11.1 (9.5) | 1.1 (0.7) | -2.0 (-1.4) | 0.799 / 0.828 / 0.795 | 1.01 / 0.87 / 0.92 / 0.91 |
| 11:30 | 12.7 (6.6) | 15.9 (5.1) | 12.9 (4.1) | 0.789 / 0.821 / 0.815 | 0.63 / 0.91 / 0.97 / 1.01 |
| 13:00 | 23.9 (12.0) | 23.7 (7.8) | 21.5 (7.4) | 0.777 / 0.817 / 0.807 | 0.40 / 0.62 / 0.74 / 0.74 |
| 14:30 | 15.7 (6.0) | 24.4 (3.5) | 21.8 (3.2) | 0.774 / 0.821 / 0.807 | 0.47 / 0.85 / 0.96 / 1.10 |

- **HAR works at every time** (18.6% to 29.1%, gate t 5.1 to 11.0). The pre-registered falsifier "the lift exists
  only at 09:50" is rejected: it is the other way round for the simple formulas.
- **The simple formulas have nothing at 09:50** (4 five-minute bars) and are 21-25% WORSE than "ATR14 + opening
  range" there. At 10:30 they only match it. From 11:30 on they are as good as HAR or better.
- Even HAR adds only 4.3% over the opening-range baseline at 09:50: early in the day the opening range already
  says most of it (as research/movehunt_1127 found). The gain over it grows to 11-24% later.
- The literal B0 is far too low at 09:50 (the typical range is 1.48x its forecast) and too high in the afternoon
  (0.68x at 13:00, 0.70x at 14:30). At 10:30 its one constant happens to fit (B0T is not better than B0 there:
  -1.0%).

## 5. By liquidity third and price bucket (RI vs B0T in %, gate t in brackets)

Cuts on 20-day median dollar volume $37.12M / $137.33M, frozen from FIT rows (`a_cuts.json` = `b_cuts.json`).

| liquidity third | rows | QLIKE B0T | C24 | C05 | C11 | C24 RI (t) | C05 RI (t) | C11 RI (t) |
|---|---|---|---|---|---|---|---|---|
| low | 453,621 | 0.510 | 0.395 | 0.423 | 0.444 | 22.5 (9.9) | 17.0 (6.2) | 13.0 (4.6) |
| mid | 505,954 | 0.487 | 0.379 | 0.381 | 0.388 | 22.2 (8.8) | 21.7 (6.9) | 20.4 (6.5) |
| high | 503,158 | 0.467 | 0.365 | 0.370 | 0.382 | 21.9 (8.5) | 20.8 (7.4) | 18.2 (6.8) |

| price (p0) | rows | QLIKE B0T | C24 RI (t) | C05 RI (t) | C11 RI (t) |
|---|---|---|---|---|---|
| $2-10 | 152,042 | 0.486 | 22.0 (9.1) | 15.4 (5.5) | 11.4 (4.1) |
| $10-30 | 421,868 | 0.496 | 22.0 (9.4) | 18.3 (6.7) | 15.6 (5.7) |
| $30-100 | 534,727 | 0.493 | 22.7 (8.7) | 22.1 (6.9) | 20.0 (6.3) |
| $100+ | 354,096 | 0.470 | 21.7 (8.3) | 20.4 (7.0) | 17.5 (6.1) |

Not an illiquid-name or low-price effect: HAR gains 22% in every third and every bucket. The simple formulas are
weaker in the least liquid third and under $10 (bar noise), as the pre-registration expected.

## 6. By bar tier and by month

| tier | sessions | rows | B0 | B0T | B2 | C24 | C05 | C11 | C24 RI vs B0T (gate t; w/o top 2; days better) | C05 | C11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **2-year history bars** 2026-07-09..10-05 | 62 | 786,252 | 0.631 | 0.493 | 0.459 | 0.387 | 0.399 | 0.411 | 21.5% (6.4; 20.6%; 96.8%) | 19.1% (5.4; 17.1%; 85.5%) | 16.7% (4.7; 14.6%; 83.9%) |
| **Live session bars** 2026-10-06..12-23 | 53 | 676,481 | 0.622 | 0.481 | 0.427 | 0.370 | 0.381 | 0.394 | 23.2% (7.0; 21.6%; 90.6%) | 20.9% (4.7; 18.8%; 84.9%) | 18.0% (4.1; 15.9%; 83.0%) |

- Same sign and about the same size in both tiers; the universe change on 2026-10-06 does not move the result.
- Inside each tier HAR is positive at 5 of 5 times (2-year history bars 21.5 / 18.1 / 19.2 / 29.3 / 17.9%; Live
  session bars 21.0 / 25.5 / 17.9 / 28.8 / 21.8%) and in 3 of 3 liquidity thirds. C05 at 09:50: -0.6% (2-year
  history bars), +1.5% (Live session bars), both t about 0.
- Against the literal B0: C24 38.7% (gate t 10.2) on 2-year history bars, 40.6% (11.7) on Live session bars.

| month | sessions | QLIKE B0T | C24 RI % (gate t) | C05 RI % (gate t) | C11 RI % (gate t) | days C24 better |
|---|---|---|---|---|---|---|
| 2026-07 | 17 | 0.444 | 21.0 (8.6) | 18.8 (3.8) | 16.0 (3.1) | 100% |
| 2026-08 | 21 | 0.562 | 30.4 (9.4) | 25.2 (6.1) | 23.2 (6.3) | 100% |
| 2026-09 | 21 | 0.477 | 12.4 (3.8) | 13.4 (1.9) | 10.8 (1.5) | 90% |
| 2026-10 | 22 | 0.454 | 16.8 (7.8) | 13.3 (3.3) | 10.1 (2.4) | 95% |
| 2026-11 | 19 | 0.493 | 26.2 (4.0) | 23.4 (2.5) | 21.0 (2.4) | 84% |
| 2026-12 | 15 | 0.490 | 26.2 (4.5) | 25.9 (4.0) | 22.9 (3.7) | 93% |

Positive in 6 of 6 months for all three. September 2026 is the weak month (as March 2026 was on validation): the
lift is real but not constant (12% to 30% for HAR).

## 7. Secondary losses (whole holdout)

- **MSE of log range**, RI vs B0T: C24 22.3% (gate t 8.7), C05 18.2% (6.0), C11 15.4% (5.2). Same picture.
- **Spearman (does it sort stocks better?)**: B0T 0.790, C24 0.826 (+0.036, day t 24.5, NW t 14.2, better on 115 of
  115 days), C05 0.800 (+0.010, day t 5.0, NW t 2.9), C11 0.792 (+0.001, t 0.6: nothing).
  The two simple formulas rank stocks no better than ATR14 and worse than B1b / B2 (0.804); at 09:50 they rank
  clearly worse than ATR14 (0.778 / 0.769 vs 0.813). Their gain is in the LEVEL for that stock on that day, not in
  the sorting. HAR improves both.

## 8. Pre-registered sensitivity checks, holdout part (no gate; cannot change the verdict)

| check | C24 vs B0T RI % (gate t) | C05 vs B0T | C11 vs B0T | note |
|---|---|---|---|---|
| main (set P) | 22.25 (9.3) | 19.90 (7.1) | 17.27 (6.2) | |
| S1 target = range including the decision price, own calibration | 22.26 (9.3) | 19.70 (7.0) | 16.96 (6.1) | |
| S2 only rows with >= 80% of the minutes so far having a bar | 23.48 (9.9) | 21.61 (7.7) | 19.81 (7.2) | 78.8% of rows |
| S5 coefficient set F (fitted to 2025-12-31 only, no refit) | 22.53 (9.4) | 20.44 (7.4) | 17.93 (6.5) | forecasts 6 months stale |

S5 by decision time keeps every sign (C05 at 09:50 +1.0%, C11 -2.5%). A model fitted in 2025 and left alone for
six to twelve months does as well as the refitted one: the coefficients are stable.

S6, Spearman of each forecast against other targets (B0T / B2 / C24 / C05 / C11): range incl. decision price
0.791 / 0.804 / 0.826 / 0.800 / 0.791; larger one-sided move 0.728 / 0.740 / 0.760 / 0.734 / 0.725; next 120 min
0.795 / 0.808 / 0.830 / 0.798 / 0.788; to the close 0.796 / 0.809 / 0.831 / 0.793 / 0.783. HAR's ranking gain
carries to every target; the simple formulas' small gain is gone beyond 60 minutes.

(S3 and S4 are validation-only checks: ANALYST_B.md. Analyst A did not run S1-S6 on validation; the rehearsal run
gave S1 / S2 on validation for C05 as 16.7% / 19.6% and C11 13.6% / 17.7%, in line with the holdout.)

## 9. In plain terms: how far off is the forecast? (descriptive, not in PREREG section 8, no gate)

ratio = realised next-60-minute range / forecast range, every scored row pooled (1,462,733). "As calibrated" = the
forecast exactly as fitted on the dev dates. "Centred" = each series divided by its own holdout median, so only the
spread is compared (what a stop set as a constant x forecast would face; this centring uses holdout data and is
shown only for that reason).

| forecast | 10th | 25th | median | 75th | 90th | 75th / 25th | 90th / 10th | sd of ln ratio | range > 2x forecast | range < 0.5x forecast | either (as calibrated) | either (centred) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B0: ATR14 x one constant (the system's shape) | 0.47 | 0.65 | 0.93 | 1.35 | 1.88 | **2.09** | 3.99 | 0.543 | 8.1% | 12.2% | **20.3%** | 19.9% |
| B0T: ATR14, per-time scale | 0.54 | 0.70 | 0.93 | 1.25 | 1.68 | **1.80** | 3.12 | 0.457 | 5.2% | 7.4% | **12.6%** | 12.2% |
| B2: ATR14 + opening range | 0.54 | 0.69 | 0.92 | 1.23 | 1.62 | 1.77 | 2.98 | 0.434 | 4.3% | 6.8% | 11.1% | 10.5% |
| C11 Garman-Klass 5-min | 0.58 | 0.74 | 0.97 | 1.29 | 1.70 | 1.75 | 2.92 | 0.424 | 5.2% | 4.7% | 9.9% | 9.9% |
| C05 Parkinson 5-min | 0.59 | 0.74 | 0.97 | 1.28 | 1.68 | 1.74 | 2.87 | 0.416 | 4.9% | 4.5% | 9.4% | 9.4% |
| **C24 HAR + ATR14** | 0.58 | 0.73 | 0.95 | 1.24 | 1.62 | **1.70** | 2.78 | 0.405 | 4.1% | 4.4% | **8.5%** | 8.4% |

- **Big misses (range more than double or less than half the forecast): 20.3% with the system's shape, 12.6% with
  time-scaled ATR14, 8.5% with HAR.** That is 58% fewer than today's shape and a third fewer than time-scaled ATR14.
  Looser band (more than 1.5x or less than 0.67x): 46% -> 37% -> 31%.
- **The middle narrows less.** 75th / 25th percentile: 2.09 -> 1.80 -> 1.70. In log terms the spread is 25% narrower
  than today's shape and 11% narrower than time-scaled ATR14 (sd 0.543 -> 0.457 -> 0.405). Half of all cases still
  land outside 0.73x-1.24x of the HAR forecast.
- **Most of what today's shape gets wrong is the clock.** The typical next-hour range is about 0.25 x ATR14 overall,
  but 0.40 x ATR14 at 09:50, 0.30 at 10:30, 0.23 at 11:30, 0.18 at 13:00 and 0.19 at 14:30. So a 0.25 x ATR14 distance
  is about 0.6 of the coming hour's typical range at 09:50 and about 1.4 of it in the early afternoon. With one
  constant, the range is more than 2x the forecast in 23% of 09:50 cases and less than half of it in 24% of 13:00
  cases.
- At a fixed time of day, big misses with time-scaled ATR14 / HAR: 09:50 9.5% / 6.5%; 10:30 10.1% / 7.0%; 11:30
  12.9% / 9.6%; 13:00 15.0% / 9.6%; 14:30 15.3% / 9.9%. HAR helps most in the afternoon, where ATR14 knows least
  about today.
- Same in both tiers: big misses B0 / B0T / C24 = 20.6 / 12.3 / 8.5% (2-year history bars) and 20.0 / 12.8 / 8.6%
  (Live session bars).
- Every forecast sits a little high on these dates (medians 0.93-0.97): Jul-Dec 2026 hours were narrower than the
  fitting period. A user of any of these would need to re-centre the level from time to time; the spread numbers
  above do not depend on that.

## 10. All four handed-over finalists, from validation (2-year history bars, set F, 118 sessions)

| id | definition | validation QLIKE | validation RI vs B0T (gate t) | holdout |
|---|---|---|---|---|
| C24 | HAR + ATR14: per-time regression of the log range on yesterday's, 5-session and 20-session realised variance, today-so-far realised variance, the stock's own 20-session mean range for that hour, and ATR14 | 0.37214 | 21.05% (11.0) | **22.25% (9.3) PASS** |
| C23 | the same without ATR14 | 0.37263 | 20.95% (10.8) | **not scored** (same family as C24; dropped) |
| C05 | Parkinson on 5-minute bars, last 60 minutes, per-time calibration | 0.39208 | 16.82% (6.7) | **19.90% (7.1) PASS** |
| C11 | Garman-Klass on 5-minute bars, last 60 minutes, per-time calibration | 0.40597 | 13.88% (5.4) | **17.27% (6.2) PASS** |

On validation ATR14 added nothing to HAR (C24 vs C23: 0.13%, t 1.3; ATR14 weight 0.02-0.15 inside the blend against
about 0.9 alone). C23 has no holdout number, so "HAR without ATR14 is just as good" stays a validation statement.
The other 20 candidates were scored on validation only (ANALYST_A.md: 11 of the 22 fixed formulas were worse than
B0T; every 1-minute version lost to its 5-minute twin; every Rogers-Satchell 1-minute version lost).

## 11. What this says, what it does not, and what is worth keeping

**Says.** On locked data, with costs not relevant (no trades), the next hour's range of a liquid stock is forecast
clearly better by a blend of realised-volatility readings than by ATR14, at every decision time after 09:50, in
every liquidity third and price bucket, in both bar tiers and in every month. The result did not shrink from
validation to holdout (21.1% -> 22.2%), and a model left unrefitted for 6-12 months did equally well.

**Does not say.**
- Nothing about stops, exits or R. A better range forecast is not a better stop: explorer 2026-12-27-B-stop-size
  (stops 2-4x wider catch no more move) and stopfloor_1127 (tight stops lose mainly to cost) stand untouched, and
  ANALYST_C.md's Live read-out (descriptive) ended in "no follow-up suggested" by its own pre-registered test.
- The forecast is better, not good: QLIKE 0.38, and half of all cases still fall outside 0.73x-1.24x of it.
- HAR vs the simple Parkinson formula is not decided (t 1.2). HAR is the only one that works at 09:50.
- The result is for names that trade in most minutes (about three quarters of the static universe is eligible; a
  HAR forecast exists on 72% of `panel_live_x` rows).
- The skeptic pass (PREREG section 10) is still open (section 0).

**Worth keeping, in order of how cheap it is.**
1. **The clock** (B0 -> B0T): 22.3% on the holdout (gate t 18.1), no new estimator, only one scale per time of day.
   This is KQ-04's question and it is the larger half of the total 39.6%.
2. **"Today so far"** is the input with the information (ANALYST_B.md): the simple 5-minute Parkinson reading of the
   last 60 minutes gets 19.9% on its own from 10:30 on.
3. **HAR** for a forecast that also works at 09:50 and also sorts stocks better (Spearman +0.036).

**Next step (proposal only; nothing is applied).** Under PREREG section 13, a PASS allows one thing: a proposal to
register a follow-up study under the PROT-27 change guard (same signals, per setup, costs in, >= 15 Testing
sessions, the evidence in the guard column, owner approval). PROT-27 is a protected item, and sizing tilts and
gates on proven setups are on the GUARDRAILS list, so that follow-up is the owner's call via the backlog, not
something this run starts.

## 12. Configurations counter

| group | count |
|---|---|
| Candidates scored on VALIDATION (C01-C24) | 24 (cap 24) |
| Baselines scored on VALIDATION (B0, B0T, B1a, B1b, B2) | 5 (analyst A scored 26 series, analyst B 7; 4 baselines shared = 29 distinct) |
| Finalists scored on HOLDOUT, once | 3 (C24, C05, C11) + the 5 baselines |
| Handed over but not scored on HOLDOUT | 1 (C23) |
| Holdout runs | 1 (coefficient set P; S5's set-F forecasts are part of the same run) |
| Sensitivity checks on HOLDOUT (no gate) | 4 (S1, S2, S5, S6) |
| Descriptive read-outs added here (no gate, not in PREREG section 8) | 2 (ratio spread of section 9; tier x time / tier x third cross-tabs) |
| Post-hoc candidates | 0 |

## 13. Files

Run folder = `/home/user/MCF-research/research/kestrel/runs/2026-12-27-KQ-vol-forecast`. Nothing committed.

| file | what |
|---|---|
| `code/holdout.py` | this scorer (`--mode dry` rehearsal on validation rows; `--mode holdout` the one run). sha256 `9ff9d171...07c7` |
| `code/frozen_a.py`, `code/frozen_b.py` | the frozen forecast scripts, unchanged (sha256 `093e6645...f6f2`, `88ada7cc...f85a`) |
| `results/holdout_verdict.csv` | the six conditions per finalist, against B0T and against B0 |
| `results/holdout_levels.csv` | QLIKE, MSE log, Spearman, bias, floor shares: whole holdout, by decision time, by tier |
| `results/holdout_compare.csv` | every pair x split (all / time / liquidity third / price / tier / month / tier x time / tier x third) x loss, with day t, NW t, gate t, w/o best / top 2, best-session share |
| `results/holdout_session_loss.csv` | per-session mean QLIKE / MSE log / Spearman, 8 series, with tier |
| `results/holdout_sens.csv`, `results/holdout_s6_spearman_targets.csv` | S1, S2, S5 (also by time), S6 |
| `results/holdout_ratio_spread.csv` | section 9: percentiles and miss shares of range / forecast (all, by time, tier, liquidity third) |
| `results/holdout_meta.json`, `results/holdout_runlog.jsonl`, `results/holdout_stdout.txt` | hashes, row / session counts, INFRA check, run log, console output |
| `results/holdout_a_coefs_P_refit.json`, `results/holdout_b_coefs_P_refit.json` | coefficients re-fitted inside the run (equal to `a_coefs_P.json` / `b_coefs_P.json`) |

Scratch (not in git): `/home/user/kq01-scratch/stage5/` holds the frozen scripts' forecast files for sets P and F
(they contain holdout-date forecasts, including the unread C23 columns); `/home/user/kq01-scratch/dry/` holds the
rehearsal tables. Scratch total 2.6 GB.
