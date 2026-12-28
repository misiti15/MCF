Educational only — not financial advice

# KQ-02 Shared-day t — ANALYST A: the joint day block bootstrap tool, all book / side / family / setup cuts

Run 2026-12-28-04 KQ. Research only, report only. Source of every number: **Live** (closed paper lots) or **Live,
resampled sessions**; **R after LR8 costs**. The SYN table is **simulated** data (no Live R).
**Rule-change note (applies to every table below):** ARENA rulebook from session 12-02 (1R = 0.125% of equity, −2R
per-setup daily stop, 400 slots, SHOCK-V, one rulebook) — W-ALL pools two regimes and is never one regime; LR8 costs
booked from 11-12 and re-costed here on one basis for the whole window; ledger batches 11-12 / 11-17 / 11-19;
HALT-SCALE 12-03, lineup moves 12-03 / 12-09 / 12-15 / 12-21. Arena = Testing A–H + Setup Generator as one pool (no
account leads); Graveyard separate and never a headline.

**Deviations from the pre-registration: none in seeds, B, K, L, thresholds or units.** B = 9,999, 2,000 SYN panels,
all 340 unit-windows scored. Two things to know: (1) the 5-seed repeat was run on every unit at L = 1 and on book /
sides at L = 3 (more than the "headline units" asked for; same configurations, no new ones); (2) 12 post hoc figures
were added, labelled below, and cannot move the verdict.

## Failures and limits first

1. **H3 / H5 at L = 1 are close to a tautology, not evidence.** With a plain day draw, the bootstrap error bar of
   "mean of session means" is by arithmetic sd × sqrt((D − 1) / D) / sqrt(D): IR_c must come out near 0.991 at 57
   sessions, 0.987 at 40, 0.970 at 17, whatever the data. It did (0.983 / 0.989 / 0.980). So "IR_c is honest at L = 1"
   only confirms the tool is coded right; it says nothing new about the day t. The informative checks on the day t
   are the block lengths (L = 2, 3), the bootstrap's own 5% line (c95), and analyst C's placebo size.
2. **PASS bar 4 is missed for the day t in W-ALL.** Arena book, IR_c: 0.98 at L = 1 vs **1.19 at L = 3** (5 seeds
   1.18–1.20), a 20% gap (bar: within 15%). It also breaks condition 3 of "the day t is already honest" (book L = 3
   must be ≤ 1.15) in W-ALL. In W-PRE (one regime) the book is 1.04 and passes. A post hoc check (below) says the
   W-ALL gap is the level shift at the 12-02 rulebook change, not day-to-day carry-over — but that check was not
   registered, so by the prereg's wording the L = 3 number is the W-ALL headline for H3 until C's PL3 is in.
3. **Block-length results on small units are noisy.** At L = 3 the IR_c of single setups and families ranges 0.67–1.26
   and 11–27% fall outside 0.80–1.25; up to 24% of draws are invalid for a setup (fewer than 8 distinct active days).
   The Graveyard book reads *conservative* at L = 3 (0.85 W-ALL, 0.79 W-PRE: good and bad days alternate there).
   None of this supports a per-unit statement.
4. **The formula check at L = 1 is not independent:** arch's IID bootstrap and the tool call the same numpy generator
   the same way, so with one seed the draws are identical (ratio 1.00000). The L = 2 / 3 comparison with arch's
   stationary bootstrap is independent (agreement within 1.9%, Monte-Carlo noise).
5. In SYN the two-way SE (e) fell back to the session SE in 100% (rho 0.2) and 57% (rho 0) of panels — expected,
   the synthetic panel has no setup effect; (e) and (f2) in SYN are my quick copies, analyst B owns them.
6. A bootstrap cannot show a kind of day the 57 sessions never held: every error bar here is a floor.

## Panel check (INFRA gate): passed

| Check | Want | Got |
|---|---|---|
| Rows / lots counted once | 47,843 / 47,822 | 47,843 / 47,822 |
| Arena W-ALL / W-PRE / W-POST: sessions, lots | 57, 31,831 / 40, 24,865 / 17, 6,966 | same |
| Graveyard W-ALL / W-PRE / W-POST: sessions, lots | 46, 15,991 / 29, 12,035 / 17, 3,956 | same |
| Arena total R (W-ALL / PRE / POST) | −4,479.3 / −4,290.5 / −188.8 | same |
| Unit list rebuilt from `lots.csv.gz` vs `prereg_units.csv` | 1,308 rows, 340 eligible | 1,308 rows, 340 eligible, 0 rows differ |
| Invalid draws for a book | ≤ 20% | max 0.3% (the 17-session windows) |

## Headlines (arena, L = 1, B = 9,999; first value seed 2026122801, then the 5-seed range)

Source: Live, resampled sessions; R after LR8. Rule-change note above applies (W-ALL = two regimes pooled).

| # | Number | Value | 5 seeds | Spread | Reading band |
|---|---|---|---|---|---|
| H1 | IR_a, BOOK W-ALL (lot-level t) | **6.55** | 6.55–6.61 | 0.9% | inflated: the lot t is 6.5× too big |
| H2 | IR_b, BOOK W-ALL (setup-day t) | **1.28** | 1.27–1.31 | 2.5% | inflated: 28% too big |
| H3 | IR_c, BOOK W-ALL (day-clustered t) | **0.98** | 0.98–1.00 | 1.7% | honest (but see failure 1; L = 3: 1.19) |
| H4 | IR_a / IR_b / IR_c, BOOK W-PRE | **6.87 / 1.32 / 0.99** | 6.73–6.94 / 1.30–1.34 / 0.98–1.00 | 3.0 / 2.4 / 1.9% | inflated / inflated / honest |
| H5 | median IR_c, 22 FG × SIDE units W-ALL | **0.99** | 0.987–0.991 | 0.4% | honest; 100% of units inside 0.80–1.25 (all seeds) |
| H5 | median IR_c, 75 SETUP units W-ALL | **0.985** | 0.985–0.991 | 0.6% | honest; 100% of units inside 0.80–1.25 (all seeds) |

All spreads are under the 5% bar (PASS bar 2 for H1–H3). W-POST book (not a headline, 17 sessions): 2.65 / 1.16 / 0.98.

**What the three t's look like for the arena book, W-ALL** (57 sessions, 31,831 lots, avg R −0.141, avg R w/o best
day −0.145, best-day share n/a (total R negative), avg R w/o top 2 days −0.152):

| t-stat | value | honest version (÷ IR, L = 1) |
|---|---|---|
| (a) lot-level t | −28.5 | −4.35 |
| (b) setup-day t | −8.5 | −6.66 |
| (c) day-clustered t (what MCF shows) | −6.18 | −6.29 |

### L = 3 vs L = 1 (mean of 5 seeds; range of L = 3 in brackets)

| Unit | Window | IR_a L1 → L3 | IR_b L1 → L3 | IR_c L1 → L3 | IR_c L3 / L1 |
|---|---|---|---|---|---|
| arena book | W-ALL | 6.58 → 6.57 | 1.29 → 1.44 [1.42–1.45] | 0.99 → **1.19** [1.18–1.20] | **1.21 (bar: ≤ 1.15)** |
| arena long | W-ALL | 5.67 → 5.74 | 2.17 → 2.20 | 0.99 → 1.06 [1.05–1.07] | 1.07 |
| arena short | W-ALL | 10.95 → 10.43 | 2.40 → 2.50 | 0.99 → 1.12 [1.11–1.12] | 1.13 |
| arena book | W-PRE | 6.84 → 6.34 | 1.32 → 1.55 [1.54–1.57] | 0.99 → 1.03 [1.01–1.04] | 1.04 |
| arena long | W-PRE | 5.76 → 5.32 | 2.24 → 2.26 | 0.98 → 0.98 | 1.00 |
| arena short | W-PRE | 11.4 → 10.4 | 2.46 → 2.51 | 0.99 → 0.94 | 0.96 |
| Graveyard book | W-ALL | 2.97 → 2.62 | 1.10 → 0.95 | 0.99 → 0.85 | 0.87 |
| Graveyard long / short | W-ALL | 5.5 → 6.0 / 4.4 → 4.6 | 1.65 → 1.67 / 1.62 → 1.75 | 0.99 → 0.95 / 0.99 → **1.21** | 0.97 / 1.23 |
| Graveyard book | W-PRE | 3.15 → 2.76 | 1.02 → 0.75 | 0.98 → 0.80 | 0.82 |

Reading: IR_a and IR_b do not depend on block length in any way that changes the reading (always far above 1.15 for
the arena book). The day t is the only one where blocks matter, and only where two regimes are pooled (arena W-ALL)
or in the Graveyard short side (1.20–1.23).

**Post hoc, not pre-registered (12 figures, cannot move the verdict):** taking each regime's own mean out of the
session means (pre 12-02: −0.159; from 12-02: −0.033), arena book IR_c at L = 3 falls from 1.19 to **0.98**
(5 seeds 0.97–0.98); long 1.05 → 1.05; short 1.12 → 1.08. Lag-1 autocorrelation of the book's session means: +0.24
raw, +0.08 after removing the regime means (long +0.14 → +0.14, short +0.18 → +0.15). So the book's W-ALL block
inflation is the rulebook change being read as "good days follow good days"; the sides keep a small carry-over
(5–8%) that stays under the 1.15 line. File `results/a_posthoc.csv`.

## The three questions the prereg asks of my numbers

**1. Are the lot-level and setup-day t's too big? Yes, in every window and almost every pooled unit.**
Live, resampled sessions; L = 1; seed 2026122801; rule-change note above.

| Population, window | Class (units) | median IR_a | median IR_b | median IR_c | IR_c range |
|---|---|---|---|---|---|
| arena W-ALL | BOOK (1) / SIDE (2) | 6.55 / 8.29 | 1.28 / 2.27 | 0.98 / 0.99 | — |
| arena W-ALL | ORIGIN × SIDE (4) | 5.37 | 1.82 | 0.99 | 0.98–1.00 |
| arena W-ALL | FG (15) / FG × SIDE (22) | 2.15 / 2.48 | 1.18 / 1.21 | 0.99 / 0.99 | 0.96–1.00 |
| arena W-ALL | SETUP (75) | 1.65 | = (c) | 0.985 | 0.93–1.01 |
| arena W-PRE | BOOK / SIDE / FG × SIDE (18) / SETUP (42) | 6.87 / 8.58 / 2.65 / 1.80 | 1.32 / 2.35 / 1.25 / = (c) | 0.99 / 0.99 / 0.98 / 0.98 | 0.94–1.00 |
| arena W-POST | BOOK / SIDE / FG × SIDE (8) / SETUP (6) | 2.65 / 4.75 / 2.54 / 1.84 | 1.16 / 2.02 / 1.34 / = (c) | 0.98 / 0.96 / 0.96 / 0.97 | 0.94–0.98 |
| Graveyard W-ALL | BOOK / SIDE / FG × SIDE (13) / SETUP (25) | 3.00 / 4.94 / 2.80 / 2.46 | 1.09 / 1.63 / 1.10 / = (c) | 0.99 / 0.98 / 0.99 / 0.98 | 0.93–1.00 |
| Graveyard W-PRE | BOOK / SIDE / FG × SIDE (9) / SETUP (21) | 3.13 / 5.33 / 2.96 / 2.49 | 1.03 / 1.70 / 1.12 / = (c) | 0.98 / 0.98 / 0.99 / 0.98 | 0.93–1.01 |
| Graveyard W-POST | BOOK / SIDE / FG × SIDE (5) | 2.58 / 3.84 / 2.52 | 1.24 / 1.51 / 1.16 | 0.97 / 0.97 / 0.96 | 0.96–0.97 |

- The **lot-level t of a single setup is also too big**: median IR_a 1.65 over the 75 arena setups (0.76 to 8.6;
  83% of setups at or above 1.15, 4% below 0.90). A setup's lots on one day move together (same tape, same symbols).
- The setup-day t (b) is worst where one side is pooled: long 2.16, short 2.38 (W-ALL). For the whole book it is
  only 1.28 because longs and shorts partly cancel inside a day.
- Arena short side, W-ALL: lot t −18.5, but the session-clustered lot t is −1.6 (bootstrap p 0.22) while the day t is
  −2.9 (bootstrap p 0.006). Lot-weighted and day-weighted averages are different estimators here: a few very busy
  short days (best day +410R) carry the lot-weighted one. Stat line: 16,080 lots, 57 days, avg R −0.134, w/o best
  day −0.164, w/o top 2 days −0.176, day t −2.92.

**2. Is MCF's day-clustered t honest? At L = 1 yes by construction; with blocks yes in W-PRE, not cleanly in W-ALL.**
- Condition 1 (IR_c 0.90–1.10, book and both sides, W-ALL and W-PRE, L = 1): met, 0.98–0.99 — tautological (failure 1).
- Condition 2 (medians 0.90–1.10 and ≥ 80% of units in 0.80–1.25): met, 0.99 / 0.985 and 100%.
- Condition 3 (L = 3 ≤ 1.15 for book and sides): **W-PRE met** (1.03 / 0.98 / 0.94); **W-ALL not met for the book**
  (1.19; sides 1.06 / 1.12 pass). Post hoc: the miss is the 12-02 regime step.
- Condition 4 (placebo size of (c) vs t(D − 1)) is analyst C's.
- The bootstrap's own 5% line for the day t (c95, |t*| 95th percentile): arena book 1.99–2.03 at 57 sessions (t(56)
  line 2.003), 1.99–2.05 at 40 (2.023), **2.08–2.16 at 17** (2.120). Median over setups 2.11 (arena W-ALL), with a
  long tail (max 5.1) on thin setups. So the flat 2.0 is fine at 40–57 sessions and too low at 17, as the prereg
  expected; t(D − 1) tracks the bootstrap line.
- For the session-clustered LOT t (CR1) the bootstrap line is much higher than 2: **2.72–2.83 for the arena book
  W-ALL**, 2.76–2.87 W-PRE (effective sessions G_eff = 41 of 57 and 29 of 40; short side 33 of 57). A CR1 lot t read
  against 2.0 would still over-reject; the day t does not have this problem.

**3. Per-unit p-values (descriptive only — no unit is a finding from its own row).** Units with bootstrap-t p < 0.05
on the day-weighted mean, L = 1, vs the number expected by chance (5% of rows): arena W-ALL FG × SIDE 6 of 22
(expected 1.1), SETUP 7 of 75 (expected 3.75; |day t| > 2 on 10); arena W-PRE FG × SIDE 5 of 18 (0.9), SETUP 4 of 42
(2.1); arena W-POST SETUP 1 of 6 (0.3). Nearly all are on the negative side (the arena's average R is negative).
Romano-Wolf adjusted p's are analyst C's column; "not significant" is not evidence of no edge.

## SYN synthetic check (tool unit test): PASS

Simulated panels only: 50 setups, 57 sessions, Poisson lots (1 to 45 per setup-session, busy / quiet days; about
33,600 lots per panel), true mean 0, lot sd 1.3, common session shock. 2,000 panels per world, seed 2026122824,
B = 999 inside each panel.

| World | Truth IR_a (sd of the estimate across panels ÷ naive SE) | Tool IR_a (mean) | Tool ÷ truth | IR_b truth / tool | IR_c truth / tool |
|---|---|---|---|---|---|
| rho = 0.2 | 12.67 (formula sqrt(1 + (m − 1) rho): 12.31) | 12.03 | **0.95** (bar: within 10%) | 4.83 / 4.72 | 1.01 / 0.99 |
| rho = 0 | 0.99 | 0.98 | 1.00 (bar: IR 0.90–1.10) | 1.00 / 0.99 | 0.98 / 0.99 |

Size at nominal 5% (share of the 2,000 zero-edge panels rejecting; Monte-Carlo noise ±0.5 pt):

| Test | rho = 0.2 | rho = 0 |
|---|---|---|
| (a) lot t vs 1.96 | **88.4%** | 4.9% |
| (b) setup-day t vs 1.96 | **69.2%** | 5.2% |
| (c) day t vs 2.0 flat / vs t(D − 1) | 6.0% / 6.0% | 5.0% / 4.9% |
| (d) bootstrap-t: lot / cell / day estimator | 5.1% / 6.1% / 6.1% | 4.7% / 5.0% / 4.8% |
| (e) two-way (my copy) | 5.9% | 4.0% |
| (f1) CR1 vs t(D − 1) | 5.9% | 4.8% |
| (f2) sign flip: lot / day (my copy) | 5.4% / 6.0% | 4.8% / 5.1% |

All three bars met ((d) size inside 3–8% in both worlds). The tool's SE is 2–5% low at rho = 0.2 (the known
(D − 1) / D shrink of a bootstrap SE plus a ratio-estimator effect): IRs from this tool are, if anything, slightly
understated. Rejections split evenly between "too high" and "too low".

## Formula check against open implementations: done (statsmodels 0.15.0, arch 9.0.0, installed outside the repo)

- se_lot, the session-clustered CR1 SE and the prereg's two-way formula (session + setup − cell) on the arena book
  equal statsmodels' nonrobust / one-way cluster / two-way cluster SEs to 14 decimal places in all three windows
  (e.g. W-ALL: 0.00494 / 0.03366 / 0.03390).
- Stationary bootstrap vs `arch.bootstrap.StationaryBootstrap` (9,999 draws): SE_boot of the three estimators agrees
  within 1.9% at L = 2 and 3 (Monte-Carlo noise); mean block length 2.00 / 2.96 (tool) vs 2.00 / 2.95 (arch); the
  2.96 instead of 3.00 is the cut at the end of a 57-session draw, in both. L = 1: identical draws (failure 4).
- The scratch install was deleted; `code/a_formula_check.py` says how to re-run it.

## Configurations run

- Section 3, my part: **2,645** = statistics (a), (b), (c) and (d) (3 estimators × L) on 171 pooled unit-windows and
  (a), (c), (d) on 169 setup unit-windows; 340 of 340 unit-windows scored; (e), (f1) tests, (f2) are analyst B's
  (the tool also reports the CR1 SE and IR_f1 as defined in section 3).
- Section 6, SYN: **22** (2 worlds × 11 tests). Formula check: 3 closed forms + 3 block lengths.
- Seed repeats (seeds ..02 to ..05) of the registered configurations: not new configurations.
- **Post hoc, not pre-registered: 12 figures** (regime-demeaned IR_c at L = 1 / 3 for book / long / short = 6;
  lag-1 autocorrelation raw / demeaned × 3 = 6).

## Files

- Tool: `code/shared_day_boot.py` — `shared_day_boot(lots, unit_mask, L, B, seed)` returns the three estimators, the
  naive SEs, SE_boot, bootstrap-t p, c95, invalid-draw share and IR_a / IR_b / IR_c; the date draw depends only on
  (sessions, L, B, seed), so all units share the same dates.
- `code/a_run.py` (panel check, unit lines, section 3, seeds; 13 s), `code/a_syn.py` (17 s),
  `code/a_formula_check.py`, `code/a_posthoc.py`.
- `results/unit_lines.csv` (340 rows: n lots, active days, avg R, avg R w/o best day, best-day share, day t, avg R
  w/o top 2 days), `results/a_units.csv` (928 rows = 340 unit-windows × L), `results/a_seeds.csv`,
  `results/a_headlines.csv`, `results/a_class_summary.csv`, `results/a_syn_summary.csv`, `results/a_syn_tests.csv`,
  `results/a_syn_panels_rho02.csv` / `_rho00.csv`, `results/a_formula_check.csv`, `results/a_posthoc.csv`, logs
  `results/a_run_log.txt`, `a_syn_log.txt`, `a_formula_check_log.txt`. All under 0.5 MB.
- Nothing committed; nothing written outside the run folder; scratch deleted. I did not read analysts B's or C's
  files.

## In plain words

1. Counting every lot as an independent result makes the arena's t about 6.5 times too big (−28.5 is really about
   −4.4). Counting every setup-day as independent makes it about 28% too big for the book and more than double for
   one side alone.
2. The day-clustered t MCF already shows is not inflated by setups sharing days. With 17 sessions its 5% line is
   about 2.1, not 2.0.
3. One caution: across the whole window the day t for the book looks about 19% too big once runs of days are kept
   together — and that seems to be the 12-02 rulebook change, not a hidden day-to-day link. It is one more reason
   never to read the whole window as one regime.
4. The tool gives the right answer on made-up data where the truth is known, and matches statsmodels and arch.
