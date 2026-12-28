Educational only — not financial advice

# KQ-01 Volatility forecast accuracy — NOTES (run 2026-12-27-22 KQ, lane Q)

**In plain words (5 lines).**
1. **Asked:** at 09:50, 10:30, 11:30, 13:00 and 14:30, does any range-based estimate built from today's 1-minute bars
   forecast how far a stock travels (high minus low) in the NEXT 60 minutes better than ATR14, the 14-day average
   daily range behind 1R = 0.25 x ATR14? 24 candidate forecasts + 5 reference baselines, fitted on Apr 2025 - Jun 2026,
   the top 3 scored ONCE on 115 locked sessions (2026-07-09..12-23; 1,462,733 stock x time rows).
2. **Answer: yes. Verdict PASS** (pre-registered bar, still met after both skeptic passes). The best forecast, a blend
   of realised-volatility readings called HAR (C24), has an error score 22.25% lower than ATR14 with its own scale
   per time of day; better on 108 of 115 days, at 5 of 5 times, in 3 of 3 liquidity thirds, in both bar tiers; best
   day = 3.3% of the gain. The skeptics put the fair size at **19-21%** (18.9% when ATR14's level is kept fresh, t 9.3).
3. **Most of the gain needs no new estimator.** Against the system's actual shape (one constant x ATR14 at all
   times) HAR is 39.6% better, and of that: the clock 54%, the stock's own usual range for that hour 12%, the
   09:30-09:49 opening range 13%, HAR's own part 19% (= 11.1% over "ATR14 + own hour + opening range", t 9.8).
4. **The simple formulas are weaker than they look.** Parkinson (C05) 19.9% and Garman-Klass (C11) 17.3% pass by
   the letter, but give nothing at 09:50 and only 8.4% (t 3.4) / 5.4% (t 2.2) over the harder baseline. On
   validation 12 of the 22 fixed formulas were WORSE than time-scaled ATR14 (every 1-minute Rogers-Satchell and
   Garman-Klass, Yang-Zhang with the overnight gap).
5. **A better forecast is not a better stop.** The typical miss of a distance set from the forecast falls from 45%
   (today's shape) to 35% (clock) to 31% (HAR). On 31,828 Live lots (R after LR8 costs) the registered read-out
   gives no follow-up flag. PROT-27 is untouched, its change guard is NOT met, nothing is applied.

Words used: **QLIKE** = the main error score for a volatility forecast (lower is better; it punishes forecasts that
are too low more than too high). **RI** = how much lower the error is, in %. **Day-clustered t** = t of the
per-session difference (one number per day, so thousands of stocks on one day count once). **Gate t** = the smaller
of that t and a version that allows for good and bad days coming in runs (Newey-West, 5 lags). **B0** = ATR14 x one
constant for all times (the system's shape). **B0T** = ATR14 with its own scale per decision time (the baseline the
pass bar uses; the stricter one). **B2** = ATR14 + the opening range. **SKC** = the skeptic's harder "nothing new"
baseline: ATR14 + the stock's own usual range for that hour + the opening range.

REPORT ONLY. Forecast scoring on bars; no trade simulated, no simulator written; no stop, size, setup, exit, config
or rule changed or proposed for change.

---

## 1. Failures and weak points first

1. **12 of the 22 fixed formulas lose to time-scaled ATR14** on validation (C01, C07, C08, C09, C13-C20). 1-minute
   bars are too noisy (27% of 1-minute bars have high = low); every 1-minute version loses to its 5-minute twin.
   (ANALYST_A.md and HOLDOUT.md say 11; the count is 12, skeptic 2.)
2. **The headline size is overstated.** The frozen ATR14 scale ran stale in a quieter half-year (realised variance
   was 0.82 of its forecast, 0.62 at 13:00; one fit session, 2025-04-09, carries 13.3% of its 13:00 scale). With a
   fresh level for ATR14 the lead is 18.9% (gate t 9.29), without the April-2025 shock week 20.8%, with a
   best-possible level 19.9%. The 13:00 figure roughly halves: 29.1% -> 14.9%.
3. **"22% better than ATR14" is mostly not the estimator.** Over the harder baseline SKC, HAR adds 11.1% (t 9.8); at
   09:50 only 2.4% (t 1.7). In stop terms that is under 2 cases in 100 either way.
4. **Parkinson and Garman-Klass are fragile beyond the registered bar.** Nothing at 09:50 (C05 +0.4%, C11 -3.1%) and
   21-25% WORSE than "ATR14 + opening range" there; they sort stocks worse than SKC; nothing on the 10 widest SPY
   days (t 1.0 / 0.8); a third (C05) to almost half (C11) of their gain is the whole market's level that day, not
   which stock moves. Against a fresh-level B2, C11 is no longer clearly ahead (5.4%, t 1.7).
5. **The forecast is better, not good.** Half of all cases still land outside 0.73x-1.24x of the HAR forecast; the
   coming hour's range is more than double or less than half of it 8.5% of the time.
6. **The Live read-out shows no usable effect.** Registered flag not met (section 8). Analyst C's "trades after an
   active hour lose more" (-0.059R) is which setups carry tight stops: inside setups -0.013R (t -0.5).
7. **Process deviations** (none changes the verdict; all disclosed):
   - The skeptic passes ran AFTER the holdout (the pre-registration puts them before). They could verify, not block.
   - The finalists, coefficients and scorer were frozen by sha256 hash, not by commit, before the one holdout run
     (`results/holdout_meta.json`; file times 04:16-04:19Z frozen, 04:40-04:41Z the run).
   - Analyst C printed three rank correlations on Live lots (dates inside the holdout), then removed them; they
     are in no file and came after the finalists were frozen (file times).
   - Four finalists were handed over; the pre-registered rule allows one per family, so **C23 (HAR without ATR14)
     was NOT scored on the holdout**. "ATR14 adds nothing to HAR" (0.13%, t 1.3) is a validation statement only.
   - The builder's formula self-test missed its band by a hair for Rogers-Satchell (0.9399 vs 0.94; converges with
     finer steps). No finalist uses Rogers-Satchell.
   - Skeptic checklist items NOT done: item 2 (refit on a random half of the fit sessions) and item 12 (formula
     cross-check against the R package TTR documentation). Partial cover: both skeptics refitted from scratch with
     own code and matched; coefficients fitted to 2025-12-31 only score the same on the holdout (S5).
   - The two frozen scripts disagree on reference baseline B1a (one floors yesterday's range at a tick); no verdict
     line uses B1a.
8. **Survivorship label.** The 2-year history packs hold only 1-8 currently-inactive names per session (of
   4,300-5,200), far fewer than "delisted names included" implies. The Live session tier (53 sessions, that
   morning's real universe) gives the same answer (23.2% vs 21.5%), so the verdict does not rest on it.
9. **Scope.** The result is for names that trade in most minutes: 77% of the liquid universe is eligible, and a HAR
   forecast exists on 72% of Live-tier rows. Thin names gain less (HAR 17.5%, Parkinson 13.0%, Garman-Klass 7.1%).

---

## 2. Outside methods (title, site; full citations and checks in SOURCES.md)

| method | source |
|---|---|
| Parkinson range estimator | "The Extreme Value Method for Estimating the Variance of the Rate of Return", Parkinson 1980, Journal of Business (econpapers.repec.org) |
| Garman-Klass | "On the Estimation of Security Price Volatilities from Historical Data", Garman and Klass 1980, Journal of Business (econpapers.repec.org) |
| Rogers-Satchell | "Estimating Variance From High, Low and Closing Prices", Rogers and Satchell 1991, Annals of Applied Probability (projecteuclid.org) |
| Yang-Zhang | "Drift-Independent Volatility Estimation Based on High, Low, Open, and Close Prices", Yang and Zhang 2000, Journal of Business (econpapers.repec.org) |
| HAR blend (yesterday / 5 days / 20 days) | "A Simple Approximate Long-Memory Model of Realized Volatility", Corsi 2009, Journal of Financial Econometrics (econpapers.repec.org; ssrn.com) |
| time-of-day shape of volatility | "Intraday Periodicity and Volatility Persistence in Financial Markets", Andersen and Bollerslev 1997, Journal of Empirical Finance (kellogg.northwestern.edu; nber.org) |
| the error score (QLIKE) | "Volatility Forecast Comparison Using Imperfect Volatility Proxies", Patton 2011, Journal of Econometrics (scholars.duke.edu; ideas.repec.org) |
| the comparison test | "Comparing Predictive Accuracy", Diebold and Mariano 1995, Journal of Business & Economic Statistics (nber.org); small-sample fix Harvey, Leybourne, Newbold 1997 (ideas.repec.org) |
| ATR14-fraction stops in practice | "A Profitable Day Trading Strategy For The U.S. Equity Market", Zarattini, Barbon, Aziz 2024, Swiss Finance Institute paper 24-98 (ideas.repec.org) |
| time-of-day move forecast from past sessions | "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)", Zarattini, Aziz, Barbon 2024, SFI paper 24-97 (ideas.repec.org) |
| pooled intraday volatility forecasting | "Volatility Forecasting with Machine Learning and Intraday Commonality", Zhang, Zhang, Cucuringu, Qian 2022/23 (arxiv.org 2202.08962) |
| formula cross-reference | R package TTR, function `volatility` (search.r-project.org) |

The formulas were written from the standard forms, not read from the original papers (SOURCES.md says so per entry).
The ATR14 baseline is the system's own: `mcf/features.py atr` via `mcf/data/priors.py` (read-only).

---

## 3. Data

| block | sessions | rows scored | bar tier (source label) | use |
|---|---|---|---|---|
| warm-up 2025-03-03..03-31 | 21 | 0 | 2-year history bars | trailing features only |
| FIT 2025-04-01..12-31 | 187 full | 2,068,006 | 2-year history bars | fit (coefficient set F) |
| VALIDATION 2026-01-09..06-30 | 118 (+5 purged) | 1,512,189 | 2-year history bars | compare all 29 series, pick finalists |
| HOLDOUT 2026-07-09..10-05 | 62 | 786,252 | 2-year history bars | scored once |
| HOLDOUT 2026-10-06..12-23 | 53 | 676,481 | Live session bars | scored once (same run) |
| Live lots 2026-10-06..12-24 | 57 | 31,828 lots | Live (R after LR8 costs) | descriptive only |

- One row = stock x session x decision time. Feature bars end the minute before the decision; target bars start at
  the decision minute. Nothing before 09:50. Holdout coefficients (set P) = FIT + VALIDATION, 305 sessions,
  3,580,195 rows, fitted before the holdout file was opened.
- Universe per row: price >= $2, 20-day median dollar volume >= $5M, ATR14 >= 1% of price, a bar in at least half of
  the minutes so far, 15+ valid sessions of history. About 2,350 stocks per decision time (77% of the liquid list).
- 458 packs read, 528 million 1-minute bars, none missing. Removed as not full days: half-days 2025-07-03,
  2025-11-28, 2025-12-24, 2026-11-27, 2026-12-24 and the short packs 2026-12-02 (ends 12:02 ET), 2026-12-15 (ends
  10:43 ET). Purged, never fitted or scored: the first 5 sessions of validation and of the holdout.
- **Locked block 2024-11-01..2025-02-28: never read, never downloaded.** Earliest data touched: 2025-03-03 (daily
  packs for sessions before 2025-05-20 were not opened; a later "donor" pack supplied their daily bars).
- The 2026-10-06 tier break is a change of universe construction; every holdout number is shown for both tiers.
- No trade R appears in the forecast results, so no rule / config change applies to them. The Live section
  (section 8) straddles several rule changes, listed there.

---

## 4. Every configuration tried (count: 29 registered forecast series; about 142 read-outs in all)

**Validation, 2-year history bars, 118 sessions, 1,512,189 rows, coefficient set F. Worst first.** RI and gate t are
against B0T (time-scaled ATR14). Source files: `results/a_overall.csv`, `results/b_levels.csv`, `b_compare.csv`.

| rank | id | what | QLIKE | RI vs B0T % | gate t | note |
|---|---|---|---|---|---|---|
| 29 | C13 | Rogers-Satchell, 1-min bars, last 30 min | 0.8832 | -87.4 | -26.4 | worse |
| 28 | C16 | Rogers-Satchell, 5-min, last 30 min | 0.7733 | -64.0 | -4.3 | worse |
| 27 | C14 | Rogers-Satchell, 1-min, last 60 min | 0.6602 | -40.1 | -18.0 | worse |
| 26 | B0 | baseline: ATR14 x one constant (the system's shape) | 0.5973 | -26.7 | -17.5 | reference |
| 25 | B1a | baseline: same hour yesterday | 0.5719 | -21.3 | -12.8 | reference |
| 24 | C15 | Rogers-Satchell, 1-min, since the open | 0.5681 | -20.5 | -12.2 | worse |
| 23 | C07 | Garman-Klass, 1-min, last 30 min | 0.5618 | -19.2 | -8.4 | worse |
| 22 | C01 | Parkinson, 1-min, last 30 min | 0.5325 | -13.0 | -4.8 | worse |
| 21 | C08 | Garman-Klass, 1-min, last 60 min | 0.5075 | -7.7 | -3.8 | worse |
| 20 | C17 | Rogers-Satchell, 5-min, last 60 min | 0.5049 | -7.1 | -1.6 | worse |
| 19 | C18 | Rogers-Satchell, 5-min, since the open | 0.4977 | -5.6 | -1.3 | worse |
| 18 | C20 | Yang-Zhang, 20 daily bars, gap included | 0.4933 | -4.7 | -5.9 | worse |
| 17 | C19 | Yang-Zhang, 10 daily bars, gap included | 0.4927 | -4.5 | -6.2 | worse |
| 16 | C09 | Garman-Klass, 1-min, since the open | 0.4833 | -2.5 | -1.5 | worse |
| 15 | B0T | baseline: ATR14, own scale per time (the pass bar's baseline) | 0.4714 | — | — | reference |
| 14 | C02 | Parkinson, 1-min, last 60 min | 0.4681 | 0.7 | 0.3 | no lift |
| 13 | C03 | Parkinson, 1-min, since the open | 0.4541 | 3.7 | 1.5 | no lift |
| 12 | C22 | Yang-Zhang open-to-close part, 20 daily bars | 0.4535 | 3.8 | 3.6 | small |
| 11 | C21 | Yang-Zhang open-to-close part, 10 daily bars | 0.4527 | 4.0 | 4.6 | small |
| 10 | B1b | baseline: same hour, 20-session mean | 0.4503 | 4.5 | 3.6 | reference |
| 9 | B2 | baseline: ATR14 + opening range | 0.4230 | 10.3 | 6.7 | reference |
| 8 | C10 | Garman-Klass, 5-min, last 30 min | 0.4223 | 10.4 | 4.0 | |
| 7 | C12 | Garman-Klass, 5-min, since the open | 0.4146 | 12.1 | 5.6 | |
| 6 | C04 | Parkinson, 5-min, last 30 min | 0.4079 | 13.5 | 5.2 | |
| 5 | **C11** | Garman-Klass, 5-min, last 60 min | 0.4060 | 13.9 | 5.4 | **finalist 3** (best of a family not yet picked) |
| 4 | C06 | Parkinson, 5-min, since the open | 0.4033 | 14.4 | 6.8 | same family as C05, not picked |
| 3 | **C05** | Parkinson, 5-min, last 60 min | 0.3921 | 16.8 | 6.7 | **finalist 2** (best fixed formula) |
| 2 | C23 | HAR: yesterday, 5-session, 20-session and today-so-far realised variance + the stock's own 20-session range for that hour | 0.3726 | 20.95 | 10.8 | handed over, NOT scored on the holdout (same family as C24) |
| 1 | **C24** | HAR + ATR14 | 0.3721 | 21.05 | 11.0 | **finalist 1** (lowest validation error) |

Counts, everything included:

| group | count | status |
|---|---|---|
| Candidate forecasts (C01-C24) | 24 (the pre-registered cap) | all scored on validation |
| Reference baselines (B0, B0T, B1a, B1b, B2) | 5 | all scored on validation and holdout |
| Finalists scored on the holdout, one run | 3 (C24, C05, C11) | C23 handed over, not scored |
| Pre-registered sensitivity checks S1-S6 | 6 | no gate; none changed a sign |
| Holdout read-outs not in the pre-registration (ratio spread; tier cross-tabs) | 2 | descriptive |
| Live descriptive cuts, analyst C | 32 (29 reported + 3 removed, see failures) | descriptive, no gate |
| **POST-HOC**, skeptic 1 (no gate, never candidates) | 34: 4 level re-calibrations, 19 row / symbol filters, 11 loss-shape variants | verification only |
| **POST-HOC**, skeptic 2 (no gate, never candidates) | 39: 5 harder baselines SKA-SKE (each on 3 coefficient sets), 3 re-centring modes, 9 inference variants, 7 subset reads, 6 regime splits, 8 Live re-cuts (incl. the 2 registered rho read-outs), 1 discarded table | verification only |
| Post-hoc candidates added | 0 | |
| **Total read-outs** | **about 142** (29 forecast series + 113 checks and cuts) | the pass bar was applied to 3 |

Post-hoc skeptic baselines, validation / holdout QLIKE (2-year history bars / both tiers): SKA "ATR14 x one factor
per time" 0.4748 / 0.4925; SKB "+ own hour profile" 0.4440 / 0.4576; SKD "+ one market-wide number for the day and
time" 0.4512 / 0.4551; SKE "own hour + market number" 0.4221 / 0.4227; SKC "own hour + opening range" 0.4103 /
0.4264. They are baselines made harder after the fact, not candidates.

Multiple-testing bar: the registered gate was t >= 3.0 (24 candidates: sqrt(2 ln 24) = 2.52). The strictest reading
(Bonferroni for 24 tests with 24 degrees of freedom, from 25 weeks) is 3.45, and 4.02 for 100 tests. The smallest robust t of any finalist
against B0T is 6.1.

---

## 5. Holdout (scored once; coefficient set P; 115 sessions = 62 on 2-year history bars + 53 on Live session bars)

**Levels (QLIKE, lower is better):** B0 0.6269; B1a 0.5639; B0T 0.4874; B1b 0.4610; B2 0.4443; SKC 0.4264
(post-hoc); C11 0.4032; C05 0.3904; **C24 0.3790**. Same order as validation.

**Pass bar, against B0T (all six conditions; registered numbers):**

| | C24 HAR + ATR14 | C05 Parkinson 5-min / 60 min | C11 Garman-Klass 5-min / 60 min |
|---|---|---|---|
| QLIKE improvement vs time-scaled ATR14 (B0T) | **22.25%** | 19.90% | 17.27% |
| day-clustered t / Newey-West t / gate t | 14.44 / 9.30 / **9.30** | 8.93 / 7.08 / 7.08 | 7.91 / 6.17 / 6.17 |
| improvement w/o best session | 21.85% | 19.24% | 16.56% |
| improvement w/o top-2 sessions | 21.53% | 18.67% | 16.01% |
| best-session share of the gain | 3.3% (2026-11-05) | 5.3% (2026-09-16) | 6.0% (2026-09-16) |
| days better | 93.9% (108 of 115) | 85.2% | 83.5% |
| decision times with a gain (need 4 of 5) | 5 of 5 | 5 of 5 (09:50 only +0.4%) | 4 of 5 (09:50 negative) |
| liquidity thirds with a gain (need 3 of 3) | 3 of 3 | 3 of 3 | 3 of 3 |
| error below the system's shape B0 (0.6269) | 0.3790 yes | 0.3904 yes | 0.4032 yes |
| improvement vs B0 ("includes the clock"; not the verdict) | 39.55% (gate t 15.2) | 37.72% (14.7) | 35.68% (14.0) |
| **registered verdict** | **PASS** | PASS | PASS |
| post-hoc, skeptic 1: vs ATR14 with a fresh level (previous 20 sessions per time) | 18.91% (gate t 9.29) | 16.46% (5.23) | 13.72% (4.38) |
| same, w/o top-2 sessions / best-session share / days better | 18.16% / 4.1% / 96.5% | 14.29% / 11.3% / 81.7% | 11.43% / 13.4% / 76.5% |
| **after the skeptics** | **PASS, size 19-21%** | passes by the letter; fragile (section 6) | passes by the letter; fragile |

The clock alone (B0 -> B0T): 22.26%, gate t 18.1, better on 96.5% of days. HAR vs Parkinson directly: 2.9%, t 1.2
(not settled).

**By decision time (improvement vs B0T in %, gate t in brackets):**

| time | C24 | C05 | C11 | C24 vs a fresh-level ATR14 (skeptic 1) | C24 vs "ATR14 + opening range" (B2) |
|---|---|---|---|---|---|
| 09:50 | 21.3 (7.6) | **0.4 (0.1)** | **-3.1 (-1.1)** | 19.8 | 4.3 (3.2) |
| 10:30 | 21.6 (8.7) | 12.7 (3.9) | 10.0 (3.2) | 19.5 | 11.1 (9.5) |
| 11:30 | 18.6 (5.1) | 21.6 (4.9) | 18.8 (4.1) | 18.5 | 12.7 (6.6) |
| 13:00 | 29.1 (11.0) | 28.9 (8.3) | 26.8 (7.9) | **14.9** | 23.9 (12.0) |
| 14:30 | 19.5 (5.2) | 27.8 (4.7) | 25.4 (4.4) | 21.5 | 15.7 (6.0) |

**By liquidity third (20-day median dollar volume; cuts $37.12M / $137.33M frozen from the fit rows):**

| third | rows | C24 | C05 | C11 | C24 vs a fresh-level ATR14 |
|---|---|---|---|---|---|
| low | 453,621 | 22.5 (9.9) | 17.0 (6.2) | 13.0 (4.6) | 20.7 |
| mid | 505,954 | 22.2 (8.8) | 21.7 (6.9) | 20.4 (6.5) | 19.1 |
| high | 503,158 | 21.9 (8.5) | 20.8 (7.4) | 18.2 (6.8) | 16.8 |

**By bar tier:** 2-year history bars (62 sessions) C24 21.5% (gate t 6.4), C05 19.1% (5.4), C11 16.7% (4.7); Live
session bars (53 sessions) 23.2% (7.0), 20.9% (4.7), 18.0% (4.1). **By month:** C24 positive in 6 of 6 (12.4% in
2026-09 to 30.4% in 2026-08). **By price:** C24 21.7-22.7% in every bucket from $2-10 to $100+.

**Sensitivity (registered, no gate):** target including the decision price 22.26%; only rows with a bar in 80%+ of
minutes 23.48%; coefficients fitted to 2025-12-31 only and left alone 22.53%. Other error scores agree (log-range
squared error 22.3% lower; rank correlation with the realised range 0.826 vs 0.790, better on 115 of 115 days).

**In stop-sizing words (descriptive, nothing simulated):** if a distance were a constant x the forecast, the coming
hour's range is more than double or less than half of it in 20.3% of cases with the system's shape, 12.6% with
time-scaled ATR14, 10.1% with SKC, 8.5% with HAR. Typical miss 45% / 35% / 33% / 31%. Of the drop from 20.3% to
8.5%: clock 65%, own hour + opening range 21%, HAR 14%. Today's 0.25 x ATR14 is about 0.6 of the typical coming
hour's range at 09:50 and about 1.4 of it at 13:00 (median next-hour range / (0.25 x ATR14): 1.58 at 09:50, 1.20 at
10:30, 0.91 at 11:30, 0.73 at 13:00, 0.75 at 14:30).

---

## 6. What the skeptics changed (their numbers win)

**Confirmed, could not be broken.** Both re-fitted and re-scored with separate code and matched the holdout to 6
digits. Skeptic 1 rebuilt 720 random rows x 28 columns from re-downloaded raw packs with loops that can only see
past bars: 0 mismatches; a census of 98,869 rows and ATR14 on 20,619 stock-sessions: 0 mismatches. ATR14 is the
live definition (the session's own daily bar excluded), not a strawman. No holdout row entered any fit. Floor rows,
thin windows, stale names, capped losses, the top-50 symbols removed: HAR stays 17-27% ahead. 96% of 3,415 symbols
are forecast better; the top 10 symbols carry 2.9% of the gain.

**Changed:**

| HOLDOUT.md said | should read |
|---|---|
| HAR 22.2% better than time-scaled ATR14 | True as registered. Fair size **19-21%**: 18.9% (gate t 9.29, 111 of 115 days) against ATR14 with a level from the previous 20 sessions; 20.8% without the 2025-04-03..04-11 shock week in the fit; 19.9% with the best level per time. All six conditions still hold on the harder baseline |
| "validation 21.1% -> holdout 22.2%, it did not shrink" | 2.3-3.1 points are ATR14's level drifting on the holdout. Level-free: 20.8% -> 19.9%. No shrink worth the name, no widening either |
| 13:00: 29.1% | 14.9% (fresh level, t 9.4) or 25.8% (no shock week) |
| day t 14.4 | Quote 7 to 10: good and bad days come in runs (lag-1 correlation 0.41). Newey-West 9.3 (5 lags) / 8.2 (10) / 7.8 (20); resampling whole weeks 9.8; whole months 6.7; 25 of 25 weeks positive |
| the gain is the new estimator | Share of the gain over the system's shape: clock 54%, slope 2%, own hour profile 12%, opening range 13%, HAR 19%. HAR vs SKC: **11.1% (t 9.8)** holdout, 9.3% (8.6) validation, 13.5% (6.1) on 2025-09..12 |
| C05 / C11 PASS | Pass by the registered bar; fragile beyond it. Vs SKC: C05 8.4% (t 3.4; 2.4 once levels are re-centred), C11 5.4% (t 2.2; 1.3-1.5). Sorting stocks only: C05 -1.8%, C11 -6.1% vs SKC (HAR +7.9%, t 14.7). 10 widest SPY days: C05 t 1.0, C11 t 0.8, HAR 20.5% (t 2.4). "Every finalist beats ATR14 + opening range" holds firmly only for HAR (fresh-level B2: C24 11.1% t 8.3, C05 8.4% t 2.7, C11 5.4% t 1.7) |
| 11 of 22 fixed formulas worse than B0T | 12 of 22 |
| analyst C's pre-registered test ended in "no follow-up" | The registered quantity had not been computed. Skeptic 2 ran it: flag not met, same conclusion (section 8) |
| analyst C: the active-hour gap "is possibly absorbed by the ARENA rulebook" | Not supported: it is a setup mix (tight-stop setups land in the "active" third by construction) |

**Added by the skeptics (post-hoc reads, no gate):**
- **Not one regime.** HAR vs B0T: 23.9% (t 8.7) on 2025-09..12 (own walk-forward split, 78 sessions, 2-year history
  bars), 21.1% (11.0) validation, 22.2% (9.3) holdout; similar in calm and wide markets, on up and down days.
- **HAR's gain is stock-specific**: 21.6% (t 11.6) with every series re-centred per session and time. For
  Parkinson / Garman-Klass 13.4% / 9.7% survive that.
- **It carries to the names the system trades, and is larger there.** Rows where a Live arena lot was opened,
  scored at the first decision time AFTER the signal (19,572 rows, 53 sessions, Live session bars; forecast
  scoring only, no trade R): HAR 24.8% (t 7.2), Parkinson 31.1% (8.0), Garman-Klass 29.6% (7.9) vs B0T; HAR 15.1%
  (6.9) and Parkinson 22.1% (4.7) vs SKC. On traded rows Parkinson is ahead of HAR by 8.3% (t 1.7: not settled).
- **Size in plain terms:** a 22% lower QLIKE is about an 11% smaller typical miss.

---

## 7. What is firm

1. One constant x ATR14 misprices the clock: the typical next-hour range is 0.40 x ATR14 at 09:50, 0.30 at 10:30,
   0.23 at 11:30, 0.18 at 13:00, 0.19 at 14:30. One scale per time of day removes 22.3% of the error (gate t 18.1;
   t 16-19 however tested). Live lots show the same shape: median next-hour range 1.26 x the lot's 1R at
   09:50-10:29, 0.77 x at 13:00-14:29.
2. The stock's own usual range for that hour and the opening range add another 12.5% over time-scaled ATR14.
3. A realised-volatility blend adds a further 11.1% (t 9.8) and is the only forecast that works at every time and
   also sorts stocks better. "Today so far" is the input that carries it (about a fifth of the weight at 09:50,
   more than half from 13:00).
4. Bar size matters more than the formula: 5-minute bars over 60 minutes beat every 1-minute version; Parkinson >=
   Garman-Klass > Rogers-Satchell at this horizon.
5. Coefficients are stable: fitted in 2025 and left alone 6-12 months they score the same. The LEVEL is not: a
   fitted scale goes stale (a level from the previous 20 sessions took ATR14's error from 0.4874 to 0.4683 and left
   HAR's unchanged at 0.379), and the April-2025 shock week distorts a fitted scale (13% of the 13:00 scale from
   one session).

---

## 8. Live descriptive section (no gate, no filter, no sizing tilt, no setup verdict)

**Source: Live.** Closed lots of run kind paper on the 9 non-Graveyard account branches, pooled as one arena (no
account leads), 2026-10-06..12-24: 31,828 lots over 57 sessions (24 cross-account duplicates dropped). R = R after
LR8 costs (`mcf.costs.with_cost_r`); mean cost 0.045R per lot; R after costs is at or below raw R on 100% of lots.
Bars: Live session bars. Graveyard is kept separate.

**Rule / config changes inside this window** (research/ledger.jsonl effective dates; every pooled figure mixes
them): 2026-10-23 ST-A; 10-29 -2R per-setup latch; 10-30 cost filter 0.15R (testing); 11-12 LR8 costs, LR1, LR3;
11-17 half-size testing lots; 11-20 stop-price rounding; 11-23 burst brake; 11-30 ETF-STOP50; **12-02 ARENA-U2**
(one rulebook, -2R per-setup stop everywhere, sizing 0.125%); 12-03 HALT-SCALE. Pool avg R per lot: -0.172 before
2026-12-02 (40 sessions), -0.027 from it (17 sessions). Every table is split at 2026-12-02.

**How wide is the next hour against the stop?** Median 0.93 x the lot's 1R (middle half 0.64-1.36R; 30,606 lots
with a full window, 56 sessions). By entry time: 1.26R at 09:50-10:29, 0.96R at 10:30-11:29, 0.83R at 11:30-12:59,
0.77R at 13:00-14:29. Price, liquidity and side barely move it (0.90-0.98R).

**(a) ORACLE split: NOT TRADABLE, uses the future.** Fifths of the REALISED next-hour range / 1R:

| realised next hour | lots | sessions | stop-out | avg R | avg R w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| Q1 narrow (< 0.58) | 6,124 | 56 | 9.5% | -0.056 | -0.064 | -0.069 | n/a (total < 0) | -3.7 |
| Q2 | 6,119 | 56 | 21.5% | -0.087 | -0.092 | -0.098 | n/a | -4.5 |
| Q3 | 6,121 | 56 | 31.3% | -0.105 | -0.115 | -0.126 | n/a | -4.0 |
| Q4 | 6,121 | 56 | 47.3% | -0.187 | -0.196 | -0.202 | n/a | -4.1 |
| Q5 wide (> 1.51) | 6,121 | 56 | 59.6% | -0.285 | -0.297 | -0.305 | n/a | -4.3 |

Widest minus narrowest: -0.111R (day t -2.7); before 2026-12-02 -0.165R (t -3.9); from it +0.023R (t +0.3). Inside
setups -0.081R (t -2.0). The stop-out pattern is mostly mechanical (a stop needs a 1R move). Every fifth is
negative: even perfect knowledge of the range sorts losses by size, it does not find winners.

**(b) NON-oracle, registered read-out (known before entry):** fifths of rho = HAR forecast of the next hour / the
lot's stop distance, forecast taken at the latest decision time before the signal. 29,462 of 31,828 lots have a
forecast row; 53 sessions (skeptic 2; `results/sk2_c_prereg_rho_quintiles.csv`):

| rho fifth | lots | stop-out | avg R | raw R | avg R w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| Q1 low (< 0.86) | 5,893 | 12.8% | -0.076 | -0.055 | -0.083 | -0.091 | n/a (total < 0) | -2.8 |
| Q2 | 5,892 | 26.8% | -0.118 | -0.084 | -0.137 | -0.147 | n/a | -3.0 |
| Q3 | 5,892 | 35.9% | -0.153 | -0.112 | -0.160 | -0.165 | n/a | -4.7 |
| Q4 | 5,892 | 39.8% | -0.099 | -0.051 | -0.107 | -0.115 | n/a | -2.8 |
| Q5 high (> 1.69) | 5,893 | 53.3% | -0.238 | -0.154 | -0.257 | -0.270 | n/a | -5.5 |

Top minus bottom fifth: -0.130R (day t -3.4; w/o the two most extreme sessions -0.105R; the most extreme session is
18% of the gap). Before 2026-12-02: -0.179R (t -3.9, 39 sessions). **From 2026-12-02: +0.007R (t 0.1, 14
sessions).** Inside setups: -0.109R (t -3.1) whole window, -0.046R (t -0.8) after 12-02. Avg R is not monotone (Q4
beats Q2 and Q3). **Registered flag (stop-outs monotone AND |day t| >= 2 on both sides of 2026-12-02): NOT met ->
no follow-up suggested.**

**(c) NON-oracle, analyst C's substitute (nothing fitted):** thirds of the pre-entry 60-minute Parkinson range / 1R:

| third | lots | sessions | stop-out | avg R | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| T1 quiet (< 0.83) | 10,510 | 57 | 17.1% | -0.090 | -0.099 | -0.105 | n/a (total < 0) | -4.8 |
| T2 | 10,510 | 57 | 35.2% | -0.145 | -0.153 | -0.159 | n/a | -4.3 |
| T3 active (> 1.43) | 10,510 | 57 | 48.0% | -0.196 | -0.208 | -0.215 | n/a | -5.2 |

Active minus quiet: -0.059R (day t -1.9); before 2026-12-02 -0.098R (t -2.8); from it +0.033R (t +0.5).
**Skeptic 2: this is a setup mix.** Inside each setup (204 setups with 30+ lots, 30,388 lots): -0.013R (t -0.5);
inside setup and time bucket: 0.000R (t 0.0). The active third's median stop is 0.99% of price against 1.63% in
the quiet third, and it is 37% of lots before 12-02 against 21% after. Nobody should read this as "trades after an
active hour do worse". Graveyard, separate, same shape: -0.089 / -0.112 / -0.203R.

**ATR14 check (skeptic item 11): passes.** `|target - stop| / 2` equals 0.25 x ATR14 within 3% on 99.9% of 3,142
t1s1 lots. The booked 1R of a lot differs from 0.25 x ATR14 by the entry slip (risk / ATR14: 5% / median / 95% =
0.17 / 0.26 / 0.51).

---

## 9. What can be kept, and the next step (proposals only: PROPOSALS.md)

Good news first: this is one of the few MCF studies where a pre-registered idea passed a locked holdout cleanly, in
both bar tiers, in every month, and larger on the names we trade. Size IS forecastable, an hour ahead, all day.

1. **The clock is nearly free.** One number per time of day is worth 22% and needs no estimator. It is the natural
   first input for KQ-04 (time-of-day normalisation), which is already open.
2. **"ATR14 + own hour profile + opening range" (SKC)** is a second nearly-free step (another 12.5%) and the right
   baseline for anything that follows.
3. **HAR is a ready, frozen, tested "how far will this stock travel in the next hour" forecast** (code
   `code/frozen_b.py`, coefficients `results/b_coefs_P.json`). Its best use is probably not a stop but the
   north-star question "who moves": it sorts stocks better than ATR14 at every time of day, which is the input the
   who-moves ranker (KM-08) and the afternoon-movers study (KH-05) need.
4. **For traded names after 10:30 the simple 60-minute Parkinson reading may be enough** (31.1% vs B0T on traded
   rows; ahead of HAR by 8.3%, t 1.7). Worth one frozen forward re-score, no new configuration.
5. **A method lesson:** a pooled Live cut by "x / stop distance" can be a setup mix. Cut inside setups from the
   start.

What it does NOT license: any change to stops, 1R, exits or sizing. The Live read-out found no effect after
2026-12-02; earlier work found wider stops catch no more move (explorer 2026-12-27-B-stop-size) and tight stops
lose mainly to cost (stopfloor_1127). PROT-27's change guard ("Beat t1s1 on the same signals, per setup, costs in,
>= 15 Testing sessions") is not met by this run and is not claimed.

Honest limits for the next reader: the Jul-Dec 2026 holdout is now spent for this family of forecasts (new work
needs sessions from 2026-12-28 on); the Live window after ARENA is only 14-17 sessions; the forecast covers names
that trade in most minutes.

---

## 10. Files

| file | what |
|---|---|
| `PREREG.md`, `SOURCES.md` | pre-registration (committed 3509fba8 before any score) and outside sources |
| `BUILD.md`, `build/` | panel build, session list, look-ahead check, formula self-test |
| `ANALYST_A.md`, `ANALYST_B.md`, `ANALYST_C.md` | validation of the 22 fixed formulas; HAR models; Live descriptive |
| `HOLDOUT.md` | the one holdout run (read with section 6 above: the skeptics' numbers win) |
| `SKEPTIC_1.md`, `SKEPTIC_2.md` | data / look-ahead review; statistics / meaning review |
| `PROPOSALS.md` | proposals only, nothing applied |
| `code/` | `build_panel.py`, `check_lookahead.py`, `analyst_a/b/c.py`, `frozen_a.py`, `frozen_b.py`, `holdout.py`, `skeptic1.py`, `skeptic2.py` |
| `results/` | `a_*` and `b_*` (validation), `holdout_*` (holdout), `c_*` (Live), `skeptic1_*`, `sk2_*` (skeptics) |

The panels (1.3 GB) and raw packs were scratch and are deleted; `code/build_panel.py` rebuilds them from the public
bar packs in about 8 minutes (it refuses any pack inside the locked block).
