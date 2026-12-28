Educational only — not financial advice

# KQ-01 SKEPTIC 1 — data and look-ahead (tries to break HOLDOUT.md)

Written 2026-12-28, AFTER the holdout was scored. REPORT ONLY: forecast scoring on bars. No trade, no R, no
simulator, no stop / size / setup / config change. PROT-27 is not touched. Nothing committed.
The holdout file was read here only to VERIFY the scored result. No model was picked, no candidate added, C23
(handed over, never scored on the holdout) was not scored.
**Sources.** Raw 1-minute and daily packs re-downloaded for this review: **2-year history bars** (4 of the 6 chosen
sessions and their trailing windows) and **Live session bars** (2 sessions, windows 2026-10-29..2026-12-16). Panel numbers: the same panels the
holdout used (`panel_dev`, `panel_holdout`; the holdout = 62 sessions of 2-year history bars + 53 sessions of Live
session bars, both shown). No Live trade figure appears, so no rule / config change applies to any number here.
Own code throughout (`code/skeptic1.py` imports nothing from the builder, the frozen scripts or the scorer).

**In plain words (5 lines).**
1. **The verdict stands: PASS.** I could not break it. My own code, fitted from scratch on the dev file, reproduces
   the headline to 4 digits: HAR blend (C24) 22.25% better than time-scaled ATR14, gate t 9.30; C05 19.90% (7.08);
   C11 17.27% (6.17); the clock alone 22.26% (18.09).
2. **No look-ahead found.** 720 random rows over 6 sessions (2 dev, 4 holdout) were rebuilt from re-downloaded raw
   packs with plain loops that can only see bars before the decision minute: 0 mismatches in 28 columns. On every
   panel row of those 6 sessions (98,869 rows) the decision price, target and bar counts match, and ATR14 matches
   for all 20,619 symbols. The ATR14 baseline is the live definition, not a strawman.
3. **The size is a little overstated.** The frozen ATR14 scale ran stale in a quieter half-year (realised variance
   was 0.82 of its forecast; one shock hour, 2025-04-09 13:00, carries 13% of its 13:00 scale). Give ATR14 a fresh level
   (trailing 20 sessions) and HAR's lead is **18.9%** (gate t 9.3), not 22.25%. Fair range: **19-21%**. The 29.1% at
   13:00 becomes 14.9%.
4. **The two simple formulas are weaker than the report reads.** A third to almost half of their gain is "how busy
   the whole market is today", not which stock moves. Against "ATR14 + opening range" with a fresh level, C05 is
   8.4% (t 2.7) and C11 5.4% (t 1.7): C11 no longer clearly beats it. HAR still does (11.1%, t 8.3).
5. Dirty rows do not drive it: without floor rows, thin target windows, stale names, with capped losses, by
   symbol, by ATR% fifth, the gain stays 17-27% for HAR. It is larger in clean liquid names, not smaller.

---

## 0. What was checked, and the result of each

| # | check | result |
|---|---|---|
| 1 | Target and ingredients rebuilt from raw packs (6 sessions, 720 rows, 28 columns) | **0 mismatches**; largest relative difference 7.1e-8 (float32 storage) |
| 2 | Census on every panel row of the 6 sessions (decision price, target, bar counts, ATR14) | **0 mismatches** in 98,869 rows / 20,619 symbol-sessions |
| 3 | Any feature using bars at or after the decision minute | none: my feature code is handed only bars with m <= m_t - 1 and equals the panel |
| 4 | Target window overlapping features | none: target = bars m_t..m_t+59 only; `m_last < m_t` on all 6.7M panel rows |
| 5 | The session's own daily bar inside ATR14 / prev close / dollar volume | excluded (the pack does contain it; including it would change ATR14 on 99.6% of sampled rows, so the check has power) |
| 6 | ATR14 = the live definition | yes: `mcf/data/priors.py` `_daily_part` + `mcf/features.py` `atr` (section 3) |
| 7 | Coefficients, smearing factors, tercile cuts from fitting dates only | yes: own refit on dev rows 2025-04-01..2026-06-30 equals the frozen files (section 4) |
| 8 | Purge gaps | respected: 0 purge rows fitted, first scored holdout session 2026-07-09 |
| 9 | Universe filter known at the decision time | yes for E2-E7 (rebuilt from raw: eligibility flag equal on 720 of 720 rows) |
| 10 | Survivorship | the 2-year tier is thinner on delisted names than its label says; no effect on the verdict (section 5) |
| 11 | Half-days, short packs | all 4 holdout non-FULL sessions confirmed non-FULL from the raw packs and skipped by the trailing windows |
| 12 | Duplicates | 0 duplicate keys in both panels; 0 duplicate (symbol, minute) bars in 130 re-downloaded packs |
| 13 | Clock change, bar stamps | every pack: first bar 09:30:00 ET, last 15:59:00 ET, 0 bars outside, 0 on the wrong date, both clock changes covered |
| 14 | Bar holes, zero-range / illiquid rows, heavy-tail rows driving QLIKE | no (section 7) |
| 15 | Headline recomputed with own code | identical (section 6) |
| 16 | Holdout hygiene (not my lane, checked because it was cheap) | script and panel hashes equal `holdout_meta.json`; file times in order (section 8) |

---

## 1. Independent re-derivation from raw packs

**Sessions (chosen by me, on purpose, before any comparison was run).**

| session | block / tier | why | previous 20 FULL sessions (my own FULL test) | skipped as non-FULL |
|---|---|---|---|---|
| 2025-05-12 | dev FIT, 2-year history bars | daily bars come from the donor pack `1day-2025-05-20` | 2025-04-11..05-09 | none |
| 2026-03-09 | dev VALIDATION, 2-year history bars | first session after the spring clock change | 2026-02-06..03-06 | none |
| 2026-07-09 | holdout, 2-year history bars | first scored session after the purge | 2026-06-09..07-08 | none |
| 2026-09-16 | holdout, 2-year history bars | HAR's worst day, Parkinson's best | 2026-08-18..09-15 | none |
| 2026-11-30 | holdout, **Live session bars** | the session after the 2026-11-27 half-day; window crosses the autumn clock change | 2026-10-29..11-25 | 2026-11-27 |
| 2026-12-16 | holdout, **Live session bars** | the session after the short pack 2026-12-15 | 2026-11-12..12-14 | 2026-12-15, 12-02, 11-27 |

Packs read: 130 one-minute packs (6 sessions + their trailing windows + the 4 non-FULL days met on the way) and
6 daily packs (4 more were opened for their footer metadata only); earliest 1-minute pack 2025-04-11; the donor daily pack starts 2025-03-03 (footer checked before
opening). Nothing dated in the locked block was downloaded or read. Raw packs were deleted after use.

**Sample.** Per session 120 panel rows drawn with a fixed seed: 100 eligible + 20 not eligible = **720 rows**
(600 eligible; 134 / 163 / 118 / 163 / 142 rows at the five decision times). 498 of them have at least one missing
minute before the decision time (so the gap-fill rule is exercised), 70 have fewer than 30 bars in the target
window, 196 have fewer than 20 valid past windows.

**Method.** For each row, per-symbol dictionaries of bars and plain Python loops: the feature code receives only
the bars with minute <= m_t - 1, the target code only the bars m_t..m_t+59. Past sessions: each of the previous
20 FULL sessions' packs reduced the same way (valid-session flag, 5-minute realised variance, that day's own
window range). Daily: the live ATR recipe by hand. Tolerance 1e-4 relative.

| group | columns | mismatching rows of 720 | largest relative difference |
|---|---|---|---|
| target | `p0`, `hi60`, `lo60`, `y_range`, `y_floor`, `n_bars_60` | 0 | 5.7e-8 |
| bars so far | `m_first`, `n_bars_sofar`, `m_last`, `zero1_so` | 0 | 5.8e-8 |
| B0 / B0T | `atr14`, `prev_close`, `n_daily`, `dv_med20`, `x_b0` | 0 | 5.8e-8 (`atr14` 3.6e-16) |
| B2 | `or20` | 0 | 5.8e-8 |
| C05 / C11 | `v_pk_5m_w60`, `v_gk_5m_w60` | 0 | 5.8e-8 |
| C24 | `rv_today`, `rv_d`, `rv_w`, `rv_w_n`, `rv_m`, `rv_m_n`, `wr_mean20`, `wr_n20`, `wr_prev` | 0 | 7.1e-8 |
| eligibility | `elig` (all of E2-E7 rebuilt from raw) | 0 | 0 |

**Mismatch rate 0.0% (0 of 20,160 cell comparisons).** Forecasts built from my raw-derived inputs equal the ones
built from the panel on all 600 eligible rows (largest difference 1.2e-7) and give the same row losses (largest
absolute QLIKE difference 2.3e-6) for B0, B0T, B2, C05, C11 and C24.

**Census (groupby code, every panel row of the 6 sessions).** 98,869 rows: decision price 0 mismatches, target 0,
bars in the target window 0, bars so far 0, first-bar minute 0. ATR14 for all 20,619 symbol-sessions: 0 mismatches
beyond 1e-9. No panel symbol is missing from its daily pack.

---

## 2. Look-ahead: each path I tried

- **Bars after the decision minute in a feature.** Not possible in my code by construction, and my values equal
  the panel's, so not present in the panel on the sampled rows. On all 6,737,891 panel rows `m_last < m_t`,
  `m_last >= m_t - 5`, `n_bars_sofar <= m_t`, `n_bars_60 <= 60`.
- **Target touching the decision bar.** Target = bars stamped m_t and later; the decision price is the close of
  the bar stamped m_t - 1 or earlier. Stamps are bar STARTS (every pack runs 09:30:00..15:59:00 ET), so the bar
  m_t - 1 is closed at the decision instant.
- **The session's own daily bar.** Every daily pack holds the session's own bar (max date = the session; no later
  dates). The panel excludes it. Including it would have changed ATR14 on 99.6% of the sampled rows.
- **Past sessions.** `rv_d`, `rv_w`, `rv_m`, `wr_prev`, `wr_mean20` use sessions strictly before the row's
  session, skipping non-FULL days: rebuilt exactly, including across both clock changes and across the three
  non-FULL days before 2026-12-16.
- **Gap fill.** Forward only (previous minute's close); minutes before the first bar take that bar's open, and a
  row needs its first bar by 09:34, long before 09:50.
- **Split adjustment.** 2-year packs were all fetched 2026-11-17..19 with split adjustment as of then, 1-minute
  and daily in the same run, so prices and ATR14 are on one basis. Live packs are fetched the same evening
  (2026-12-16: 17:34 ET) as the live code would see them. The |ln(p0 / prev close)| <= ln 3 guard removes 0.00%.
- **What is NOT known at the decision time, by design:** the FULL-session flag (uses the whole day). It removes
  5 half-days (known in advance) and 2 packs that were simply fetched mid-session (2026-12-15 at 10:44 ET,
  2026-12-02 ends 12:02): a data-archive accident, not a market outcome. No look-ahead in any scored row.

---

## 3. Is the ATR14 baseline the real one or a strawman?

Live code (`origin/claude/intraday-trading-system-witis4`): `mcf/data/priors.py` `_daily_part` takes Alpaca SIP
daily bars, split-adjusted, with date < the session, keeps the last 30, and calls `mcf/features.py` `atr`:
true range = max(H - L, |H - prev C|, |L - prev C|), **simple mean of the last 14**, built once before the open and
fixed for the day. The panel does the same on the same kind of bars (pack metadata: feed `sip`, adjustment
`split`). My hand-coded version of the live recipe equals the panel for 20,619 of 20,619 symbol-sessions.

Staleness and timeframe are therefore what live uses: a 14-day daily window, nothing of today. The gate baseline
B0T is stronger than what the system does (own intercept and slope per decision time). The literal system shape
B0 is scored next to it. The Live-lot leg (stops of 0.25 x ATR setups against `atr14`) is ANALYST_C's; I did not
repeat it.

One thing makes the frozen ATR14 baseline weaker than a careful user's would be, and it is in the design, not a
bug: its level is fitted once and then left alone (section 7, finding F1).

---

## 4. Calibration dates, purge, duplicates

- **Own refit.** Fitting rows = dev file, eligible, not purged, 2025-04-01..2026-06-30: 3,580,195 rows, 305
  sessions, 0 purge rows. Coefficients against the frozen files: B0 identical; B0T / B2 / C24 within 2e-11; C05 /
  C11 within 1.7e-5 (the frozen script uses the rounded constant 1.5958, I use sqrt(8 / pi); the intercept absorbs
  it). My holdout forecasts against the stage-5 forecast files: B0, B0T, B2, C24 within 5e-11; C05 / C11 within
  3.4e-5.
- **Tercile cuts.** Recomputed from eligible FIT rows: $37,122,616 / $137,327,952 = the frozen file.
- **Purge.** `purge = 1` on 2026-01-02..01-08 and 2026-07-01..07-08 only; none fitted, none scored.
  The trailing 20-session inputs of the first holdout weeks reach back into June 2026 (dev). That is ordinary
  past data, not a leak; dropping the first 20 scored sessions changes nothing (22.3%, gate t 8.0).
- **Duplicates.** 0 duplicate (symbol, session, decision time) keys in 4,723,206 dev rows and 2,014,685 holdout
  rows. 0 duplicate (symbol, minute) bars, 0 bars outside 09:30-15:59 ET, 0 bars on a wrong date, 0 non-positive
  prices, 0 bars with high < low in the 130 packs.
- **Eligibility flag.** Recomputed from the stored columns: equal on every row of both panels.
- **Minor.** The two frozen scripts disagree on B1a (up to 12.8% in h: one floors yesterday's range at one tick,
  the other does not). B1a is a reference baseline that loses to B0T by 15.7%; no effect on any verdict line.

---

## 5. Universe, survivorship, half-days, holes

- **What the pack universe is.** 2-year history bars: per session, names that pass the live universe filters on
  the 20 sessions BEFORE that session (price >= $5, dollar volume >= $1M, ATR >= 1%), plus the lab list; so the
  universe itself is known in advance. Live session bars: the `universe.csv` the live prep built that morning.
  The panel then applies its own stricter filter from prior daily bars only.
- **Delisted names: thinner than the label says.** The 2-year tier is described as including delisted names. The
  pack metadata lists the names that are inactive today: **8 of 4,317** (2025-05-12), 6 of 5,076 (2026-03-09),
  3 of 5,222 (2026-07-09), 1 of 4,663 (2026-09-16). Over 2 to 19 months one would expect many more names to have
  been bought out or delisted, so the 2-year tier is close to a survivors' list. Effect on this study:
  - the holdout part of that tier is only 1.5 to 4.5 months old when fetched, and the Live tier (53 sessions) has
    no survivorship at all and gives the same answer (HAR 23.2% vs 21.5%);
  - names that do drop out are scored and do not hurt: 257 of the 3,173 symbols scored in the 2-year part of the
    holdout have no panel row left in December 2026 (5.0% of those rows); on them HAR beats B0T by 27.4%
    (gate t 7.5);
  - both series are scored on the same rows, so a missing name cannot favour one of them.
  It matters more for the 2025 fitting period (coefficients only). Worth knowing for other studies on this tier.
- **From the pack builder's code, not verified on a pack:** for the first three weeks after the locked block
  (early March 2025) the universe is built from the first 20 post-block sessions, i.e. forward-looking. Those are
  warm-up sessions only (no targets); they feed trailing inputs of the first FIT weeks.
- **Half-days and short packs.** From the raw packs: 2026-11-27 has SPY bars to 15:59 (388 bars: the pack carries
  post-close prints on a half-day), so the SPY leg of the FULL test does not catch it; the second leg does
  (1,471 names with a bar after 15:00; the lowest FULL session in the whole build has 4,026). 2026-12-02 stops at
  12:02, 2026-12-15 at 10:43. None is in the panel; all are skipped by the trailing windows (rebuilt exactly).
  The 6 scored sessions next to a non-FULL day: HAR 17.4% (t 2.7), simple formulas positive but nothing without
  their two best days. Six days; no conclusion.
- **Bar holes (eligible holdout rows).** Bars so far / minutes so far: 1st percentile 0.52, 5th 0.60, quartile
  0.82, median 0.95. Bars in the target window: 1st percentile 26, 5th 35, quartile 49, median 57 of 60; fewer
  than 30 on 2.0% of rows; the one-tick floor on 0.036%. Share of flat 1-minute bars so far: median 18%, 90th
  percentile 62%.

---

## 6. Headline, recomputed with my own code from the panels

Whole holdout (2-year history bars + Live session bars), 115 sessions, 1,462,733 rows, each session weighs the same.

| pair | QLIKE base -> candidate | RI % | day t | NW5 t | gate t | RI % w/o top 2 | best-day share | days better | HOLDOUT.md |
|---|---|---|---|---|---|---|---|---|---|
| C24 vs B0T | 0.4874 -> 0.3790 | 22.25 | 14.44 | 9.30 | **9.30** | 21.53 | 3.3% | 93.9% | 22.25 / 9.30 |
| C05 vs B0T | 0.4874 -> 0.3904 | 19.90 | 8.93 | 7.08 | **7.08** | 18.67 | 5.3% | 85.2% | 19.90 / 7.08 |
| C11 vs B0T | 0.4874 -> 0.4032 | 17.27 | 7.91 | 6.17 | **6.17** | 16.01 | 6.0% | 83.5% | 17.27 / 6.17 |
| B0T vs B0 (clock) | 0.6269 -> 0.4874 | 22.26 | 20.16 | 18.09 | 18.09 | 22.01 | 2.1% | 96.5% | 22.26 / 18.09 |
| C24 vs B2 | 0.4443 -> 0.3790 | 14.70 | 15.44 | 10.53 | 10.53 | 14.33 | 2.5% | 97.4% | 14.70 / 10.53 |
| C05 vs B2 | 0.4443 -> 0.3904 | 12.12 | 6.05 | 6.17 | 6.05 | 10.54 | 11.0% | 83.5% | 12.12 / 6.05 |
| C11 vs B2 | 0.4443 -> 0.4032 | 9.24 | 4.68 | 4.66 | 4.66 | 7.56 | 14.3% | 77.4% | 9.24 / 4.66 |

By decision time (RI % vs B0T, gate t): C24 21.3 (7.6) / 21.6 (8.7) / 18.6 (5.1) / 29.1 (11.0) / 19.5 (5.2);
C05 0.4 (0.1) / 12.7 (3.9) / 21.6 (4.9) / 28.9 (8.3) / 27.8 (4.7); C11 -3.1 (-1.1) / 10.0 (3.2) / 18.8 (4.1) /
26.8 (7.9) / 25.4 (4.4). By tier: 2-year history bars 21.5 / 19.1 / 16.7; Live session bars 23.2 / 20.9 / 18.0.
By liquidity third (low / mid / high): C24 22.5 / 22.2 / 21.9; C05 17.0 / 21.7 / 20.8; C11 13.0 / 20.4 / 18.2.
Every figure equals HOLDOUT.md. Secondary loss (MSE of log range, own code): 22.3 / 18.2 / 15.4%: equal too.

**Inference stress (C24 vs B0T).** Newey-West with 10 lags 8.2, with 20 lags 7.8; t on 25 weekly means 9.6 (25 of
25 weeks positive); t on 6 monthly means 6.6. Day-to-day autocorrelation of the difference 0.43, so the plain
day t (14.4) overstates; the registered gate (9.3) already takes the lower one. C05: NW10 7.1, NW20 7.7, weeks
23 of 25 positive. C11: 6.1 / 6.4, 23 of 25.

---

## 7. Robustness re-scores (diagnostic; none can change a finalist or the verdict)

RI % against B0T with gate t in brackets. "rows" = share of scored rows kept.

| check | rows | C24 | C05 | C11 |
|---|---|---|---|---|
| headline | 100% | 22.25 (9.3) | 19.90 (7.1) | 17.27 (6.2) |
| **Dirty rows removed** | | | | |
| without one-tick-floor rows (conditions on the future) | 100.0% | 22.19 (9.3) | 19.87 (7.1) | 17.25 (6.2) |
| without target windows of < 30 bars (conditions on the future) | 98.0% | 22.22 (9.3) | 19.50 (6.9) | 16.85 (6.0) |
| only target windows with all 60 bars (conditions on the future) | 34.2% | 23.49 (9.2) | 23.91 (7.6) | 22.07 (7.2) |
| bars so far >= 95% of minutes (known at decision time) | 54.1% | 24.35 (10.4) | 22.13 (8.0) | 20.28 (7.6) |
| bars so far < 80% of minutes: thin names only | 21.2% | 17.53 (6.8) | 12.97 (4.2) | 7.14 (2.2) |
| flat-bar share <= 20% | 53.1% | 24.44 (10.4) | 22.61 (8.2) | 20.82 (7.8) |
| flat-bar share > 40%: stale names only | 27.9% | 18.23 (7.2) | 13.52 (4.5) | 8.49 (2.7) |
| dollar volume >= $20M and price >= $5 | 82.9% | 22.37 (9.1) | 21.19 (7.3) | 19.16 (6.7) |
| ATR% fifths, lowest .. highest | 20% each | 22.6 / 22.8 / 20.7 / 20.7 / 24.9 | 18.6 / 19.5 / 19.4 / 19.1 / 23.3 | 15.3 / 16.7 / 17.1 / 17.3 / 20.4 |
| **Heavy tails** | | | | |
| target winsorised at the 99.9th FIT percentile per time (PREREG item 10) | 100% | 22.40 (9.2) | 20.16 (7.1) | 17.48 (6.1) |
| row losses capped at the pooled 99.9th / 99th / 95th percentile | 100% | 22.5 / 22.5 / 20.9 | 20.2 / 20.1 / 19.2 | 17.5 / 17.8 / 17.1 |
| rows dropped when ANY series is above its own 99th percentile loss | 97.8% | 24.65 (9.8) | 21.96 (7.2) | 19.51 (6.5) |
| per-session MEDIAN row loss instead of the mean | 100% | 29.59 (8.2) | 29.53 (6.7) | 27.24 (6.3) |
| without the 50 symbols that contribute most to each gain | - | 21.11 (8.8) | 18.64 (6.5) | 15.95 (5.6) |
| **Calendar** | | | | |
| without the first 20 scored sessions | 82.1% | 22.34 (8.0) | 19.89 (6.1) | 17.27 (5.3) |
| without the 6 sessions next to a non-FULL day | 94.6% | 22.49 (9.2) | 20.27 (7.1) | 17.65 (6.1) |
| **A fairer level for the baseline (see F1)** | | | | |
| oracle level per decision time, every series (uses holdout targets) | 100% | 19.91 (7.9) | 17.66 (5.5) | 14.65 (4.6) |
| walk-forward level, trailing 20 sessions per time, every series | 100% | 19.07 (8.0) | 18.02 (5.5) | 15.11 (4.6) |
| **walk-forward-level baselines against the FROZEN finalists** | 100% | **18.91 (9.3)** | **16.46 (5.2)** | **13.72 (4.4)** |
| set P refitted without the shock week 2025-04-03..04-11, every series | 100% | 20.84 (8.8) | 18.34 (6.4) | 15.55 (5.4) |
| oracle level per (session, time): pure cross-section | 100% | 21.63 (11.6) | 13.37 (6.3) | 9.67 (4.5) |

Dirty or illiquid rows are not the source: removing them leaves the gain where it was or raises it; the gain is
smallest exactly in thin and stale names. Row facts: 63.7% / 59.4% / 58.4% of single rows are better with C24 /
C05 / C11 than with B0T; 96.2% / 85.7% / 80.4% of the 3,415 symbols are better on average; the ten largest
contributing symbols give 2.9-3.8% of the gain.

---

## 8. Findings

**F1 (medium; changes a size, not the verdict). The frozen ATR14 scale is stale, and that inflates the gap by
about 1.5 to 3.5 points overall and by half at 13:00.**
- B0T's forecast sits too high on the holdout: mean realised variance / forecast = 0.82 (C24 0.90), and 0.62 at
  13:00 (C24 0.74).
- Cause 1, the period: Jul-Dec 2026 hours were narrower than the fitting period, and a 14-day daily ATR with a
  scale fitted once cannot notice.
- Cause 2, one hour: the variance scale ("smearing factor") is a plain mean, and **the single session 2025-04-09
  carries 13.3% of B0T's 13:00 sum** (an even share would be 0.3%). B0T's 13:00 factor is 1.95 with that week and
  1.68 without; C24's 1.64 and 1.51. The pre-registered check S3 covered this on validation only.
- Sizes with the baseline's level kept fresh: walk-forward level (trailing 20 sessions, a forecast a user could
  have made) 18.9% (gate t 9.3; 111 of 115 days better); refit without the shock week 20.8% (8.8); oracle level
  per time 19.9% (7.9). At 13:00: 29.1% -> **14.9%** (walk-forward baseline, t 9.4) or 25.8% (no shock week).
  By time against the walk-forward baseline: C24 19.8 / 19.5 / 18.5 / 14.9 / 21.5%; all five positive, every
  liquidity third positive (20.7 / 19.1 / 16.8%), both tiers positive (17.9 / 20.2%). All six pass conditions
  still hold for C24 on this harder line.
- The registered verdict uses the frozen B0T, and stays as scored. For anyone sizing a follow-up: read HAR's
  lead as **about 19-21%**, not 22%.

**F2 (medium for C05 / C11; none for C24). The simple formulas' gain is partly "the market is busy today", and it
is a difference of two fat tails.**
- With every series re-centred per (session, time), i.e. judged only on which stocks move more: C24 21.6%
  (unchanged), C05 13.4%, C11 9.7%. So about a third (C05) to almost half (C11) of their headline gain is the
  day's market-wide level, which a single market-wide number would also give.
- Against "ATR14 + opening range" (B2): headline C05 12.1% / C11 9.2%. With B2's level kept fresh: C05 8.4%
  (gate t 2.7), C11 5.4% (t 1.7). Pure cross-section: C05 3.3%, C11 -0.8%. HOLDOUT.md's line "every finalist beats
  B2 over the whole holdout" is true as registered, but for C11 it does not survive a fresh-level B2, and for C05
  only weakly. C24 against the same: 11.1% (t 8.3) and 12.6% in pure cross-section.
- Concentration: the best 1% of rows give 32% of C24's net gain and the worst 1% take back 23%; for C05 it is
  50% and -41%; for C11 58% and -51%. The largest single-row loss is 679 for B0T and about 1,600 for C24 and C05.
  The candidates fail harder on rare jump rows; capping losses does not change any figure (section 7).
- 09:50: C05 +0.4% and C11 -3.1% as reported; against the walk-forward baseline -1.4% and -5.0%.
- Where the gain lives: drop the 10% of rows where ATR14 misses most (a one-sided cut that favours the baseline by
  construction, so read it only as a location test) and C24 keeps 16.4% (t 7.1), C05 2.8% (t 1.0), C11 -1.1%.
  The simple formulas earn their gain on the rows ATR14 gets most wrong; HAR is also better on the ordinary rows.

**F3 (low). Survivorship in the 2-year tier is larger than its label suggests** (1 to 8 inactive names per pack).
No effect on this verdict (section 5). Flag for the next study that leans on 2025 packs.

**F4 (low, already disclosed in HOLDOUT.md).** Freeze by hash instead of commit; skeptic after the holdout
instead of before. What I could check: `frozen_a.py`, `frozen_b.py`, `holdout.py`, both coefficient files and
both panels still hash to the values in `holdout_meta.json`; file times run frozen scripts 04:16-04:18,
coefficients 04:18-04:19, analyst reports 04:19-04:21, scorer 04:37, rehearsal on dev 04:38-04:40, the one
holdout run 04:40-04:41. `analyst_a.py`, `analyst_b.py`, `check_lookahead.py` never open the holdout file.

**F5 (info). Odd prints exist and are left in.** Example: HDV 2026-12-11 14:30, a 10.3% hourly range in an ETF
with a 1.3% ATR (row loss 679 for B0T, 1,592 for C24). One holdout row has a range above 50% (LCID 2026-07-14
13:00). Winsorising or capping moves no figure by more than 0.3 points.

**Nothing found** on: look-ahead in any feature, target / feature overlap, the daily bar, clock changes, purge,
calibration dates, duplicates, the eligibility filter, half-day handling, the ATR14 definition.

---

## 9. Not covered here

- The Live-lot check of ATR14 against real stops (ANALYST_C.md; PREREG item 11).
- Formula cross-check against outside references and the self-test band (PREREG item 12; no finalist uses
  Rogers-Satchell).
- Refitting on a random half of the FIT sessions (PREREG item 2) and the multiple-testing allowance (item 13).
- Whether a better forecast helps a stop. Nothing here tests that.

## 10. Configurations counter (this review)

| group | count |
|---|---|
| New estimators / candidates | 0 |
| Series scored on the holdout | the same 3 finalists + B0, B0T, B2 (C23 not scored; B1a / B1b not re-scored) |
| Level re-calibration diagnostics (post-hoc, no gate) | 4 (oracle per time; oracle per session and time; walk-forward 20 sessions, shown in two pairings; set P without the shock week) |
| Row-filter diagnostics | 17 (+ 2 symbol-based: without the top-50 symbols; names that later vanish) |
| Loss-shape diagnostics (winsorised target, capped / trimmed / median losses, MSE log) | 11 |
| Raw-pack sessions re-derived | 6 (720 sampled rows; 98,869 census rows) |

## 11. Files

Run folder = `/home/user/MCF-research/research/kestrel/runs/2026-12-27-KQ-vol-forecast`. Nothing committed.

| file | what |
|---|---|
| `code/skeptic1.py` | `panel` (structure checks, own refit, own re-score, diagnostics) and `packs` (raw re-derivation) |
| `results/skeptic1_rederive_columns.csv` | per column: rows, mismatches, largest and median relative difference |
| `results/skeptic1_rederive_forecasts.csv` | forecasts and row losses from raw-derived inputs against the panel's |
| `results/skeptic1_rederive.json` | per session: pack facts, pack metadata, census counts, trailing window, skipped days |
| `results/skeptic1_rescore.csv` | every check x pair: RI, mean d, day t, NW t, gate t, w/o top 2, best-day share, days better |
| `results/skeptic1_levels.csv` | QLIKE, bias, row-loss percentiles per series |
| `results/skeptic1_panel.json` | structure checks, coefficient differences, concentration, inference stress, smearing factors, bias by time, survivorship |
| `results/skeptic1_worst_rows_B0T.csv`, `results/skeptic1_y_gt_50pct.csv` | the 40 worst baseline rows; rows with a range above 50% |

Scratch (not in git): `/home/user/kq01-scratch/skeptic1/` (4 MB: logs, own coefficient file, per-session sample
files; raw packs deleted).
