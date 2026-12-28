Educational only — not financial advice

# KQ-01 ANALYST B — HAR-type models (C23 HAR, C24 HAR+ATR), stage 2 (dev only)

Written 2026-12-28. REPORT ONLY: no trade, no R, no simulator, no stop / size / config change. PROT-27 is not touched.
**Source of every number here: 2-year history bars** (`panel_dev.parquet`, sha256 `781323a4...353bd`).
Coefficient set F = FIT 2025-04-01..2025-12-31 (187 sessions, 2,068,006 eligible non-purge rows), scored on
VALIDATION 2026-01-09..2026-06-30 (118 sessions, 1,512,189 rows; the 5 purge sessions are out).
`panel_holdout.parquet` was never opened (the frozen script refuses it without `--stage5`; tested: it refused).
No Live figure appears here, so no rule-change note applies.

**In plain words (5 lines).**
1. The HAR blend (yesterday, last 5 days, last 20 days, today so far, plus the stock's own usual range for that hour)
   forecasts the next-60-minute range clearly better than ATR14 on Jan-Jun 2026: error score (QLIKE) 0.373 against
   0.471 for ATR14 with its own clock scale (B0T) = **20.9% better**, on 94% of sessions, gate t 10.8.
2. It holds at every decision time (18% to 22%), in every liquidity third (19% to 23%), every price bucket (19% to 23%)
   and every month (16% to 27%). No single day carries it (best session = 2.5% of the gain).
3. **Adding ATR14 to the blend adds nothing useful**: 0.13% (t 1.3, better on only 47% of sessions). Once the
   realised-vol terms are in, ATR14 has no information left. The reverse is large: HAR adds 21% over calibrated ATR14.
4. Where the weight sits: at 09:50 mostly the stock's own usual range for that hour (20-session) and yesterday; by
   13:00-14:30 mostly **today so far**. "Today so far" is the single most valuable input at every time.
5. This is validation only. The holdout decides, and even a holdout pass is a forecast result, not a stop result.

Against the system's literal shape B0 (one constant x ATR14 for all times) HAR is 37.6% better; 21.1 points of that
is the clock alone (B0 -> B0T), which any series gets. Against the opening-range baseline B2 HAR is 11.9% better,
but only 2.5% at 09:50 (gate t 2.7): at 09:50 the opening range already gives almost all of it.

## 1. What was scored (configurations)

| group | ids | count |
|---|---|---|
| Candidates scored on VALIDATION by this analyst | C23, C24 | 2 |
| Baselines scored (references) | B0, B0T, B1a, B1b, B2 | 5 |
| Pre-registered sensitivity checks run (validation part) | S1, S2, S3, S4, S6 | 5 (S5 is holdout-only) |
| Post-hoc additions | none | 0 |
| Holdout looks | none | 0 |

All ids are the pre-registered ones, exactly as PREREG section 6 (per-decision-time pooled OLS of ln y_range on the
logged inputs, smearing factor on the fitting rows, `rv_*` floored at (0.01 / p0)^2). One fit on FIT, no monthly
re-fit (the prereg fixes set F). The coefficient breakdown in section 4 is read off the ONE fitted model per time
(clustered t, standardised weight, drop-one R2 from the t-statistic): no extra model was fitted or scored.
Cross-check: my B0 / B0T / B1b levels and the tercile cut points equal analyst A's files to 6 digits
(`results/a_overall.csv`, `a_cuts.json`); the two codes are independent.

## 2. Levels on VALIDATION (failures first; session-equal-weighted means, 118 sessions)

| id | what | QLIKE (primary) | MSE log | Spearman | bias mean(y_v / h) |
|---|---|---|---|---|---|
| B0 | ATR14, one constant | 0.5973 | 0.2803 | 0.7914 | 0.929 |
| B1a | same window yesterday | 0.5719 | 0.2650 | 0.7126 | 1.041 |
| B0T | ATR14, per-time scale (gate baseline) | 0.4714 | 0.2098 | 0.7914 | 0.939 |
| B1b | same window, 20-session mean | 0.4503 | 0.2000 | 0.8055 | 0.949 |
| B2 | ATR14 + opening range | 0.4230 | 0.1871 | 0.8060 | 0.914 |
| **C23** | **HAR** | **0.3726** | 0.1653 | 0.8271 | 0.941 |
| **C24** | **HAR + ATR14** | **0.3721** | 0.1651 | 0.8276 | 0.936 |

For context (analyst A's table, same rows): the best fixed formula is C05 Parkinson 5-min W60 at 0.3921 (16.8% over
B0T). Both HAR models are below it.

## 3. Comparisons (per-session loss difference d = baseline - candidate; QLIKE; T = 118)

| candidate vs baseline | RI % | day t | NW5 t | gate t | RI % w/o best | RI % w/o top 2 | mean d w/o top 2 | best-session share | sessions better |
|---|---|---|---|---|---|---|---|---|---|
| C23 vs B0T | 20.95 | 13.62 | 10.82 | 10.82 | 20.66 | 20.46 | +0.0959 | 2.5% | 94.1% |
| C24 vs B0T | 21.05 | 14.00 | 11.03 | 11.03 | 20.76 | 20.54 | +0.0963 | 2.5% | 94.9% |
| **C24 vs C23 (what ATR adds to HAR)** | **0.13** | 1.31 | 1.34 | 1.31 | 0.09 | 0.05 | +0.0002 | 32.6% | 47.5% |
| C23 vs B0 (includes the clock) | 37.61 | 19.87 | 17.74 | 17.74 | 37.39 | 37.19 | +0.2206 | 1.9% | 94.9% |
| C24 vs B0 (includes the clock) | 37.70 | 20.18 | 17.93 | 17.93 | 37.47 | 37.26 | +0.2210 | 1.9% | 94.9% |
| B0T vs B0 (the clock alone) | 21.08 | 17.29 | 17.48 | 17.29 | 20.67 | 20.44 | +0.1206 | 3.5% | 94.1% |
| C23 vs B1b | 17.25 | 9.64 | 8.22 | 8.22 | 16.73 | 16.44 | +0.0735 | 4.3% | 92.4% |
| C23 vs B2 | 11.92 | 12.08 | 11.21 | 11.21 | 11.75 | 11.62 | +0.0490 | 2.3% | 94.9% |
| C24 vs B2 | 12.03 | 12.76 | 11.78 | 11.78 | 11.86 | 11.74 | +0.0494 | 2.4% | 95.8% |
| B2 vs B0T | 10.25 | 9.99 | 6.73 | 6.73 | 9.96 | 9.74 | +0.0457 | 3.9% | 87.3% |
| B1b vs B0T | 4.47 | 5.03 | 3.61 | 3.61 | 4.31 | 4.17 | +0.0196 | 4.5% | 78.0% |

Secondary losses agree: MSE log C23 21.2% / C24 21.3% better than B0T (gate t 10.4 / 10.5); Spearman +0.036 over B0T
(0.827 against 0.791; day t 21, NW t 11), +0.021 over B2. C24 over C23 on Spearman: +0.0004.

Read against the pre-registered bar (it applies to the HOLDOUT, shown here only as orientation): RI >= 5% yes; gate
t >= 3 yes; positive at 5 of 5 times yes; every liquidity third yes; w/o top 2 positive and best-session share < 50%
yes; below the literal B0 yes. Nothing is claimed until the holdout run.

### By decision time (QLIKE)

| time | B0 | B0T | B2 | C23 | C24 | C23 vs B0T RI % (gate t) | C24 vs B0T RI % (gate t) | C24 vs C23 RI % (t) | C23 vs B2 RI % (gate t) | sessions C23 beats B0T |
|---|---|---|---|---|---|---|---|---|---|---|
| 09:50 | 0.6423 | 0.4113 | 0.3297 | 0.3213 | 0.3210 | 21.9 (8.7) | 21.9 (8.9) | 0.09 (0.8) | 2.5 (2.7) | 95.8% |
| 10:30 | 0.4374 | 0.4308 | 0.3771 | 0.3394 | 0.3387 | 21.2 (10.1) | 21.4 (10.4) | 0.19 (0.7) | 10.0 (8.5) | 92.4% |
| 11:30 | 0.5406 | 0.4567 | 0.4084 | 0.3581 | 0.3572 | 21.6 (9.3) | 21.8 (9.7) | 0.26 (1.2) | 12.3 (9.6) | 93.2% |
| 13:00 | 0.6867 | 0.5476 | 0.5235 | 0.4466 | 0.4463 | 18.4 (4.3) | 18.5 (4.5) | 0.08 (0.3) | 14.7 (5.2) | 94.1% |
| 14:30 | 0.6817 | 0.5106 | 0.4765 | 0.3978 | 0.3975 | 22.1 (6.9) | 22.1 (7.0) | 0.06 (1.0) | 16.5 (8.1) | 92.4% |

The lift exists well beyond 09:50 (the pre-registered falsifier (b) does not hold on validation): the gain over the
opening-range baseline GROWS through the day as "today so far" fills in.
Bias mean(y_v / h) by time, C23: 0.968 / 0.968 / 0.934 / 0.861 / 0.974 (B0T: 0.979 / 0.996 / 0.946 / 0.779 / 0.994;
B0: 1.84 / 1.11 / 0.64 / 0.53 / 0.53). Every calibrated series over-forecasts the 13:00 window on validation (the FIT
period had a fatter 13:00 tail: smearing factor 1.69 there against about 1.45 elsewhere); HAR is the least affected.

### By liquidity third (dv_med20 cuts $37.12M / $137.33M, frozen from FIT rows: `results/b_cuts.json`)

| third | rows | B0T | C23 | C24 | C23 vs B0T RI % (gate t) | C24 vs B0T RI % (gate t) | C24 vs C23 RI % (t) | C23 vs B2 RI % |
|---|---|---|---|---|---|---|---|---|
| low | 467,600 | 0.507 | 0.389 | 0.389 | 23.2 (10.9) | 23.3 (11.1) | 0.12 (1.4) | 11.7 |
| mid | 503,773 | 0.469 | 0.373 | 0.373 | 20.4 (10.1) | 20.5 (10.3) | 0.18 (1.9) | 11.4 |
| high | 540,816 | 0.442 | 0.357 | 0.357 | 19.2 (8.9) | 19.2 (9.1) | 0.10 (0.7) | 12.6 |

Not an illiquid-names effect: the most liquid third still gains 19%.

### By price bucket (p0)

| bucket | rows | B0T | C23 | C24 | C23 vs B0T RI % (gate t) | C24 vs B0T RI % (gate t) | C24 vs C23 RI % (t) |
|---|---|---|---|---|---|---|---|
| $2-10 | 143,415 | 0.486 | 0.374 | 0.374 | 23.0 (11.8) | 22.9 (12.0) | -0.12 (-1.3) |
| $10-30 | 432,586 | 0.482 | 0.372 | 0.372 | 22.9 (11.6) | 22.9 (11.8) | 0.02 (0.2) |
| $30-100 | 578,350 | 0.477 | 0.380 | 0.379 | 20.3 (8.9) | 20.5 (9.2) | 0.30 (2.2) |
| $100+ | 357,838 | 0.445 | 0.361 | 0.361 | 18.7 (8.1) | 18.8 (8.2) | 0.09 (1.0) |

### By month (C23 vs B0T)

| month | sessions | B0T | C23 | RI % | day t | sessions better |
|---|---|---|---|---|---|---|
| 2026-01 | 15 | 0.486 | 0.377 | 22.6 | 12.7 | 100% |
| 2026-02 | 19 | 0.500 | 0.365 | 26.9 | 9.1 | 100% |
| 2026-03 | 22 | 0.394 | 0.330 | 16.2 | 4.9 | 90.9% |
| 2026-04 | 21 | 0.511 | 0.419 | 18.0 | 3.3 | 85.7% |
| 2026-05 | 20 | 0.463 | 0.345 | 25.5 | 7.2 | 95.0% |
| 2026-06 | 21 | 0.485 | 0.401 | 17.2 | 7.3 | 95.2% |

C24 vs C23 by month: 0.04% to 0.24%, day t 0.2 to 1.1, better on 40-55% of sessions in every month.

## 4. Coefficients in plain English (set F; full table `results/b_coefs.csv`)

The model is in logs, so a coefficient is "if this input is 1% higher, the forecast range is b% higher". The
realised-variance inputs are variances, so their effect in volatility units is 2 x the coefficient; that is what the
table shows. The rows add up to about 1 at every time: the model is a weighted blend of five readings of the same
thing.

**C23 HAR — weight of each horizon, in volatility units (t in brackets = session-clustered)**

| input | 09:50 | 10:30 | 11:30 | 13:00 | 14:30 |
|---|---|---|---|---|---|
| today so far (`rv_today`) | 0.22 (14) | 0.37 (14) | 0.46 (19) | 0.55 (15) | 0.58 (16) |
| yesterday (`rv_d`) | 0.33 (5.1) | 0.30 (8.2) | 0.23 (6.9) | 0.15 (3.1) | 0.17 (2.8) |
| last 5 sessions (`rv_w`) | 0.15 (3.0) | 0.13 (2.7) | 0.13 (2.5) | 0.34 (2.6) | 0.14 (2.3) |
| last 20 sessions, whole day (`rv_m`) | -0.28 (-5.6) | -0.24 (-4.1) | -0.14 (-2.0) | -0.36 (-3.5) | -0.25 (-5.0) |
| own usual range of THIS window, 20 sessions (`wr_mean20`) | 0.55 (9.0) | 0.41 (9.8) | 0.30 (5.4) | 0.33 (5.3) | 0.35 (5.9) |
| sum | 0.97 | 0.97 | 0.98 | 1.00 | 0.99 |
| fit R2 (B0T: 0.57 / 0.56 / 0.55 / 0.53 / 0.52) | 0.683 | 0.681 | 0.680 | 0.660 | 0.666 |

- **Today so far carries the most weight and it grows with the clock**: about a fifth at 09:50 (20 minutes of data),
  more than half from 13:00. Removing it would cost 3 to 6 points of R2 at every time; no other input costs more
  than 1.3 points. This is the information ATR14 cannot have.
- **Yesterday matters early, fades by the afternoon** (0.33 at 09:50, 0.15-0.17 after 13:00).
- **The 20-session level enters twice**: as the stock's usual range for this exact hour (positive, large) and as the
  whole-day 20-session variance (negative). The two are strongly correlated, so read them together: net 20-session
  weight is about 0.27 at 09:50 and about 0.0-0.16 later. The negative sign says: what matters is how wide THIS hour
  usually is for this stock, not how wide its whole day is. It is a contrast, not "more monthly vol = less range".
- **The 5-session term is the weakest** (t 2.3-3.0) except at 13:00.
- Smearing factors 1.46 / 1.45 / 1.44 / 1.69 / 1.55 (B0T: 1.71 / 1.70 / 1.67 / 2.15 / 1.84): HAR leaves a thinner
  right tail of misses than ATR14.

**C24 HAR+ATR — what ATR14 gets once the HAR terms are in**

| | 09:50 | 10:30 | 11:30 | 13:00 | 14:30 |
|---|---|---|---|---|---|
| ATR14 coefficient (t) | 0.09 (2.2) | 0.15 (3.6) | 0.13 (2.9) | 0.11 (2.9) | 0.02 (0.6) |
| ATR14 coefficient alone (B0T) | 0.89 | 0.89 | 0.89 | 0.93 | 0.89 |
| R2 gained by adding ATR14 | 0.0005 | 0.0012 | 0.0009 | 0.0007 | 0.00003 |

ATR14's weight drops from about 0.9 on its own to 0.02-0.15 inside the blend, taken from the two 20-session terms; the
other coefficients do not move. In-sample it is statistically visible at 10:30-13:00, but out of sample it is worth
0.13% of QLIKE and helps on fewer than half the sessions. **ATR14 is a noisier copy of what the 20-session terms
already say.**

Set P (FIT + VALIDATION, 305 sessions, 3,580,195 rows; `results/b_coefs_P.json`) gives the same picture: today-so-far
0.20 / 0.35 / 0.44 / 0.54 / 0.59 in volatility units, own-window 0.55 / 0.47 / 0.39 / 0.35 / 0.36, ATR14 in C24
0.04-0.13. The coefficients are stable when 118 sessions are added.

## 5. Pre-registered sensitivity checks (validation part; no gate)

| check | C23 vs B0T RI % (gate t) | C24 vs B0T RI % (gate t) | C24 vs C23 RI % (gate t) | note |
|---|---|---|---|---|
| main | 20.95 (10.8) | 21.05 (11.0) | 0.13 (1.3) | |
| S1 target y_env, own calibration | 21.00 (10.8) | 21.10 (11.1) | 0.13 (1.3) | |
| S2 rows with >= 80% of bars so far | 22.80 (10.9) | 22.85 (11.0) | 0.06 (0.5) | 80.6% of rows |
| S3 fit without 2025-04-03..04-11 | 21.71 (9.7) | 21.91 (9.9) | 0.25 (2.3) | 180 fit sessions |
| S4 fit without the 34 donor sessions | 21.10 (10.5) | 21.22 (10.6) | 0.15 (2.4) | 153 fit sessions |

S6, Spearman of the forecast against other targets (B0T / B2 / C23 / C24): y_env 0.792 / 0.806 / 0.828 / 0.828;
y_exc 0.730 / 0.743 / 0.763 / 0.763; next 120 min 0.796 / 0.809 / 0.830 / 0.830; to the close 0.796 / 0.808 / 0.829 /
0.829. The ranking gain carries to every target definition. Nothing depends on the shock week, the donor sessions or
thin-bar rows. Floors: y floor binds on 0.025% of scored rows; `rv_today` on its floor 0.007%; other `rv_*` 0%.

## 6. Finalists (by VALIDATION QLIKE, pre-registered ids only)

| pick | id | definition | validation QLIKE | vs B0T | why |
|---|---|---|---|---|---|
| 1 | **C24 HAR+ATR** | per-time OLS of ln y_range on ln rv_d, rv_w, rv_m, rv_today, wr_mean20, x_b0 | 0.37214 | 21.05%, gate t 11.0 | lowest QLIKE of my series (and below analyst A's best, C05 at 0.3921) |
| 2 | **C23 HAR** | the same without ATR14 | 0.37263 | 20.95%, gate t 10.8 | a statistical tie with pick 1 (difference t 1.3); the simpler model; uses no ATR14 at all |

Both are the HAR family, so under the prereg finalist rule (one per family) they fill ONE slot: C24 by the letter
(lowest QLIKE); C23 is the fallback. If only one goes to the holdout, the rule says C24; the honest reading is that
the ATR term is decoration.

## 7. Honest limits

- Validation only (one 6-month window, wider-range than FIT). The verdict is the ONE holdout run.
- C24 nests B0T, so its t against B0T is conservative; C23 does not nest it and still wins by the same margin.
- A third of static-filter rows are not eligible (thin names fail the bar-count rules); the result is for names
  that trade in most minutes. `panel_live_x` gets a HAR forecast on 72% of its rows (ATR baselines on 100%).
- The forecast still misses a lot: R2 0.66-0.68 in logs, QLIKE 0.37. It is better, not good.
- A better range forecast is not a better stop. Earlier work (explorer 2026-12-27-B-stop-size, stopfloor_1127)
  found wider stops catch no more move and tight stops lose to cost; nothing here contradicts that. Any use needs
  a new pre-registered study under the PROT-27 change guard.
- What is worth keeping whatever the holdout says: (a) the clock alone is worth 21% over the literal one-constant
  ATR14 (KQ-04's question); (b) "today so far" is the input with the information; (c) ATR14 can be dropped from a
  blend without loss.

## 8. Files

Run folder = `/home/user/MCF-research/research/kestrel/runs/2026-12-27-KQ-vol-forecast`. Nothing committed.

| file | what |
|---|---|
| `code/analyst_b.py` | this analysis (about 70 s). sha256 `3d698fdf...d781` |
| `code/frozen_b.py` | frozen fit + forecast script. sha256 `88ada7cc...f85a` |
| `results/b_levels.csv`, `b_by_tau_levels.csv` | levels, bias, Spearman |
| `results/b_compare.csv` | every pair x split (all / tau / tercile / price / month) x loss, with t, NW t, w/o best / top 2, shares |
| `results/b_coefs.csv`, `b_regressor_corr_fit.csv` | coefficients, clustered t, weights; regressor correlations (FIT) |
| `results/b_sens.csv`, `b_s6_spearman_targets.csv`, `b_coefs_F_sens.json` | S1-S4, S6 |
| `results/b_session_loss.csv` | per-session mean QLIKE / MSE log / Spearman, 7 series |
| `results/b_coefs_F.json`, `b_coefs_P.json`, `b_cuts.json`, `b_floor_shares.json` | coefficient sets, cut points, floor shares |

Frozen script use (set P is fitted from the dev file only; `predict` reads no target column):
```
python3 code/frozen_b.py fit     --dev /home/user/kq01-scratch/panel_dev.parquet --set P --out results/b_coefs_P.json
python3 code/frozen_b.py predict --panel <panel.parquet> --coefs results/b_coefs_P.json --out <forecasts.parquet> [--stage5]
```
Output: keys + `f_<id>` (range) and `h_<id>` (variance scale) for B0, B0T, B1a, B1b, B2, C23, C24. Checked: set F
from the script equals the analysis coefficients exactly and reproduces the validation QLIKE of section 2; it ran on
`panel_live_x`; it refused `panel_holdout.parquet` without `--stage5`.
