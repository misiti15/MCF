Educational only — not financial advice

# KH-06 ANALYST B — lane B (ANATOMY / catalysts), DEV legs

Written 2026-12-31 about 03:50 ET (market closed). Block scored: **DEV-score, 175 sessions 2025-09-09..2026-05-21,
2-year history bars** (bar study: not Live trades, not a 2-year backtest; survivor-biased tier). Only
`universe06_dev.parquet` and `build/sessions.csv` were opened. The holdout files, `catalyst06_holdout.parquet` and
`build/daytype_holdout.csv` were NOT read (for the catalyst and universe holdout files only the parquet column
NAMES were listed, to check the holdout script's column list; no value was read). Locked block asserted in code.
Alpaca 0, MarcoFlow 0. Nothing fitted: lane B has no weights. No R is computed in this lane (lane C does that), so
no cost line applies.

Units: every share and difference is in **percentage points**; one value per session, then statistics over
sessions. "Best day" = the session that helps the sign of the mean most. Day t = `mcf.analytics.robust.day_t`;
carry t = Newey-West, 5 session lags. DEV bar 3.14, both t's must clear.

**Configurations run: 110** = 77 registered DEV legs (BA 24, BB 24, BC 12, BD 12, BT 4, P2 1) + 33 exploratory
post-hoc (PH1 20, PH2 12, matcher diagnostic 1; none can be a finalist). The registered set was run three times
with identical numbers (one fix touched only a post-hoc base rate; one cosmetic). A dry run of the holdout-only
code paths used RANDOM fake catalyst flags on DEV rows (noise by construction, written to the session scratchpad,
not reported, not counted). The 23 holdout-only configurations (F1-F3 rows, B1, B1m, B1 by state, B1 by ex-post
type, P1) are NOT scored: they have no DEV leg.

## 1. Failures and problems first

1. **No price or sector fact says WHICH WAY.** Of the 24 down-list-versus-up-list rows (BB), 23 are under the DEV
   bar. Gap down is, if anything, slightly MORE common on the up list (7.2% of D25 vs 8.7% of U25; −1.5 points,
   t −1.9). Gap up is the same on both (11.4% vs 10.9%; +0.5, t 0.5, gone without the best day). Heavy drop
   yesterday, sector-down-while-SPY-up and weaker-than-sector: all within noise (|t| <= 1.4). The gap and
   relative-weakness facts mark **who moves, not the side** — the same reading as gapnews_1127 (48-51%).
2. **The one BB row over the bar is a borrow-list artefact, not a signal:** "not easy to borrow" is more common on
   the UP list at 10:30 (18.5% vs 22.8%; −4.3, t −3.79 / carry −4.33; 09:50: −3.5, t −3.04 / −3.39, day t under
   the bar). Among common stocks it disappears (post-hoc PH1: 0.65% vs 0.93%, t −1.3): it is fund / unknown-class
   membership (undated December 2026 snapshot), i.e. the up list holds more non-common names.
3. **"Sector down while SPY up" (F8), the dispatch's sector-weakness idea, has no lift at all:** 14.9% of D25 vs
   15.6% of matched controls (−0.7, t −1.1); precision 2.34% vs base 2.21%. "Heavy drop yesterday" (F6) the same:
   2.9% vs 2.8% (+0.1, t 0.3), precision 2.60%. Both are FAIL-as-markers on DEV.
4. **Up-state mornings are not a different animal (BC, 12 rows): 0 over the bar.** Largest: "at the low" marks
   movers a little more on up-state mornings (+4.8 points, Welch t 2.16, MDE 5.5). With 52 up-state sessions the
   MDE per fact is 2.1-7.6 points: this split can only see large differences.
5. **Ex-post up days versus down days (BD, 12 rows, description): 0 over the bar.** Leads only: not easy to borrow
   24.2% vs 16.8% (t 2.54 / 2.84), restricted 5.3% vs 2.9% (t 2.38), run-up 10.1% vs 5.0% (t 2.37), under VWAP
   55% vs 48% (t 1.85). Gap down, weaker-than-sector, sector-down: no difference (|t| < 0.4).
6. **The matcher's own placebo is not clean.** P2 (each mover's first control minus its other four) should be 0.
   It is +1.39 points for gap up at 09:50 (t 3.30 / 3.32) and +1.59 at 10:30 (t 3.74 / 3.09), −1.75 for "at the
   low" at 09:50 (t −2.81 / −3.02), and 0.5-1.3 points for several others. Cause: 51% of the movers sit in the
   open-ended top `or20` quintile and the nearest control has a bigger opening range than the other four (matcher
   diagnostic: `or20` percentile 0.72 movers / 0.72 first control / 0.71 the rest). **Any BA difference under
   about 2 points is inside the matcher's residual** and must not be called "marked", on DEV or on the holdout,
   whatever its t. This removes F13, F14, F15, F12 and F10 from the BA list of real marks (F14's precision row
   below stands on its own, without the matcher).
7. **Precision is low in absolute terms even for the best facts.** A gap of 1 ATR or more (either sign) gives
   10-14% against a 2.2% base: 6 of 7 flagged names are not on the down list. Each such fact covers 7-16% of the
   25 down-movers (2-4 names a session).
8. Earnings, peer earnings and headlines (F1-F3) and the gated cell **B1 have no DEV leg**: nothing in this file
   says anything about them. B1's best possible verdict stays PROMISING.
9. Thin spots: F8 exists on 95 of 175 sessions for the precision row (SPY must be above its prior close);
   BD uses 54 up / 35 down sessions.

## 2. MDE line (printed before any cell mean; `analyst_b/dev_MDE.csv`)

MDE = 2.49 x sd / sqrt(175). Control-against-control placebo sd 3.0-11.5 points -> MDE 0.6-2.2 points; real BA
series sd 5.0-17.4 -> MDE 0.95-3.3 points (smallest F6, F14; largest F10 under VWAP, F12). BC (52 vs 123 sessions):
MDE 2.1-7.6 points. BD (54 vs 35): 2.5-11.6 points. Matching: 4,375 of 4,375 movers matched at both anchors
(0 dropped), 4,371 / 4,375 with all 5 controls.

## 3. BA — D25 against matched controls, with precision (DEV-score, 2-year history bars)

n = 4,375 movers, 175 sessions per row. "BA" = share among D25 − share among matched controls. Precision =
P(in D25 | fact) pooled; base 2.21% (09:50) / 2.24% (10:30). "Lift" = per-session precision − base.

**09:50 anchor**

| fact | D25 % | ctrl % | BA | w/o best | w/o top 2 | best share | day t | carry t | P2 placebo | D25 names / session (recall) | precision | lift (day t; w/o best; w/o top 2) | reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F5 gap up >= 1 ATR | 11.4 | 3.5 | **+7.95** | 7.66 | 7.43 | 4% | 10.59 | 8.92 | +1.39 | 2.9 (11.4%) | 13.6% | +16.6 (12.5; 16.2; 15.8) | clears 3.14 — but side-free (BB) |
| F4 gap down <= −1 ATR | 7.2 | 2.8 | **+4.37** | 4.06 | 3.77 | 8% | 6.57 | 5.98 | +0.72 | 1.8 (7.2%) | 10.2% | +14.0 (9.3; 13.5; 13.0) | clears — side-free |
| F7 run-up >= 3 ATR in 5 sessions | 9.4 | 4.8 | **+4.55** | 4.20 | 3.92 | 8% | 4.95 | 4.12 | +0.49 | 2.3 (9.4%) | 6.1% | +4.9 (6.6; 4.6; 4.4) | clears |
| F9 weaker than sector | 16.3 | 12.3 | **+4.01** | 3.73 | 3.47 | 7% | 4.65 | 4.06 | +1.30 | 4.1 (16.3%) | 5.3% | +3.6 (10.7; 3.5; 3.4) | clears — side-free |
| F13 leveraged / inverse | 4.4 | 2.1 | +2.32 | 2.12 | 1.96 | 9% | 4.48 | 4.33 | −0.02 | 1.1 (4.4%) | 2.7% | +0.45 (1.4) | t clears; precision at base |
| F14 restricted | 4.4 | 2.9 | +1.51 | 1.39 | 1.28 | 9% | 3.89 | 4.07 | +0.52 | 1.1 (4.4%) | 4.0% | +2.7 (5.1; 2.5; 2.3) | under 2 points (item 6) |
| F15 not easy to borrow | 18.3 | 16.4 | +1.95 | 1.66 | 1.39 | 15% | 2.20 | 1.81 | −0.60 | 4.6 | 2.0% | −0.15 (−1.4) | no |
| F12 not common | 24.4 | 22.5 | +1.96 | 1.59 | 1.28 | 19% | 1.50 | 1.32 | −1.18 | 6.1 | 1.8% | −0.35 (−3.0) | no |
| F10 under VWAP | 53.1 | 51.5 | +1.64 | 1.37 | 1.13 | 17% | 1.25 | 1.03 | −0.62 | 13.3 | 2.3% | +0.23 (3.4) | no |
| F6 heavy drop yesterday | 2.9 | 2.8 | +0.11 | −0.04 | −0.17 | 132% | 0.30 | 0.30 | −0.24 | 0.7 | 2.6% | +0.9 (1.8) | **no lift** |
| F8 sector down, SPY up | 14.9 | 15.6 | −0.73 | −0.59 | −0.47 | 19% | −1.09 | −1.07 | +1.06 | 3.7 | 2.3% | −0.08 (−0.6; 95 sessions) | **no lift** |
| F11 at the low | 22.0 | 23.2 | −1.16 | −0.97 | −0.78 | 17% | −1.10 | −0.93 | −1.75 | 5.5 | 1.7% | −0.27 (−2.5) | no (slightly under base) |

**10:30 anchor**

| fact | D25 % | ctrl % | BA | w/o best | w/o top 2 | best share | day t | carry t | P2 placebo | precision | lift (day t) | reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F5 gap up | 10.8 | 3.4 | **+7.42** | 7.09 | 6.76 | 5% | 8.46 | 7.36 | +1.59 | 12.9% | +15.3 (11.1) | clears — side-free |
| F9 weaker than sector | 17.9 | 13.3 | **+4.61** | 4.34 | 4.10 | 7% | 5.66 | 4.82 | +0.57 | 4.5% | +2.4 (10.6) | clears |
| F11 under the 09:30-09:49 low | 22.9 | 18.5 | **+4.32** | 4.06 | 3.82 | 7% | 3.74 | 3.54 | −0.71 | 2.4% | +0.65 (3.0) | clears on BA; precision near base |
| F7 run-up | 9.0 | 4.8 | **+4.24** | 3.99 | 3.75 | 6% | 5.26 | 4.56 | +0.50 | 5.9% | +4.6 (6.8) | clears |
| F4 gap down | 6.7 | 2.8 | **+3.99** | 3.62 | 3.45 | 10% | 6.65 | 4.95 | +0.87 | 9.6% | +13.4 (9.1) | clears — side-free |
| F13 leveraged / inverse | 4.7 | 2.1 | +2.60 | 2.38 | 2.19 | 9% | 4.84 | 4.71 | −0.18 | 2.8% | +0.6 (1.7) | t clears; precision at base |
| F14 restricted | 5.2 | 2.9 | +2.33 | 2.17 | 2.04 | 7% | 4.98 | 5.02 | +0.31 | 4.3% | +3.0 (5.3) | clears; about 2x base |
| F12 not common | 25.1 | 22.7 | +2.41 | 2.11 | 1.80 | 13% | 1.90 | 1.76 | −1.78 | 1.9% | −0.30 | no |
| F15 not easy to borrow | 18.5 | 16.3 | +2.20 | 1.88 | 1.60 | 15% | 2.46 | 2.27 | −0.76 | 2.1% | −0.12 | no |
| F10 under VWAP | 50.2 | 50.0 | +0.19 | −0.06 | −0.31 | 129% | 0.15 | 0.13 | −0.67 | 2.3% | +0.18 | **no lift** |
| F6 heavy drop yesterday | 2.7 | 2.8 | −0.04 | 0.04 | 0.11 | 212% | −0.10 | −0.10 | −0.53 | 2.5% | +0.9 (1.8) | **no lift** |
| F8 sector down, SPY up | 13.3 | 14.1 | −0.85 | −0.59 | −0.33 | 32% | −1.23 | −1.32 | +0.47 | 2.3% | −0.12 | **no lift** |

What marks a down-mover against a matched name on DEV: **a big gap of either sign, a 5-session run-up, weakness
against its own sector fund**, and at 10:30 **trading under the opening-range low** and an already tripped
restriction flag. Full rows (counts, lift w/o best day / top 2, carry t): `analyst_b/dev_BA.csv`.

## 4. BB — D25 against U25: does the fact say which side (DEV-score)

n = 4,375 + 4,375 list names, 175 sessions per row.

| fact | 09:50 D25 % | U25 % | diff | w/o best | w/o top 2 | best share | day t | carry t | 10:30 diff | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F10 under VWAP | 53.1 | 48.2 | +4.91 | 4.57 | 4.25 | 7% | 2.88 | 2.48 | +2.72 | 1.54 | 1.39 |
| F11 at the low | 22.0 | 19.2 | +2.81 | 2.44 | 2.17 | 14% | 2.09 | 1.86 | +1.01 | 0.70 | 0.61 |
| F7 run-up | 9.4 | 7.7 | +1.65 | 1.38 | 1.16 | 17% | 2.08 | 2.13 | +0.57 | 0.72 | 0.67 |
| F9 weaker than sector | 16.3 | 15.0 | +1.33 | 1.06 | 0.83 | 21% | 1.33 | 1.13 | +1.30 | 1.36 | 1.46 |
| F8 sector down, SPY up | 14.9 | 13.9 | +0.91 | 0.67 | 0.42 | 28% | 1.06 | 1.23 | +0.71 | 0.79 | 0.81 |
| F5 gap up | 11.4 | 10.9 | +0.48 | −0.02 | −0.32 | 105% | 0.53 | 0.59 | +0.43 | 0.44 | 0.51 |
| F13 leveraged / inverse | 4.4 | 4.6 | −0.21 | −0.00 | 0.18 | 100% | −0.29 | −0.35 | −0.37 | −0.48 | −0.62 |
| F6 heavy drop yesterday | 2.9 | 3.4 | −0.55 | −0.28 | −0.09 | 50% | −1.02 | −1.05 | −0.43 | −0.91 | −0.92 |
| F14 restricted | 4.4 | 5.2 | −0.78 | −0.60 | −0.46 | 24% | −1.67 | −2.14 | −1.26 | −2.75 | −2.84 |
| F4 gap down | 7.2 | 8.7 | −1.51 | −1.06 | −0.72 | 30% | −1.87 | −2.25 | −1.76 | −2.17 | −2.30 |
| F12 not common | 24.4 | 26.6 | −2.17 | −1.89 | −1.62 | 14% | −1.68 | −1.97 | −3.02 | −2.36 | −2.46 |
| F15 not easy to borrow | 18.3 | 21.9 | −3.52 | −3.24 | −3.01 | 8% | −3.04 | −3.39 | **−4.27** | −3.79 | −4.33 |

Best side lean: under VWAP at 09:50, 53% of the down list against 48% of the up list (+4.9, t 2.88 / 2.48: under
the 3.14 bar, and gone at 10:30). A 5-point tilt on a fact half the universe has is not a side call. A gapped-down,
restricted name is slightly more likely to be on the UP list (bounce side), not the down list.

## 5. BC — up-state mornings (S950, decision-time) minus other sessions, 09:50 (DEV-score)

52 up-state / 123 other sessions. Value = BA on up-state − BA on other; Welch t; carry t = Newey-West dummy slope.

| fact | BA up-state | BA other | diff | w/o best | w/o top 2 | t | carry t | MDE |
|---|---|---|---|---|---|---|---|---|
| F11 at the low | +2.22 | −2.59 | +4.80 | 4.00 | 3.42 | 2.16 | 2.19 | 5.5 |
| F12 not common | +4.03 | +1.09 | +2.94 | 1.72 | 0.80 | 0.96 | 1.02 | 7.6 |
| F15 not easy to borrow | +3.92 | +1.11 | +2.81 | 1.89 | 1.02 | 1.35 | 1.59 | 5.2 |
| F10 under VWAP | +3.62 | +0.81 | +2.80 | 2.03 | 1.35 | 0.99 | 0.96 | 7.0 |
| F13 leveraged / inverse | +3.08 | +2.00 | +1.08 | 0.56 | 0.07 | 0.89 | 0.88 | 3.0 |
| F14 restricted | +1.86 | +1.37 | +0.50 | 0.08 | −0.18 | 0.54 | 0.61 | 2.3 |
| F5 gap up | +7.74 | +8.03 | −0.29 | −0.08 | 0.14 | −0.17 | −0.21 | 4.3 |
| F4 gap down | +4.02 | +4.52 | −0.50 | −0.30 | −0.14 | −0.33 | −0.39 | 3.8 |
| F6 heavy drop yesterday | −0.32 | +0.30 | −0.62 | −0.39 | −0.24 | −0.74 | −0.76 | 2.1 |
| F9 weaker than sector | +3.46 | +4.24 | −0.78 | −0.40 | −0.10 | −0.42 | −0.48 | 4.6 |
| F8 sector down, SPY up | −1.80 | −0.28 | −1.52 | −1.07 | −0.74 | −1.06 | −1.14 | 3.6 |
| F7 run-up | +2.74 | +5.31 | −2.57 | −2.33 | −2.14 | −1.50 | −1.55 | 4.3 |

0 of 12 over the bar. The anatomy of a down-mover is the same on up-state mornings as on other mornings, within a
resolution of 2-8 points. This is a measurement split only; no switch is proposed (rule 26).

## 6. BD — EX-POST up days against ex-post down days, 09:50 (description only; DEV-score)

Share of D25 names with the fact; 54 ex-post up / 35 ex-post down sessions (flat: 86, last column). Known only at
16:00: never a condition.

| fact | up days % | down days % | diff | w/o best | w/o top 2 | t | carry t | flat days % |
|---|---|---|---|---|---|---|---|---|
| F10 under VWAP | 55.0 | 47.7 | +7.38 | 6.61 | 5.88 | 1.85 | 1.80 | 54.1 |
| F15 not easy to borrow | 24.2 | 16.8 | +7.35 | 6.45 | 5.58 | 2.54 | 2.84 | 15.3 |
| F7 run-up | 10.1 | 5.0 | +5.05 | 4.18 | 3.36 | 2.37 | 2.46 | 10.7 |
| F13 leveraged / inverse | 6.7 | 4.2 | +2.51 | 1.88 | 1.39 | 1.36 | 1.28 | 3.1 |
| F14 restricted | 5.3 | 2.9 | +2.40 | 2.05 | 1.84 | 2.38 | 2.28 | 4.6 |
| F12 not common | 27.8 | 25.7 | +2.06 | 0.85 | −0.25 | 0.44 | 0.42 | 21.8 |
| F9 weaker than sector | 15.6 | 14.6 | +0.93 | 0.39 | 0.06 | 0.35 | 0.34 | 17.5 |
| F4 gap down | 5.9 | 5.6 | +0.25 | −0.09 | −0.45 | 0.18 | 0.18 | 8.6 |
| F5 gap up | 10.4 | 11.0 | −0.53 | −0.33 | −0.13 | −0.16 | −0.14 | 12.2 |
| F11 at the low | 22.2 | 22.9 | −0.71 | −0.29 | 0.14 | −0.20 | −0.21 | 21.5 |
| F8 sector down, SPY up | 11.5 | 12.8 | −1.32 | −1.10 | −0.88 | −0.31 | −0.33 | 17.8 |
| F6 heavy drop yesterday | 2.2 | 3.9 | −1.74 | −1.70 | −1.65 | −1.37 | −1.44 | 2.9 |

0 of 12 over the bar. Up-day down-movers are not visibly a different animal at 09:50 on these facts; the leads
(more hard-to-borrow / non-common names, more restricted names, more names after a run-up) all point at
funds, inverse products and extended names, not at a tradable common-stock short.

## 7. BT — timing (description; by EX-POST day type; DEV-score)

| row | all (175) | ex-post up (54) | flat (86) | down (35) | up − down | t / carry t |
|---|---|---|---|---|---|---|
| BT1 whole-day down-movers: median share of the open-to-low fall made by 09:49 | 28.7% | 31.3% | 30.3% | 20.9% | +10.3 | 3.72 / 3.68 |
| BT2 the same by 10:29 | 46.8% | 47.4% | 49.4% | 39.5% | +7.9 | 2.46 / 2.64 |
| BT3 D25_950 names with >= 1 ATR14 of fall left after the 09:51 open | 55.5% | 49.1% | 52.5% | 72.8% | −23.7 | −4.38 / −3.80 |
| BT4 D25_1030 names with >= 1 ATR14 left after the 10:31 open | 40.9% | 34.1% | 37.4% | 59.7% | −25.5 | −4.46 / −3.72 |

The only rows of this lane with a large, bar-clearing day-type difference, and it is the unhelpful one: on
ex-post up days the day's top-25 down-moves are **smaller and earlier**. About half of the 09:50-anchored list
(12 names a session) and a third of the 10:30 list (8-9 names) still have 1 ATR (= 4R at 1R = 0.25 ATR) to fall
after the entry open, against 18 and 15 names on down days. This is description (the type is known at 16:00) and
it is before any shortability filter (lane C, K2). It is the capture ceiling for a down list on an up day.

## 8. Exploratory, post-hoc (counted: 33; none can be a finalist) — `analyst_b/dev_posthoc_*.csv`

- **PH1, common stocks only (movers 3,307 and pool both common), 09:50.** The marks hold without funds: gap up
  +7.69 (t 11.9 / 8.4; precision 16.9% vs base 2.39%), gap down +4.41 (t 7.8 / 6.8; 13.8%), weaker than sector
  +4.63 (t 4.8 / 4.5; 5.6%), run-up weaker at +2.22 (t 3.1 / 2.9: under the bar, so part of F7 is leveraged
  products). F6, F8 still nothing. BB among common stocks: under VWAP +6.07 (55% vs 48%; t 3.74 / carry 2.98:
  carry under the bar), at the low +3.30 (t 2.81 / 2.50), restricted −1.36 (t −2.84 / −3.43: more on the up list).
  Gap down −1.28 (t −1.7): still no side.
- **PH2, matched on the signed-gap quintile as well (the statistics skeptic's question), 09:50.** 97 of 4,375
  movers lose their control (2.2%). Gap rows survive because the facts sit in the tail inside the end quintiles
  (F4 +4.63, F5 +7.38). **Weaker than sector gets stronger (+6.10, t 7.95 / 7.23)**, run-up +4.76 (t 5.3 / 4.6),
  restricted +1.93 (t 5.0 / 5.1), F8 and F6 still nothing (−0.20, +0.14).
- **Matcher diagnostic:** `or20` percentile of movers 0.72, first control 0.72, other controls 0.71; 51% of movers
  are in the top `or20` quintile (item 6 above).

## 9. What this means for the holdout pass and for the other lanes

- Expect the holdout BA table to repeat F4, F5, F7, F9 (and F11 / F14 at 10:30) as "marked", and the BB table to
  show no side. If the holdout shows a side for a price fact, it is a surprise against a DEV null and needs the
  |t| >= 3.2 lead rule, not a result.
- Mechanism M1 ("own reasons leave marks") is half right on DEV: the marks exist (gap, relative weakness to
  sector) but they are the marks of a name **in play**, shared by the up list. The sector-rotation form of M1
  (sector fund down while SPY is up) finds nothing. Lane A's NC1 (up-list mirror) is therefore the decisive
  control for the WHO verdict; this table predicts NC1 will show a large share of any gain is side-free.
- Optimistic next steps that stay inside the rules: (a) the catalyst facts F1-F3 and B1 are the only untested
  candidates for a real side signal — they are scored once on the holdout; (b) "under VWAP at 09:50" among common
  stocks (55% vs 48%) is the only price lean worth a registered re-test, as a tie-breaker inside a who-list, not
  as a signal; (c) "weaker than its sector fund" strengthens after gap matching and is a clean WHO feature for
  Move Hunt whatever the side.
- No setup is proposed from this lane. No day-type switch, gate or hedge is proposed.

## 10. Frozen artefacts and the holdout script

- `code/analyst_b_anatomy.py` (sha256 `e14d2033d0b1…`, full hash in `analyst_b/frozen_spec.json`). One script,
  split as argument:
  `python code/analyst_b_anatomy.py holdout --data /home/user/kh06-scratch --out holdout/analyst_b` — ONCE.
  It scores all 100 lane-B configurations (F1-F15 x BA / BB at both anchors, BC, BD; BT; B1 with Y1-Y6 and the
  verdict; B1m; B1 by S950 state and by ex-post type; P1; P2), by bar tier, joins the DEV sign from
  `analyst_b/dev_*.csv`, and labels a row "marked" only when |day t| and |carry t| >= 3.03 with the same sign.
  `--posthoc` adds PH1 / PH2 (counted, exploratory). The freezer may import its functions instead.
- `analyst_b/frozen_spec.json` (definitions, bars, matcher, sha256 of the script and of every DEV table, the
  matching-residual caveat), `analyst_b/dev_{MDE,match_counts,P2,BA,BB,BC,BD,BT}.csv`, `dev_posthoc_*.csv`,
  `dev_meta.json` (configuration count), `dev_run.log`.
- Things the freezer / skeptics should know:
  1. The registered F3 row = live-ingested sessions (from 2026-10-19); back-filled sessions are printed as a
     separate sub-row and are never a substitute. The peer-map grouping of F2 is one sub-row of BA-F2-950
     (`holdout_BA_F2_peermap.csv`), not an extra configuration.
  2. B1m uses the same ">= 3 marked names" session rule as B1 (PREREG states it for B1 only).
  3. "Best day" for two-group rows (BC, BD) = the favoured group without its most helpful session; best-day share
     is not defined there.
  4. The holdout path was exercised only through a dry run with random catalyst flags and fake tiers on DEV rows;
     column names of the holdout files were checked from the parquet schema (no values read).
  5. Read every holdout BA row beside its P2 row (item 6): under about 2 points = matching residual.
- Not committed, not pushed (parallel analysts share the worktree). Files touched: only `ANALYST_B.md`,
  `analyst_b/*`, `code/analyst_b_anatomy.py`.
