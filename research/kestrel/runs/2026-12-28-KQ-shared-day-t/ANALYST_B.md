Educational only — not financial advice

# KQ-02 Shared-day correlation in our t-stats — ANALYST B (analytic route)

Run 2026-12-28-04 KQ. Source for every number: **Live** (paper lots), **R after LR8 costs**; the bands on the
pairwise averages are **Live, resampled sessions**. Report only: nothing here is a gate, verdict or rule change.
Not read before filing: ANALYST_A.md, ANALYST_C.md, `code/shared_day_boot.py`, any `a_*` / `c_*` file.

**Rule-change note (applies to every table below):** ARENA rulebook from session 12-02 (1R = 0.125% of equity, −2R
per-setup daily stop, 400 slots, one rulebook) — W-ALL pools two regimes and is never one regime; LR8 costs booked
from 11-12 and re-costed here on one basis for the whole window; 17 / 29 / 27 ledger entries effective 11-12 / 11-17 /
11-19; HALT-SCALE 12-03, lineup moves 12-03 / 12-09 / 12-15 / 12-21. Arena = Testing A-H + Setup Generator as one
pool, no account leads. Graveyard is separate and is never a reason to be excited.

**DEVIATIONS from the pre-registration: none in K, B, seeds, windows, thresholds or units.** No count was reduced.
Choices the prereg left open, and extras, are listed in section 9 (all counted).

## In plain words (5 lines)
1. A t computed as if the 31,831 arena lots were independent is about **6.8 times too big** (book, whole window); as if
   the 3,424 setup-days were independent, about **1.3 times too big**. Both are "inflated" on the prereg bands.
2. MCF's day-clustered t cannot be inflated by setups sharing a day: its error bar already uses one number per
   session. My analytic ratio for it is 1.00 by arithmetic, which is an identity, not evidence.
3. One session does a lot of the work: without 11-25 (book −1,202R that day) the lot-level factor drops from 6.8 to 3.9.
4. Longs and shorts move against each other, so the book's setup-day factor (1.3) hides much bigger factors inside
   each side (2.2 long, 2.4 short).
5. Problems found: the lot-weighted session-clustered t is not usable for cuts dominated by one session (15
   unit-windows), and a post hoc check shows mild day-to-day carry-over in the whole-window day means (1.19).

## 0. Failures and limits first
- **H3 analytic is not an independent measurement.** A session-clustered (CR1) error bar on the day-mean estimator is
  algebraically the same number as SE_dayw. The only analytic content is what an L = 1 day bootstrap must return,
  sqrt((D − 1) / D) = 0.991 at 57 sessions. Agreement with A and C on H3 therefore only checks their code.
- **sqrt(deff) under-states H1.** The design-effect route gives 5.35 against 6.82 from the standard errors (deff is
  62% of the squared SE ratio). SOURCES recipe 3 warned this gap means a few sessions dominate; it does (11-25).
  Without that session the two agree (3.95 vs 3.87).
- **The lot-weighted CR1 t fails for one-session-dominated cuts.** In 15 of 340 unit-windows the effective number
  of sessions G_eff is below 5 (most lots sit in one session). There the sign-flip 5% line is 3.2 (median; up to
  5.0) instead of about 2.05, and the CR1 p and the sign-flip p differ by 0.60 (median). Table in section 4.
- **Two-way clustering added nothing in 133 of 165 pooled unit-windows**: the setup term was smaller than the cell
  term, so by the prereg rule the session-clustered SE is reported and flagged.
- **Post hoc (not pre-registered): day-to-day carry-over in the day-mean series.** Newey-West (Bartlett, m = 3) over
  SE_dayw is 1.19 for the arena book in W-ALL (1.17 long, 1.15 short), 1.05 in W-PRE. W-ALL mixes two regimes with
  different average R (−0.159 per day before ARENA, −0.033 since), which by itself produces this. It bears on the
  "already honest" condition 3 (IR_c at L = 3 <= 1.15), which is A's to score.
- **Family labels are names.** "Within family" in the pairwise table is mostly GEN-with-GEN (150 setups, one label).
- Pairwise correlations: one pair is noise. Parent-copy has 2-15 pairs per table; read it as a direction only.
- 17 sessions since ARENA: every W-POST figure is "cannot tell yet". Never quote a W-POST t to two decimals.
- A bootstrap or a formula cannot show a kind of day the 57 sessions never held: all error bars are floors.
- Minor: BUILD.md prints the since-ARENA arena total as −188.8R; the 4-decimal lot R in `lots.csv.gz` sums to
  −188.749R. Rounding only (longs −264.5, shorts +75.7 match).

## 1. Panel check (results/b_verify.csv, code/b_verify.py)
All 39 checks pass: 47,843 rows, 47,822 lots counted once, 57 sessions 10-06..12-24, no row in the locked block;
arena 31,831 lots / 306 setups / 3,424 setup-days / −4,479.3R; W-PRE 24,865 lots / 40 sessions / −0.173; W-POST
6,966 / 17 / 200 setups; Graveyard 15,991 / 46 sessions / 130 setups / −2,158.8R; market-adjusted avg since ARENA
−0.0693; `setup_day.csv` equals the lots cell by cell (4,525 cells, max difference 0.001R); all 1,308 unit-windows
of `prereg_units.csv` reproduced, 340 eligible, same class table as the prereg. Not INFRA.

## 2. Headlines (analytic versions) — arena BOOK, Live, R after LR8 costs

| Headline | What I compare | W-ALL (57 sessions) = H1-H3 | W-PRE (40 sessions) = H4 |
|---|---|---|---|
| **IR_a** (lot-level t) | SE_day (CR1, session-clustered) ÷ SE_lot, same estimator theta_lot | **6.82** | **7.13** |
| the same, as an L = 1 bootstrap should read it | × sqrt((D − 1) / D) | 6.76 | 7.04 |
| the same, from the design effect | sqrt(deff), lots within a session | 5.35 | 5.67 |
| the same without the largest session (11-25) | SE ratio, 56 / 39 sessions | 3.87 | 4.00 |
| **IR_b** (setup-day t) | session-clustered SE of theta_cell (prereg formula) ÷ SE_cell | **1.30** | **1.34** |
| the same, as an L = 1 bootstrap should read it | × sqrt((D − 1) / D) | 1.29 | 1.33 |
| the same, from the design effect | sqrt(deff), cells within a session | 1.30 | 1.31 |
| the same without the largest session | SE ratio | 1.36 | 1.44 |
| **IR_c** (MCF day t) | CR1 on the day-mean estimator ÷ SE_dayw (an identity) | **1.000** | **1.000** |
| the same, as an L = 1 bootstrap should read it | sqrt((D − 1) / D), exact: every session is active for the book | 0.991 | 0.987 |

Bands: IR_a inflated (>= 1.15), IR_b inflated, IR_c honest by construction. No seeds enter these numbers, so the
5-seed spread is zero. Rule-change note above applies; W-PRE is the one-regime window.

The t's behind them (arena book; never read W-ALL as one regime):

| Window | avg R per lot | (a) lot t | (b) setup-day t | (c) day t | (f1) session-clustered t | (e) two-way t | 5% line t(D − 1) |
|---|---|---|---|---|---|---|---|
| W-ALL | −0.141 | −28.5 | −8.5 | −6.18 | −4.18 | −4.15 | 2.003 |
| W-PRE | −0.173 | −30.9 | −7.7 | −7.05 | −4.34 | −4.34 (flagged = session) | 2.023 |
| W-POST | −0.027 | −2.6 | −3.7 | −1.1 | −1.0 | −1.0 (flagged) | 2.120 |

Stat line, arena book: W-ALL 31,831 lots, 57 active days, avg R −0.141, w/o best day −0.145, w/o top 2 days −0.152,
best-day share n/a (total R <= 0), day t −6.18. W-PRE 24,865 lots, 40 days, −0.173, −0.182, −0.192, n/a, day t −7.05.
W-POST 6,966 lots, 17 days, −0.027, −0.043, −0.050, n/a, day t about −1.1.

Note the day t (−6.2) is larger in size than the lot-weighted session-clustered t (−4.2). That is not inflation: they
estimate different averages (equal weight per day, −0.121, vs per lot, −0.141), and the day-weighted one gives the
2,278-lot session of 11-25 the weight of one day.

## 3. Book and sides (results/b_units.csv, b_icc.csv)

Analytic inflation, raw R. IR_a = SE_day ÷ SE_lot; IR_b = session-clustered ÷ naive SE of the setup-day mean.

| Population, window | Unit | Sessions | IR_a | sqrt(deff) lots | IR_a w/o largest day | IR_b | sqrt(deff) cells | G_eff |
|---|---|---|---|---|---|---|---|---|
| Arena W-ALL | book | 57 | 6.82 | 5.35 | 3.87 | 1.30 | 1.30 | 41.2 |
| Arena W-ALL | long | 57 | 5.75 | 5.53 | 4.81 | 2.19 | 2.09 | 43.7 |
| Arena W-ALL | short | 57 | 11.45 | 8.82 | 6.34 | 2.42 | 2.34 | 32.7 |
| Arena W-PRE | book | 40 | 7.13 | 5.67 | 4.00 | 1.34 | 1.31 | 28.7 |
| Arena W-PRE | long | 40 | 5.90 | 5.55 | 4.75 | 2.29 | 2.15 | 31.7 |
| Arena W-PRE | short | 40 | 12.03 | 9.65 | 6.68 | 2.50 | 2.40 | 22.6 |
| Arena W-POST (cannot tell yet) | book | 17 | 2.7 | 2.8 | 2.2 | 1.2 | 1.2 | 15.6 |
| Arena W-POST | long | 17 | 4.9 | 5.2 | 4.3 | 2.0 | 2.0 | 12.7 |
| Arena W-POST | short | 17 | 4.9 | 4.9 | 4.5 | 2.2 | 2.2 | 14.1 |
| Graveyard W-ALL (separate) | book | 46 | 3.00 | 3.33 | 2.74 | 1.12 | 1.11 | 36.9 |
| Graveyard W-ALL | long | 46 | 5.50 | 6.03 | 4.90 | 1.67 | 1.69 | 35.3 |
| Graveyard W-ALL | short | 46 | 4.44 | 4.66 | 4.22 | 1.63 | 1.65 | 35.9 |

Rule-change note above applies. Largest sessions dropped: arena book and shorts 11-25 (−1,202R / −1,335R), arena
longs 11-20 (−422R); W-POST book and longs 12-11, shorts 12-15 (+128R); Graveyard book and longs 11-20, shorts 11-09.

**Intraclass correlation (lots or cells within one session), raw vs market-adjusted R, arena:**

| Window, unit | ICC lots raw | ICC lots adjusted | ICC cells raw | ICC cells adjusted | N lots → N_eff raw | Cells → C_eff raw |
|---|---|---|---|---|---|---|
| W-ALL book | 0.036 | 0.018 | 0.011 | 0.008 | 31,831 → 1,112 | 3,424 → 2,023 |
| W-ALL long | 0.082 | 0.024 | 0.110 | 0.022 | 15,751 → 515 | 1,597 → 364 |
| W-ALL short | 0.157 | 0.041 | 0.128 | 0.029 | 16,080 → 207 | 1,849 → 337 |
| W-PRE book | 0.036 | 0.018 | 0.011 | 0.006 | 24,865 → 775 | 2,342 → 1,357 |
| W-PRE long | 0.078 | 0.024 | 0.122 | 0.030 | 12,200 → 396 | 1,057 → 229 |
| W-PRE short | 0.165 | 0.043 | 0.134 | 0.031 | 12,665 → 136 | 1,298 → 225 |
| W-POST book | 0.016 | 0.007 | 0.008 | 0.008 | 6,966 → 876 | 1,082 → 707 |

In words: the within-session link is small per pair of lots (0.04-0.16) but a session holds 560 lots on average, so
it multiplies up. About three quarters of the within-side link is the tape (ICC falls from 0.08-0.16 to 0.02-0.04
once the market's move is taken out); the rest survives. With adjusted R the lot-level factor is still 4.2 for the
book (W-ALL; 3.0 long, 5.0 short). 144 ICC figures in `results/b_icc.csv`.

## 4. All 340 unit-windows, closed form (results/b_units.csv, b_class_summary.csv)

Per-unit rows are descriptive; no unit is a finding from its own row and none is named here.

**Analytic inflation by class, arena (median, range; share of units at or above 1.15):**

| Window | Class | Units | IR_a median (min-max) | >= 1.15 | IR_b median (min-max) | >= 1.15 | G_eff ÷ sessions (median) |
|---|---|---|---|---|---|---|---|
| W-ALL | SIDE | 2 | 8.60 (5.75-11.45) | 2 of 2 | 2.30 (2.19-2.42) | 2 of 2 | 0.67 |
| W-ALL | ORIGIN × SIDE | 4 | 5.43 (4.50-11.78) | 4 of 4 | 1.85 (1.70-2.16) | 4 of 4 | 0.58 |
| W-ALL | FG | 15 | 2.13 (1.24-14.67) | 15 of 15 | 1.20 (0.99-1.98) | 9 of 14 | 0.57 |
| W-ALL | FG × SIDE | 22 | 2.30 (1.05-14.67) | 21 of 22 | 1.25 (1.02-1.98) | 15 of 20 | 0.57 |
| W-ALL | SETUP | 75 | 1.64 (0.80-6.77) | 62 of 75 | — ((b) = (c) for one setup) | — | 0.57 |
| W-PRE | SIDE | 2 | 8.97 (5.90-12.03) | 2 of 2 | 2.39 (2.29-2.50) | 2 of 2 | 0.68 |
| W-PRE | ORIGIN × SIDE | 4 | 5.85 (4.62-12.22) | 4 of 4 | 1.83 (1.54-2.27) | 4 of 4 | 0.62 |
| W-PRE | FG | 12 | 2.52 (1.20-14.07) | 12 of 12 | 1.22 (0.98-2.02) | 9 of 11 | 0.62 |
| W-PRE | FG × SIDE | 18 | 2.69 (1.08-14.07) | 17 of 18 | 1.30 (1.00-2.02) | 14 of 16 | 0.60 |
| W-PRE | SETUP | 42 | 1.83 (0.86-6.80) | 38 of 42 | — | — | 0.55 |
| W-POST (cannot tell yet) | FG / FG × SIDE / SETUP | 8 / 8 / 6 | 2.3 / 2.5 / 1.8 | all | 1.4 / 1.4 / — | 5 of 8 each | 0.71 / 0.69 / 0.75 |

Rule-change note above applies. Graveyard W-ALL (separate): IR_a medians 2.5-5.0 in every class, IR_b 0.99-1.65.
Even one setup's lot-level t is too big by a median 1.64 (62 of 75 setups >= 1.15, 2 below 0.90): a setup's own lots
on one day move together. That is within-setup day clustering, which the day t already removes.

**How many unit t's cross a 5% line (two-sided), next to the number expected by chance. Arena:**

| Window | Class | Units | Chance (5%) | (a) lot t > 1.96 | (b) setup-day t > 1.96 | (c) day t > 2.0 flat | (c) vs t(D − 1) | (f1) CR1 vs t(D − 1) | (f2) sign flip, lot-weighted | (f2) sign flip, day t | (e) two-way |
|---|---|---|---|---|---|---|---|---|---|---|---|
| W-ALL | FG | 15 | 0.75 | 10 | 7 | 6 | 6 | 7 | 7 | 6 | 6 of 14 |
| W-ALL | FG × SIDE | 22 | 1.1 | 15 | 8 | 7 | 6 | 8 | 7 | 6 | 5 of 20 |
| W-ALL | SETUP | 75 | 3.75 | 32 | — | 10 | 10 | 11 | 6 | 10 | — |
| W-PRE | FG | 12 | 0.6 | 8 | 5 | 5 | 5 | 6 | 6 | 5 | 5 of 11 |
| W-PRE | FG × SIDE | 18 | 0.9 | 13 | 6 | 5 | 5 | 7 | 7 | 5 | 5 of 16 |
| W-PRE | SETUP | 42 | 2.1 | 19 | — | 4 | 4 | 7 | 4 | 4 | — |
| W-POST | SETUP | 6 | 0.3 | 1 | — | 1 | 1 | 0 | 0 | 1 | — |

Rule-change note above applies. Both tails, arena W-ALL setups: day t above +2: 1, below −2: 9 (lot t above +1.96: 3,
below −1.96: 29); W-PRE 0 and 4. The arena's average R is negative, so most crossings are on the losing side.
Whether 10 of 75 is more than a no-edge world gives is section 5's question (analyst C), not answered here. This is a
count, not a verdict on any setup, and no setup below 15 active days / 30 lots is in it.

**(f1) vs (f2): CR1 with t(D − 1) against the whole-day sign flip, all 340 unit-windows by effective sessions:**

| G_eff (lot-weighted) | Unit-windows | CR1 p vs sign-flip p, lot-weighted: median gap | max gap | Sign-flip 5% line, lot-weighted: median (max) | Day t: t(D − 1) p vs sign-flip p, max gap | Sign-flip 5% line, day t (median) |
|---|---|---|---|---|---|---|
| under 5 | 15 | 0.60 | 0.73 | 3.20 (5.02) | 0.01 | 2.09 |
| 5 to 10 | 54 | 0.06 | 0.31 | 2.60 (4.65) | 0.02 | 2.13 |
| 10 to 20 | 196 | 0.01 | 0.30 | 2.26 (3.07) | 0.17 | 2.08 |
| over 20 | 75 | 0.002 | 0.03 | 2.10 (2.29) | 0.01 | 2.02 |

In words: for the book and sides (G_eff 13-44) the closed-form p and the sign-flip p agree to the second decimal.
For cuts where one session holds most of the lots, the lot-weighted session-clustered t is driven by that one day
and its usual 5% line is far too low. The day t does not have this problem: its t(D − 1) p and its sign-flip p agree
within 0.025 in 336 of 340 unit-windows (the 4 others have p above 0.4 either way), and its sign-flip 5% line (2.02-
2.13) sits on t(D − 1), not on 2.0. 7 / 28 of the 119 arena W-ALL unit-windows have G_eff under 5 / under 10.
(f2) used all 2^D sign patterns for the 91 unit-windows with D <= 17 and 9,999 draws (seed 2026122806) for the rest.

**(e) two-way cluster (session and setup):** 165 pooled unit-windows have >= 2 setups. In 133 the setup-clustered
variance was below the cell-clustered one, so SE_session is reported and flagged (prereg rule). Where it was not
flagged the two-way SE is 0-1% above SE_day (arena book W-ALL: 0.0339 vs 0.0337; t −4.15 vs −4.18). Clustering by
setup adds nothing measurable on top of clustering by session.

## 5. Pairwise daily correlations between setups (results/b_pairs.csv)

P1 = correlation of setup-day mean R on sessions both traded (>= 15 shared; 10 in W-POST). P2 = correlation of daily
total R with 0 on idle sessions over the two setups' common span. Band = 95% from 2,000 session redraws (seed
2026122811; Live, resampled sessions). No-link = each setup's days shuffled on their own, 200 times (seed 2026122812),
5%-95% of the shuffled average.

**Arena W-ALL, raw R (two regimes pooled; rule-change note above applies):**

| Split | P1 pairs | P1 mean (band) | No-link 5-95% | P1 median | P1 5th..95th pct | above +0.3 / below −0.3 | P2 pairs | P2 mean (band) |
|---|---|---|---|---|---|---|---|---|
| All pairs | 665 | +0.039 (+0.015..+0.064) | −0.015..+0.015 | +0.039 | −0.45..+0.57 | 18% / 14% | 6,246 | +0.017 (+0.006..+0.027) |
| Within family | 33 | +0.284 (+0.20..+0.37) | −0.07..+0.07 | +0.320 | −0.31..+0.82 | 52% / 9% | 1,011 | +0.030 (+0.013..+0.052) |
| Within family group | 86 | +0.288 (+0.23..+0.37) | −0.05..+0.04 | +0.325 | −0.32..+0.81 | 52% / 7% | 1,229 | +0.052 (+0.035..+0.070) |
| Across groups | 579 | +0.002 (−0.02..+0.03) | −0.015..+0.018 | +0.013 | −0.45..+0.48 | 13% / 15% | 5,017 | +0.009 (−0.004..+0.020) |
| Long with long | 60 | +0.097 (+0.04..+0.17) | −0.05..+0.06 | +0.075 | −0.31..+0.47 | 20% / 8% | 1,091 | +0.084 (+0.05..+0.11) |
| Short with short | 253 | +0.210 (+0.13..+0.30) | −0.02..+0.03 | +0.191 | −0.24..+0.66 | 35% / 4% | 1,867 | +0.113 (+0.06..+0.15) |
| Long with short | 295 | −0.109 (−0.18..−0.04) | −0.02..+0.03 | −0.122 | −0.51..+0.29 | 4% / 24% | 2,914 | −0.068 (−0.09..−0.03) |
| Parent with its copy | 5 | +0.704 (+0.53..+0.83) | −0.16..+0.20 | +0.706 | +0.55..+0.82 | 5 of 5 / 0 | 15 | +0.548 (+0.43..+0.64) |

The shuffled world itself puts about 10% of P1 pairs above +0.3 and 10% below −0.3, so the tails of single pairs
are mostly noise; the averages are the read.

**Same table on market-adjusted R (arena W-ALL), means only:**

| Split | P1 mean (band) | P2 mean (band) |
|---|---|---|
| All pairs | +0.016 (−0.005..+0.037) | +0.014 (+0.004..+0.022) |
| Within family group | +0.164 (+0.11..+0.23) | +0.043 (+0.03..+0.07) |
| Across groups | −0.006 (−0.03..+0.02) | +0.007 (−0.004..+0.014) |
| Long with long | +0.025 (−0.03..+0.09) | +0.043 (+0.02..+0.06) |
| Short with short | +0.045 (+0.01..+0.08) | +0.031 (+0.01..+0.05) |
| Long with short | −0.003 (−0.04..+0.03) | −0.005 (−0.02..+0.01) |
| Parent with its copy | +0.573 (+0.42..+0.72) | +0.518 (+0.39..+0.60) |

**Other windows, raw R, P1 mean (band), pairs:** W-PRE (one regime): all +0.025 (−0.003..+0.063), 386; within group
+0.334 (+0.24..+0.45), 39; across groups −0.010, 347; long-long +0.083 (band includes 0), 23; short-short +0.164
(+0.08..+0.26), 159; long-short −0.106 (−0.19..−0.02), 159; parent-copy +0.70, 3 pairs. W-POST (cannot tell yet):
all +0.048 (−0.003..+0.120), 149; within group +0.42, 28; short-short +0.27, 51; long-short −0.12 (band touches 0), 52.
Graveyard W-ALL (separate): all +0.019 (band includes 0), 180; long-long +0.36, 36; short-short +0.29, 49; long-short
−0.25 (−0.42..−0.10), 95; within family group +0.005 (no link beyond side), 50.

In words:
- Averaged over all pairs, setups are almost uncorrelated day to day (+0.04; +0.02 once the market is taken out).
  That average hides two opposite links that cancel: same side moves together (+0.10 long, +0.21 short), opposite
  sides move against each other (−0.11).
- The side links are the tape: on market-adjusted R they fall to +0.03 / +0.05 / 0.00.
- Setups in the same name group stay linked after the adjustment (+0.29 raw, +0.16 adjusted), and a parent and its
  copy are close to one bet (+0.70 raw, +0.57 adjusted; 5 pairs with >= 15 shared sessions, so a direction only).
- The same pattern holds in the one-regime window W-PRE.

## 6. Effective number of independent setups (results/b_meff.csv)

Correlation matrix of zero-filled daily totals. Descriptive only; rule 33 is not touched.

| Population, window, basis | Unit set | S | Cap (D − 1) | Nyholt | Li-Ji | Galwey | Mean pair corr | S_eff | sqrt(2 ln N): with S / Nyholt / Li-Ji / Galwey |
|---|---|---|---|---|---|---|---|---|---|
| Arena W-ALL raw | FG × SIDE | 22 | 56 | 21.0 | 18 | 17.6 | +0.001 | 21.5 | 2.49 / 2.47 / 2.40 / 2.40 |
| Arena W-ALL raw | setups | 75 | 56 (binds) | 72.2 | 44 | 36.7 | +0.011 | 41.0 | 2.94 / 2.93 / 2.75 / 2.68 |
| Arena W-ALL adjusted | FG × SIDE | 22 | 56 | 21.5 | 19 | 19.2 | +0.007 | 19.1 | 2.49 / 2.48 / 2.43 / 2.43 |
| Arena W-ALL adjusted | setups | 75 | 56 (binds) | 73.1 | 46 | 40.0 | +0.011 | 40.6 | 2.94 / 2.93 / 2.77 / 2.72 |
| Arena W-PRE raw | FG × SIDE | 18 | 39 | 17.1 | 15 | 14.2 | +0.002 | 17.4 | 2.40 / 2.38 / 2.33 / 2.30 |
| Arena W-PRE raw | setups | 42 | 39 (binds) | 40.0 | 27 | 24.1 | +0.023 | 21.7 | 2.73 / 2.72 / 2.57 / 2.52 |
| Arena W-PRE adjusted | FG × SIDE | 18 | 39 | 17.5 | 16 | 15.6 | +0.008 | 15.7 | 2.40 / 2.39 / 2.36 / 2.34 |
| Arena W-PRE adjusted | setups | 42 | 39 (binds) | 40.6 | 29 | 26.1 | +0.014 | 26.6 | 2.73 / 2.72 / 2.60 / 2.55 |
| Graveyard W-ALL raw | FG × SIDE | 13 | 45 | 12.3 | 11 | 10.9 | −0.004 | 13.6 | 2.27 / 2.24 / 2.19 / 2.19 |
| Graveyard W-ALL raw | setups | 25 | 45 | 23.4 | 17 | 17.2 | +0.019 | 17.2 | 2.54 / 2.51 / 2.38 / 2.39 |

Rule-change note above applies. In words: 75 eligible arena setups behave like roughly 37-72 independent ones,
depending on the formula (they differ by 2x, as SOURCES warned), and with 75 setups on 57 sessions the eigenvalue
methods cannot return more than 56 whatever the data say. The largest common factor explains 14% of the setups'
daily variance (20% for the 22 family-side units; 8% and 12% on adjusted R). Putting any of these in place of N
moves rule 33's sqrt(2 ln N) line by at most 0.26 (2.94 → 2.68). On this measure the "how many independent setups"
correction is small; the reference for the leaderboard question stays section 5's joint null.

## 7. Driscoll-Kraay: does day-to-day carry-over add to the session-clustered error bar? (results/b_dk.csv)

SE_DK ÷ SE_day, Bartlett kernel, m = 3, lot-weighted estimator, sessions in calendar order, no small-sample factor on
either side.

| Population, window | Book | Long | Short | Book, adjusted R | First-lag autocorrelation of session residuals (book / long / short) |
|---|---|---|---|---|---|
| Arena W-ALL | 0.98 | 1.09 | 0.97 | 0.95 | +0.12 / +0.08 / +0.09 |
| Arena W-PRE | 0.91 | 1.00 | 0.93 | 0.83 | +0.09 / −0.02 / +0.07 |
| Graveyard W-ALL (separate) | 0.89 | 1.18 | 1.07 | 1.01 | −0.22 / +0.26 / +0.09 |

Rule-change note above applies. In words: for the lot-weighted average, carry-over between sessions adds nothing to
the arena's session-clustered error bar (ratios 0.91-1.09, all inside "honest"). Graveyard longs read 1.18. Caveats:
this estimator is biased low in short samples, each ratio is rough at 40-57 sessions, and it was not run on 17.
The post hoc line in section 0 (same kernel on the equal-weight day means: 1.19 / 1.17 / 1.15 arena W-ALL; 1.05 /
1.10 / 0.97 W-PRE; Graveyard 0.80 / 1.01 / 1.27) points the other way for W-ALL, so "no carry-over" is safe for the
one-regime window and not settled for the pooled one.

## 8. Formula check against open implementations (results/b_formula_check.csv)

`statsmodels` 0.15.0 and `scipy` 1.18.1 were installed outside the repo (`pip install --target` in scratch, since
deleted). On 6 units (arena book W-ALL / W-PRE / W-POST, arena long and short W-ALL, Graveyard book W-ALL), 48
comparisons: SE_lot, SE_day (CR1; `cov_type="cluster"` by session), cluster by setup, cluster by cell, the two-way SE
(two-column `groups`), Driscoll-Kraay (`nw-groupsum`, 3 lags, no correction), the t(D − 1) p-value and 5% line.
**Largest relative difference 6 in a million** (CSV rounding); Driscoll-Kraay agrees to 15 digits. SOURCES' formulas
for these are confirmed. Not checked against an outside package: the Meff formulas (no `poolr` in Python) and the
wild cluster bootstrap (no `fwildclusterboot`); the latter is cross-checked only by its agreement with t(D − 1) for
the day t and for units with many effective sessions. `code/b_*.py` runs without scipy (own t-distribution, checked
against scipy to 6 digits); only `b_formula_check.py` needs the two packages.

## 9. Configurations run, choices and extras

**Run (registered):** section 3 closed form **2,036** statistics = 171 pooled unit-windows × 6 (a, b, c, f1, f2 × 2) +
165 two-way (units with >= 2 setups) + 169 setup-windows × 5 (a, c, f1, f2 × 2). Section 4 **213** = pairwise 24 +
ICC 144 + Meff 36 + Driscoll-Kraay 9. Total registered: **2,249**. Nothing registered was dropped or re-windowed.

**Post hoc, not pre-registered (counted: 54 figures; none can move the verdict):**
- Driscoll-Kraay on market-adjusted R, 9 (the prereg text says "raw and adjusted" for all of section 4 but counts 9).
- Newey-West ratio on the day-mean series, 9 (section 0 / 7).
- One extra split in the pairwise tables, "same group, other family", 24 (CSV only).
- Sign split of the setup day-t counts, 12 (section 4 text: 3 population-windows × above / below × 2 lines).

**Choices where the prereg was silent (made before looking at the outputs, stated so they can be challenged):**
- IR_b compares the same estimator on both sides: the prereg's session-clustered SE of theta_cell over
  sd(m_sd) / sqrt(C). SOURCES recipe 2's other "SE_cell" (lot-weighted, clustered by cell) is in the CSV as
  `moulton_day_over_cellclu`.
- Headline IR_a uses CR1 (with D / (D − 1)); the "as a bootstrap should read it" line removes that factor.
- (f2) with sampled draws: one 9,999 × sessions sign matrix per population-window (seed 2026122806), shared by all its
  units; p = plain share of |t*| >= |t| as registered (no +1).
- P2: ">= 8 active sessions each" is counted inside the two setups' common span.
- Bootstrap band: the pair set is fixed from the real sample; a pair counts in a draw with >= 5 distinct sessions
  (97.5%-100% of pair-draws kept in arena windows; 94% for the 4 Graveyard W-POST pairs).
- No-link shuffle: P1 shuffles a setup's values among its own active days; P2 shuffles its daily totals inside its
  own first-to-last span; pair set fixed.
- ICC "largest day" = the unit's own largest-|T_d| session on the same R basis.
- Driscoll-Kraay: sessions with no lot of the unit keep their place with a zero residual (none occur for these units).
- Setup side for the pairwise splits is the label in `setups.csv`; pairs with a "both" setup are in "all" only.

## 10. Files
- `ANALYST_B.md` (this file).
- `code/b_common.py`, `b_verify.py`, `b_units.py`, `b_pairs.py`, `b_icc_meff_dk.py`, `b_summary.py`,
  `b_formula_check.py`. Run from `code/` in that order; whole run under 1 minute, one process.
- `results/b_verify.csv` (39 checks), `b_units.csv` (340 unit-windows, every statistic), `b_class_summary.csv`,
  `b_headlines.csv`, `b_pairs.csv` (216 rows), `b_icc.csv` (144), `b_meff.csv` (12 rows = 36 Meff figures),
  `b_dk.csv` (18), `b_posthoc_nw_daymean.csv` (9), `b_formula_check.csv` (48). Largest 142 KB.
- Nothing committed; nothing outside this run folder written; scratch under /tmp/kq02_scratch/B deleted.

## 11. What this says about the question (analytic side only; the tool's grade is the integrator's)
- The mechanism is not falsified: lot-level and setup-day t's are too big, by about 6.8x and 1.3x for the arena book
  (7.1x and 1.3x in the one-regime window), and by more inside each side.
- The day-clustered t is immune to same-day sharing by construction. What can still mislead with it: reading it
  against a flat 2.0 with few sessions (the line is 2.12 at 17, about 2.08 for a typical 22-day setup), day-to-day
  carry-over across the regime break, and the fact that it weights days, not lots.
- A lot-weighted session-clustered t should carry G_eff beside it; under about 10 effective sessions its usual line
  is too low and the sign-flip p is the safer read.
- Counting "independent setups" by eigenvalues changes little here, because the average cross-setup link is near zero
  (same-side and opposite-side links cancel). The leaderboard question needs the joint null, not Meff.
