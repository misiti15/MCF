Educational only — not financial advice

# KQ-01 SKEPTIC 2 — statistics and meaning (tries to break HOLDOUT.md)

Written 2026-12-28. REPORT ONLY: forecast scoring on bars and a re-read of analyst C's Live tables. No trade is
simulated, no stop / size / setup / config is changed or proposed. PROT-27 (1R = 0.25 x ATR14) is not touched.
Nothing committed. Where a number here disagrees with HOLDOUT.md or an analyst file, this one wins.

**Sources.** Forecast numbers: 1-minute bars, re-computed with my own code (`code/skeptic2.py`, no import of the
frozen scripts or of `holdout.py`) from `panel_dev.parquet` and `panel_holdout.parquet`. HOLDOUT = 2026-07-09..
2026-12-23, 115 sessions, 1,462,733 rows, BOTH bar tiers (2-year history bars to 2026-10-05, Live session bars
from 2026-10-06). VALIDATION = 2026-01-09..06-30 (2-year history bars). "2025" = 2025-09-09..12-31, my own
walk-forward split of the FIT block (2-year history bars). SPY day ranges: Alpaca daily bars from the same release
packs. Live R (section 9 only): Live lots, R after LR8 costs. The holdout had already been scored once; it was read
here only to verify that verdict. No model was picked or changed. Locked block 2024-11-01..2025-02-28: not read.

**In plain words (5 lines).**
1. **The PASS stands, for the HAR blend (C24).** Rebuilt from the panels with separate code, every level matches
   HOLDOUT.md to 6 digits. Its lead over time-scaled ATR14 survives every test I could throw at it: resampling whole
   weeks 2,000 times (t 9.8), whole months (t 6.7), 20 lags of day-to-day memory (t 7.8), resampling stocks and weeks
   together (t 10.0). The strictest bar I can justify for the number of things tried is 4.0.
2. **But "22% better than ATR14" overstates what the new estimator adds.** Of the whole improvement over the
   system's one-constant ATR14, 54% is the clock, and another 25% comes from two things the system already has (the
   stock's own usual range for that hour, and the 09:30-09:49 opening range). What HAR adds on top of those is
   **11.1%** (t 9.8), about a fifth of the whole.
3. **The two simple formulas pass by the letter, but thinly.** Against that harder "nothing new" baseline Parkinson
   (C05) is 8.4% better (t 3.4, 2.4 once levels are re-centred) and Garman-Klass (C11) 5.4% (t 2.2). They sort
   stocks WORSE than it, and they add nothing on the 10 widest market days in any of the three periods.
4. **In stop terms the gain is visible but small.** A distance set from the forecast misses the coming hour's range
   by a typical 45% with one constant, 35% with time-scaled ATR14, 33% with "ATR14 + own hour + opening range", 31%
   with HAR. The big step is the clock.
5. **Analyst C is labelled correctly and reproduces exactly, with one wrong reading.** Its "active hour loses more"
   gap (-0.059R) disappears inside setups (-0.013R, t -0.5): it is which setups have tight stops, not the hour. The
   read-out the pre-registration actually asked for (forecast / stop distance) was never run; I ran it: by the
   pre-registered flag, no follow-up.

---

## 0. Failures and limits of this review first

- **Order of work.** PREREG puts the skeptic before the holdout. This pass ran after it (HOLDOUT.md section 0 says
  so). I therefore could not block anything; I can only say whether the scored verdict holds.
- **My harder baselines are post hoc.** SKA-SKE (section 4) were written after the holdout was scored. They can only
  make the baseline harder; they are not candidates and can never be finalists. They are counted in section 12.
- **My 2025 split re-uses fitted dates.** 2025-09..12 was inside coefficient sets F and P. I refit on 2025-04-01..
  08-29 only and purged 5 sessions, so the forecasts are out of sample, but those months were not untouched data.
- **The month-block resample has only 6 blocks** and the 2-week one 13: read them as a floor, not as precise.
- **Not checked here:** look-ahead, bar holes, survivorship, the builder (skeptic 1's part). C23 was not scored on
  the holdout by me either.
- **One bug of my own, caught:** my first match of Live lots to forecast rows read the journal's signal time as
  Eastern; it is UTC. That table was discarded and re-run (99% of lots had landed at 14:30). Only the corrected
  one is reported.

## 1. Reproduction (own fit, own losses; holdout, set P)

| series | QLIKE mine | QLIKE HOLDOUT.md | MSE log | Spearman | bias mean(y_v / h) |
|---|---|---|---|---|---|
| B0 ATR14 x one constant | 0.6269 | 0.6269 | 0.2991 | 0.790 | 0.84 |
| B0T ATR14 per-time (gate baseline) | 0.4874 | 0.4874 | 0.2127 | 0.790 | 0.82 |
| B1b same hour, 20 sessions | 0.4610 | 0.4610 | 0.1987 | 0.804 | 0.90 |
| B2 ATR14 + opening range | 0.4443 | 0.4443 | 0.1937 | 0.804 | 0.83 |
| C11 Garman-Klass 5-min | 0.4032 | 0.4032 | 0.1800 | 0.792 | 0.94 |
| C05 Parkinson 5-min | 0.3904 | 0.3904 | 0.1740 | 0.800 | 0.94 |
| C24 HAR + ATR14 | 0.3790 | 0.3790 | 0.1653 | 0.826 | 0.90 |

Largest difference in QLIKE across the 7 series: 4e-7. Fit rows 3,580,195 / 305 sessions, scored rows 1,462,733 /
115 sessions, liquidity cut points $37.12M / $137.33M: all equal. The six pass conditions re-computed give the
same answers. **No arithmetic error found.**

## 2. Is the configuration count honest, and does the t bar cover it?

- **Code read for hidden variants** (`analyst_a.py`, `analyst_b.py`, `frozen_a.py`, `frozen_b.py`, `holdout.py`,
  `analyst_c.py`): no loop over windows, lags, floors or calibration families beyond the 24 pre-registered ids and
  5 baselines; no commented-out candidates; no leftover scripts in the run folder or scratch. The holdout scorer has
  one finalist list, hard-coded, and a run log that refuses a second run. `PREREG.md` is committed (3509fba8,
  03:56Z) and unchanged since.
- **Timeline** (file times): finalists and coefficient files 04:16-04:19Z; analyst C's tables 04:28-04:29Z;
  `holdout.py` written 04:37Z, rehearsed on validation 04:38-04:40Z, the one holdout run 04:40-04:41Z with the same
  hash at start and finish. So analyst C's disclosed peek (three rank correlations on Live lots) came AFTER the
  finalists were frozen and could not have shaped them.
- **The count in HOLDOUT.md section 12 is right** (24 candidates + 5 baselines on validation; 3 finalists + 5
  baselines on the holdout; 1 run; 4 sensitivity checks; 2 descriptive extras). `holdout_compare.csv` holds 1,738
  comparison rows, but they are read-outs of the same 8 forecast series, not new forecasts.
- **One counting slip:** ANALYST_A.md and HOLDOUT.md section 10 say "11 of the 22 fixed formulas were worse than
  B0T". `a_overall.csv` gives **12** (C01, C07, C08, C09, C13-C20); 10 were better.
- **The t bar.** On the holdout only 3 finalists meet fresh data, so selection among 24 is already paid for by the
  split. Critical values with 25 weeks as the honest number of independent blocks (24 degrees of freedom,
  two-sided 5%, Bonferroni): 3 tests 2.57; 24 tests 3.45; 29 tests 3.53; 100 tests 4.02. The pre-registered 3.0
  sits below the 24-test value of 3.45, so the bar was slightly lenient on paper. It does not matter: the smallest
  robust t of any finalist against B0T is 6.1 (section 3).

## 3. Is the t inflated? (holdout, per-session series, T = 115, 25 calendar weeks)

**Pooling and overlap.** The t in HOLDOUT.md is computed on ONE number per session (mean over all five times and
all stocks), as registered. The five times inside a session are far from independent: the per-session gain at
09:50 and at 10:30 correlates 0.68 for C24 (0.51 C05, 0.46 C11), and the session mean is 1.6-1.9x more variable
than five independent times would make it. Had the 575 session-times been pooled as independent, C24's t would
have read 19.3 instead of 14.4. They were not. Dropping 10:30 altogether (four non-overlapping windows): C24
22.4% (gate t 8.9), C05 21.4% (7.2), C11 18.8% (6.3). Dropping 09:50: 22.4% (9.3) / 23.6% (8.4) / 21.1% (7.5).

**Day-to-day memory.** C24's daily gain is autocorrelated (lag 1: 0.41, lag 2: 0.28): about 36 effective days out of
115. So the plain day t of 14.4 is too high by roughly 1.5x. The gate used the lower Newey-West figure (9.3), which
is fair.

| comparison (QLIKE) | RI % | day t | NW 5 | NW 10 | NW 20 | week resample t (2,000 draws) | 2-week blocks | month blocks | 10-session moving block | t of 25 weekly means | weeks positive | 95% range of RI (week resample) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **C24 vs B0T** | 22.25 | 14.4 | 9.3 | 8.2 | 7.8 | **9.8** | 8.6 | 6.7 | 8.6 | 9.6 | 25 of 25 | 18.6 to 25.8 |
| **C05 vs B0T** | 19.90 | 8.9 | 7.1 | 7.1 | 7.7 | **7.0** | 7.4 | 7.3 | 7.2 | 6.9 | 23 of 25 | 15.0 to 24.2 |
| **C11 vs B0T** | 17.27 | 7.9 | 6.2 | 6.1 | 6.4 | **6.1** | 6.4 | 6.2 | 6.2 | 6.1 | 23 of 25 | 12.3 to 21.6 |
| B0T vs B0 (the clock) | 22.26 | 20.2 | 18.1 | 16.8 | 15.9 | 18.6 | 15.8 | 16.3 | 17.4 | 17.9 | 25 of 25 | 20.1 to 24.3 |
| C24 vs B2 (opening range) | 14.70 | 15.4 | 10.5 | 8.9 | 8.1 | 10.6 | 8.6 | 7.0 | 9.3 | 10.9 | 25 of 25 | 12.3 to 17.3 |
| C24 vs C05 | 2.93 | 1.2 | 1.3 | 1.5 | 2.0 | 1.2 | 1.6 | 2.5 | 1.4 | 1.3 | 19 of 25 | -2.0 to +7.2 |

- In none of the 2,000 week resamples did any finalist's gain over B0T fall below the 5% bar (lowest draw: C24
  16.3%, C05 10.5%, C11 7.8%).
- **By decision time, week resample t against B0T:** C24 8.1 / 9.1 / 5.3 / 10.6 / 5.3; C05 0.1 / 4.0 / 5.0 / 7.5 / 5.6;
  C11 -0.7 / 3.3 / 4.3 / 7.1 / 5.3 (09:50 ... 14:30). Same picture as HOLDOUT.md section 4.
- **Stocks as the cluster.** C24 is better than B0T for 96% of the 3,415 symbols (99% of the 2,737 with 200+ rows);
  C05 86%, C11 80%. The 10 best symbols carry 2.9% / 3.3% / 3.8% of the gain. Resampling stocks AND weeks together:
  t 10.0 / 6.9 / 6.0.
- **HAR vs Parkinson stays undecided** (week resample t 1.2; range -2.0% to +7.2%). HOLDOUT.md says so already.

**Verdict of this section: not inflated in any way that matters.** Quote "t about 7 to 10" for C24, not 14.

## 4. Calibration or information? What is left against "ATR14 x a time-of-day factor"

Skeptic baselines (post hoc, fitted on the same fitting rows as everything else, never candidates):

| id | what it knows |
|---|---|
| SKA | ATR14 x ONE factor per decision time, nothing else (slope fixed at 1): the literal "ATR14 x time-of-day factor" |
| SKB | ATR14 + the stock's own usual range for that hour over the last 20 sessions. Nothing about today |
| SKC | SKB + the 09:30-09:49 opening range. Today enters only through the open; nothing after 09:50 |
| SKD | ATR14 + ONE market-wide number for that day and time (how active all stocks are so far today, on average) |
| SKE | SKB + that market-wide number. Nothing stock-specific about today |

**Holdout, as fitted (set P), QLIKE; RI in %, gate t in brackets**

| series | QLIKE | C24 better by | C05 better by | C11 better by |
|---|---|---|---|---|
| B0 ATR14 x one constant | 0.6269 | 39.6 (15.2) | 37.7 (14.7) | 35.7 (14.0) |
| SKA ATR14 x time-of-day factor | 0.4925 | 23.0 | 20.7 | 18.1 |
| B0T (gate baseline) | 0.4874 | 22.2 (9.3) | 19.9 (7.1) | 17.3 (6.2) |
| SKB + own hour profile | 0.4576 | 17.2 (7.8) | 14.7 (4.8) | 11.9 (3.9) |
| SKD + one market number | 0.4551 | 16.7 | 14.2 | 11.4 |
| B2 + opening range | 0.4443 | 14.7 (10.5) | 12.1 (6.0) | 9.2 (4.7) |
| SKE own profile + market number | 0.4227 | 10.3 (10.0) | 7.6 (2.9) | 4.6 (1.8) |
| **SKC own profile + opening range** | **0.4264** | **11.1 (9.8)** | **8.4 (3.4)** | **5.4 (2.2)** |

- **The per-time slope adds nothing.** SKA to B0T is 1.0%. "ATR14 x a time-of-day factor" IS the gate baseline, so
  the gate was fair on that point.
- **Where the whole gain over the system's shape comes from** (B0 0.6269 down to C24 0.3790 = 0.248 QLIKE points):

| step | holdout 2026-07..12 | validation 2026-01..06 | 2025-09..12 (my split) |
|---|---|---|---|
| the clock (one factor per time) | 54% | 54% | 43% |
| per-time slope | 2% | 2% | 0% |
| the stock's own usual range for that hour | 12% | 12% | 10% |
| the opening range | 13% | 15% | 18% |
| **what HAR adds beyond all of that** | **19%** | **17%** | **28%** |

  So about four fifths of the improvement needs no range estimator and nothing after 09:50. HAR's own part is real
  (11.1% over SKC on the holdout, 9.3% on validation, 13.5% in 2025; gate t 9.8 / 8.6 / 6.1) but it is the smaller
  part.
- **Level drift.** Every forecast sat too high on the holdout, ATR14 the most (bias 0.82 against 0.90 for C24).
  QLIKE punishes that, so part of the 22.2% is "ATR14's level drifted more", not "HAR sorts better".

| re-centring of every series | C24 vs B0T | C05 vs B0T | C11 vs B0T | C24 vs SKC | C05 vs SKC | C11 vs SKC |
|---|---|---|---|---|---|---|
| none (as fitted) | 22.2 (9.3) | 19.9 (7.1) | 17.3 (6.2) | 11.1 (9.8) | 8.4 (3.4) | 5.4 (2.2) |
| scale from the previous 20 sessions (no look-ahead) | 19.1 (8.0) | 18.2 (5.6) | 15.3 (4.7) | 9.7 (9.1) | 8.7 (2.4) | 5.5 (1.5) |
| best scale per decision time (uses the outcomes: diagnostic) | 19.9 (7.9) | 17.7 (5.5) | 14.7 (4.6) | 9.6 (10.3) | 7.0 (2.4) | 3.6 (1.3) |
| best scale per session and time (diagnostic: only the sorting of stocks inside a day is left) | 21.6 (11.6) | 13.4 (6.3) | 9.7 (4.5) | **7.9 (14.7)** | **-1.8 (-2.8)** | **-6.1 (-9.7)** |

  - About 2.3 to 3.1 of C24's 22.2 points is level drift. With that removed, validation to holdout reads 20.8% ->
    19.9% for C24 (not 21.1% -> 22.2%), 16.5% -> 17.7% for C05, 13.5% -> 14.7% for C11. "It did not shrink" is fair;
    "the gaps widened" was the baseline drifting.
  - **Last row: once the day's overall level is known, the simple formulas sort stocks WORSE than "ATR14 + own hour
    + opening range".** Their edge over it is knowing how wide today is for everyone, which one market-wide number
    (SKD) also gives: that number alone is worth 6.6% over B0T. HAR still sorts better (7.9%, t 14.7).
- **By decision time against SKC (holdout, week resample t):** C24 2.4% (1.7) at 09:50, then 7.7% (6.6), 11.0%
  (6.0), 17.3% (10.4), 13.0% (6.5). C05: **-23.4%** (-10.3), -2.8% (-1.5), 14.2% (4.0), 17.1% (5.1), 21.9% (2.7).
  At 09:50 even HAR adds nothing clear over the harder baseline.

## 5. One regime? (RI vs B0T in %, gate t in brackets; C24 / C05 / C11)

| period (coefficients fitted before it) | sessions | C24 | C05 | C11 | C24 vs SKC |
|---|---|---|---|---|---|
| 2025-09-09..12-31, set W (2-year history bars) | 78 | 23.9 (8.7) | 22.5 (5.5) | 19.9 (5.1) | 13.5 (6.1) |
| 2026-01-09..06-30, set F (2-year history bars) | 118 | 21.1 (11.0) | 16.8 (6.7) | 13.9 (5.4) | 9.3 (8.6) |
| 2026-07-09..12-23, set P (holdout, both tiers) | 115 | 22.2 (9.3) | 19.9 (7.1) | 17.3 (6.2) | 11.1 (9.8) |

Same size in 2025 and in both halves of 2026. Holdout months (C24): 21.0, 30.4, 12.4, 16.8, 26.2, 26.2 (equal to
HOLDOUT.md). C05's monthly gate t is below 2 in September 2026 (1.9), March 2026 (1.2), April 2026 (1.98) and
September 2025 (1.7); C24's lowest month is 3.4.

**Wide or calm market days (holdout, sessions sorted by the SPY high-low range)**

| split | sessions | C24 | C05 | C11 |
|---|---|---|---|---|
| SPY range that day, calm third (0.30-0.68%) [known only after the close] | 39 | 26.5 (7.1) | 24.4 (6.0) | 21.5 (5.3) |
| middle third (0.68-1.01%) | 38 | 21.2 (5.7) | 13.7 (2.5) | 11.1 (2.1) |
| wide third (1.04-4.41%) | 38 | 18.6 (4.7) | 21.0 (4.1) | 18.6 (3.7) |
| SPY mean range of the previous 14 sessions, calm third [known before the open] | 39 | 16.2 (6.7) | 14.7 (3.4) | 11.9 (2.7) |
| middle third | 38 | 24.8 (6.2) | 22.4 (5.1) | 20.1 (4.5) |
| wide third | 38 | 25.6 (7.2) | 22.4 (5.1) | 19.7 (4.7) |
| SPY down days / up days | 60 / 55 | 21.9 (6.0) / 22.6 (9.3) | 19.9 (4.5) / 19.9 (6.0) | 17.1 (3.9) / 17.4 (5.3) |
| **the 10 widest SPY days** | 10 | 20.5 (2.4) | **11.6 (1.0)** | **8.7 (0.8)** |

The 10 widest SPY days in the other two periods: validation C24 10.0% (1.8), C05 3.6% (0.4), C11 -0.7% (-0.1);
2025 C24 10.5% (3.3), C05 2.7% (0.3), C11 3.1% (0.4). **On the handful of shock days the simple formulas have
nothing in all three periods, and HAR about half its usual gain.** Those are the days a stop matters most. Outside
them the result is one size in calm and wide markets, in up and down days: not one regime. The daily gain does not
track the SPY range (correlation -0.12 / -0.02 / -0.02).

## 6. Do the three scores agree? (holdout)

| | C24 vs B0T | C05 vs B0T | C11 vs B0T | C24 vs SKC | C05 vs SKC | C11 vs SKC |
|---|---|---|---|---|---|---|
| QLIKE, RI % (gate t) | 22.2 (9.3) | 19.9 (7.1) | 17.3 (6.2) | 11.1 (9.8) | 8.4 (3.4) | 5.4 (2.2) |
| MSE of log range, RI % (gate t) | 22.3 (8.7) | 18.2 (6.0) | 15.4 (5.2) | 9.7 (8.3) | 5.0 (2.9) | 1.7 (1.0) |
| Spearman difference (NW t; days better) | +0.036 (14.2; 100%) | +0.010 (2.9; 62%) | +0.001 (0.4; 44%) | +0.012 (12.7; 100%) | **-0.014 (-13.8; 9%)** | **-0.023 (-21.1; 4%)** |
| mean absolute log miss, lower by | 11.1% | 8.8% | 7.3% | 4.8% | 2.3% | 0.7% |
| rows where the candidate is the closer one | 56.8% | 53.6% | 52.9% | 54.3% | 50.5% | 49.9% |
| QLIKE RI with row losses capped at the 99th percentile | 22.5 | 20.1 | 17.7 | 11.2 | 8.4 | 5.8 |
| share of the gain from the worst 1% of rows | 8.9% | 10.0% | 8.0% | 9.2% | 11.6% | 6.0% |

- **C24: all three agree**, against both baselines, at every time and in every month.
- **C05 / C11: QLIKE and MSE agree against B0T; rank does not.** C11 sorts stocks no better than ATR14, C05 barely.
  Against the harder baseline both sort worse, and C11's MSE gain is not distinguishable from zero. At 09:50 both
  rank clearly worse than ATR14 (-0.035 / -0.044). HOLDOUT.md section 7 already says their gain is "in the level";
  section 4 above says what that level is: the day's overall width.
- **Not a tail effect.** Capping the worst rows changes nothing; the worst 1% of rows carry 8-10% of the gain.
- **What a "22% lower QLIKE" is in plain units:** an 11% smaller typical miss. QLIKE moves about twice as fast as
  the miss itself (implied log spread 0.494 -> 0.435; measured 0.455 -> 0.404).

## 7. Economic size in stop terms (holdout rows; descriptive, nothing simulated, no stop is proposed)

Read as: "if a distance were set as a constant x the forecast, how far off the coming hour's high-low range would
it be". Forecasts exactly as calibrated on the dev dates.

| forecast | typical miss (median, either side) | range between 0.75x and 1.33x of the forecast | range more than double or less than half |
|---|---|---|---|
| B0: ATR14 x one constant (the system's shape) | 45% | 39.5% | 20.3% |
| B0T: ATR14, per-time scale | 35% | 47.9% | 12.6% |
| SKC: ATR14 + own hour + opening range | 33% | 50.5% | 10.1% |
| C05 Parkinson | 32% | 51.5% | 9.4% |
| **C24 HAR** | **31%** | **52.6%** | **8.5%** |

With each series re-centred per decision time (spread only): typical miss 34.1% (B0T) / 31.9% (SKC) / 30.4% (C24);
within 25%: 39.3% / 41.3% / 43.0%; double-or-half: 11.9% / 9.7% / 8.3%.

- **The clock is the visible step**: 20.3% big misses down to 12.6%. Of the full drop from 20.3% to 8.5%, the clock
  is 65%, "own hour + opening range" another 21%, HAR's own part 14%.
- **HAR over time-scaled ATR14: visible, small.** 4 more cases in 100 land within 25%; 4 fewer in 100 are a big
  miss. Over the harder baseline: under 2 in 100 either way. That is cosmetic for a single stop.
- **By time of day, big misses B0 / B0T / SKC / C24:** 09:50 23.8 / 9.5 / 6.9 / 6.5%; 10:30 11.7 / 10.1 / 8.0 / 7.0%;
  11:30 14.8 / 12.9 / 11.1 / 9.6%; 13:00 25.9 / 15.0 / 12.1 / 9.6%; 14:30 25.4 / 15.3 / 12.2 / 9.9%. HAR's own part
  is largest after 13:00 (about 2.5 points over the harder baseline) and nil at 09:50.
- **For the one-sided move** (the larger of the up-move and the down-move from the decision price, which is closer
  to what a stop faces than the high-low range): big misses 18.7% (B0T) / 16.8% (SKC) / 15.5% (C24). Harder to
  forecast for everyone, and the gain is a little smaller.
- **How different would the number be?** The HAR distance differs from the time-scaled ATR14 distance by more than
  25% in 28% of cases and by more than 50% in 7%; from the one-constant ATR14 distance by more than 25% in 57%;
  from the harder baseline by more than 25% in only 11%.
- **The system's own 1R against the coming hour** (median next-hour range / (0.25 x ATR14)): 1.58 at 09:50, 1.20 at
  10:30, 0.91 at 11:30, 0.73 at 13:00, 0.75 at 14:30. Same shape as HOLDOUT.md section 9 and analyst C's Live table.

## 8. Does it carry to the names the system actually trades? (forecast scoring only; no trade R here)

Holdout rows on Live session bars (2026-10-06..12-23, 53 sessions) where a Live arena lot was opened in that
stock, scored at the FIRST decision time AFTER the lot's signal, so the row is picked by the past only: 19,572
rows. (Picking the decision time before the signal would select on what happens next; that version is in the csv,
labelled, and is not used.)

| | QLIKE B0T | C24 vs B0T | C05 vs B0T | C11 vs B0T | C24 vs SKC | C05 vs SKC | B0T vs B0 | C05 vs C24 |
|---|---|---|---|---|---|---|---|---|
| traded rows, RI % (gate t) | 0.503 | 24.8 (7.2) | 31.1 (8.0) | 29.6 (7.9) | 15.1 (6.9) | 22.1 (4.7) | 22.8 (8.5) | +8.3 (1.7) |
| all other Live-session-bar rows | 0.480 | 23.1 (6.8) | 20.4 (4.5) | 17.5 (3.9) | 10.5 (6.6) | 7.3 (2.9) | 22.3 (13.4) | -3.5 (-1.5) |

Big misses on the traded rows (re-centred): 16.0% (B0), 12.5% (B0T), 11.5% (SKC), 8.5% (C24), 7.1% (C05).

- **The result carries, and is larger, on traded names.** This is the best news in this review.
- **On traded names the simple Parkinson reading is at least as good as HAR** (+8.3%, t 1.7: not settled either
  way). The system trades stocks that have just moved, mostly after 10:30, which is where "the last 60 minutes"
  is strongest. So "HAR is best" holds for the whole universe, not for the traded subset.
- Rule changes inside this window (2026-10-29 latch, 11-12 LR8, 11-20 stop rounding, 11-30 ETF-STOP50, 12-02
  ARENA-U2, 12-03 HALT-SCALE) change WHICH lots exist, so which rows are picked; they do not touch a forecast.

## 9. Analyst C's Live cuts

**Checked and correct.**
- Every table and difference in ANALYST_C.md sections 2-3 reproduces exactly from `lots_measured.parquet`
  (terciles -0.090 / -0.145 / -0.196R; quintiles -0.056 ... -0.285R; all day t).
- **Labels are right.** Section 2 is headed ORACLE / NOT TRADABLE and uses the realised range. Section 3 is
  non-oracle: bars before the entry minute only. Its one soft spot is disclosed: the cut points are taken over
  all lots of the whole window.
- **Columns present:** lots, sessions, avg R after LR8 costs, raw R next to it, avg R w/o best day, avg R w/o top 2
  days, day-clustered t (t of the per-session mean). Best-day share is "n/a" because every bucket's total is
  negative: correct, not an omission.
- **Costs are in.** R after costs is at or below raw R on 100% of the 31,828 lots; mean cost 0.045R per lot.
- **Rule-change context** is given with a before / after split at 2026-12-02. Graveyard is separate.
- **No setup verdict, no filter, no sizing tilt** is drawn. Families appear only as a description of stop width.

**Challenged.**

1. **The non-oracle gap is a setup mix, not an hour effect.** The split is on (pre-entry range) / (the lot's own
   stop distance). A setup with a tight stop lands in the "active" third by construction: median stop 0.99% of
   price in the active third against 1.63% in the quiet third. Re-cut INSIDE each setup (Live, R after LR8 costs,
   active minus quiet third, per-session difference):

| cut | lots | all 57 sessions | before 2026-12-02 (40) | from 2026-12-02 (17) |
|---|---|---|---|---|
| analyst C, pooled | 31,530 | -0.059R, day t -1.9 | -0.098R, t -2.8 | +0.033R, t +0.5 |
| w/o the most extreme session / w/o the two | | -0.050R / -0.042R | -0.086R / -0.076R | |
| week resample (12 weeks) | | t -1.9, range -0.126 to 0.000R | t -2.7 | t +1.3 |
| **inside each setup** (204 setups with 30+ lots) | 30,388 | **-0.013R, t -0.5** | -0.026R, t -0.7 | +0.017R, t +0.4 |
| **inside each setup and time-of-day bucket** | 29,058 | **0.000R, t 0.0** | | |

   So ANALYST_C.md's "what can be kept" line ("the effect has the expected sign and is steady ... not noise so much
   as possibly absorbed by the ARENA rulebook") is not supported. The gap is which setups carry tight stops (already
   known: stopfloor_1127), and it faded after 2026-12-02 because the lot mix changed (the active third is 37% of
   lots before, 21% after). Nobody should read section 3 as "trades after an active hour do worse".
   The ORACLE gap does survive inside setups, weaker: -0.081R, day t -2.0 (pooled -0.111R, t -2.7).
2. **The read-out the pre-registration asked for was never run.** PREREG section 9 defines the follow-up flag on
   quintiles of rho = finalist forecast / the lot's stop distance. Analyst C (rightly, before stage 5) used other
   quantities, and HOLDOUT.md section 11 then cites "its own pre-registered test". Run now, with C24, set P
   (Live lots, R after LR8 costs; 29,462 of 31,828 arena lots have a forecast row; 53 sessions; descriptive only):

| rho fifth (forecast hour / 1R) | lots | stop-out | avg R | raw R | avg R w/o best day | w/o top 2 days | day t |
|---|---|---|---|---|---|---|---|
| Q1 low (< 0.86) | 5,893 | 12.8% | -0.076 | -0.055 | -0.083 | -0.091 | -2.8 |
| Q2 | 5,892 | 26.8% | -0.118 | -0.084 | -0.137 | -0.147 | -3.0 |
| Q3 | 5,892 | 35.9% | -0.153 | -0.112 | -0.160 | -0.165 | -4.7 |
| Q4 | 5,892 | 39.8% | -0.099 | -0.051 | -0.107 | -0.115 | -2.8 |
| Q5 high (> 1.69) | 5,893 | 53.3% | -0.238 | -0.154 | -0.257 | -0.270 | -5.5 |

   Best-day share: undefined (all totals negative). Stop-out rate: monotone. Top minus bottom fifth, per-session
   difference in avg R: all -0.130R (day t -3.4; w/o the two most extreme sessions -0.105R); before 2026-12-02
   -0.179R (t -3.9, 39 sessions); **from 2026-12-02 +0.007R (t 0.1, 14 sessions)**. The flag needs |t| >= 2 on both
   sides: **not met. No follow-up suggested** — the same conclusion analyst C reached, now on the registered
   quantity. Inside each setup: -0.109R (day t -3.1, week resample t -2.4) over the whole window, -0.132R (t -3.1)
   before and -0.046R (t -0.8) after; inside setup and decision time: -0.089R (t -2.2), +0.007R after. For the ratio
   of the two forecasts (HAR / time-scaled ATR14, which no entry fill can move): -0.083R (t -2.0) all, -0.084R
   (t -1.7) before, -0.079R (t -1.0) after. A sign that is steady and a size that is not established. It is a
   description: no filter, no tilt, no setup verdict follows (rule 26), and avg R is not even monotone across the
   fifths (Q4 is better than Q2 and Q3).
3. **The top-minus-bottom differences carried no one-big-day check.** Supplied above. No single session carries
   them (most extreme session: 18% of the pooled gap, 15% before 2026-12-02).
4. **Small wording points.** "No follow-up suggested" is followed by a suggestion to re-run in February 2027: fine
   as a re-run of the same script, but it is a follow-up. "The clock ... most likely to matter for trades" is a
   guess; nothing in the file tests it.
5. The ATR14 check was changed from the pre-registered form (|entry - stop| / 0.25) to |target - stop| / 2. The
   change is disclosed and sensible (the fill moves the entry); the builder's own exact match with the system's
   ATR code is the stronger evidence in any case.

## 10. Corrections to HOLDOUT.md (my numbers win)

| where | it says | should read |
|---|---|---|
| lines 1-3, section 11 | HAR 22.2% better than time-scaled ATR14 | True as registered. Add: 11.1% (t 9.8) over "ATR14 + the stock's own hour profile + opening range"; about four fifths of the whole gain over the system's shape needs no range estimator |
| line 1 | "Validation said 21.1%; the holdout says 22.2%. It did not shrink" | 2.3 to 3.1 points of the 22.2 are ATR14's level drifting on the holdout. Level-free: 20.8% -> 19.9%. No shrink worth the name, but no widening |
| section 1, C05 and C11 "PASS" | PASS | PASS by the registered bar (week resample t 7.0 / 6.1). Fragile beyond it: 8.4% (t 3.4, 2.4 re-centred) and 5.4% (t 2.2, 1.5 re-centred) over the harder baseline; they sort stocks worse than it; nothing on the 10 widest SPY days |
| section 3 | day t 14.44 for C24 | Overstated by day-to-day memory (lag-1 autocorrelation 0.41). Robust range 6.7 to 9.8. The gate figure 9.30 is fine |
| section 10 (and ANALYST_A.md) | 11 of the 22 fixed formulas worse than B0T | 12 of 22 |
| section 11 | analyst C ended in "no follow-up suggested" by its own pre-registered test | The registered quantity (rho) had not been computed. Computed here: flag not met, same conclusion |
| section 11 "worth keeping" | clock, today so far, HAR | Insert between 1 and 2: the stock's own hour profile and the opening range, 12.5% over B0T with no new estimator |
| section 3 note | HAR vs Parkinson not settled | Still not settled; on traded rows Parkinson is ahead by 8.3% (t 1.7) |

Nothing in sections 2, 4, 5, 6, 8 or 9 of HOLDOUT.md needed a correction.

## 11. What this means, and what can be kept

**The verdict stands: PASS, on C24.** It is not luck, not one regime, not a few stocks, not a tail, not the
overlap of the 09:50 and 10:30 windows, and not only calibration.

**What the headline should not be allowed to say.** "A new volatility estimator beats ATR14 by 22%." The accurate
sentence is: time-of-day alone fixes more than half of what is wrong with one-constant ATR14; the stock's own hour
profile and the opening range fix a further quarter; a realised-volatility blend adds a last fifth, worth about 2
fewer big misses in 100.

**Worth keeping, cheapest first (proposals for study only; nothing is applied).**
1. The clock (KQ-04's question): 22.3%, t about 16 to 19 however it is tested, no estimator.
2. The stock's own usual range for that hour + the opening range: another 12.5%, both already computed in the
   system's research. A clean candidate baseline for any follow-up.
3. "Today so far" for decisions after 10:30, where the traded names live: on traded rows the simple 60-minute
   Parkinson reading beats the harder baseline by 22% (t 4.7).
4. HAR where a forecast is needed at every time and for sorting stocks.

**If a follow-up is registered** (owner's call, under the PROT-27 change guard; sizing tilts and gates on proven
setups are on the ask-first list): its baseline should be SKC, not B0T, so the estimator has to earn its place
over what is nearly free; shock days should be a named split; and the Live read-out should be cut inside setups
from the start.

## 12. Configurations counter (skeptic 2)

| group | count |
|---|---|
| Pre-registered series re-fitted and re-scored (B0, B0T, B1b, B2, C05, C11, C24) | 7, on 3 coefficient sets (P holdout, F validation, W = my 2025 split) |
| Skeptic baselines, post hoc, not candidates (SKA-SKE) | 5, on the same 3 sets |
| Re-centring modes | 3 (previous-20-sessions scale; best scale per time; best scale per session and time) |
| Inference variants | 9 (NW 5 / 10 / 20; week, 2-week, month block resample; 10-session moving block; weekly means; stock and stock x week resample) |
| Subset reads | 7 (without 09:50; without 10:30; opening-range movers bottom 80% / top 20% / top 5%; Live-lot rows by 2 mappings) |
| Regime splits per period | 6 (month; half-year; SPY same-day thirds; SPY previous-14 thirds; 10 widest days; up / down days) |
| Analyst C re-cuts (Live) | 8 (terciles and quintiles reproduced; inside setup; inside setup x time; oracle inside setup; registered rho and forecast-ratio fifths, each pooled / inside setup / inside setup x time) |
| Holdout re-scored for a verdict | 0 (verification only; no finalist changed, no model picked) |
| Discarded | 1 table (Live-lot rows with the time-zone bug, section 0) |

## 13. Files

Run folder = `/home/user/MCF-research/research/kestrel/runs/2026-12-27-KQ-vol-forecast`. Nothing committed.

| file | what |
|---|---|
| `code/skeptic2.py` | stages `score` (own fit, 45 s), `analyze` (70 s), `analystc`. sha256 `c3443325...` |
| `results/sk2_levels.csv` | section 1 |
| `results/sk2_inference.csv`, `sk2_overlap.csv`, `sk2_by_tau.csv`, `sk2_symbol_cluster.csv` | section 3 |
| `results/sk2_calibration.csv`, `sk2_bias_by_tau.csv` | section 4 (3 periods x 4 re-centring modes x 12 series) |
| `results/sk2_regimes.csv` | section 5 |
| `results/sk2_loss_agreement.csv`, `sk2_loss_agreement_splits.csv` | section 6 |
| `results/sk2_economic.csv`, `sk2_economic_centred_per_time.csv`, `sk2_hour_range_in_R.csv` | section 7 |
| `results/sk2_movers_and_live_rows.csv` | section 8 (both mappings, by decision time) |
| `results/sk2_c_pk_terciles.csv`, `sk2_c_oracle_quintiles.csv`, `sk2_c_prereg_rho_quintiles.csv`, `sk2_c_prereg_rho_rel_quintiles.csv`, `sk2_c_summary.json` | section 9 |
| `results/sk2_summary.json`, `sk2_analyze_stdout.txt`, `sk2_analystc_stdout.txt` | counts, critical values, console output |

Scratch (not in git): `/home/user/kq01-scratch/sk2/` holds my coefficient files and `spy_qqq_daily.csv` (SPY / QQQ
daily bars 2025-04-01..2026-12-23, cut from 9 `1day` packs after the footer check; the packs are deleted). The
row-level forecast files (1.2 GB) were deleted after the run; `python3 code/skeptic2.py score` rebuilds them and is
needed before `analystc`. Scratch total back at 2.6 GB.
