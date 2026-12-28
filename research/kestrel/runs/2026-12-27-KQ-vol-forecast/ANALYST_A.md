Educational only — not financial advice

# KQ-01 ANALYST A — estimator horse race on dev dates (PREREG stage 2, non-regression series)

Written 2026-12-28. REPORT ONLY: no trade, no R, no simulator, no stop / size / setup change (PROT-27 untouched).
**Source of every number: 2-year history bars.** Fit = FIT sessions 2025-04-01..2025-12-31 (coefficient set F,
2,068,006 rows, 187 sessions). Scored on VALIDATION 2026-01-09..2026-06-30 (1,512,189 rows, 118 sessions; the 5
purge sessions 2026-01-02..01-08 left out). Rows = `elig == 1 & purge == 0`, the same rows for every series.
`panel_holdout.parquet` was not opened. Nothing committed.

**In plain words (5 lines).**
1. 11 of the 22 fixed formulas do WORSE than ATR14 once ATR14 gets its own scale per time of day. Every
   Rogers-Satchell version on 1-minute bars, every 1-minute Garman-Klass and the gap-included Yang-Zhang lose.
2. The 5-minute Parkinson and Garman-Klass versions win. Best: Parkinson on 5-minute bars over the last 60
   minutes (C05): error score 16.8% lower than time-scaled ATR14, better on 84% of the 118 days.
3. Most of the gain over the system's single constant is the clock, not the estimator: one-constant ATR14 ->
   time-scaled ATR14 is worth 21.1%; C05 adds 16.8% on top (34.4% in all).
4. The lift is weak at 09:50 (6%, not significant) and in March 2026 (6%); it is 13-23% from 10:30 on and
   similar in every liquidity third and price bucket. No single day carries it (best day 3.4% of the total).
5. Finalists frozen: C05 (Parkinson 5-min, 60 min) and C11 (Garman-Klass 5-min, 60 min). Validation only: the
   holdout decides. A better forecast is not a better stop.

Configurations scored by this analyst: **26** (4 baselines B0, B0T, B1a, B1b + 22 candidates C01-C22), one
calibration family, one run. Post-hoc additions: **0**. B2, C23, C24 (regressions) are analyst B's. Sensitivity
checks S1-S6 were not run here.

## 1. Failures first — all 26 series, worst to best (VALIDATION, mean of per-session QLIKE)

RI = relative improvement in QLIKE, positive = better. Gate t = the smaller of the day-clustered t and the
Newey-West (5 lags) t of the per-session loss difference against B0T, T = 118 sessions.

| rank | id | series | QLIKE | MSE log | Spearman | RI vs B0 % | RI vs B0T % | gate t vs B0T | days better than B0T |
|---|---|---|---|---|---|---|---|---|---|
| 26 | C13 | RS-1m-W30 | 0.8832 | 0.2796 | 0.698 | -47.9 | -87.4 | -26.4 | 0% |
| 25 | C16 | RS-5m-W30 | 0.7733 | 0.2087 | 0.770 | -29.5 | -64.0 | -4.3 | 10% |
| 24 | C14 | RS-1m-W60 | 0.6602 | 0.2528 | 0.723 | -10.5 | -40.1 | -18.0 | 4% |
| 23 | **B0** | ATR14, one constant (the system's shape) | 0.5973 | 0.2803 | 0.791 | — | -26.7 | -17.5 | 6% |
| 22 | B1a | same window yesterday | 0.5719 | 0.2650 | 0.713 | 4.3 | -21.3 | -12.8 | 8% |
| 21 | C15 | RS-1m-SO | 0.5681 | 0.2350 | 0.746 | 4.9 | -20.5 | -12.2 | 12% |
| 20 | C07 | GK-1m-W30 | 0.5618 | 0.2330 | 0.734 | 5.9 | -19.2 | -8.4 | 19% |
| 19 | C01 | PK-1m-W30 | 0.5325 | 0.2120 | 0.763 | 10.9 | -13.0 | -4.8 | 36% |
| 18 | C08 | GK-1m-W60 | 0.5075 | 0.2211 | 0.750 | 15.0 | -7.7 | -3.8 | 36% |
| 17 | C17 | RS-5m-W60 | 0.5049 | 0.1952 | 0.786 | 15.5 | -7.1 | -1.6 | 55% |
| 16 | C18 | RS-5m-SO | 0.4977 | 0.1945 | 0.788 | 16.7 | -5.6 | -1.3 | 56% |
| 15 | C20 | YZ-D20 (gap included) | 0.4933 | 0.2303 | 0.772 | 17.4 | -4.7 | -5.9 | 29% |
| 14 | C19 | YZ-D10 (gap included) | 0.4927 | 0.2290 | 0.766 | 17.5 | -4.5 | -6.2 | 25% |
| 13 | C09 | GK-1m-SO | 0.4833 | 0.2128 | 0.764 | 19.1 | -2.5 | -1.5 | 42% |
| 12 | **B0T** | ATR14, per-time scale (gate baseline) | 0.4714 | 0.2098 | 0.791 | 21.1 | — | — | — |
| 11 | C02 | PK-1m-W60 | 0.4681 | 0.2016 | 0.776 | 21.6 | 0.7 | 0.3 | 55% |
| 10 | C03 | PK-1m-SO | 0.4541 | 0.1973 | 0.785 | 24.0 | 3.7 | 1.5 | 59% |
| 9 | C22 | YZrth-D20 | 0.4535 | 0.2021 | 0.799 | 24.1 | 3.8 | 3.6 | 81% |
| 8 | C21 | YZrth-D10 | 0.4527 | 0.2011 | 0.795 | 24.2 | 4.0 | 4.6 | 77% |
| 7 | B1b | same window, trailing 20 sessions | 0.4503 | 0.2000 | 0.805 | 24.6 | 4.5 | 3.6 | 78% |
| 6 | C10 | GK-5m-W30 | 0.4223 | 0.1891 | 0.789 | 29.3 | 10.4 | 4.0 | 71% |
| 5 | C12 | GK-5m-SO | 0.4146 | 0.1847 | 0.799 | 30.6 | 12.1 | 5.6 | 81% |
| 4 | C04 | PK-5m-W30 | 0.4079 | 0.1833 | 0.796 | 31.7 | 13.5 | 5.2 | 81% |
| 3 | C11 | **GK-5m-W60** | 0.4060 | 0.1826 | 0.799 | 32.0 | 13.9 | 5.4 | 77% |
| 2 | C06 | PK-5m-SO | 0.4033 | 0.1792 | 0.806 | 32.5 | 14.4 | 6.8 | 85% |
| 1 | C05 | **PK-5m-W60** | 0.3921 | 0.1762 | 0.807 | 34.4 | 16.8 | 6.7 | 84% |

What failed, and why it looks that way (read from the fitted slopes in `a_coefs_F.csv`, not a new test):
- **Rogers-Satchell on 1-minute bars** (C13-C15): fitted slope 0.47-0.69 (0.47-0.58 for C13) against 0.77-0.90 for
  5-minute Parkinson (C05). 1.27% of validation rows sit on the x floor for C13 (the estimate is exactly zero when every bar
  closes at an extreme). The raw number is mostly noise at this bar size. RS-5m-W30 (C16) also fails: 6 bars.
- **1-minute bars in general**: every 1-minute version is worse than its 5-minute twin (PK W60: 0.468 vs 0.392;
  GK W60: 0.507 vs 0.406). 27% of 1-minute bars have high = low.
- **Short windows**: W30 is worse than W60 for every 1-minute estimator; at 5 minutes W60 > SO > W30.
- **Yang-Zhang with the overnight gap** (C19, C20) is worse than time-scaled ATR14 (-4.5%, -4.7%); the
  open-to-close part alone (C21, C22) is slightly better (+4.0%, +3.8%) and about equal to B1b.
- **Rank order barely moves.** Spearman: C05 0.807 vs ATR14 0.791 (+0.016, day t 7.2). ATR14 already sorts
  stocks by next-hour range nearly as well as the best formula; the candidates' gain is mostly in the LEVEL for
  that stock on that day. At 09:50 ATR14 ranks better than C05 (0.809 vs 0.791).
- Half of the gain over the literal B0 is the clock alone (B0 -> B0T 21.1%, gate t 17.3, 94% of days).

## 2. The two finalists against each baseline (VALIDATION, 118 sessions, 1,512,189 rows)

| | C05 PK-5m-W60 | C11 GK-5m-W60 |
|---|---|---|
| QLIKE | 0.3921 | 0.4060 |
| RI vs B0T | 16.8% | 13.9% |
| mean per-session loss difference vs B0T | 0.0793 | 0.0654 |
| day-clustered t / Newey-West t / gate t | 8.35 / 6.67 / 6.67 | 6.94 / 5.44 / 5.44 |
| days better than B0T | 83.9% | 77.1% |
| RI without best session / without top 2 | 16.5% / 16.2% | 13.6% / 13.3% |
| best-session share of the total difference | 3.4% | 3.5% |
| RI vs literal B0 ("includes the clock") | 34.4% (gate t 13.5) | 32.0% (gate t 12.6) |
| RI vs B1b (same window, 20 sessions) | 12.9% (gate t 4.8, 75% of days) | 9.8% (gate t 3.6, 69% of days) |
| MSE of log range: RI vs B0T | 16.0% (gate t 5.7) | 13.0% (gate t 4.6) |
| Spearman, difference vs B0T | +0.016 (day t 7.2) | +0.008 (day t 3.6) |
| bias mean(y_v / h), all times | 0.986 | 0.991 |
| rows with x on its floor | 0.000% | 0.0004% |

C05 against C11 directly: 3.4% lower QLIKE, gate t 9.9. C05 against C06 (PK-5m-SO, numerically second):
2.8%, gate t 2.1.

Against analyst B's regression series (their `results/b_levels.csv`, same rows; not scored by me): B2 opening
range + ATR 0.4230, C23 HAR 0.3726, C24 HAR+ATR 0.3721. So C05 beats B2 by 7.3% and is 5.4% worse than HAR:
the best fixed formula is NOT the lowest validation QLIKE overall. The four baselines I share with analyst B
agree to 6 decimals (B0, B0T, B1b) and 0.571886 vs 0.571898 for B1a.

## 3. Splits (RI vs B0T in %, gate t in brackets; VALIDATION)

**By decision time (118 sessions each; about 300k-304k rows each)**

| time | QLIKE B0 | QLIKE B0T | QLIKE B1b | QLIKE C05 | QLIKE C11 | C05 RI (t) | C11 RI (t) | Spearman B0T / C05 | bias B0T / C05 |
|---|---|---|---|---|---|---|---|---|---|
| 09:50 | 0.642 | 0.411 | 0.378 | 0.385 | 0.398 | 6.3 (1.9) | 3.3 (1.0) | 0.809 / 0.791 | 0.98 / 0.99 |
| 10:30 | 0.437 | 0.431 | 0.409 | 0.377 | 0.388 | 12.6 (4.6) | 10.0 (3.6) | 0.801 / 0.806 | 1.00 / 0.99 |
| 11:30 | 0.541 | 0.457 | 0.434 | 0.358 | 0.368 | 21.7 (6.3) | 19.4 (5.6) | 0.790 / 0.822 | 0.95 / 0.94 |
| 13:00 | 0.687 | 0.548 | 0.535 | 0.446 | 0.462 | 18.5 (4.0) | 15.6 (3.5) | 0.783 / 0.810 | 0.78 / 0.89 |
| 14:30 | 0.682 | 0.511 | 0.496 | 0.395 | 0.415 | 22.7 (5.0) | 18.8 (4.1) | 0.774 / 0.807 | 0.99 / 1.13 |

- Positive at 5 of 5 times for both finalists, but **09:50 is weak**: 6.3% with gate t 1.9, and B1b (0.378) is
  better than C05 (0.385) there. With only 20 minutes of bars the formula has 4 five-minute bars.
- **13:00 calibration drifts**: the FIT smearing factor at 13:00 is high for every series (B0T 2.15, C05 1.77,
  against 1.4-1.7 at other times), so validation bias is 0.78 (B0T) / 0.89 (C05): forecasts too high. It hits
  every series; I did not look for the FIT days behind it (S3, the April-2025 shock week, is the registered check).
- The literal B0 is 84% too low at 09:50 (bias 1.84) and almost 2x too high after 11:30 (0.64 / 0.53 / 0.53).

**By liquidity tercile** (cuts $37.12M / $137.33M of dv_med20, from FIT fitting rows; `results/a_cuts.json`)

| tercile | rows | QLIKE B0T | C05 | C11 | C05 RI (t) | C11 RI (t) |
|---|---|---|---|---|---|---|
| low | 467,600 | 0.507 | 0.427 | 0.450 | 15.7 (5.9) | 11.2 (4.0) |
| mid | 503,773 | 0.469 | 0.386 | 0.394 | 17.8 (6.5) | 16.0 (5.8) |
| high | 540,816 | 0.442 | 0.367 | 0.379 | 17.0 (6.3) | 14.3 (5.4) |

**By price bucket**

| p0 | rows | QLIKE B0T | C05 | C11 | C05 RI (t) | C11 RI (t) |
|---|---|---|---|---|---|---|
| [2, 10) | 143,415 | 0.486 | 0.411 | 0.428 | 15.5 (6.8) | 11.9 (5.0) |
| [10, 30) | 432,586 | 0.482 | 0.401 | 0.414 | 16.9 (6.8) | 14.2 (5.5) |
| [30, 100) | 578,350 | 0.477 | 0.392 | 0.405 | 17.7 (6.1) | 15.1 (5.2) |
| [100, inf) | 357,838 | 0.445 | 0.375 | 0.390 | 15.7 (5.1) | 12.3 (4.0) |

The lift is not an illiquid-name or low-price effect: it is the same size in every third and bucket.

**By month** (RI vs B0T %, gate t): C05 Jan 19.4 (5.6), Feb 26.4 (7.2), **Mar 5.7 (1.2)**, Apr 12.7 (2.0),
May 18.9 (2.7), Jun 18.0 (4.9). C11 Jan 17.1, Feb 23.7, Mar 2.3 (0.4), Apr 10.1, May 16.5, Jun 13.9. Positive in
6 of 6 months, but March 2026 is close to nothing and April is thin: the lift is not constant.

y floor binds on 0.025% of validation rows (0.003% at 09:50 to 0.044% at 14:30).

## 4. Finalists and the frozen script

Rule used: PREREG section 7, restricted to my 22 fixed-formula ids and the task's cap of 2.
- **C05 PK-5m-W60** — the lowest validation QLIKE of C01-C22 = the prereg's "best fixed-formula candidate"
  (pick 2 of the prereg, since HAR is lower overall).
- **C11 GK-5m-W60** — the next-best from a family not yet picked (GK); beats B0T on validation, as required.
  C06 (PK-5m-SO) is numerically second but is the same family as C05, so it is not picked.
- Not finalists: RS family best C18 and YZ family best C21 (C21 beats B0T by 4.0% but is not better than B1b).

`code/frozen_a.py` (sha256 `093e66459b2b470d95c17c833a1914a220462b729ec0a6bb547ea4b91e67f6f2`), finalists
hard-coded, no option that changes a forecast other than the coefficient set:
```
python3 code/frozen_a.py --dev /home/user/kq01-scratch/panel_dev.parquet --panel <panel.parquet> \
    --coef-set P --out <forecasts.parquet> [--coefs-out coefs.json]
```
It fits (a, b, s) per decision time on the dev file only (P = FIT + VALIDATION, 3,580,195 rows, 305 sessions;
F for check S5), reads NO target column of `--panel`, and writes per row `f_<id>`, `h_<id>`, `xfloor_<id>` for
B0, B0T, B1a, B1b, C05, C11 plus the keys, block, purge, elig. `analyst_a.py` imports the same functions, so the
validation numbers above and the frozen forecasts share one code path. Smoke test on the dev file: re-scoring
its coefficient-set-F output with separate loss code gave the same QLIKE to 6 decimals for all 6 series.
Coefficient set P as the script fits it: `results/a_coefs_P.json` (to be committed at stage 4 by whoever freezes).

## 5. What this does not show / open points for the skeptic

- Validation only, one period (Jan-Jun 2026, a wider-range period than FIT). The verdict is the holdout's.
- 22 candidates were compared and the best picked: the 16.8% carries selection. The top 6 are all 5-minute
  PK / GK and sit within 0.03 QLIKE of each other, so the family result is sturdier than the exact id.
- The gain is in level, little in rank (section 1). Whether a stop built on it does anything is not tested here.
- 09:50 and March 2026 are weak; the 13:00 scale drifted between FIT and VALIDATION for every series.
- Not checked here: S1-S6, the 50%-of-FIT refit (skeptic item 2), floor-row and winsorised re-scores (items 6,
  10), the Rogers-Satchell self-test miss (item 12; RS is not a finalist, so it does not touch these picks).

## 6. Files

- `code/analyst_a.py` (sha256 `c4d7fe3395b01841f569761c9f4e339e27026c48e5adbb82e939f2c6553aa740`), `code/frozen_a.py`.
- `results/a_overall.csv` (26 series: levels, RI / t / without-best / top-2 / share against B0 and B0T, MSE,
  Spearman, bias, x-floor share), `a_by_tau.csv`, `a_by_liq.csv`, `a_by_price.csv`, `a_by_month.csv`,
  `a_session_qlike.csv` (per-session mean QLIKE, 118 x 26), `a_coefs_F.csv` / `.json`, `a_coefs_P.json`,
  `a_cuts.json`, `a_meta.json` (row counts, dev file sha256 `781323a4...353bd`).
- Re-run: `python3 code/analyst_a.py --dev /home/user/kq01-scratch/panel_dev.parquet --out results` (35 s).
