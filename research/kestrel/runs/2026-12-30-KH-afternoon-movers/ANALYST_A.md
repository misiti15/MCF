Educational only — not financial advice

# KH-05 ANALYST A (WHO) — which names make the afternoon's 50 movers, from the 12:00 state. DEV ONLY

Written 2026-12-30 evening ET (market closed). Research only: nothing was changed, no git command was run.
**Source of every number: bar study on 2-year history bars, DEV 2025-04-07..2026-05-21.** Not Live trades, not a
2-year backtest. Rankers fitted on DEV-fit (100 sessions, 89,915 rows), scored on DEV-score (175 sessions,
2025-09-09..2026-05-21, 190,012 rows, 7,851 afternoon movers = 44.9 a session, 1,101 eligible names a session);
the 5 inner-purge sessions are unused. Files opened: `universe12_dev.parquet`, `aftlist_dev.parquet`,
`daylist_dev.parquet` only. No holdout or un-suffixed file was opened. No R is quoted in this lane (recall only),
so no cost line applies; every recall number is before any trade form.

Code `code/analyst_a_who.py` (sha256 `597e99342543`); outputs `analyst_a/who_cells.csv` (every row, full columns),
`who_results.json`, `recall_by_session.csv`, `ranker_coefs_dev_fit.csv`.

## 1. In plain words (failures first)

1. **Fresh names: no lift (A5).** Among afternoon movers that were NOT on the morning list (74% of the afternoon
   50, 33 a session), the 12:00 ranker finds 15.9% in 50 names against 15.4% for the 09:50 facts: **+0.5 point,
   day t 0.9**, +0.03 without the top 2 days, best-day share 57%, better on only 38% of sessions. Nothing there.
2. **The lift is almost all "this morning's movers kept moving".** Of carried movers (on the morning list, 12 a
   session) the 12:00 ranker finds 73% against 47% for the 09:50 facts; the plain morning range finds 75%.
   22 of the ranker's 50 names are morning-list members (26 for the plain morning range, 13 for the 09:50 facts).
3. **Over "already moving" the margin is thin (A2): +2.0 points** (30.7% vs 28.6%; day t 3.4, carry t 3.2):
   0.9 more mover a session than sorting by the 09:30-11:59 range, better on 55% of sessions, worst day −22.7.
4. **On the % label most of the lift goes away (A4): +1.3 points** (58.1% vs 56.8%), day t 3.0 but **carry t 2.70,
   below the 2.79 bar**. With moves in % of price the 09:50 facts already find 57%, because the % list is mostly
   the high-ATR% names. Its registered DEV condition (> 0) is met; the t bar is not.
5. **The refitted 09:50 baseline is slightly weaker than KH-04's frozen weights (DA3): −1.0 point, t −4.4.**
   KH-04's weights (fitted on the morning target, on all 280 DEV sessions, so they have seen these sessions'
   features) score 24.6% on the afternoon target against 23.6% for the registered R950. Against the stronger
   one the 12:00 ranker still leads by +6.0 points (t 9.5). A1 is not a weak-baseline artefact, but about one
   point of it is.
6. **What does hold: the primary A1 = +7.0 points of recall@50** (30.7% vs 23.6%; 13.6 vs 10.5 movers in 50
   names; random 4.7% = 2.1 movers). Day t 11.5, carry t 11.9, +6.7 without the best day, +6.5 without the top 2,
   best-day share 4%, better on 81% of sessions, both halves of DEV-score alike (+6.9 / +7.2, post-hoc). It
   clears its DEV condition and its +2.0 floor.
7. **The nine 09:50 facts add nothing once the noon facts are in (DA4):** the twelve noon facts alone score 30.3%,
   all 21 score 30.7% (+0.4, t 1.3).

**Reading for the run.** On DEV the 12:00 list is real and much better than the 09:50 list, but it is a list of
names already moving at noon. Mechanism M1 ("information arrives during the morning and marks NEW afternoon
movers") is not supported on fresh names; M2 ("volatility clusters inside the day") carries the result. If the
holdout repeats this, PREREG's rules give at best PROMISING worded "carried names only" (W6), with W4 and W5
resting on small margins (A2 +2.0, A4 +1.3).

## 2. Minimum detectable effect (printed before any cell mean)

R950 against R950 plus one noise feature, 20 seeds: sd of the per-session recall@50 difference 0.86 points
(median; 0.90 seed 0, 1.56 largest). **MDE = 2.49 x 0.86 / sqrt(175) = 0.16 point** (80% power, one-sided 5%).
Real ranker differences are noisier (sd 5-8 points a session), so the t columns below are what count.

## 3. Multiple-testing bar

DEV bar **|t| >= 2.79** = sqrt(2 ln 49), on the day-clustered t AND the carry t (Newey-West, 5 session lags). 41
stats rows are printed here (sqrt(2 ln 41) = 2.73, below the registered bar, so 2.79 stands). Configurations
scored by this lane: **26 registered** (A1-A5; DA1, DA2 x3, DA3, DA4, DA5 x3, DA6 x2, DA7, DA8, DA9, DA10, DA12,
DA13, DA14, DA17, DA18, DA19) **+ 2 post-hoc = 28**. Not scored on DEV, as registered: DA11, DA15, DA16
(holdout pass only).

## 4. Gated cells (DEV-score, 175 sessions, n = 190,012 name-sessions; values in points of recall@50)

| cell | 12:00 ranker | compared with | effect | w/o best day | w/o top 2 | best-day share | day t | carry t | sessions > 0 | DEV condition | met? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **A1 P0-WHO** R1200 − R950, target y (7,851 movers) | 30.65 | 23.64 | **+7.01** | +6.75 | +6.51 | 4% | 11.47 | 11.89 | 81% | > 0, both t >= 2.79 (W1 DEV part); floor +2.0 | **yes** |
| A2 R1200 − BMOV (morning range alone) | 30.65 | 28.65 | +2.01 | +1.80 | +1.60 | 11% | 3.45 | 3.24 | 55% | > 0 (W4 DEV part); holdout floor +1.0 | yes |
| A3 R1200 − BCLK (ATR%, 5-session range, liquidity) | 30.65 | 8.51 | +22.14 | +21.93 | +21.74 | 2% | 23.09 | 13.68 | 99% | > 0 (W4 DEV part); holdout floor +2.0 | yes |
| A4 % label, both refitted (7,007 movers) | 58.09 | 56.78 | +1.30 | +1.22 | +1.14 | 7% | 3.02 | **2.70** | 54% | > 0 (W5 DEV part) | yes (> 0); carry t below 2.79 |
| A5 FRESH movers only (5,827; 175 of 175 sessions have >= 5) | 15.88 | 15.36 | **+0.52** | +0.22 | +0.03 | **57%** | **0.94** | 1.06 | 38% | none on DEV (W6 is a holdout condition) | > 0 but indistinguishable from 0 |

Random baseline: 50 / eligible names = 4.66% recall, 4.18% precision. Medians and worst days: A1 +6.1 / −8.2;
A2 +2.2 / −22.7; A3 +20.0 / −4.0; A4 +2.4 / −11.6; A5 0.0 / −17.5.

**Lane finalist.** PREREG has no finalist selection: all gated cells are scored on the holdout whatever DEV shows,
and only A1 can produce the WHO verdict. A1 is the cell that carries the lane (DEV part of W1 met). A2, A3, A4
meet their DEV conditions (> 0). A5 has no DEV condition and is flat.

## 5. Descriptive rows (no gate; none can pass or become a finalist)

Recall@50 in points unless said; 175 sessions unless said.

| row | left | right | effect | w/o best | w/o top 2 | best-day share | day t | carry t | sessions > 0 |
|---|---|---|---|---|---|---|---|---|---|
| DA1 R1200 − random | 30.65 | 4.66 | +26.00 | +25.80 | +25.63 | 1% | 29.34 | 18.51 | 99% |
| DA1 R950 − random | 23.64 | 4.66 | +18.98 | +18.82 | +18.66 | 1% | 23.04 | 13.64 | 98% |
| DA1 BMOV − random | 28.65 | 4.66 | +23.99 | +23.75 | +23.54 | 2% | 25.02 | 16.07 | 99% |
| DA1 BCLK − random | 8.51 | 4.66 | +3.86 | +3.74 | +3.65 | 4% | 9.31 | 7.77 | 74% |
| DA2 A1 at recall@25 | 20.60 | 15.34 | +5.26 | +5.09 | +4.96 | 4% | 11.81 | 10.39 | 77% |
| DA2 A1 at recall@100 | 42.56 | 34.38 | +8.18 | +7.88 | +7.67 | 4% | 12.04 | 12.09 | 84% |
| DA2 A1 at recall@200 | 56.07 | 47.64 | +8.43 | +8.12 | +7.84 | 4% | 10.17 | 10.27 | 79% |
| DA3 R950 − KH-04 frozen 09:50 weights | 23.64 | 24.62 | **−0.98** | −1.02 | −1.06 | n/a | −4.38 | −3.85 | 21% |
| DA3 R1200 − KH-04 frozen 09:50 weights | 30.65 | 24.62 | +6.04 | +5.77 | +5.53 | 5% | 9.53 | 9.73 | 74% |
| DA4 F12 alone − R950 | 30.28 | 23.64 | +6.64 | +6.40 | +6.18 | 4% | 10.45 | 10.94 | 77% |
| DA4 (beside) R1200 − F12 alone | 30.65 | 30.28 | +0.37 | +0.32 | +0.27 | 14% | 1.35 | 1.23 | 38% |
| DA5 `rvol_am` alone − random | 26.07 | 4.66 | +21.42 | +21.26 | +21.10 | 1% | 26.44 | 16.12 | 99% |
| DA5 `rng_60` alone − random | 27.10 | 4.66 | +22.44 | +22.18 | +21.95 | 2% | 24.06 | 16.08 | 99% |
| DA5 `mv_950` alone − random | 19.88 | 4.66 | +15.22 | +14.92 | +14.71 | 3% | 19.31 | 18.11 | 97% |
| DA5 (beside) R1200 − `rvol_am` / `rng_60` / `mv_950` | 30.65 | 26.07 / 27.10 / 19.88 | +4.58 / +3.56 / +10.77 | +4.41 / +3.43 / +10.63 | +4.28 / +3.33 / +10.49 | 4% / 4% / 2% | 9.14 / 6.03 / 14.88 | 8.81 / 7.13 / 11.31 | 67% / 66% / 87% |
| DA6a P(y) morning-list members − others (%) | 24.77 | 3.25 | +21.53 | +21.25 | +21.09 | 2% | 25.82 | 17.99 | 99% |
| DA6a recall@50 on CARRIED movers, R1200 − R950 (174 sessions) | 73.18 | 46.99 | +26.19 | +25.77 | +25.43 | 2% | 17.95 | 16.94 | 91% |
| DA6b P(y) on KH-04's 09:50-anchored list today − not (%) | 43.37 | 2.50 | +40.87 | +40.55 | +40.26 | 1% | 38.07 | 38.13 | 100% |
| DA8 A1 on FOMC sessions (6) | 30.10 | 23.46 | +6.64 | +3.71 | +2.85 | 53% | 2.15 | 3.23 | 83% |
| DA8 A1 on other sessions (169) | 30.67 | 23.65 | +7.03 | +6.75 | +6.50 | 5% | 11.24 | 11.56 | 81% |
| DA9 A1 without leveraged / inverse funds | 31.60 | 24.97 | +6.64 | +6.35 | +6.15 | 5% | 10.98 | 11.88 | 78% |
| DA9 A2 without leveraged / inverse funds | 31.60 | 29.57 | +2.03 | +1.81 | +1.64 | 12% | 3.47 | 3.34 | 53% |
| DA10 A1, refitted without 2025-04-07..04-11 | 30.40 | 23.86 | +6.54 | +6.29 | +6.11 | 4% | 11.07 | 11.55 | 79% |
| DA12 A1 without `hist_gap` rows | 30.89 | 23.77 | +7.12 | +6.85 | +6.58 | 4% | 11.32 | 11.96 | 83% |
| DA13 up-movers, R1200 − R950 | 34.61 | 25.81 | +8.80 | +8.48 | +8.21 | 4% | 10.28 | 10.10 | 74% |
| DA13 down-movers, R1200 − R950 | 31.47 | 24.98 | +6.49 | +6.14 | +5.94 | 6% | 8.53 | 9.89 | 69% |
| DA14 A1 on `y_net` (11:59 close to the 15:54 close) | 18.01 | 14.82 | +3.19 | +3.09 | +2.99 | 4% | 7.37 | 7.19 | 65% |
| DA17 P(y) names absent from the last 20 packs − survivors (%) | 5.45 | 4.14 | +1.30 | +1.16 | +1.06 | 12% | 3.39 | 2.53 | 55% |
| DA17 A1 on survivors only | 30.93 | 23.67 | +7.26 | +7.00 | +6.78 | 4% | 11.77 | 11.91 | 85% |
| DA18 A1 on the $95M minute-built floor (`y95`, 973 names) | 31.08 | 24.18 | +6.90 | +6.66 | +6.42 | 4% | 11.26 | 11.76 | 77% |
| DA19 A1, both rankers as the fixed tree setting (difference only) | — | — | +6.47 | +6.18 | +5.96 | 5% | 9.86 | 8.99 | 77% |

**DA1 levels.** Precision@50 (movers among the 50 names): R1200 27.2% (13.6 movers), BMOV 25.4% (12.7), R950
21.0% (10.5), BCLK 7.6% (3.8), base rate 4.2% (2.1). Recall@25 / 50 / 100 / 200 of R1200: 20.6 / 30.7 / 42.6 /
56.1%; of R950: 15.3 / 23.6 / 34.4 / 47.6%; of BMOV: 19.5 / 28.6 / 38.5 / 50.4%.

**DA1 coefficients (DEV-fit; inputs are 0-1 percentiles).** R1200: `rng_am` +1.46, `rvol_60` +1.11, `rng_30`
+1.09, `rng_60` +1.04, `dist_ext` +0.59, `or20` +0.44, `mv_pc` +0.43, `mv_950` +0.39, `gap` +0.35, `atr_pct`
+0.30, `vwap_dist` +0.24, `rr5` +0.23, `prng` +0.21, `mv_open` +0.21, `pdv` +0.17, `rvol20` +0.11, `fo20` +0.03,
`rvol_am` −0.02, `ladv` −0.26, `vshare_60` −0.66, **`rrng_am` −1.13** (range against the name's own norm enters
negative next to `rng_am`: the two are collinear, do not read the sign alone). R950: `or20` +1.69, `rvol20`
+1.09, `gap` +0.73, `pdv` +0.48, `rr5` +0.29, `atr_pct` +0.25, `prng` +0.25, `fo20` +0.16, `ladv` −0.21. Full
table: `analyst_a/ranker_coefs_dev_fit.csv`.

**DA6, fresh vs carried.**
- Of the afternoon 50, **26.1% are carried** from the morning list (11.6 a session) and **73.9% are fresh**
  (33.3 a session); the carried share ranges 0% to 81% by session.
- A morning-list name (47 a session) makes the afternoon list 24.8% of the time; any other name 3.2%.
- Recall@50 by group (levels): carried movers R1200 73.2% / BMOV 75.4% / R950 47.0%; fresh movers R1200 15.9% /
  R950 15.4% / BMOV 12.3% / BCLK 7.4%. So on fresh names the model does beat the plain morning range (levels
  only, no registered test), but not the 09:50 facts.
- Against KH-04's 09:50-anchored list of the same day (44 names a session): 42.8% of the afternoon 50 are on it.
  That list's windows run past 12:00, so this overlap is partly the same move counted twice and is NOT known at
  12:00: description of the target only.

**DA7, the afternoon list inside the whole day** (8,750 list rows). 37.3% of the afternoon 50 are also on the
whole-day top 25 of the same side (12% to 96% by session). Median list move: afternoon 0.85 ATR / 2.8% against
whole-day 1.20 ATR / 4.0%. Best decision point: 70.3% at 12:00-13:55 (10.3% exactly at 12:00), 29.7% at 14:00 or
later. Of the whole-day list, 19.8% of rows are decided at or after 12:00 (higher than the 7-11% in DISPATCH's
prior, which was measured on the stored catalogue; different universe and tier).

**DA8.** 6 FOMC sessions: +6.6 points, the same size as other days, but one day is 53% of it. Too few for any
reading; a named split, never a switch.

**DA17, survivorship.** 97 names (4,483 rows, 242 movers) eligible in DEV-score are absent from the last 20
packs. They make the afternoon list slightly more often (5.4% vs 4.1%; carry t 2.5, below the bar). Pooled
recall@50 on those movers: R1200 39.7% vs R950 35.1%; on survivors 30.0% vs 23.0%. Dropping them leaves A1 at
+7.3. Names never pulled into the packs remain invisible.

## 6. Post-hoc (2 configurations, counted, cannot pass)

| row | effect | w/o best | w/o top 2 | best-day share | day t | carry t | sessions |
|---|---|---|---|---|---|---|---|
| PH1 A1, first half of DEV-score (to 2026-01-14) | +6.87 | +6.38 | +6.14 | 8% | 7.74 | 9.60 | 87 |
| PH1 A1, second half (from 2026-01-15) | +7.16 | +6.63 | +6.43 | 8% | 8.45 | 7.85 | 88 |
| PH2 (F9 + `rng_am`) − R950 | +3.88 (27.52 vs 23.64) | +3.65 | +3.44 | 7% | 8.14 | 7.56 | 175 |
| PH2 R1200 − (F9 + `rng_am`) | +3.13 (30.65 vs 27.52) | +3.01 | +2.94 | 4% | 7.88 | 8.14 | 175 |

PH2 splits A1 roughly in half: +3.9 points from adding the morning range to the 09:50 facts, +3.1 from the other
eleven noon facts (mostly the last-hour range and volume).

## 7. Traps checked, and what is not settled

- **Seam.** Features are the builder's `feature_cols` percentiles only (bars starting <= 11:59); the builder's
  seam test covers them (0 of 1,806,266 cells changed). `am_*` was used only for fresh / carried, never as a
  ranker input. Not re-tested here: the leak skeptic should.
- **Stale ATR.** A4 is the check: the lift shrinks from +7.0 to +1.3 points on the % label and its carry t
  misses the bar. Part of the ATR-unit result is "names whose ATR14 is stale-low look like movers all day".
- **Carry.** Carry t is close to day t for A1, A2, A4 (ranker-vs-ranker differences are not serially
  correlated), but 1.6-1.7 times smaller for the level-vs-random and A3 rows. Both are shown.
- **Leveraged funds, shock stretch, `hist_gap`, $95M floor, trees:** A1 stays between +6.5 and +7.3 in all.
- **Baseline strength.** DA3: use KH-04's frozen weights as the tougher 09:50 comparator when wording the
  result (+6.0 rather than +7.0).
- **Tier.** DEV is 2-year history bars only (survivor-biased, itself a volatility screen). Nothing here says
  anything about Live session bars; that is DA11 on the holdout.
- **Not a setup.** This lane says who moves, not which way and not at what cost. 27% precision means 36 of the
  50 names are not movers. Any use as a gate, tilt or switch is rule-26 ask-first and is not proposed.
- **For KM-08 (lane M).** At 12:00, with the logistic form and the afternoon-list target, DEV says: noon facts
  beat 09:50 facts by about 7 points of recall@50, the 09:50 facts are redundant at noon, and the gain is in
  names already on the morning list. Holdout pending.
