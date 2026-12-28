Educational only — not financial advice

# KQ-02 Shared-day correlation in our t-stats (tool) — NOTES

Run 2026-12-28-04 KQ, lane Q. Research only, report only: a statistics-tool study. No gate, no setup / family /
account verdict, no ranking, no rule change, nothing applied. No setup is named.
**Source of every number: Live** (closed paper lots) or **Live, resampled sessions** (whole sessions redrawn or
sign-flipped, nothing simulated); **R after LR8 costs**. Arena = Testing A-H + Setup Generator as ONE pool (no account
leads); Graveyard separate, never a headline.
**Rule-change note (applies to every table below):** ARENA rulebook from session 12-02 (1R = 0.125% of equity, −2R
per-setup daily stop, 400 slots, SHOCK-V, one rulebook), so the whole window (W-ALL, 10-06..12-24) pools two regimes
and is never read as one; LR8 costs re-costed on one basis for the whole window; ledger batches 11-12 / 11-17 / 11-19;
HALT-SCALE 12-03, lineup moves 12-03 / 12-09 / 12-15 / 12-21. W-PRE = 10-06..12-01 (one regime), W-POST = from 12-02.

**DEVIATIONS:** no registered K, B, seed, window, threshold or unit was changed or reduced by anyone. 23 smaller
items (choices where the prereg was silent, who ran which check) are listed in section 9. Extra work is counted as
"post hoc, not pre-registered" (about 264 figures) and moved no bar.

## In plain words (5 lines)

1. **Verdict: FAIL for the tool, by the rules written before the run.** The measurements themselves all reproduce
   (three analysts and two skeptics); it is the new bootstrap tool that missed its own pre-set test, on one of its
   three averages. So this run proposes no change to how MCF shows t-stats.
2. A t-stat that counts every trade as its own result is far too big for the arena pool: roughly 4 to 7 times
   (6.6-6.8 on the full record, 3.9 without the single session of 11-25). Counting every setup-day: about 1.3 times
   (2.2-2.4 times inside longs or shorts alone). Such t's should not be trusted when they turn up.
3. The "Day t" MCF already shows is not blown up by setups sharing days, and it gives about 5% false alarms where 5%
   is the target when days are redrawn one at a time (whole window and pre-ARENA window alike). In whole-window
   worlds that keep days in runs (across the 12-02 change) it false-alarms about 10%, against about 6% inside the
   pre-ARENA window; the pre-set "already honest" result is therefore NOT established for the whole window.
4. "How many setups are above t 2" swings 1.1-1.25 times more than it would if setups were unrelated. With no edge at
   all, 75 setups would show about 2.6 above t 2 (anywhere from 0 to 6); the board shows 1.
5. The lesson for the next attempt: fix the average in advance (one number per day), treat 12-02 as a boundary from
   the start, and test the tool on made-up data that has one giant session like 11-25.

## 1. Verdict and each bar (prereg section 9, applied literally)

**FAIL (tool).** PASS is out on any reading. Live, resampled sessions; R after LR8; rule-change note above.

| Bar | Item | Value | Threshold | Met |
|---|---|---|---|---|
| FAIL line | (d) day bootstrap, L = 1, arena W-ALL book, PL2 — lot-weighted average | **12.05%** (C); 11.95% (integrator); 11.35% (skeptic 1); 10.8% ± 1.4 (skeptic 2) | inside 2-10% | **tripped** |
| FAIL line | same — day-weighted / setup-day average | 4.85% / 5.55% | inside 2-10% | not tripped |
| FAIL line | SYN check fails / analysts disagree on direction | passes / none (all >= 1.15 on H1, H2) | — | not tripped |
| PASS 1 | (d) L = 1 book, PL1 / PL2: day-weighted; setup-day; **lot-weighted** | 4.30 / 4.85; 4.90 / 5.55; **0.35 / 12.05%** | 3-8% | **no** (lot-weighted) |
| PASS 1 | pooled classes, lot-weighted, PL2 | 7.94% as mean of 43 units; **8.60%** as mean of 4 class means; single units 2.1-40.2% | 3-8% | **no** (corrected by skeptic 2: does not hold) |
| PASS 1 | SYN check | tool ÷ truth 0.95; (d) 4.7-6.1% | 10%; 3-8% | yes, on well-behaved made-up panels only |
| PASS 2 | 5-seed spread of H1 / H2 / H3 | 0.9% / 2.5% / 1.7% | under 5% | yes (but see limits: not H1's real uncertainty) |
| PASS 3 | A / B / C and skeptic rebuild within tolerance | all six numbers inside; skeptics 1 and 2 inside | ±15%; ±0.10 | yes |
| PASS 4 | book, L = 3 vs L = 1: IR_c W-ALL; IR_b W-PRE | **1.21** (0.99 → 1.19); **1.18** (1.32 → 1.55) | within 15% | **no, twice** (second one found by integrator and skeptic 1; A had not flagged it) |
| PASS 4 | escape: PL3 shows (d) L = 3 holding for the book | 8.1 / 8.8 / 9.7% (C); 9.1 / 8.2 / 9.4% (integrator) | 3-8% | **no** |
| INFRA | panel, 340 eligible units, invalid draws for the book | all reproduce; at most 0.3% | <= 20% | not INFRA |

Why FAIL and not PROMISING: the prereg registers (d) for three averages and the FAIL line does not say which one it
means. The lot-weighted one is outside 2-10% in four runs (four separate code paths; the integrator's re-run uses
C's worlds, the two skeptics drew their own). Choosing "day-weighted only" now would be a
reading picked after seeing the numbers, and unresolved findings push the grade down, not up. PROMISING also needs
bar 1 to hold for the book and has no case for a block-length miss. **Prereg gaps to fix next time (4):** estimator
not named in the FAIL line / bar 1; "mean over the pooled classes" not defined; window not named for bar 4 and
"honest" condition 3; no PROMISING case for a block-length miss.

Cause of the failure (reproduced; the split is post hoc): one session, 11-25 (2,278 arena lots, −1,202R). In redrawn
worlds that happen to miss it, the lot-weighted test false-alarms 29%; in worlds that hold it, 0.6%. Three sessions
carry 76% of that average's session variance. It is the average, not the code: the plain session-clustered t (CR1)
gives 13.2% in two implementations and at K = 200,000 worlds.

## 2. The 8 headline numbers (arena, L = 1)

IR = how many times too big the t is (1.0 = honest; >= 1.15 inflated). Live, resampled sessions; R after LR8;
rule-change note above (W-ALL = two regimes pooled).

| # | Number | A (bootstrap) | B (formula) | C (placebo worlds) | Skeptics 1 / 2 | Reading |
|---|---|---|---|---|---|---|
| H1 | lot-level t, book W-ALL | 6.55 (6.55-6.61) | 6.82 | 6.72 | 6.63 / 6.59-6.65 | inflated. **Corrected (skeptic 2): "roughly 4-7x"; 3.87 without 11-25** |
| H2 | setup-day t, book W-ALL | 1.28 | 1.30 | 1.31 | 1.30 / 1.28-1.29 | inflated; 1.36 without 11-25 |
| H3 | day-clustered t, book W-ALL | 0.98 | 1.000 (identity) | 1.005 | 0.99 / 0.99 | honest at L = 1, but forced by arithmetic (0.991); **1.19-1.20 at L = 3** |
| H4 | same three, book W-PRE | 6.87 / 1.32 / 0.99 | 7.13 / 1.34 / 1.00 | 6.77 / 1.29 / 1.007 | 6.90 / 1.31 / 1.00 | inflated / inflated / honest (4.00 without 11-25) |
| H5 | median day-t ratio, 22 family-side units / 75 setups, W-ALL | 0.99 / 0.985 | n/a (identity) | 1.004 / 1.014 | 0.991 / 0.988 | honest; 100% of units inside 0.80-1.25 |
| H6 | count of setups above t 2: spread with shared days ÷ without | 1.248 (integrator, A's tool) | n/a | 1.247 (1.230-1.264) | 1.246-1.263 / 1.23 | needs a joint band. **Corrected (skeptic 2): "1.1-1.25x"** (1.105 with the sign-flip null) |
| H7 | false alarms of the day bootstrap, book W-ALL, PL1 / PL2: day-weighted; setup-day; lot-weighted | 4.30 / 5.15; 5.25 / 5.30; 0.35 / 11.95 (integrator, A's tool) | n/a | 4.30 / 4.85; 4.90 / 5.55; **0.35 / 12.05** | 5.20 / 4.45; 4.70 / 4.80; 0.85 / 11.35 // 5.0 / 5.8; 5.2 / 4.4; 0.8 / 10.8 | first two hold; **lot-weighted fails** |
| H8 | false alarms of Day t vs t(D − 1), book W-ALL, PL1 / PL2 | n/a | n/a | 4.25 / 5.35% | 5.65 / 4.40 (5.01 / 5.05 at 200,000 worlds, post hoc) // 5.6 / 5.6 | holds (target 5%) |

Corrections carried from the integrator: B's "bootstrap-expected" H1 line (6.76 / 7.04) overstates what a day
bootstrap returns by 2.7%; pooled over 199,980 draws it settles at 6.58 (W-ALL) and 6.85 (W-PRE). A, B and C compute
one quantity three ways, so their agreement is a code cross-check, not three lines of evidence (skeptic 2).

The book's t's behind the ratios (Live, R after LR8; never read W-ALL as one regime):

| Window | lot t | setup-day t | Day t | session-clustered lot t | 5% line t(D − 1) |
|---|---|---|---|---|---|
| W-ALL | −28.5 | −8.5 | −6.18 | −4.18 | 2.003 |
| W-PRE | −30.9 | −7.7 | −7.05 | −4.33 | 2.023 |
| W-POST (cannot tell yet) | −2.6 | −3.7 | −1.1 | −1.0 | 2.120 |

The Day t (−6.2) and the session-clustered lot t (−4.2) are different averages (one vote per day, −0.121, against
one vote per lot, −0.141), not an inflation. A's "honest version" column and A's short-side p-values (0.22 vs 0.006)
were **refuted by skeptic 2** (per-unit row turned into a finding; uses the uncalibrated lot-weighted test) and are
dropped.

## 3. Is the day-clustered t honest? The 4-part result: NOT met (3 of 4)

Live, resampled sessions; R after LR8; rule-change note above.

| Condition | Value | Threshold | Met |
|---|---|---|---|
| 1. Day-t ratio at L = 1, book and both sides, W-ALL and W-PRE | 0.975-0.999 | 0.90-1.10 | yes — forced by arithmetic, no evidence |
| 2. Median over 22 family-side units / 75 setups; share in 0.80-1.25 | 0.991 / 0.985; 100% | 0.90-1.10; >= 80% | yes — same caveat |
| 3. Ratio with days kept in runs (L = 3), book / long / short, W-ALL | **1.19** / 1.06 / 1.12 | <= 1.15 | **no (book)** |
| 3. same, W-PRE | 1.02 / 0.98 / 0.94 | <= 1.15 | yes |
| 4. False alarms of Day t vs t(D − 1), PL1 / PL2: W-ALL book; W-PRE book | 4.25 / 5.35%; 4.65 / 5.35% | 3-8% | yes |

Supported wording (skeptics' correction): the Day t is not inflated by shared days (by construction), false-alarms
about 5% when days are exchangeable, about 10% in whole-window block worlds (C 9.35%, integrator 10.70%, skeptic 2
9.9-10.0%; the exact C figure was not reproduced on C's own worlds — unverified, same reading), and about 6% in the
pre-ARENA window (5.5-6.3%, post hoc). **"It is the 12-02 rulebook step, not day-to-day carry-over" is a post hoc
reading, not tested**: three checks, each run after the miss was seen (A regime-demeaned ratio 0.98; B Newey-West 1.19
whole window vs 1.05 W-PRE; C block worlds 1.04 in W-PRE). B's Driscoll-Kraay 0.98 does not conflict: it is on the
lot-weighted average, which barely moves with blocks.
Separate line the prereg asks for: Day t read against a flat 2.0 gives 4.3 / 5.4% (W-ALL book), 5.9 / 6.8% for setups
and 5.8-7.1% at 17 sessions: about 1 point hotter than t(D − 1) at 17 sessions, still inside 3-8%.

## 4. The selection question (arena W-ALL, 75 eligible setups, each setup's Day t)

"No edge" worlds keep the setups' shared days. Live, resampled sessions; R after LR8; rule-change note above (two
regimes pooled). A pool statement only: no setup is named, ranked or judged, and none of this may be carried into a
FOOTRACE / RETIRE reading.

| Summary | Observed | Expected with no edge (5-95% band, shared days) | Band if setups were unrelated | p |
|---|---|---|---|---|
| setups with Day t above 2 | 1 | 2.6 (0-6) | 0-5 | 0.88 |
| setups with Day t above 1.5 | 1 | 5.7 (1-11) | 2-10 | 0.99 |
| setups with Day t below −2 | 9 | 2.3 (0-6) | 0-5 | 0.008 |
| setups with Day t below −1.5 | 20 | 5.5 (1-11) | 2-9 | < 0.001 |
| best / worst Day t | 2.44 / −2.69 | 3.16 / −2.95 | — | 0.70 / 0.46 |

- H6 = 1.247 (integrator 1.248 on dates C never drew: 1.246): shared days add about one setup to the top of the
  band; the expected count does not change. W-PRE (42 setups): 0 above 2 (expected 1.3, band 0-4), 4 below −2
  (p 0.074 with shared days, 0.039 read as unrelated); ratio 1.21.
- No surplus of positive Day t's over a no-edge world; a surplus of negative ones. That describes the pool (its
  average R is negative), not any setup. "Not significant" is not evidence of no edge; power is low at 57 sessions.
- **Corrected (skeptic 2): the Romano-Wolf column (smallest adjusted p 0.76-0.77, 0 of 75 below 0.10) and the
  best-t comparison (5.30 vs 5.29-5.34) are uninformative on this panel**: 57% of the null's best |t| come from the
  30 setups with <= 20 active days. Neither is a result. `results/c_romano_wolf_arena_ALL.csv` holds setup ids and
  must not be copied into a brief or board.

## 5. Calibration: false alarms at a 5% target (bar 3-8%)

Mean over the units of a class; POOLED4 = sides, origin × side, families, family × side. Analyst C, K = 2,000 worlds
(noise ±0.5 point); book cells re-run by the integrator and both skeptics. Live, resampled sessions; R after LR8;
rule-change note above.

| Test | W-ALL book PL1 / PL2 | W-ALL POOLED4 | W-ALL setups | W-PRE book PL1 / PL2 |
|---|---|---|---|---|
| lot t vs 1.96 | 91.0 / 77.6 | 53.3 / 46.6 | 35.1 / 28.4 | 91.8 / 79.2 |
| setup-day t vs 1.96 | 24.9 / 13.9 | 18.0 / 16.4 | = Day t | 26.0 / 12.6 |
| Day t vs flat 2.0 | 4.3 / 5.4 | 5.6 / 5.7 | 5.9 / 6.8 | 5.3 / 5.6 |
| Day t vs t(D − 1) | 4.3 / 5.4 | 5.1 / 5.3 | 5.0 / 5.9 | 4.7 / 5.4 |
| day bootstrap, day-weighted | 4.3 / 4.9 | 4.8 / 4.9 | 4.6 / 5.2 | 4.8 / 5.1 |
| day bootstrap, setup-day average | 4.9 / 5.6 | 4.9 / 4.9 | 4.6 / 5.2 | 4.6 / 3.3 |
| day bootstrap, **lot-weighted** | **0.4 / 12.0** | 4.6 / 7.9 | 6.2 / **8.6** | **0.8 / 11.4** |
| session-clustered lot t (CR1) vs t(D − 1) | 3.6 / **13.2** | **8.3 / 9.9** | **11.1 / 11.0** | 4.2 / **13.0** |
| whole-day sign flip, lot-weighted (PL2 only) | **12.0** | 8.0 | 7.8 | **11.3** |
| whole-day sign flip, Day t (PL2 only) | 5.2 | 5.2 | 5.8 | 5.2 |

- Every test on a one-number-per-day average holds; every session-clustered test on the per-lot average in the
  table fails under PL2. Not in the table: the two-way (setup and session) t on the per-lot average reads 3.5 / 5.9%
  for the book (pooled classes 4.0 / 5.2%, single units 0-41%), but nearly all of its PL2 false alarms sit on one
  side (5.7% too high, 0.2% too low), so it is not shown calibrated either.
- **Refuted (skeptic 2): B's "under about 10 effective sessions use the sign-flip p".** The arena book has 41
  effective sessions of 57 and still fails, sign flip included. No session-clustered p on a lot-weighted average is
  shown calibrated here at any size.
- Single setups range widely even for the Day t (3.9-31.0% under PL2): a record carried by one or two days can make
  any day-level test misbehave in redrawn worlds. No unit is named.
- Block worlds (PL3, W-ALL book): Day t 9.3%, bootstrap L = 1 9.0% (day-weighted), L = 3 8.1%. Pooled classes fine.
- Shuffled family labels (PL4): "this family differs from its side" comes up 51.9% of the time on a lot-level t with
  random families; 6.0% on a day-paired t; 5.6% on the day bootstrap of the daily difference.
- SYN (made-up panels, A): tool ÷ truth 0.95, (d) 4.7-6.1%. **Corrected: a pass on well-behaved panels only**; they
  have no dominant session, so SYN could not catch the failure above. Formula check: session-clustered and two-way
  error bars match statsmodels to 6 in a million; block bootstrap matches arch within 1.9% at L = 2 / 3.

## 6. Dependence measures (analyst B; not rebuilt by a skeptic)

Live, R after LR8; bands are Live, resampled sessions; rule-change note above. Arena W-ALL unless said.

| Measure | Value |
|---|---|
| Average day-to-day correlation, all 665 setup pairs | +0.04 (band +0.015..+0.064; no-link reference ±0.015); +0.02 market-adjusted |
| Same family group (86 pairs) | +0.29 (+0.16 market-adjusted) |
| Long with long / short with short / long with short | +0.10 / +0.21 / −0.11 (market-adjusted: +0.03 / +0.04 / 0.00) |
| Parent with its copy | +0.70 on 5 pairs (band +0.53..+0.83). **Corrected: too few pairs to say more than the direction** |
| Link between two lots in one session (ICC), book / long / short | 0.036 / 0.082 / 0.157 (market-adjusted 0.018 / 0.024 / 0.041) |
| Design effect: 31,831 book lots are worth | about 1,112 independent lots (3,424 setup-days about 2,023) |
| Effective number of independent setups among the 75 | 37-72 depending on formula (arithmetic cap 56 binds); families 22 → 18-21 |
| Day-to-day carry-over in the per-lot average (Driscoll-Kraay ratio), book | 0.98 (W-PRE 0.91): none |

In words: on average setups look almost unrelated, but only because same-side links (positive) and opposite-side
links (negative) cancel; most of the side link is the market's move. W-PRE shows the same pattern.
**Corrected (skeptic 2):** B's "rule 33's line would move 2.94 → 2.68" is dropped. Rule 33 counts configurations
tried in a setup's lineage, not live setups; the effective-setups figure says nothing about rule 33.

## 7. W-POST (17 sessions since ARENA) — descriptive, cannot tell yet

Live / Live, resampled sessions; R after LR8; ARENA rulebook throughout; lineup moves 12-03 / 12-09 / 12-15 / 12-21.
- Book ratios: lot t about 2.6-2.7x too big, setup-day t about 1.2x, Day t 0.98. Day t about −1.1 against a 5% line
  of 2.12 (not 2.0).
- Calibration at 17 sessions: day bootstrap on day-weighted / setup-day averages 4.2-5.1%; lot-weighted 1.95% under
  PL1 (outside 3-8%; by the prereg this is a "do not use", not a FAIL). Flat 2.0 runs about 1 point hot (5.8-7.1%).
- Selection (31 setups, sign-flip nulls): no-edge band for "above t 2" is 0-3; spread ratio 1.15. **Corrected
  (skeptic 2): the observed column is dropped** — the worst t printed by C belongs to a setup with 9 active days,
  below the 15-active-day line, so it supports no reading.

## 8. Graveyard (separate population; descriptive; never a reason to be excited)

Live / Live, resampled sessions; R after LR8; 46 sessions from 10-21; rule-change note above.
- Book ratios: lot t 3.0x too big, setup-day t 1.1x, Day t 0.99; sides 4.4-5.5x and 1.6-1.7x.
- Calibration (book, PL1 / PL2): Day t vs t(D − 1) 5.0 / 4.6%; day bootstrap 4.4-5.2% on all three averages (no
  single dominating session there). With runs of days the book reads conservative (0.85); short side 1.21.
- Selection, 25 setups: 0 above t 1.5 (no-edge band for "above 2": 0-3); 10 below −2 (band 0-3, p < 0.001). Spread
  ratio 1.34. Pairwise: long-long +0.36, short-short +0.29, long-short −0.25.

## 9. Deviations

No K, B, seed, window, threshold or unit changed; no compute reduction. Full list of 23: INTEGRATION.md section 6.
The ones that matter for reading:
- Choices where the prereg was silent: B's form of the setup-day ratio and sign-flip matrices; C's rule for which
  redrawn worlds score a unit (>= 8 distinct active sessions; 98-100% scored, lowest unit 88%); C used 9,999 random
  flips where all patterns were registered for 15-17-session units (noise only); PL4 leaves out 7 two-sided setups.
- Found by skeptic 2, not disclosed by C: C's inner validity rule counts distinct slots of the redrawn world, not
  distinct real sessions (thin units only; no effect on the book).
- C did not run SYN / the formula check (A ran both). A's L = 1 check against arch is not independent (same draws).
- The integrator's N1 re-run shares C's date draws at the registered seeds (arithmetic check only); a second set on
  other dates was added post hoc and agrees.
- Re-running `a_formula_check.py`, `b_formula_check.py`, `c_placebo.py`, `c_pl4.py` needs scipy / statsmodels / arch
  installed outside the repo.
- Not verified by anyone but the author: the dependence measures (prereg section 4; section 6 here) (B), PL3 / PL4 and pooled-class means (C; PL3
  book cells re-run by integrator and skeptic 2), SYN (A). Analyst isolation cannot be checked.

## 10. Configurations tried

**Registered: 5,233 of 5,233 scored** (section 3: 4,820; section 4: 213; section 5: 73; section 6: 127), recounted
by the integrator from the result files. Corrected tallies: A's "2,645" and B's "2,036" use other counting rules and
must not be summed; by the prereg's arithmetic A's share is 3,635 and B's 1,185. No work is missing.
**Post hoc, not pre-registered: about 264 figures** — A 12, B 54, C 56, integrator 64, skeptic 1 19, skeptic 2 about
59. Integrator repeats of registered configurations: 52. None moved a bar. Finalists: none (nothing is selected).

## 11. Stat line for every unit cited

Live, R after LR8 costs (`results/unit_lines.csv`); rule-change note above. Best-day share is n/a when total R <= 0.

| Unit, window | Lots | Active days | Avg R | Avg R w/o best day | Best-day share | Day t | Avg R w/o top 2 days |
|---|---|---|---|---|---|---|---|
| Arena book, W-ALL | 31,831 | 57 | −0.141 | −0.145 | n/a | −6.18 | −0.152 |
| Arena long, W-ALL | 15,751 | 57 | −0.148 | −0.162 | n/a | −4.53 | −0.173 |
| Arena short, W-ALL | 16,080 | 57 | −0.134 | −0.164 | n/a | −2.92 | −0.176 |
| Arena book, W-PRE | 24,865 | 40 | −0.173 | −0.182 | n/a | −7.05 | −0.192 |
| Arena long, W-PRE | 12,200 | 40 | −0.169 | −0.188 | n/a | −4.42 | −0.203 |
| Arena short, W-PRE | 12,665 | 40 | −0.176 | −0.217 | n/a | −3.07 | −0.233 |
| Arena book, W-POST (cannot tell yet) | 6,966 | 17 | −0.027 | −0.043 | n/a | −1.10 | −0.050 |
| Graveyard book, W-ALL (separate) | 15,991 | 46 | −0.135 | −0.144 | n/a | −5.50 | −0.148 |
| Graveyard long, W-ALL | 9,795 | 46 | −0.135 | −0.152 | n/a | −2.66 | −0.169 |
| Graveyard short, W-ALL | 6,196 | 46 | −0.136 | −0.148 | n/a | −2.58 | −0.160 |

Family, family × side and setup units are cited only as class medians and counts; their lines are in the same file.

## 12. Sources used (SOURCES.md; **0 of 16 were opened in full** — formulas came from memory and were then checked
against statsmodels / arch and the made-up panels, not against the papers)

1. Petersen (2009), Estimating Standard Errors in Finance Panel Data Sets — nber.org
2. Thompson (2011), Simple formulas for standard errors that cluster by both firm and time — econpapers.repec.org
3. Cameron, Gelbach, Miller (2011), Robust Inference With Multiway Clustering — cameron.econ.ucdavis.edu
4. Cameron, Gelbach, Miller (2008), Bootstrap-Based Improvements for Inference with Clustered Errors — nber.org
5. MacKinnon, Nielsen, Webb (2023), Cluster-robust inference: A guide to empirical practice — arxiv.org
6. Driscoll, Kraay (1998), Consistent Covariance Matrix Estimation with Spatially Dependent Panel Data — ideas.repec.org
7. Politis, Romano (1994), The Stationary Bootstrap — gnosis.library.ucy.ac.cy
8. Fama, French (2010), Luck versus Skill in the Cross-Section of Mutual Fund Returns — econpapers.repec.org
9. Kosowski, Timmermann, Wermers, White (2006), Can Mutual Fund "Stars" Really Pick Stocks? — econpapers.repec.org
10. Harvey, Liu (2022), Luck versus Skill ...: Reexamining the Evidence — people.duke.edu
11. Harvey, Liu (2021), Lucky factors — econpapers.repec.org
12. White (2000), A Reality Check for Data Snooping — users.ssc.wisc.edu
13. Nyholt (2004); Li, Ji (2005), Adjusting multiple testing ... eigenvalues of a correlation matrix — nature.com
14. Kish (1965), Survey Sampling (design effect) — en.wikipedia.org / cran.r-project.org summaries
15. Ibragimov, Mueller (2010), t-Statistic Based Correlation and Heterogeneity Robust Inference — princeton.edu
16. Bailey, Lopez de Prado (2014), The Deflated Sharpe Ratio — papers.ssrn.com

## 13. Limits

- A bootstrap cannot show a kind of day the 57 sessions never held: every error bar here is a floor, not a ceiling.
- H1's size rests on one session; the 0.9% seed spread is random-draw noise, not the uncertainty of the number.
- W-PRE is 40 of the same 57 sessions and contains 11-25: not a replication. W-POST has 17 sessions: cannot tell yet.
- The whole-window results mix two rulebooks; the regime explanation of the block-length miss is untested.
- Family groups are names, not tested mechanisms; "within family" is mostly generator setups with each other.
- All methods change the ERROR BAR only. Avg R, total R and the concentration columns stay the primary read.
- Reports a future proposal would touch were not proposed here (FAIL): rule 38's Day t column, the FOOTRACE review
  lists and the leaderboard, where the owner has said there are already many columns (ask first).

## 14. Conflict flagged (not resolved here)

`research/kestrel/KESTREL.md` line 89 still says "Primary (Testing H) leads any live summary". That conflicts with
the owner's 2026-12-20 one-arena rule ("Primary is gone. All testing accounts the same."). This run followed the
12-20 rule (no account leads). The charter was not edited; the owner should say which wording stands.

## 15. Files

ANALYST_A.md, ANALYST_B.md, ANALYST_C.md, INTEGRATION.md, SKEPTIC_1.md, SKEPTIC_2.md, PROPOSALS.md ("No proposals");
tool `code/shared_day_boot.py` (stays in this run folder; not for use on per-lot averages); results under `results/`
(`i_bars.csv` = every bar, `unit_lines.csv` = stat lines). Nothing committed; no config, ledger or owner message.

Educational only — not financial advice.
