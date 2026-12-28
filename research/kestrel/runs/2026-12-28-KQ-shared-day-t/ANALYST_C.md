Educational only — not financial advice

# KQ-02 shared-day t — ANALYST C: placebo calibration and the leaderboard null

Run 2026-12-28-04 KQ. Research only, a statistics-tool study: no setup verdicts, no ranking, no rule change.
**Source: Live** closed lots (paper accounts), **R after LR8 costs**; every placebo / null figure is **"Live, resampled
sessions"** (whole sessions redrawn or sign-flipped; nothing simulated). Arena = Testing A-H + Setup Generator as one
pool, no account leads; Graveyard separate and never a positive.
**Rule-change note (applies to every table below):** ARENA rulebook from session 12-02 (1R = 0.125% of equity, −2R
per-setup daily stop, 400 slots, SHOCK-V) — W-ALL pools two regimes and is never one regime; LR8 costs re-costed on
one basis for the whole window; 17 / 29 / 27 ledger entries effective 11-12 / 11-17 / 11-19; HALT-SCALE 12-03 and
lineup moves 12-03 / 12-09 / 12-15 / 12-21.

Independence: I did not read ANALYST_A.md / ANALYST_B.md, `code/shared_day_boot.py`, or any `a_*` / `b_*` file.

## DEVIATIONS (stated first)

No K or B was reduced: K = 2,000 worlds (PL1, PL2, PL3), K = 1,000 (PL4), inner B = 999, nulls B = 9,999 × 5 seeds.
1. **(f2) inside placebo worlds.** Windows with more than 17 sessions use 9,999 random whole-day sign flips for every
   unit, including units with 15-17 active sessions (prereg: all 2^D patterns when D <= 17). W-POST uses all 131,072
   patterns. Effect: Monte-Carlo noise only.
2. **Which worlds score a unit (prereg silent).** A unit is scored in a PL2 / PL3 world only if the world holds >= 8
   distinct active sessions of that unit (the prereg's validity rule, applied to worlds); a (d) p-value needs >= 200
   valid inner draws. Share of worlds scored: 100% for book / side / origin × side (99.8% in W-POST); 98-99% on average for FG, FG × SIDE
   and SETUP (lowest unit 88%).
3. **(b) for a single setup equals (c)** read against 1.96; shown, not a separate test. **(e) is not defined** for a
   single setup. (e) falls back to the session-clustered SE when V_setup < V_cell or V <= 0: 58-82% of PL1 worlds,
   0.1% (arena book, PL2) to 53% (Graveyard families, PL2) — so (e) is mostly (f1) in sign-flip worlds.
4. **PL4** leaves out the 7 two-sided setups (304 lots): they have no "rest of the same side".
5. **Seeds.** Each population-window run restarts the world stream at 2026122821 and the inner stream at 2026122822;
   N1, N2, N3 are drawn one after the other from one generator per seed (2026122831..35); PL4 uses 2026122823 for
   labels and inner draws. The third inflation estimate has one world seed (K = 2,000; its own Monte-Carlo error is
   about ±1.6% of the value), not a 5-seed spread.
6. **Not done by C:** the SYN synthetic check and the open-implementation formula check (prereg gives them to the
   tool owner). My substitute is `code/c_selftest.py`: every fast statistic against a slow lot-by-lot rebuild of one
   resampled world and one nested draw (largest difference 2e-15).
7. `scipy` (t quantiles only) was installed in scratch, outside the repo; `c_placebo.py` and `c_pl4.py` need it.

Panel check (INFRA): 47,822 lots counted once; arena 31,831 / 24,865 / 6,966 lots in 57 / 40 / 17 sessions; Graveyard
15,991 in 46; every one of the eligible units reproduces its frozen lot and active-session count
(119 / 79 / 29 arena, 54 Graveyard W-ALL). The 31-setup W-POST descriptive set reproduces.

## In plain words (5 lines)

1. MCF's day-clustered t is honest: on worlds with a known answer it false-alarms 4.2-5.4% of the time for the arena
   book (target 5%), and its error bar matches the true spread to within 1% (ratio 1.005).
2. The lot-level t is too big by about ×6.7 for the arena book and the setup-day t by about ×1.3; on no-edge worlds
   they "find" something 78-91% and 14-25% of the time.
3. **Failure:** the day bootstrap does NOT work for the lot-weighted average of the arena book — 0.4% false alarms in
   one placebo, 12.0% in the other (bar 3-8%). It works for the day-weighted and setup-day averages (4.3-5.6%).
4. "How many setups have t above 2" is 1.25× more variable than an independent reading says, because setups share
   days. The arena board shows 1 setup above +2 (no-edge band 0-6) and 9 below −2 (band 0-6, p 0.008).
5. When good and bad days come in runs, the W-ALL book's day t false-alarms about 9% — but not in the one-regime
   W-PRE window (5.9%), so this looks like the 12-02 rule change, not a day-to-day carry-over (post hoc).

## Headline numbers (arena, Live, resampled sessions, R after LR8 costs)

| | number | reading |
|---|---|---|
| **H6** selection inflation, W-ALL (sd of count(t > 2), N1 ÷ N2) | **1.247** (5 seeds 1.230-1.264) | >= 1.15: the count needs a joint band |
| H6 companion: 95th pct of max t, N1 vs N2 | 5.30 vs 5.29 (seeds 5.26-5.35 / 5.27-5.32) | the same; the best-t line is not moved by shared days |
| **H7** size of (d) L = 1, book, W-ALL, PL1 / PL2 — theta_day | **4.30% / 4.85%** | holds |
| H7 — theta_cell | 4.90% / 5.55% | holds |
| H7 — theta_lot | **0.35% / 12.05%** | FAILS both ways (outside 3-8 and outside 2-10) |
| H7, mean over the 4 pooled classes (43 units), PL1 / PL2 | day 4.78 / 4.87; cell 4.90 / 4.86; lot 4.56 / 7.94 | holds (lot: mean inside, units range 0-17% / 2-40%) |
| **H8** size of (c) vs t(D − 1), book, W-ALL, PL1 / PL2 | **4.25% / 5.35%** | holds |
| H8, W-PRE book | 4.65% / 5.35% | holds |
| H8, pooled classes / SETUP class, W-ALL | 5.12 / 5.25 and 5.03 / 5.94 | holds |
| **C's H1 analogue** IR_a, book W-ALL (sd of theta_lot over PL2 worlds ÷ mean naive SE) | **6.72** | lot-level t far too big |
| **C's H2 analogue** IR_b, book W-ALL | **1.31** | setup-day t too big |
| **C's H3 analogue** IR_c, book W-ALL | **1.005** | day t honest |
| **C's H4 analogue**, book W-PRE: IR_a / IR_b / IR_c | **6.77 / 1.29 / 1.007** | same reading in the one-regime window |

Monte-Carlo noise on a size at K = 2,000 is about ±0.5 point. H1-H5 proper belong to analyst A.

## Failures and limits first

- **The session bootstrap-t is not calibrated for the lot-weighted average (theta_lot) of a big pooled unit.**
  Arena book W-ALL: 0.35% (PL1, far too few) and 12.05% (PL2, far too many; 11.6 of the 12.0 points are "too high").
  W-PRE: 0.75% / 11.40%. Sides: 2.0% / 8.9%. Origin × side: 2.8% / 10.3%. The same failure shows in my separate
  implementations of the other session-clustered tests on theta_lot under PL2 — (f1) CR1 13.2% and (f2) sign-flip
  12.0% for the book — so it is the estimator, not the bootstrap code. Post hoc context (not pre-registered): 3
  sessions carry 76% of the book's session-clustered variance in W-ALL (79% in W-PRE), although the lot count is not
  concentrated (G_eff 41 of 57). When a redrawn world misses those days its average AND its error bar shrink
  together, and the test over-rejects on one side. By the letter of PREREG section 9 the FAIL line reads "(d) L = 1
  size for the arena W-ALL book outside 2-10% under PL2": true for theta_lot (12.05%), not for theta_day (4.85%) or
  theta_cell (5.55%). The prereg does not say which estimator that line means; the integrator must decide. My
  reading: no session-clustered p-value on the lot-weighted book average should be quoted; the day-weighted one is fine.
- **(f1) CR1 vs t(D − 1) runs hot on small units** even in sign-flip worlds: FG 9.1%, FG × SIDE 8.7%, SETUP 11.1%
  (arena W-ALL PL1; W-PRE 12.1 / 10.6 / 11.8). Lot-weighted again.
- **Block worlds (PL3, W-ALL):** every L = 1 test on the book runs hot: (c) vs t(D − 1) 9.3%, (d) theta_day 9.0%,
  theta_cell 8.0%; the L = 3 bootstrap only partly repairs it (8.1% / 8.8%, lot 9.7%). Pooled classes are fine
  (4.3-6.8% at L = 1; 6.0-8.3% at L = 3). So the registered PL3 does NOT show (d) L = 3 holding 3-8% for the book.
- **A setup's (c) range is wide:** the SETUP-class mean size is fine, but single units range 0.4-6.3% (PL1) and
  3.9-31.0% (PL2) in arena W-ALL: a record carried by one or two days can make any day-level test misbehave in the
  redrawn worlds. No unit is named.
- **(e) two-way** is conservative for the Graveyard (book 1.6%, families 2.0% under PL2) and one-sided for the arena
  book under PL2 (5.7% too high / 0.2% too low).
- A bootstrap cannot show a kind of day the 57 sessions never held: every band is a floor on the uncertainty.

## Section 6 — calibration: size at nominal 5% (% of placebo worlds rejecting)

Mean over the units of a class. POOLED4 = SIDE + ORIGIN × SIDE + FG + FG × SIDE together. Full per-class mean, range
and the too-high / too-low split: `results/c_size_by_class.csv`; per unit: `results/c_pl*_tests.csv`. Bar: 3-8%.
Tests: a = lot t vs 1.96; b = setup-day t vs 1.96; c = day t; d = day bootstrap-t (inner B = 999); e = two-way
cluster; f1 = CR1 vs t(D − 1); f2 = whole-day sign-flip bootstrap-t. (f2) under PL1 is exact by construction: not
informative there.

**Arena W-ALL** (57 sessions; 1 book, 2 sides, 4 origin × side, 15 FG, 22 FG × SIDE, 75 setups). Live, resampled sessions.

| test | PL1 BOOK | PL1 POOLED4 | PL1 SETUP | PL2 BOOK | PL2 POOLED4 | PL2 SETUP |
|---|---|---|---|---|---|---|
| a lot t, 1.96 | 91.0 | 53.3 | 35.1 | 77.6 | 46.6 | 28.4 |
| b setup-day t, 1.96 | 24.9 | 18.0 | (= c) 6.4 | 13.9 | 16.4 | (= c) 7.3 |
| c day t, flat 2.0 | 4.3 | 5.6 | 5.9 | 5.4 | 5.7 | 6.8 |
| c day t, t(D − 1) | 4.3 | 5.1 | 5.0 | 5.4 | 5.3 | 5.9 |
| d theta_lot | **0.4** | 4.6 | 6.2 | **12.0** | 7.9 | **8.6** |
| d theta_cell | 4.9 | 4.9 | 4.6 | 5.6 | 4.9 | 5.2 |
| d theta_day | 4.3 | 4.8 | 4.6 | 4.9 | 4.9 | 5.2 |
| e two-way | 3.5 | 4.0 | n/a | 5.9 | 5.2 | n/a |
| f1 CR1, t(D − 1) | 3.6 | **8.3** | **11.1** | **13.2** | **9.9** | **11.0** |
| f2 theta_lot | (4.5) | (5.0) | (5.0) | **12.0** | 8.0 | 7.8 |
| f2 theta_day | (4.2) | (5.2) | (5.1) | 5.2 | 5.2 | 5.8 |

Ranges over units (arena W-ALL, PL2): d theta_day 2.7-6.6% (pooled), 2.9-30.9% (setups); c vs t(D − 1) 4.3-6.9%
(pooled), 3.9-31.0% (setups); d theta_lot 2.1-40.2% (pooled), 3.1-39.1% (setups). Too-high / too-low split is even for
every day-weighted test (for example c vs t(D − 1), book: 2.8 / 2.5 under PL2); it is one-sided for the lot-weighted
tests under PL2 (d theta_lot book 11.6 / 0.4).

**Arena W-PRE** (40 sessions, the one-regime window; 79 units).

| test | PL1 BOOK | PL1 POOLED4 | PL1 SETUP | PL2 BOOK | PL2 POOLED4 | PL2 SETUP |
|---|---|---|---|---|---|---|
| a | 91.8 | 57.6 | 37.6 | 79.2 | 49.9 | 30.2 |
| b | 26.0 | 19.0 | 6.3 | 12.6 | 17.1 | 6.8 |
| c flat 2.0 | 5.3 | 5.4 | 5.8 | 5.6 | 6.0 | 6.3 |
| c t(D − 1) | 4.7 | 4.9 | 5.0 | 5.4 | 5.4 | 5.4 |
| d theta_lot | **0.8** | 4.0 | 6.2 | **11.4** | **8.7** | **9.3** |
| d theta_cell | 4.6 | 4.5 | 4.6 | 3.3 | 4.9 | 4.9 |
| d theta_day | 4.8 | 4.4 | 4.6 | 5.1 | 5.1 | 4.9 |
| e | 4.0 | 6.7 | n/a | 6.2 | 6.5 | n/a |
| f1 | 4.2 | **10.2** | **11.8** | **13.0** | **11.2** | **11.8** |
| f2 theta_lot | (5.0) | (4.9) | (5.0) | **11.3** | **8.6** | **8.2** |
| f2 theta_day | (4.9) | (5.0) | (5.0) | 5.2 | 5.4 | 5.4 |

**Arena W-POST** (17 sessions since ARENA; 29 units, only 6 setups). Reported in full; cannot move the verdict.

| test | PL1 BOOK | PL1 POOLED4 | PL1 SETUP | PL2 BOOK | PL2 POOLED4 | PL2 SETUP |
|---|---|---|---|---|---|---|
| a | 48.8 | 51.0 | 32.5 | 44.5 | 46.6 | 31.0 |
| b | 18.5 | 21.8 | 6.8 | 8.9 | 19.8 | 7.5 |
| c flat 2.0 | 5.8 | 6.1 | 6.2 | 6.7 | 7.1 | 7.0 |
| c t(D − 1) | 4.6 | 4.8 | 4.9 | 5.6 | 5.8 | 5.8 |
| d theta_lot | **2.0** | 5.4 | 5.8 | 3.7 | 6.8 | 5.2 |
| d theta_cell | 4.5 | 4.8 | 4.4 | 5.1 | 4.7 | 5.2 |
| d theta_day | 4.2 | 4.3 | 4.4 | 4.2 | 4.9 | 5.2 |
| e | 3.5 | 5.8 | n/a | **1.0** | 4.5 | n/a |
| f1 | 4.2 | 7.5 | 7.4 | 5.2 | **8.6** | 7.6 |
| f2 theta_lot | (4.3) | (5.0) | (4.9) | 5.8 | 6.3 | 6.0 |
| f2 theta_day | (4.8) | (4.9) | (4.9) | 5.3 | 5.7 | 5.7 |

Read at 17 sessions: the day bootstrap on the day-weighted and setup-day averages holds its size (4.2-5.2%), so the
fallback "use the sign-flip p" is not forced; the flat 2.0 line runs 1.0-1.3 points hotter than t(D − 1) (still
inside 3-8%).

**Graveyard W-ALL** (46 sessions; 54 units). Separate population; cannot move the verdict.

| test | PL1 BOOK | PL1 POOLED4 | PL1 SETUP | PL2 BOOK | PL2 POOLED4 | PL2 SETUP |
|---|---|---|---|---|---|---|
| a | 61.9 | 57.4 | 41.7 | 49.0 | 52.6 | 37.2 |
| b | 18.6 | 13.0 | 6.2 | 7.8 | 11.6 | 7.7 |
| c flat 2.0 | 5.3 | 5.4 | 5.7 | 4.9 | 5.7 | 7.3 |
| c t(D − 1) | 5.0 | 4.8 | 4.7 | 4.6 | 5.2 | 6.2 |
| d theta_lot | 5.0 | 4.4 | 5.0 | 4.8 | 5.5 | 6.8 |
| d theta_cell | 5.2 | 4.4 | 4.2 | 4.6 | 4.9 | 5.4 |
| d theta_day | 5.1 | 4.5 | 4.2 | 4.4 | 4.9 | 5.4 |
| e | 4.7 | **2.9** | n/a | **1.6** | **2.3** | n/a |
| f1 | 5.1 | 6.7 | **8.3** | 5.4 | 7.5 | **9.1** |
| f2 theta_lot | (5.1) | (4.9) | (4.8) | 5.1 | 5.4 | 6.4 |
| f2 theta_day | (5.1) | (4.8) | (4.9) | 4.7 | 5.2 | 6.1 |

**PL3 block world** (arena W-ALL, worlds drawn in runs of mean length 3; 14 tests). Live, resampled sessions.

| test | BOOK | SIDE | ORIGIN × SIDE | FG | FG × SIDE | SETUP |
|---|---|---|---|---|---|---|
| a / b | 76.5 / 17.8 | 79.6 / 41.1 | 73.1 / 30.7 | 34.5 / 11.3 | 39.0 / 12.4 | 26.2 / 6.6 |
| c flat 2.0 / t(D − 1) | **9.3 / 9.3** | 7.3 / 7.3 | 6.3 / 6.2 | 5.3 / 4.9 | 5.3 / 4.9 | 6.2 / 5.4 |
| d L = 1: lot / cell / day | **11.2** / 8.0 / **9.0** | 7.8 / 5.8 / 7.0 | **8.8** / 4.8 / 6.0 | 6.5 / 4.5 / 4.6 | 6.6 / 4.0 / 4.7 | 7.9 / 4.9 / 4.9 |
| d L = 3: lot / cell / day | **9.7 / 8.8 / 8.1** | 7.8 / 6.9 / 7.2 | **10.4** / 6.4 / 6.4 | 7.9 / 6.2 / 5.9 | **8.2** / 5.8 / 5.9 | **9.5** / 6.5 / 6.5 |
| e / f1 | 7.3 / **11.9** | 6.3 / **8.9** | 7.6 / **10.8** | 4.1 / 7.5 | 4.3 / **8.1** | n/a / **9.8** |
| f2 lot / day | **11.7 / 9.3** | **8.4** / 7.1 | **9.5** / 6.2 | 6.5 / 4.9 | 6.7 / 4.9 | 7.1 / 5.3 |

**PL4 shuffled family labels** (arena W-ALL, K = 1,000 worlds, 19,782 pseudo-group contrasts, about 20 per world).

| test of "group minus the rest of its side" | size | too high / too low | Monte-Carlo SE |
|---|---|---|---|
| Welch lot-level t | **51.9%** | 25.6 / 26.4 | 0.3 |
| day-paired t vs t(D − 1) | 6.0% | 3.0 / 3.0 | 0.2 |
| day bootstrap-t on the mean daily difference | 5.6% | 2.8 / 2.8 | 0.2 |

A family that is a random handful of setups looks "different from its side" half the time on a lot-level t. The two
day-level tests hold (6.0%, 5.6%); in 70% / 67% of worlds at least one of the ~20 pseudo-families still trips them,
which is what 20 tests at 5% give.

## The third inflation estimate (C's H1-H4 analogues)

IR = sd of the estimator across the 2,000 PL2 worlds ÷ mean naive SE in those worlds (÷ the real sample's naive SE in
brackets). Live, resampled sessions, L = 1. Bands: >= 1.15 inflated; 0.90-1.10 honest.

| unit, window | IR_a lot t | IR_b setup-day t | IR_c day t |
|---|---|---|---|
| **arena book, W-ALL** | **6.72** (6.74) | **1.31** (1.31) | **1.005** (0.991) |
| arena long, W-ALL | 5.84 (5.85) | 2.25 (2.24) | 1.026 (1.015) |
| arena short, W-ALL | 11.34 (11.36) | 2.44 (2.44) | 1.023 (1.008) |
| **arena book, W-PRE** | **6.77** (6.78) | **1.29** (1.29) | **1.007** (0.984) |
| arena long, W-PRE | 5.83 (5.83) | 2.27 (2.25) | 1.029 (1.003) |
| arena short, W-PRE | 11.31 (11.36) | 2.43 (2.42) | 1.024 (0.995) |
| arena book, W-POST | 2.57 (2.57) | 1.15 (1.15) | 0.989 (0.943) |
| arena long / short, W-POST | 4.89 / 4.77 | 1.96 / 2.12 | 1.028 / 1.014 |
| Graveyard book, W-ALL | 2.93 (2.93) | 1.11 (1.10) | 0.994 (0.971) |
| Graveyard long / short, W-ALL | 5.49 / 4.33 | 1.65 / 1.64 | 0.999 / 0.993 |

By class (PL2, `results/c_ir_placebo.csv`), median IR and share of units inside 0.80-1.25:

| class, window | n | IR_a median (5-95%) | IR_b median (5-95%) | IR_c median (5-95%) | IR_c inside 0.80-1.25 |
|---|---|---|---|---|---|
| arena FG × SIDE, W-ALL | 22 | 2.27 (1.28-5.57) | 1.22 (1.04-1.77) | 1.004 (0.986-1.035) | 100% |
| arena SETUP, W-ALL | 75 | 1.62 (0.98-4.77) | = c | 1.014 (0.986-1.053) | 100% |
| arena FG × SIDE, W-PRE | 18 | 2.59 (1.33-7.63) | 1.23 (1.01-1.73) | 1.021 (0.992-1.048) | 100% |
| arena SETUP, W-PRE | 42 | 1.79 (1.00-5.22) | = c | 1.011 (0.973-1.040) | 100% |
| arena FG × SIDE / SETUP, W-POST | 8 / 6 | 2.50 / 1.83 | 1.38 / = c | 1.025 / 1.018 | 100% |
| Graveyard FG × SIDE / SETUP, W-ALL | 13 / 25 | 2.81 / 2.42 | 1.13 / = c | 1.006 / 1.016 | 100% |

Even a single setup's lot-level t is too big (median ×1.6 arena, ×2.4 Graveyard): its own lots inside a session move
together. The day t does not need a correction in any class.

## Section 5 — the leaderboard null

Statistic: each eligible setup's day t. Nulls (no setup has edge): N1 joint day bootstrap, N2 separate dates per
setup, N3 joint whole-day sign flip; B = 9,999, 5 seeds averaged (p range over seeds in `results/c_sel_summary.csv`,
per seed in `c_sel_seeds.csv`). p = share of null draws at or beyond the observed value in the direction of the row.
Both tails shown because the arena's average R is negative. Live / Live, resampled sessions; R after LR8 costs.
No setup is named and none of this is a setup verdict.

**Arena W-ALL, 75 setups** (two regimes pooled; setups dropped per N1 draw for < 8 distinct days: 1.8%).

| summary | observed | N1 mean (5-95%) | N1 p | N2 mean (5-95%) | N2 p | N3 mean (5-95%) | N3 p |
|---|---|---|---|---|---|---|---|
| max t | 2.44 | 3.16 (1.76-5.30) | 0.70 | 3.24 (1.93-5.29) | 0.75 | 2.59 (1.73-3.72) | 0.54 |
| min t | −2.69 | −2.95 (−4.61 to −1.72) | 0.46 | −3.03 (−4.63 to −1.87) | 0.50 | −2.59 (−3.70 to −1.74) | 0.37 |
| count t > 2 | 1 | 2.57 (0-6) | 0.88 | 2.58 (0-5) | 0.93 | 2.15 (0-5) | 0.84 |
| count t > 1.5 | 1 | 5.72 (1-11) | 0.99 | 5.73 (2-10) | 1.00 | 5.54 (1-11) | 0.99 |
| count t < −2 | 9 | 2.34 (0-6) | 0.008 | 2.34 (0-5) | 0.001 | 2.17 (0-5) | 0.003 |
| count t < −1.5 | 20 | 5.54 (1-11) | < 0.001 | 5.54 (2-9) | < 0.001 | 5.55 (1-11) | < 0.001 |

- **Selection inflation (H6) = 1.247** (seeds 1.230-1.264): sd of count(t > 2) is 1.93 with shared days kept vs 1.55
  with separate dates. The lower tail gives the same (count t < −2: 1.253). With the sign-flip null in place of the
  day bootstrap the ratio is 1.105 (post hoc read-out), so the size of the effect is 1.10-1.25 depending on the null.
- The joint 5-95% band for count(t > 2) is 0-6 against 0-5 independent: one more setup at the top of the band. The
  mean count does not change (2.6 of 75 = 3.4%).
- 95th percentile of max t: 5.30 (N1) vs 5.29 (N2) — no difference. Both are fat-tailed (setups that keep only 8-12
  distinct days in a draw give wild t's); the sign-flip null, which keeps every setup's days, puts it at 3.72. A best
  t of 2.44 is unremarkable under all three.
- **L = 3 sensitivity** (N1 with blocks): count t > 2 mean 2.30 (0-6), p 0.82; count t < −2 mean 2.10 (0-6), p 0.012;
  max t 95th pct 4.91; sd ratio vs N2 1.295 (post hoc read-out). Same reading.
- **Romano-Wolf step-down adjusted p on |t|** (N1 draws; column in `results/c_romano_wolf_arena_ALL.csv`, sorted by
  name, not ranked): 10 of 75 setups have |t| > 2 (3.75 expected by chance at 5%); **0 of 75** have an adjusted
  p < 0.10; the smallest adjusted p is 0.77 (5 seeds 0.76-0.77). "Not significant after adjustment" is NOT evidence
  of no edge and is not a verdict; power is low at 57 sessions.
- What the board says as a whole: no surplus of positive day t's over a no-edge world (1 vs 2.6 expected), and a
  surplus of negative ones (9 vs 2.3, 20 vs 5.5 below −1.5). That is a statement about the pool (its average R is
  negative), not about any setup.

**Arena W-PRE, 42 setups** (before ARENA; dropped per draw 1.5%).

| summary | observed | N1 mean (5-95%) | N1 p | N2 mean (5-95%) | N2 p | N3 mean (5-95%) | N3 p |
|---|---|---|---|---|---|---|---|
| max t | 1.50 | 2.44 (1.40-4.00) | 0.92 | 2.52 (1.55-4.02) | 0.96 | 2.31 (1.43-3.46) | 0.93 |
| min t | −2.66 | −2.38 (−3.81 to −1.39) | 0.29 | −2.48 (−3.84 to −1.55) | 0.32 | −2.32 (−3.47 to −1.43) | 0.25 |
| count t > 2 | 0 | 1.32 (0-4) | 1.00 | 1.32 (0-3) | 1.00 | 1.23 (0-4) | 1.00 |
| count t > 1.5 | 0 | 3.11 (0-7) | 1.00 | 3.11 (1-6) | 1.00 | 3.11 (0-7) | 1.00 |
| count t < −2 | 4 | 1.30 (0-4) | 0.074 | 1.30 (0-3) | 0.039 | 1.24 (0-4) | 0.057 |
| count t < −1.5 | 9 | 3.13 (0-7) | 0.019 | 3.12 (1-6) | 0.003 | 3.13 (0-7) | 0.016 |

Selection inflation 1.209 (seeds 1.195-1.223); max t 95th pct 4.00 vs 4.02. Note how the shared-day band changes a
reading: count t < −2 = 4 is p 0.039 read independently and p 0.074 with shared days kept.

**Graveyard W-ALL, 25 setups** (separate; dropped per draw 1.6%). Observed: max t 0.83, min t −2.93, 0 above +1.5,
10 below −2, 13 below −1.5. N1: count t > 2 mean 0.82 (0-3); count t < −2 mean 0.94 (0-3), p < 0.001 under all three
nulls; max t p 0.99 (N1). Selection inflation 1.337 (seeds 1.320-1.350); max t 95th pct 3.66 vs 3.88.

**Arena W-POST, 31 setups with >= 30 lots and >= 8 active sessions — descriptive, cannot tell yet, never a verdict**
(17 sessions since ARENA; sign-flip nulls only).

| summary | observed | joint flip mean (5-95%) | p | independent flip mean (5-95%) | p |
|---|---|---|---|---|---|
| max t | 1.03 | 2.34 (1.27-3.77) | 0.99 | 2.40 (1.41-3.81) | 1.00 |
| min t | −3.87 | −2.34 (−3.82 to −1.27) | 0.048 | −2.40 (−3.79 to −1.43) | 0.046 |
| count t > 2 | 0 | 1.10 (0-3) | 1.00 | 1.10 (0-3) | 1.00 |
| count t > 1.5 | 0 | 2.52 (0-6) | 1.00 | 2.52 (0-5) | 1.00 |
| count t < −2 | 4 | 1.10 (0-3) | 0.042 | 1.11 (0-3) | 0.024 |
| count t < −1.5 | 8 | 2.50 (0-6) | 0.015 | 2.52 (0-5) | 0.003 |

sd ratio joint / independent 1.145 (seeds 1.124-1.154). At 17 sessions the 5% line for one day t is 2.12, not 2.0.

## Post hoc, not pre-registered (counted: 56 figures; none can move the verdict)

- **PL3 on arena W-PRE** (14 tests + 9 ratios; K = 2,000). Book: (c) vs t(D − 1) 5.9%, (d) theta_day 5.6%, theta_cell
  8.8%, theta_lot 8.0%; (d) L = 3: 7.0% / 10.0% / 7.6% (day / cell / lot). Pooled classes: (c) 4.4%, (d) theta_day 4.1%.
- **Block-world spread ratios** (sd of the estimator over PL3 worlds ÷ mean naive SE; 9 + 9 figures): book IR_c at
  L = 3 is **1.20 in W-ALL** (long 1.08, short 1.12) but **1.04 in W-PRE** (long 0.97, short 0.97). IR_a 6.42 / 6.30,
  IR_b 1.45 / 1.54. Reading: the extra day-to-day dependence in W-ALL is what a level shift at 12-02 looks like to a
  block bootstrap (avg R per lot −0.173 before, −0.027 since, per BUILD.md); inside the one-regime window the day t
  shows no carry-over. If A's registered IR_c at L = 3 for the W-ALL book is also above 1.15, "already honest"
  condition 3 fails on W-ALL for that reason, and the honest statement is "day t is right within a regime; do not
  pool across the 12-02 rule change".
- **Concentration context** (12 figures): G_eff = 41.2 / 28.7 / 15.6 (arena ALL / PRE / POST), 36.9 (Graveyard);
  top-3 sessions' share of the book's session-clustered variance of theta_lot 76% / 79% / 78% / 48%; top-3 sessions'
  share of lots 14% / 18% / 25% / 15%.
- **Extra selection read-outs** (12 figures): sd ratio N3 ÷ N2 (arena ALL 1.105, PRE 1.111, Graveyard 1.212),
  N1 L = 3 ÷ N2 (1.295), and the same ratios for count(t < −2) (`results/c_sel_inflation.csv`).

## What this says for the verdict bars (C's inputs only; the integrator grades)

- **Bar 1 (calibrated):** (d) L = 1 holds 3-8% under PL1 and PL2 in arena W-ALL for the book and for the pooled-class
  mean **when the estimator is the day-weighted or the setup-day average**. It fails for the lot-weighted book
  average (0.35% / 12.05%), which also trips the FAIL wording if that line is read to cover theta_lot.
- **"Already honest" condition 4:** (c) vs t(D − 1) is 4.25% / 5.35% (W-ALL) and 4.65% / 5.35% (W-PRE): holds.
  Conditions 1-2 on my third estimate: IR_c 1.005 / 1.007 (book), 1.02-1.03 (sides), class medians 1.004-1.021 with
  100% of units inside 0.80-1.25: hold. Condition 3 (L = 3): 1.20 for the W-ALL book on my post hoc ratio: does not
  hold in W-ALL, holds in W-PRE (1.04).
- **Separate line asked for by the prereg:** (c) read against a flat 2.0 is 4.3-5.4% for the W-ALL book, 5.6-6.8%
  for SETUP units, and 5.8-7.1% at 17 sessions: hotter than t(D − 1) by about 1 point at 17 sessions, still inside
  3-8%.
- **Selection:** H6 = 1.247 >= 1.15: a count of setups above a t line needs a joint (shared-day) band.
- **Bar 4 / PL3:** (d) L = 3 does not hold 3-8% for the W-ALL book (8.1-9.7%).

## Configurations run

| block | registered for C | run |
|---|---|---|
| Section 6: PL1, PL2 × 4 population-windows × 11 tests | 88 | 88 |
| Section 6: PL3 (arena W-ALL) | 14 | 14 |
| Section 6: PL4 | 3 | 3 |
| Section 6: SYN (2 × 11) | 22 | 0 — not C's (deviation 6) |
| Section 5: 11 null runs × 6 summaries + L = 3 (6) + Romano-Wolf (1) | 73 | 73 |
| C's third inflation estimate (book, W-ALL and W-PRE, 3 estimators) | 6 headline figures | 6 (same ratio also listed for every eligible unit in `c_ir_placebo.csv`) |
| Post hoc, not pre-registered | 0 | 56 figures (section above) |

Registered configurations scored by C: **178** (+ 6 third-estimate headlines); post hoc: **56**. Nothing was re-run
with other settings; smoke tests at K = 40 were overwritten by the K = 2,000 runs and not read for any result.

## Files

- Code: `code/c_common.py` (per-session sufficient statistics, bootstrap-t), `code/c_placebo.py` (PL1 / PL2 / PL3),
  `code/c_pl4.py`, `code/c_select.py` (N1 / N2 / N3, Romano-Wolf), `code/c_report.py` (tables), `code/c_selftest.py`.
- Results: `results/c_pl{1,2,3}_<pop>_<win>_tests.csv` (size per unit × test), `..._theta.csv` (spread of the
  estimators per unit), `c_size_by_class.csv`, `c_ir_placebo.csv`, `c_pl4_arena_ALL.csv`, `c_sel_summary.csv`,
  `c_sel_seeds.csv`, `c_sel_inflation.csv`, `c_romano_wolf_arena_ALL.csv`. All under 2 MB.
- Rerun: `python code/c_placebo.py arena ALL PL2 2000` (and the other 9 runs), `python code/c_pl4.py 1000`,
  `python code/c_select.py`, `python code/c_report.py`. Total compute about 30 minutes of process time on 3 processes.
- Nothing committed, nothing outside this run folder changed; scratch deleted.

Educational only — not financial advice.
