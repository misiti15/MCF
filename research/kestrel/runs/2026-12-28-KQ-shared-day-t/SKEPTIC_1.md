Educational only — not financial advice

# KQ-02 Shared-day t — SKEPTIC 1 (adversarial rebuild)

Run 2026-12-28-04 KQ. Research only, a statistics-tool study: no setup verdicts, no ranking, no rule change.
**Source: Live / "Live, resampled sessions"; R after LR8 costs.** Arena = Testing A–H + Setup Generator as one pool
(no account leads); Graveyard is separate and is not in any number below.
**Rule-change note (applies to every table):** ARENA rulebook from session 12-02, so W-ALL pools two regimes and is
never read as one; LR8 costs re-costed on one basis.

**DEVIATIONS: none.** B = 9,999, L = 1 (and L = 3) as registered; placebo K = 2,000 with inner B = 999 (the task
allowed K >= 500; the full K ran in under a minute). Seeds are my own (70122801.. series), on purpose.

My code imports nothing from the analysts: `code/s1_rebuild.py` (56 s, one process) and `code/s1_bigk.py`, both
starting from `data/lots.csv.gz` with `dup == 0`. I read the analysts' CSVs and .md files only to compare.

## In plain words (5 lines)
1. I could not break the arithmetic. Every headline number reproduces from the raw lots inside the prereg tolerance.
2. The lot-level t for the arena book is about 6.6 times too big and the setup-day t about 1.3 times too big. The day
   t is right at plain day draws (ratio 0.99).
3. The tool does NOT pass as registered. The day bootstrap is wrong for the lot-weighted book average: it gives
   about 1% false alarms in sign-flip worlds and 11% in resampled-session worlds, where 5% is claimed.
4. The day t for the two-regime W-ALL book reads 1.19-1.20 at 3-day blocks. That misses the "already honest"
   condition 3 (<= 1.15) and bar 4 (within 15%). The one-regime W-PRE window passes (1.01-1.03).
5. One thing the analysts' summaries left out: the setup-day ratio in W-PRE also moves more than 15% with 3-day
   blocks (1.31 to 1.55).

## Failures and limits first

- **The (d) bootstrap-t fails calibration for theta_lot (arena book).** Mine: W-ALL 0.85% (PL1) / 11.35% (PL2);
  W-PRE 0.45% / 11.55%. C: 0.35% / 12.05% and 0.75% / 11.40%. Both rebuilds are outside 3-8% and outside 2-10%.
  Under PL2 nearly all rejections are on one side (11.1 of 11.35 points "too high").
- **It is the estimator, not anyone's code.** The plain session-clustered lot t (CR1 vs t(D-1)) shows the same thing
  with no bootstrap at all: 3.9% / 13.2% at K = 200,000 (post hoc). Three sessions carry 76.5% of that estimator's
  session-clustered variance: 11-25 (2,278 lots, -1,202R), 10-15 (806 lots, -324R), 11-23 (965 lots, +65R).
- **H1's size depends on one session.** The analytic ratio is 6.82 with 11-25 and 3.87 without it (W-PRE: 7.13 and
  4.00). The direction (inflated) is safe; the "6.6" is not a stable constant.
- **H3 at L = 1 is close to a tautology**, as A and B say: a plain day draw forces about sqrt((D-1)/D) = 0.991. The
  informative checks are the placebo size of the day t and the L = 3 reading.
- **Bar 4 is missed twice, not once.** IR_c for the W-ALL book goes 0.99 to 1.19-1.20 (+21%). IR_b for the W-PRE book
  goes 1.31 to 1.55 (+18%; A's own file shows 1.32 to 1.55 on 5 seeds). A's summary lists only the first. W-PRE is
  one regime, so the 12-02 regime step cannot explain the second.
- My placebo covers the book only (the task asked for a quick check). The pooled-class means in bar 1 are C's alone.
- I did not rebuild section 4 (pairwise, ICC, Meff, Driscoll-Kraay), SYN, PL3, PL4, W-POST or the Graveyard.

## 1. Panel checks (tried to break; nothing broke)

| check | result |
|---|---|
| Rows / `dup == 0` / arena / Graveyard | 47,843 / 47,822 / 31,831 / 15,991 — matches BUILD.md |
| Graveyard leaking into the arena | no: `graveyard == 1` is exactly account `graveyard`, 0 lots elsewhere |
| Sessions | 57 arena, 10-06..12-24; `date_mismatch` 0; no lot dated 2024-11-01..2025-02-28 |
| Units vs `prereg_units.csv` (my own recount) | 1,308 of 1,308 rows match on lots and active sessions; 340 eligible |
| Look-ahead in eligibility | none: the rule uses counts inside each window only and reads no R |

## 2. Headline rebuild — arena, L = 1, B = 9,999

Live, resampled sessions; R after LR8 costs. Rule-change note as above. t(d) = theta / bootstrap SE.

| window | unit | sessions | lots | theta lot / cell / day | t (a) / (b) / (c) | bootstrap SE lot / cell / day | t(d) lot / cell / day | IR_a | IR_b | IR_c |
|---|---|---|---|---|---|---|---|---|---|---|
| W-ALL | book | 57 | 31,831 | -0.1407 / -0.1022 / -0.1213 | -28.51 / -8.52 / -6.18 | 0.0327 / 0.0156 / 0.0195 | -4.30 / -6.55 / -6.23 | **6.63** | **1.30** | **0.99** |
| W-ALL | long | 57 | 15,751 | -0.1480 / -0.1144 / -0.1398 | -22.08 / -6.71 / -4.53 | 0.0380 / 0.0372 / 0.0307 | -3.89 / -3.07 / -4.55 | 5.68 | 2.18 | 1.00 |
| W-ALL | short | 57 | 16,080 | -0.1336 / -0.0918 / -0.1156 | -18.46 / -5.48 / -2.92 | 0.0797 / 0.0404 / 0.0394 | -1.68 / -2.27 / -2.93 | 11.02 | 2.41 | 1.00 |
| W-PRE | book | 40 | 24,865 | -0.1726 / -0.1149 / -0.1588 | -30.91 / -7.71 / -7.05 | 0.0385 / 0.0196 / 0.0225 | -4.48 / -5.87 / -7.04 | **6.90** | **1.31** | **1.00** |
| W-PRE | long | 40 | 12,200 | -0.1694 / -0.1184 / -0.1502 | -22.56 / -5.55 / -4.42 | 0.0437 / 0.0480 / 0.0335 | -3.87 / -2.47 / -4.48 | 5.83 | 2.25 | 0.99 |
| W-PRE | short | 40 | 12,665 | -0.1756 / -0.1119 / -0.1488 | -21.33 / -5.40 / -3.07 | 0.0950 / 0.0512 / 0.0485 | -1.85 / -2.19 / -3.07 | 11.54 | 2.47 | 1.00 |

Five more seeds of my own, book: W-ALL IR_a 6.57-6.62, IR_b 1.28-1.30, IR_c 0.99-1.00; W-PRE 6.74-6.92, 1.31-1.33,
0.99-1.00. Invalid draws: 0 for all six units.

Reading the short side: the lot-level t of -18.5 is about -1.7 on a whole-session error bar, and the day t is -2.9.

**L = 3 (stationary blocks, B = 9,999), IR a / b / c:** W-ALL book 6.62 / 1.45 / 1.20, long 5.69 / 2.18 / 1.05,
short 10.36 / 2.47 / 1.11. W-PRE book 6.24 / 1.55 / 1.01, long 5.33 / 2.26 / 0.98, short 10.35 / 2.48 / 0.93.
Five more seeds, book IR_c at L = 3: W-ALL 1.18-1.19, W-PRE 1.02-1.03.

## 3. Headline by headline

Tolerance (prereg bar 3): within ±15% of the analysts' median for H1 and H2, ±0.10 absolute for H3.

| headline | A (bootstrap) | B (analytic) | C (placebo) | Skeptic 1 | finding |
|---|---|---|---|---|---|
| H1 IR_a, book W-ALL | 6.55 (6.55-6.61) | 6.82 (6.76 bootstrap-expected) | 6.72 | 6.63 (6.57-6.63) | **confirmed** — inflated; 3.87 without 11-25 |
| H2 IR_b, book W-ALL | 1.28 (1.27-1.31) | 1.30 | 1.31 | 1.30 (1.28-1.30) | **confirmed** — inflated |
| H3 IR_c, book W-ALL | 0.98 (0.98-1.00) | 1.000 (identity) | 1.005 | 0.99 (0.99-1.00) | **confirmed** at L = 1; L = 3 is 1.19-1.20 |
| H4 book W-PRE a / b / c | 6.87 / 1.32 / 0.99 | 7.13 / 1.34 / 1.00 | 6.77 / 1.29 / 1.007 | 6.90 / 1.31 / 1.00 | **confirmed** |
| H5 median IR_c, W-ALL | FG×SIDE 0.99, SETUP 0.985 | — | 1.004 / 1.014 | 0.991 (22 units) / 0.988 (75 units); 100% inside 0.80-1.25 | **confirmed** |
| H6 sd ratio N1 / N2, W-ALL | — | — | 1.247 (1.230-1.264) | 1.246-1.263 (3 seeds) | **confirmed** — the count needs a joint band |
| H7 (d) size, book W-ALL, PL1 / PL2 | — | — | day 4.30 / 4.85; cell 4.90 / 5.55; lot 0.35 / 12.05 | day 5.20 / 4.45; cell 4.70 / 4.80; lot 0.85 / 11.35 | **confirmed**, including the theta_lot failure |
| H8 (c) vs t(D-1), book W-ALL, PL1 / PL2 | — | — | 4.25 / 5.35 | 5.65 / 4.40 (K = 2,000); 5.01 / 5.05 (K = 200,000, post hoc) | **confirmed** — the day t holds its size |

Other figures checked against the analysts:
- Naive t's -28.51 / -8.52 / -6.18 and all theta values match A and B to the printed digit.
- Per-setup day t: largest gap to A's `unit_lines.csv` is 0.00005 and to B's `b_units.csv` 0.00000 (75 and 42 setups).
- Setup counts, W-ALL (75 setups): 1 above t 2, 9 below -2, 20 below -1.5, max 2.44, min -2.69 — equal to C.
  W-PRE (42 setups): 0 above 2, 4 below -2, max 1.50, min -2.66.
- H6 detail, W-ALL: count(t > 2) under no edge has mean 2.6 and band 0-6 with shared days kept (sd 1.95 vs 1.55
  independent). 95th percentile of max t: 5.29-5.34 joint vs 5.31-5.33 independent — no difference, as C found.
  W-PRE sd ratio 1.20-1.22 (C: 1.209).
- Side IRs: long 5.68 / 2.18, short 11.02 / 2.41 (A 5.66 / 2.16 and 10.9 / 2.38; B 5.75 / 2.19 and 11.45 / 2.42).
- Class medians, W-ALL: IR_a 1.65 over the 75 setups with 83% at or above 1.15 (A: 1.65, 83%). Largest invalid-draw
  share for a setup 11.8% (A: 12%).
- Third inflation estimate (sd of theta over 2,000 PL2 worlds / mean naive SE), book: W-ALL 6.62 / 1.32 / 1.01;
  W-PRE 6.80 / 1.30 / 0.99 (C: 6.72 / 1.31 / 1.005 and 6.77 / 1.29 / 1.007).
- Calibration contrast, book W-ALL, PL1 / PL2: lot-level t (a) rejects 90.4% / 76.5%; setup-day t (b) 25.4% / 13.8%
  (C: 91.0 / 77.6 and 24.9 / 13.9). W-PRE (d) sizes: day 4.65 / 5.00, cell 5.05 / 3.95, lot 0.45 / 11.55.

**Corrected (omissions, not wrong numbers):**
- A's summary says the W-PRE L = 3 readings "all pass". That is true for IR_c only. IR_b for the W-PRE book is 1.55
  at L = 3 against 1.31 at L = 1 (+18%), outside bar 4's 15%.
- C's H8 figures (4.25% / 5.35%) are fine but noisy. At K = 200,000 the day t's size is 5.0% in both worlds, in W-ALL
  and W-PRE.

## 4. Break attempts (post hoc, not pre-registered; 19 figures)

Arena book, analytic ratios (session-clustered SE / naive SE). Live; R after LR8 costs; rule-change note as above.

| variant | W-ALL t (a) / (b) / (c) | W-ALL IR_a / IR_b | W-PRE IR_a / IR_b | reading |
|---|---|---|---|---|
| Registered (dup == 0, arena only, inactive sessions skipped, sd with n-1) | -28.51 / -8.52 / -6.18 | 6.82 / 1.30 | 7.13 / 1.34 | base |
| 21 duplicate rows kept | -28.51 / -8.52 / -6.18 | 6.82 / 1.30 | 7.13 / 1.34 | no effect |
| Graveyard leaked in (47,822 lots) | -34.35 / -10.81 / -7.83 | 5.84 / 1.29 | 6.11 / 1.32 | would be visible: 47,822 lots, not 31,831 |
| sd with n instead of n-1 | -28.51 / -8.52 / -6.24 | 6.82 / 1.30 | 7.13 / 1.34 | day t moves 0.9%; no analyst did this |
| Cells = setup × session × account (3,464 cells) | -28.51 / -8.54 / -6.18 | 6.82 / 1.31 | 7.13 / 1.36 | no effect |
| Without session 11-25 | -21.72 / -8.70 / -6.15 | 3.87 / 1.36 | 4.00 / 1.44 | H1 falls by 43%; H2 and the day t hardly move |
| Cross-setup twin lots counted once (27,592 lots) | -24.80 / -8.12 / -6.40 | 5.45 / 1.20 | 5.63 / 1.21 | twins are part of the inflation, not most of it |

- Zero-filling a setup's inactive sessions (the wrong definition) leaves the setup counts at 1 above t 2 and 9 below
  -2 (max 2.35 instead of 2.44). The registered "skip" rule is what all three analysts used.
- Session means, book: -0.159 before ARENA (40 sessions), -0.033 since (17). Lag-1 autocorrelation +0.25 raw and
  +0.08 with each regime's own mean removed — the same as A's post hoc reading of the W-ALL L = 3 number.
- Sign of the ratios: every IR is bootstrap SE / naive SE as registered (above 1 = the naive t is too big). A, B and
  C all use that direction.
- Cell vs lot weighting: A's three theta values equal mine, so no mix-up.

## 5. What this says for the verdict bars (my view; the integrator grades)

- **Bar 1 (calibration):** met for theta_day and theta_cell on the book (4.5-5.2% and 4.7-4.8% in my run). Not met
  for theta_lot (0.85% / 11.35%).
- **FAIL line:** "(d) L = 1 size for the arena W-ALL book is outside 2-10% under PL2" is true for theta_lot in both
  C's run and mine. Section 6 registers (d) as three tests and section 9 names no estimator. Picking the two
  estimators that pass, after seeing the sizes, is a choice made after the fact. Read by the letter this is FAIL.
- **Bar 2 (5-seed spread under 5%):** met (A: 0.9 / 2.5 / 1.7%; my seeds agree).
- **Bar 3 (agreement):** met, skeptic included. H1 6.55 / 6.82 / 6.72 / 6.63; H2 1.28 / 1.30 / 1.31 / 1.30;
  H3 0.98 / 1.00 / 1.005 / 0.99.
- **Bar 4 (block length):** not met. IR_c W-ALL book +21%, IR_b W-PRE book +18%, and C's PL3 shows (d) at L = 3 at
  8.1-9.7%, outside 3-8%. So PASS is not available whichever way the FAIL line is read.
- **"Already honest" result for the day t:** conditions 1, 2 and 4 are met. Condition 3 is not met for the W-ALL
  book (1.19-1.20 against 1.15); it is met in W-PRE (1.01-1.03) and for both sides (0.93-1.11).

What stands as a measurement either way: lot-level t's are too big by about 6.6 times for the book (5.7 long, 11
short) and setup-day t's by about 1.3 times (2.2-2.4 by side). The day t read against t(D-1) keeps its 5% size inside
one regime. The count of setups above t 2 needs a joint band (0-6 with no edge, 75 setups). The observed 9 setups
below -2 is outside that band (C: p 0.008); I did not recompute that p.

## 6. Counts and housekeeping

- Registered configurations rebuilt (repeats with my own seeds, not new ones): 6 unit-windows × 9 statistics at
  L = 1 and L = 3; IR_c and IR_a on 157 FG × SIDE / SETUP unit-windows; setup counts for 2 windows; N1 / N2 for
  2 windows × 3 seeds; 8 tests × PL1 / PL2 × 2 windows on the book.
- Post hoc, not pre-registered: 19 figures (14 break-attempt rows, 1 zero-fill contrast, 2 concentration /
  autocorrelation lines, 2 large-K size rows). None can move the verdict.
- Files: `code/s1_rebuild.py`, `code/s1_bigk.py`; `results/s1_headlines.csv`, `s1_setup_t_counts.csv`,
  `s1_selection.csv`, `s1_placebo.csv`, `s1_break_attempts.csv`, `s1_bigk_size.csv`, `s1_log.txt` (largest 15 KB).
  No setup is named in any of them.
- No scratch files were needed. Nothing was committed and nothing outside the run folder was written. No network
  calls. t(D-1) lines are typed in (2.00324 at 57 sessions, 2.02269 at 40) because scipy is not installed.
