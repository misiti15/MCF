Educational only — not financial advice

# KQ-02 Shared-day correlation in our t-stats — INTEGRATION

Run 2026-12-28-04 KQ, lane Q. Research only, report only: a statistics-tool study. Nothing here is a gate, a setup
verdict or a rule change, and no setup is named.
**Source of every number: Live** (closed paper lots) or **Live, resampled sessions**; **R after LR8 costs**. Arena =
Testing A-H + Setup Generator as one pool (no account leads); Graveyard separate, never a headline.
**Rule-change note (applies to every table below):** ARENA rulebook from session 12-02 (1R = 0.125% of equity, −2R
per-setup daily stop, 400 slots, SHOCK-V, one rulebook), so W-ALL pools two regimes and is never read as one; LR8
costs re-costed on one basis for the whole window; ledger batches 11-12 / 11-17 / 11-19; HALT-SCALE 12-03 and lineup
moves 12-03 / 12-09 / 12-15 / 12-21.

**DEVIATIONS (integrator):** no registered K, B, seed, window or threshold was changed or reduced. Three things to know.
(1) At the registered seeds my N1 date draws are the same draws analyst C used (A's tool and C's code call the random
generator the same way), so that comparison checks the arithmetic, not the draws; I added a second set on dates C
never used, labelled post hoc. (2) The skeptic's rebuild (part of PASS bar 3) is a separate pass and was not available
to me. (3) I ran 64 figures that are "post hoc, not pre-registered" (listed in section 6); none can move the verdict.

## Verdict view, first

**By the letter of PREREG section 9 the tool grades FAIL. PASS is out on any reading.**

1. **FAIL line tripped for one of the three registered estimators.** The day bootstrap-t (d) at L = 1, arena W-ALL
   book, under PL2: **12.05%** false alarms for the lot-weighted average (C), **11.95%** when I re-ran it with A's
   tool. The line is "outside 2-10%". The same test gives 4.85% for the day-weighted average and 5.55% for the
   setup-day average. The prereg registers (d) for all three estimators and does not say which one the FAIL line
   means. Picking the favourable one after seeing the numbers would be a post hoc choice, so I apply the strict
   reading. Under FAIL the prereg says no t-stat reporting proposal is made; none is made here.
2. **PASS bar 1 missed** for the same reason (book, lot-weighted: 0.35% under PL1, 12.05% under PL2; bar 3-8%).
3. **PASS bar 4 missed twice.** Book IR_c in W-ALL goes 0.99 → 1.19 from L = 1 to L = 3 (ratio 1.21; bar within
   15%). Book IR_b in W-PRE goes 1.32 → 1.55 (ratio 1.18) — analyst A did not flag this one. The escape clause does
   not rescue it: PL3 shows (d) L = 3 at 8.1-9.7% for the book (C), 8.2-9.4% with A's tool; bar 3-8%.
4. **If the owner reads the FAIL line as covering only the day-weighted average** (the estimator MCF's day t uses),
   the line is not tripped, but the result is still not PASS (bar 4), and the PROMISING list does not include a
   block-length miss. The prereg has a gap there. That reading is a decision for the owner, not for this file.

**The finding, which the prereg says is reported either way** (three analysts agree, tolerance met on all six numbers):

| What | Number (arena book) | Reading band |
|---|---|---|
| Lot-level t, W-ALL (H1) | too big by ×6.5-6.8 (−28.5 is about −4.2 to −4.4) | inflated |
| Setup-day t, W-ALL (H2) | too big by ×1.28-1.31 (×2.2-2.4 inside one side) | inflated |
| Day-clustered t, W-ALL (H3) | ×0.98-1.005 at L = 1; false alarms 4.25% / 5.35% vs a 5% target | honest at L = 1 |
| Same three, W-PRE, one regime (H4) | ×6.8-7.1 / ×1.29-1.34 / ×0.99-1.01 | inflated / inflated / honest |
| Count of setups above t 2 (H6) | 1.25× more variable than an independent reading | needs a joint band |

Live, resampled sessions; R after LR8; rule-change note above (W-ALL = two regimes pooled).

**"MCF's day-clustered t is already honest": 3 of the 4 conditions hold; the 4-part result is NOT met.** Condition 3
fails for the W-ALL book (IR_c at L = 3 is 1.19, bar ≤ 1.15). It holds in W-PRE (1.02) and for both sides (1.06 /
1.12). Three post hoc checks by three analysts (A regime-demeaned 0.98, B Newey-West 1.05 in W-PRE, C block worlds
1.04 in W-PRE) point to the 12-02 rulebook step, not day-to-day carry-over. They are post hoc and cannot move the bar.
Honest wording: the day t is right inside one regime; across the 12-02 change its error bar is about 19% too small.

## 1. Failures and limits first

- **The session bootstrap is not calibrated for the lot-weighted book average.** Confirmed with A's tool on C's
  worlds: 0.35% (PL1) and 11.95% (PL2) in W-ALL, 0.65% / 11.30% in W-PRE. C is right that it is the estimator, not
  C's code: the plain session-clustered t (f1) gives 13.25% under PL2 in both implementations. Three sessions carry
  76% of that estimator's session variance (C, post hoc), and one session (11-25, book −1,202R, 2,278 lots) takes
  H1 from 6.8 to 3.9 when removed (B). So H1's "×6.6" is itself a number carried by one day; the direction
  (inflated) is not in doubt, the size is.
- **A's SYN check passed but could not have caught this.** The simulated panels have no dominating session, so (d)
  on the lot-weighted average reads 5.1% there. SYN is a code test, not a calibration on our data.
- **H3 / H5 at L = 1 are near-tautologies** (A and B both say so): a plain day draw forces IR_c to
  sqrt((D − 1) / D) = 0.991. Pooled over 199,980 draws A's tool returns 0.9912. The real evidence that the day t is
  honest is C's placebo size (4.25% / 5.35%).
- **Block worlds (PL3, W-ALL book):** every L = 1 day-level test runs hot. (c) vs t(D − 1): 9.35% (C), 10.70% (A's
  tool, its own block worlds). In W-PRE the same test reads 5.95% / 6.30% (post hoc).
- **Skeptic rebuild pending.** My stand-in: 300 date draws rebuilt lot by lot in pandas match A's tool to 1e-16.
- W-POST (17 sessions) and Graveyard are reported by the analysts in full and cannot move the verdict. One W-POST
  cell is outside 3-8%: (d) lot-weighted, book, PL1 1.95%. Day-weighted and setup-day versions hold (4.2-5.1%).
- A bootstrap cannot show a kind of day the 57 sessions never held: every error bar here is a floor.

## 2. Task 1 — section 5 N1 read-out re-run with A's tool (cross-check of C)

Arena W-ALL, 75 eligible setups, 57 sessions, statistic = each setup's day t, B = 9,999, 5-seed means.
Live, resampled sessions; R after LR8; rule-change note above (two regimes pooled). No setup is named; not a verdict.
Before any read-out the script checks that its per-draw t reproduces the tool's own p-value and 5% line for every
setup (largest difference 0).

| Summary | Observed | C: N1 mean (5-95%) | C: p | A's tool, seeds ..31-35 | A's tool, other dates (post hoc) |
|---|---|---|---|---|---|
| max t | 2.44 | 3.16 (1.76-5.30) | 0.70 | 3.16 (1.76-5.30), p 0.70 | 3.15 (1.76-5.31), p 0.70 |
| min t | −2.69 | −2.95 (−4.61 to −1.72) | 0.46 | −2.95 (−4.61 to −1.72), p 0.46 | −2.95 (−4.58 to −1.74), p 0.46 |
| count t > 2 | 1 | 2.57 (0-6) | 0.88 | 2.57 (0-6), p 0.88 | 2.56 (0-6), p 0.88 |
| count t > 1.5 | 1 | 5.72 (1-11) | 0.99 | 5.72 (1-11), p 0.99 | 5.71 (1-11), p 0.99 |
| count t < −2 | 9 | 2.34 (0-6) | 0.008 | 2.34 (0-6), p 0.008 | 2.36 (0-6), p 0.008 |
| count t < −1.5 | 20 | 5.54 (1-11) | < 0.001 | 5.54 (1-11), p 0.0003 | 5.58 (1-11), p 0.0002 |

- At the registered seeds the two implementations agree to the fifth decimal on every mean, sd, band and p (same
  dates, different code). On dates C never drew (seeds ..01-05) the read-out is the same.
- **H6 confirmed.** sd of count(t > 2), joint ÷ independent: C **1.247** (1.230-1.264); A's tool with its own
  independent arm **1.248** (1.227-1.265); other dates 1.246 (1.227-1.266). sd 1.93 joint vs 1.55 independent.
- 95th percentile of max t: 5.30 joint vs 5.34 independent (C: 5.30 / 5.29). No difference.
- L = 3 sensitivity: ratio 1.289 (C 1.295); count t < −2 p 0.013 (C 0.012). Same reading.
- Romano-Wolf smallest adjusted p: 0.764 (C 0.77); 0 of 75 below 0.10. Not evidence of no edge.
- C's read-out stands. Files: `results/i_n1_seeds.csv`, `i_n1_vs_c.csv`, `i_n1_h6.csv`.

## 3. Task 2 — three-way agreement, H1-H4 (arena book, L = 1)

A = bootstrap IR (seed 2026122801; 5-seed range in brackets). B = analytic IR. C = spread over 2,000 PL2 worlds ÷
mean naive SE. Live, resampled sessions; R after LR8; rule-change note above.

| Headline | A bootstrap | B analytic | C placebo | Median | Furthest from median | Tolerance | Met |
|---|---|---|---|---|---|---|---|
| H1 IR_a W-ALL | 6.55 [6.55-6.61] | 6.82 | 6.72 | 6.72 | A −2.6% | ±15% | yes |
| H2 IR_b W-ALL | 1.28 [1.27-1.31] | 1.30 | 1.31 | 1.30 | A −1.5% | ±15% | yes |
| H3 IR_c W-ALL | 0.98 [0.98-1.00] | 1.000 | 1.005 | 1.000 | A −0.017 | ±0.10 | yes |
| H4 IR_a W-PRE | 6.87 [6.73-6.94] | 7.13 | 6.77 | 6.87 | B +3.8% | ±15% | yes |
| H4 IR_b W-PRE | 1.32 [1.30-1.33] | 1.34 | 1.29 | 1.32 | C −2.1% | ±15% | yes |
| H4 IR_c W-PRE | 0.99 [0.98-1.00] | 1.000 | 1.007 | 1.000 | A −0.011 | ±0.10 | yes |

All six inside tolerance; no direction disagreement (all three ≥ 1.15 on H1 and H2). 5-seed spreads 0.9% / 2.5% /
1.7% for H1-H3 (bar under 5%). File `results/i_threeway.csv`.

**Where they differ, and who is right:**

- **H1: A 6.55-6.61 vs B 6.82.** Both are right about different things. B's figure is the textbook session-clustered
  error bar, which carries a D / (D − 1) factor (+0.9%) and treats the average as a straight line in the session
  totals. The bootstrap does not: when the 2,278-lot session is drawn twice the lot count rises with it, which damps
  the swing. Pooling 199,980 draws of A's tool gives **6.58** (W-ALL) and **6.85** (W-PRE), against B's
  "bootstrap-expected" 6.76 and 7.04. So A's number is what a day bootstrap really returns; B's expected line
  overstates it by 2.7%. For IR_b and IR_c the two routes meet (1.288 vs 1.287; 0.9912 vs 0.9912). Post hoc, 6 figures.
- **H1: C 6.72 vs A 6.58.** Same quantity; C used 2,000 worlds and stated ±1.6% noise. Re-running A's tool on C's
  2,000 worlds gives 6.725, the same as C. A's 5 × 9,999 draws are the tighter estimate.
- **B's Driscoll-Kraay 0.98 ("no carry-over") vs the 1.19 at L = 3.** No conflict: Driscoll-Kraay was registered on
  the lot-weighted average, and A's IR_a barely moves with blocks (6.59 → 6.58). The 1.19 is the day-weighted average.
- **B's sqrt(deff) 5.35 vs 6.82.** B's own explanation holds: one session dominates; without it 3.95 vs 3.87.

## 4. Task 3 — block length, and every section-9 bar

### Block length (book and sides; 5-seed means)

A = registered (A's tool, seeds ..01-05). Check = my re-draw with C's block generator (seeds ..41-45, post hoc).
Live, resampled sessions; R after LR8; rule-change note above.

| Unit, window | IR_a L1 → L3 | IR_b L1 → L3 | IR_c L1 → L3 | IR_c ratio (A / check) | IR_c L3 ≤ 1.15 |
|---|---|---|---|---|---|
| book, W-ALL | 6.59 → 6.58 | 1.28 → 1.44 (ratio 1.12) | 0.99 → **1.19** | **1.21 / 1.19** | **no** |
| long, W-ALL | 5.68 → 5.75 | 2.17 → 2.20 | 0.99 → 1.06 | 1.07 / 1.06 | yes |
| short, W-ALL | 10.94 → 10.43 | 2.40 → 2.49 | 0.99 → 1.12 | 1.13 / 1.11 | yes |
| book, W-PRE | 6.85 → 6.34 | 1.32 → **1.55 (ratio 1.18)** | 0.99 → 1.02 | 1.04 / 1.04 | yes |
| long, W-PRE | 5.78 → 5.34 | 2.24 → 2.26 | 0.98 → 0.98 | 1.00 / 0.99 | yes |
| short, W-PRE | 11.41 → 10.41 | 2.45 → 2.50 | 0.98 → 0.94 | 0.96 / 0.95 | yes |

Two independent block generators agree within 1.5%. A's 1.19 is right. A's statement that IR_a and IR_b "do not
depend on block length in any way that changes the reading" is true for the reading band (inflated either way) but
the W-PRE book IR_b ratio of 1.18 is outside the bar's 15% and should have been listed. File `results/i_block.csv`.

### Section-9 bars, one by one (`results/i_bars.csv`)

| Bar | Item | Value | Threshold | Met |
|---|---|---|---|---|
| PASS 1 | (d) L = 1, book W-ALL, PL1 / PL2 — day-weighted | 4.30% / 4.85% (A's tool 4.30 / 5.15) | 3-8% | yes |
| PASS 1 | same — setup-day average | 4.90% / 5.55% (5.25 / 5.30) | 3-8% | yes |
| PASS 1 | same — **lot-weighted** | **0.35% / 12.05%** (0.35 / 11.95) | 3-8% | **no** |
| PASS 1 | pooled classes, mean over 43 units: day / cell / lot | 4.78 / 4.87; 4.90 / 4.86; 4.56 / 7.94 | 3-8% | yes |
| PASS 1 | pooled classes, mean of the 4 class means, lot-weighted | 3.65% / **8.60%** | 3-8% | **no** (prereg does not say which mean) |
| PASS 1 | SYN check (simulated panels) | tool ÷ truth 0.95; IR 0.98-0.99 at rho 0; (d) 4.7-6.1% | 10%; 0.90-1.10; 3-8% | yes |
| PASS 2 | H1 / H2 / H3 5-seed spread | 0.9% / 2.5% / 1.7% | under 5% | yes |
| PASS 3 | A / B / C on H1-H4 | section 3 table | ±15%; ±0.10 | yes |
| PASS 3 | skeptic's rebuild inside tolerance | not available here | — | **pending** |
| PASS 4 | book L = 3 vs L = 1, W-ALL: IR_a / IR_b / IR_c | 1.00 / 1.12 / **1.21** | within 15% | **no** (IR_c) |
| PASS 4 | book L = 3 vs L = 1, W-PRE: IR_a / IR_b / IR_c | 0.93 / **1.18** / 1.04 | within 15% | **no** (IR_b) |
| PASS 4 | escape: PL3 shows (d) L = 3 holding, book: day / cell / lot | 8.05 / 8.75 / 9.65% (A's tool 9.05 / 8.15 / 9.35) | 3-8% | **no** |
| FAIL | (d) L = 1 book W-ALL under PL2: day / cell / **lot** | 4.85% / 5.55% / **12.05%** | inside 2-10% | **tripped for lot-weighted** |
| FAIL | SYN fails | passes | — | not tripped |
| FAIL | direction disagreement on H1 or H2 | none (all ≥ 1.15) | — | not tripped |
| INFRA | panel, eligible units, invalid draws, unscored headline | all reproduce (A, B, C); book invalid ≤ 0.3%; none unscored | ≤ 20% | not INFRA |
| W-POST | (d) at 17 sessions, book, PL1 / PL2: day; cell; lot | 4.20 / 4.21; 4.50 / 5.11; **1.95** / 3.66% | 3-8% | day and cell yes; lot no — not a FAIL by rule |

Live, resampled sessions; R after LR8; rule-change note above.

**"Already honest" — the 4-part result:**

| Condition | Value | Threshold | Met |
|---|---|---|---|
| 1. IR_c at L = 1, book and both sides, W-ALL and W-PRE | 0.975-0.999 (all units, all 5 seeds) | 0.90-1.10 | yes (near-tautology) |
| 2. Median IR_c, 22 FG × SIDE / 75 SETUP units; share in 0.80-1.25 | 0.991 / 0.985; 100% / 100% (C: 1.004 / 1.014; 100%) | 0.90-1.10; ≥ 80% | yes |
| 3. IR_c at L = 3, book / long / short — W-ALL | **1.19** / 1.06 / 1.12 | ≤ 1.15 | **no (book)** |
| 3. same — W-PRE | 1.02 / 0.98 / 0.94 | ≤ 1.15 | yes |
| 4. (c) vs t(D − 1), PL1 / PL2 — W-ALL book; pooled; setups | 4.25 / 5.35; 5.12 / 5.25; 5.03 / 5.94% | 3-8% | yes |
| 4. same — W-PRE | 4.65 / 5.35; 4.87 / 5.44; 4.96 / 5.43% | 3-8% | yes |

Result: **not met as a 4-part result** (condition 3, W-ALL book). Met in full inside the one-regime window.
Separate line the prereg asks for: (c) read against a flat 2.0 gives 4.30 / 5.35% (W-ALL book), 5.30 / 5.55%
(W-PRE), 5.75 / 6.67% at 17 sessions — hotter than t(D − 1) by about 1 point at 17 sessions, inside 3-8%.

**H6:** 1.247 (C), 1.248 (A's tool) — at or above 1.15: a count of setups above a t line needs a joint band.
Joint 5-95% band for count(t > 2) is 0-6 against 0-5 independent; the mean count (2.6 of 75) does not change.

## 5. Other points where the analysts' files differ

- **PL3 W-ALL book, (c) vs t(D − 1): C 9.35%, mine 10.70%.** Different block-world generators (C's loop, A's
  vectorised one) on the same seed, so different worlds; noise at 2,000 worlds is about ±0.7 point. Both outside 3-8%.
- **Configuration tallies.** A reports 2,645 and B 2,036 for section 3; they sum to 4,681, not 4,820. Neither is
  wrong about what was computed: A counted (d) for a single setup as 1 per block length (the prereg counts 3
  estimators), and A and B both counted (a), (b), (c). Counted from the result files the prereg's way, nothing is missing.
- **(f2) for units with 15-17 active sessions:** B enumerated all sign patterns; C used 9,999 random flips inside
  placebo worlds (C's deviation 1). Monte-Carlo noise only.
- **Pooled-class mean of the lot-weighted (d) under PL2:** C's 7.94% is the mean over 43 units; the mean of the four
  class means is 8.60%. The prereg does not say which. It does not change the grade (the book already fails).

## 6. Task 4 — deviations and configuration count

**Registered configurations: 5,233 of 5,233 scored** (recount from the result files, `results/i_coverage.csv`).

| Block | Registered | Found | By |
|---|---|---|---|
| Section 3 core | 4,820 | 4,820 | A: a, b, c, d at L = 1 / 2 / 3; B: f1, f2 × 2, e |
| Section 4 dependence | 213 | 213 | B (24 pairwise tables, 144 ICC, 36 Meff, 9 Driscoll-Kraay) |
| Section 5 selection | 73 | 73 | C |
| Section 6 calibration | 127 | 127 | C 105 (PL1-PL4), A 22 (SYN) |
| **Total** | **5,233** | **5,233** | |

**Post hoc, not pre-registered: 186 figures** — A 12, B 54, C 56, integrator 64. None can move the verdict.
Integrator's 64: N1 / N2 read-out and H6 on dates C never used (13); pooled 199,980-draw IRs (6); block-length
re-draw with C's generator (18); PL3 on W-PRE with A's tool (9); placebo spread ratios (18).
Integrator's repeats of registered configurations (not new ones): 52 (section 5: N1 6, N2 6, L = 3 6, Romano-Wolf 1;
section 6 book only: W-ALL PL1 6, PL2 6, PL3 9; W-PRE PL1 6, PL2 6).

**Every deviation from the prereg, in one list:**

| # | Who | Deviation | Effect |
|---|---|---|---|
| 1 | all | No K, B, seed, window, threshold or unit changed; no compute reduction | none |
| 2 | A | 5-seed repeat run on every unit at L = 1 and on book / sides at L = 3 (more than asked) | none |
| 3 | A | In SYN, (e) and (f2) are A's quick copies; (f2) reuses one sign matrix for all panels | SYN rows for (e), (f2) only |
| 4 | A | Formula check at L = 1 is not independent (same draws as arch); L = 2 / 3 is | stated |
| 5 | A | `unit_lines.csv` and the tool's CR1 / IR_f1 columns overlap B's part | none |
| 6 | B | IR_b compares the session-clustered SE of the setup-day mean with its naive SE (prereg formula); the Moulton version is in the CSV only | choice where prereg silent |
| 7 | B | Headline IR_a keeps the D / (D − 1) factor; "bootstrap-expected" line removes it | +0.9% on H1 |
| 8 | B | (f2): one 9,999 sign matrix per population-window shared by its units; all patterns when D ≤ 17 | none |
| 9 | B | P2 "≥ 8 active sessions each" counted inside the common span; pair set fixed from the real sample; shuffle rules; ICC "largest day" per unit; Driscoll-Kraay without small-sample factor | choices where prereg silent |
| 10 | B | Driscoll-Kraay also run on market-adjusted R (prereg text says both bases, its count says 9) | 9 figures counted post hoc |
| 11 | C | (f2) inside placebo worlds uses 9,999 random flips even for units with 15-17 sessions | noise only |
| 12 | C | A unit is scored in a PL2 / PL3 world only with ≥ 8 distinct active sessions; (d) p needs ≥ 200 valid inner draws | 98-100% of worlds scored; lowest unit 88% |
| 13 | C | (b) for one setup = (c) vs 1.96; (e) undefined for one setup | by definition |
| 14 | C | PL4 leaves out the 7 two-sided setups (304 lots) | small |
| 15 | C | Seeds restart per population-window; N1, N2, N3 drawn in sequence from one generator; third IR estimate has one world seed | third estimate ±1.6% |
| 16 | C | SYN and the open-implementation formula check not run by C (A ran both); C's substitute is a self-test | covered by A |
| 17 | C | Shared `code/__pycache__` deleted during clean-up | caches only |
| 18 | B, C | scipy / statsmodels / arch installed in scratch and deleted; `a_formula_check.py`, `b_formula_check.py`, `c_placebo.py`, `c_pl4.py` need them to re-run | re-run needs a pip install outside the repo |
| 19 | integrator | N1 at the registered seeds shares C's date draws; own-date set added post hoc | section 2 |
| 20 | integrator | N2 with A's tool uses one tool draw per setup (seed × 1000 + setup number); placebo inner draws seeded 2026122822 × 10000 + world; PL3 worlds from A's generator | prereg gives no rule; noise only |
| 21 | integrator | t(D − 1) lines typed in (2.00324 / 2.02269) because scipy is not installed | none |
| 22 | integrator | Skeptic rebuild not available | PASS bar 3 half-scored |
| 23 | prereg gaps found | FAIL line and bar 1 do not name the estimator; "mean over the pooled classes" does not say units or classes; bar 4 and "honest" condition 3 do not name the window; PROMISING has no case for a block-length miss | section "Verdict view" |

Isolation: A, B and C each state they read none of the others' files before filing. B and C saw file names only.

## 7. What a follow-up would need (not a proposal)

A new pre-registration that names the estimator (day-weighted or setup-day average), names the window for the
block-length bar, and treats the 12-02 rulebook change as a regime boundary from the start. The numbers in this run
suggest such a tool would hold its size (4.3-5.6% for the book, 4.8-4.9% for pooled classes), but that is for a new
run to show, not for this one to claim.

## 8. Files

- Code: `code/i_n1.py` (45 s), `code/i_checks.py` (30 s), `code/i_bars.py`. One process; no network; no scratch used.
- Results: `results/i_n1_seeds.csv`, `i_n1_vs_c.csv`, `i_n1_h6.csv`, `i_threeway.csv`, `i_bigB.csv`, `i_block.csv`,
  `i_placebo_book.csv`, `i_slow_rebuild.csv`, `i_coverage.csv`, `i_bars.csv` (largest 21 KB).
- Nothing committed, nothing written outside the run folder, no config or owner message.

## In plain words

1. Counting each lot as its own result makes the arena's t about 6.6 times too big; counting each setup-day, about
   1.3 times. Three independent methods agree on that.
2. The day-clustered t MCF already shows is not inflated by setups sharing days, as long as it is read inside one
   rulebook period. Across the 12-02 change its error bar is about a fifth too small.
3. "How many setups are above t 2" swings about 25% more than an independent reading says.
4. The tool itself fails its own pre-set test on one of its three averages (the lot-weighted one), and misses the
   block-length bar. By the rules written before the run, that is a FAIL for the tool and no reporting change is proposed.

Educational only — not financial advice.
