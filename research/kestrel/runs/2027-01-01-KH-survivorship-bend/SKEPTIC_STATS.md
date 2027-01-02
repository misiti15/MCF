Educational only — not financial advice

# KH-20 Survivorship bend — SKEPTIC, statistics lens

Run 2027-01-01-20 KH, lane H (Move Hunt). Written 2027-01-02 (market closed). Own code
(`code/skeptic_stats_kh20.py`, imports nothing from the analysts' scripts; reads only the builder tables).
**BAR STUDY** on **Live session bars** (L rows, 2026-10-06..2026-12-31) and **2-year history bars** (Y rows,
2025-04-07..2026-10-05). Not Live trades, not a 2-year backtest, not a Session replay. The two tiers are never
mixed in one number. No trade is formed and no R is shown, so no cost model applies. Movers are measured from
09:50 ET on. No bar pack was opened, no Alpaca or MarcoFlow request was made, nothing was committed.

Convention as in the analyst files: d = full universe − survivor-style universe, per session. Negative d = the
survivor-style universe OVERSTATES the rate.

## 0. The short version

1. **The arithmetic of the three analysts is right.** My rebuild of all five universes matches the builder with 0
   cells different, and my per-session values match A, B and C (largest gap 5e-07, rounding in C's file).
2. **The run is a FAIL by PREREG section 7 and should be written as one**: 5 dropped entities / 56 name-sessions
   against the 8 / 100 line. Nothing below lifts that.
3. **The "FIRM-NONE" rows on Live session bars are not evidence of no bias.** At a dropped share of 0.08% the band
   test could not have failed whatever the dead names did. Scaled to the share the 2-year tier is thought to miss,
   the Live interval for the primary is −25%..+3% of the ratio, which does not exclude a material bias.
4. **The sign of the primary (L3) is not known.** 16 of the 20 sessions that differ are positive; the mean is
   negative because of two sessions. "Opposite to KH-04's lead" should not be written.
5. **Day t is the wrong tool for these differences** (58-98% exact zeros, one or two outliers). It hides two
   firm-by-arithmetic rows (L4, L5) and prints a constant (t = 1.00) for L6.
6. **The model line "at most −0.19 points (−2.6%)" does not survive.** It is a point value; the honest range from
   the same inputs is −2.4%..+9.8%, and the missing share itself is known only to a factor of about 3 each way.
7. The best bound on the repeat ratio is the 2-year row Y2, not L3: about ±2% at a 2.4% missing share, IF the 15
   later-gone names stand for the invisible dead ones. That IF is untested.

## 1. Findings, ranked by how much they change the answer

### F1. FIRM-NONE at this distance is a test that could not fail (changes how 7 of the 12 rows are read)

- One event moves the Live repeat rate (L2) by about 0.010 points, 0.14% of the rate: one more or one fewer
  repeat mover among about 183 flagged names on one of 52 sessions. Reaching PREREG's 2% line needs about 14
  events of the same sign. The dropped names supplied 3 movers and 8 repeat-flag rows.
- Recall@50 (L6): the most the 3 dropped movers could do is about 0.11 points (0.47% of the rate).
- So "|relative bias| < 2% and ±2 SE inside ±3%" was close to guaranteed before scoring. The class says the
  dropped share is tiny, which the builder already printed.

The fair way to read the rows is **bias per 1% of name-sessions dropped**:

| # | dropped share | relative bias per 1% dropped | ±2 SE (sessions) | 5-session block bootstrap, 95% | entity bootstrap, 95% |
|---|---|---|---|---|---|
| L1 base rate | 0.086% | −1.00 | −1.33..−0.66 | −1.71..−0.32 | −1.71..−0.28 |
| L2 repeat rate | 0.076% | −3.69 | −8.92..+1.55 | −11.44..+0.26 | −8.14..0.00 |
| **L3 repeat ratio (primary)** | 0.076% | **−2.84** | −8.01..+2.32 | **−10.46..+1.19** | −6.68..+0.47 |
| L4 opening-range lift | 0.086% | +3.09 | −0.75..+6.94 | +0.38..+7.91 | +0.39..+7.46 |
| L5 gap lift | 0.086% | +4.01 | −1.57..+9.60 | +0.40..+10.59 | +0.39..+10.15 |
| L6 recall@50 | 0.086% | +1.82 | −1.82..+5.45 | 0.00..+5.45 | 0.00..+5.45 |
| L7 repeat ratio, S-REBUILD | 0.528% | +0.44 | −0.30..+1.19 | −0.68..+1.03 | not run |
| L8 recall@50, S-REBUILD | 0.544% | −0.28 | −1.28..+0.71 | −1.41..+0.58 | not run |
| Y1 base rate | 0.612% | −1.06 | −1.18..−0.94 | −1.20..−0.93 | −1.49..−0.62 |
| **Y2 repeat ratio** | 0.612% | **−0.01** | −0.61..+0.59 | −0.64..+0.64 | **−0.86..+0.75** |
| Y3 gap lift | 0.612% | +1.52 | +0.92..+2.13 | +0.96..+2.24 | +0.68..+2.50 |
| Y4 recall@50 | 0.612% | +0.11 | −0.42..+0.63 | −0.36..+0.63 | −0.90..+0.18 |

Sessions: L1, L4, L5, L6, L8 57; L2, L3, L7 52; Y rows 373. Name-sessions full / survivor-style: Live 64,754 /
64,698 (S-REBUILD 64,402); repeat-scored Live 59,144 / 59,099; 2-year 405,452 / 402,971. Entities: 5 (S-LIST),
15 (P-GONE). "Entity bootstrap" resamples the dropped names, each scored by removing it ALONE.

- **Corrected reading of L3:** at a 2.4% missing share (C's projection) the Live interval is −25%..+2.9% of the
  ratio (block bootstrap), −16%..+1.1% (entity bootstrap). A material overstatement (10%) is not excluded by the
  Live tier. Five names cannot exclude it.
- **Corrected reading of Y2:** ±1.5% at 2.4% missing (sessions), −2.1%..+1.8% (entities); at a 5.6% missing share
  −4.8%..+4.2%. This is the only row that bounds the repeat ratio usefully, and it rests on 15 names that were
  ALIVE at the 2-year pull (2,317 of their 2,481 rows are 21+ sessions before they left the packs).

### F2. The sign of the primary is not determined (changes A's and C's headline sentence)

L3, Live session bars, TRUE 1.7691 against S-LIST 1.7729, mean d −0.0038 (−0.22%), 52 sessions, 59,144 / 59,099
name-sessions. All reproduced. What the mean hides:

| piece | value |
|---|---|
| sessions with d not 0 | 20: **16 positive, 4 negative** (sign test p 0.012, in the POSITIVE direction) |
| part from the base-rate arithmetic (same movers, fewer names) | **+0.0011** (46 sessions with an unchanged repeat rate add +0.0009) |
| part from the repeat rate changing | **−0.0050**, 6 sessions; 2026-11-02 (−0.123) and 11-04 (−0.131) are 128% of the sum |
| day t / 5-session block t / Newey-West(5) t | −1.10 / −1.23 / −0.92 |
| sign-flip randomisation p | 0.49 |
| bootstrap, share of resamples with a negative mean | 87% (sessions), 81% (5-session blocks) |
| w/o best day / w/o top 2 days | −0.0013 / +0.0011 (sign flips) |
| dropped names one at a time | ROKU −0.0026, KVUE −0.0016, VRNS +0.0003, INDV +0.00003, VAL 0 |
| pooled ratio (sum of movers over sum of names, not mean of session ratios) | 1.7789 against 1.7825, d −0.0036 (−0.20%), session bootstrap −0.63%..+0.09% |

- The mean and the typical session disagree on the sign. The negative mean is two mornings on which a dropped
  mover's list place went to a name that happened to carry a repeat flag (A's replacement channel; confirmed).
- **Does not survive:** "the survivor-style universe slightly overstates the repeat ratio" and "opposite to
  KH-04's lead" as findings. **Survives:** "not different from zero at this dropped share; sign unknown".
- Mean of session ratios against pooled ratio makes no difference (−0.22% against −0.20%), so the estimand
  choice is not the problem.

### F3. The model line "at most −0.19 points (−2.6%)" is a point value, not a bound (changes C's D6)

- Its input is the Live dropped names' repeat rate, 0 of 8 flag rows, all ROKU. The exact 95% interval for 0 of
  8 is 0%..36.9%. Kept names: 7.28%.
- Same formula, same 2.4% missing share: **−0.17..+0.71 points, −2.4%..+9.8% of the rate**. The sign is open.
- The missing share is itself soft (F4): with 0.8% / 5.6% the range is −0.8%..+3.3% / −5.6%..+22.8%.
- With the 2-year later-gone names' rate instead (34 of 541 = 6.28%; entity bootstrap 2.5%..9.2%; kept 6.37%):
  −1.4%..+1.0% at 2.4% missing, −3.4%..+2.4% at 5.6%. This is the version worth quoting, with its IF.
- C's statement that the later-gone names repeat "at the same rate" (6.28% against 6.37%) is a point estimate
  with a wide entity interval: AES 1 of 62, ROKU 1 of 58, QRVO 0 of 27 against WBD 13 of 122, PSKY 9 of 70.

### F4. The time slope's t-values are not evidence; the missing share is known to a factor of about 3

- C: +0.114 points of E(s) per 21 sessions, t 10.3, Newey-West 5.7. My refit gives the same slope (0.1143).
- The series is a step function made by **5 exits** (KVUE last eligible 10-30, ROKU 11-06, VRNS 11-03, INDV
  11-02, VAL 10-07). 57 points on 5 events do not carry a t of 10. The exact Poisson 95% interval on 5 events
  is 1.6..11.7, a factor of 0.32..2.33.
- **Corrected projection at 21 months: about 2.4%, plausible range 0.8%..5.6%** (linear; MODEL, not measured).
- It is also biased low for a known reason C names: no liquid name that traded in the last 38 sessions is off
  the list yet, so only about 24 of the 57 sessions can show an exit at all.
- 5 of 1,522 entities ever eligible on Live session bars are off the list (0.33%).
- PREREG's PASS clause needed this slope at |t| >= 2. The verdict is FAIL anyway, but the slope should not be
  quoted as "measured, t 10".

### F5. Day t is the wrong test for these differences (changes the wording of L1, L4, L5, L6)

A paired per-session difference is the right design (the two universes share 99.9% of rows). The t statistic
on it is not valid here: most sessions are exact zeros and one or two sessions carry the variance.

| # | sessions d not 0 (+ / −) | day t | block-5 t | sign-flip p | what it really is |
|---|---|---|---|---|---|
| L1 | 24 (0 / 24) | −5.91 | −2.65 | < 0.0001 | an identity: d = movers x (1/n_TRUE − 1/n_S-LIST) on all 57 sessions, largest residual 7e-16. No test is needed or meaningful |
| L4 | 24 (24 / 0) | 1.61 | 1.35 | < 0.0001 | **positive on every session that differs.** 39% of the mean is pool-size arithmetic, the rest one ROKU morning |
| L5 | 23 (23 / 0) | 1.44 | 1.27 | < 0.0001 | **positive on every session that differs.** 31% arithmetic, the rest the same morning |
| L6 | 1 (1 / 0) | 1.00 | 1.00 | 1.00 | one session. t = 1.00 for ANY single non-zero session, whatever its size: the number carries no information |
| L7 | 52 (48 / 4) | 1.19 | 1.17 | 0.31 | positive on 48 of 52 sessions (base-rate arithmetic from every-day names), mean not firm |
| L8 | 3 (1 / 2) | −0.57 | −0.55 | 1.00 | three one-hit sessions |

- **Corrected:** L4 and L5 are not "no difference"; they are the same kind of row as L1: a firmly signed,
  mechanical, tiny effect (+0.27% and +0.35% of the lift). Day t missed it because the ROKU session inflates the
  variance. Sizes unchanged. B's text says this in words; B's class column (FIRM-NONE) does not.
- **L1's t of −5.91 is not a measure of confidence.** With 5-session block p-values Holm gives 0.24, and across
  the 5 entities t is −2.47 (p 0.069). It is "firm" only because it is arithmetic.

### F6. Multiple testing, exact, over everything scored

Pre-registered: 12. Test cells with a t or p that the analysts printed beyond those: 39 (B's 12 fixed-list
cells, 6 list effects, 3 recall parts, 1 level check; C's 7 non-empty date-third cells, 4 bias slopes, 4 share
slopes, 2 dropped-against-kept day tests). Family used below: **51**. Not in the family because they are
robustness cells or descriptions without a test: 58 put-back cells (A 28, B 30), A's pooled table, C's 36 MODEL
rows, C's quote look PH-C1. My own additions are counted in section 3.

| # | raw p (day t) | Holm over the 12 | Holm over all 51 | Holm over the 12 with block-5 p | entity-level t (p) |
|---|---|---|---|---|---|
| L1 | 2.1e-07 | **2.3e-06** | 9.4e-06 | 0.24 | −2.47 (0.069), 5 entities |
| Y1 | 2.0e-52 | **2.4e-51** | 1.0e-50 | 4.9e-26 | −4.55 (0.0005), 15 entities |
| Y3 | 8.4e-07 | **8.4e-06** | 3.5e-05 | 0.0004 | 3.16 (0.007; x12 = 0.083), 15 entities |
| L2, L3, L4, L5, L6, L7, L8, Y2, Y4 | 0.11..0.97 | 1.00 each | 1.00 each | 1.00 each | see F1 |

- This closes A's and B's open item: exact Holm p is 2.3e-06 (L1), 2.4e-51 (Y1), 8.4e-06 (Y3). **No
  pre-registered class changes by the letter.**
- Post-hoc cells after Holm over 51:

| post-hoc cell | as reported | Holm over 51 | verdict |
|---|---|---|---|
| B: 2-year recall, pool effect (list fixed, kept movers) | −0.090 pts, t −2.51 | 0.45 | **does not survive** |
| B: 2-year recall, list effect | +0.108 pts, t 3.73 | 0.009 | survives |
| B: 2-year recall, dropped movers counted as misses | +0.129 pts, t 3.26 | 0.046 | positive by construction (a dropped mover found 28.8% of the time becomes a certain miss) |
| B: 2-year gap lift, list fixed | +0.0198, t 3.03 | 0.095 | does not survive |
| C: later-gone names are movers more often | +1.11 pts, t 2.45 | 0.52 | **does not survive** (entity t 0.79; 7 of 15 names above the kept rate; 3 names are 55% of the movers) |
| B: daily basis recall below KH-04's minute basis | −1.61 pts, t −2.43 | 0.63 | a level description, not a firm difference |

- So B's sentence "the two effects are each visible and cancel" becomes: one half (list effect) is visible, the
  other is not, and the net is +0.018 points (t 0.41).
- A's bullet "the 15 later-gone names are movers more often (5.32% vs 4.19%)" needs "not firm" beside it:
  entity bootstrap of the pooled rate 3.7%..7.2%.

### F7. Y3, the one firm non-base-rate row, is arithmetic (confirms B, with tighter numbers)

Y3, 2-year history bars, gap lift 4.2387 against 4.1995, d +0.0392 (+0.93%), 373 sessions, 15 entities / 2,481
name-sessions.

| piece | mean | day t | block-5 t | sign-flip p |
|---|---|---|---|---|
| pool-size arithmetic (survivor recall x extra names / 50) | +0.0264 (67%) | exact | — | — |
| recall of the gap top 50 actually changing (19.685% against 19.626%) | +0.0128 (33%) | 1.65 | 1.42 | 0.10 |

- Removed one at a time, 14 of the 15 names push Y3 up, because the arithmetic part is positive for every name.
  Largest single name: ROKU, 26% of the total.
- **Survives:** "a lift computed on a survivor universe is lower by about the dropped share times 1.5".
  **Does not survive as a finding about who moves:** the +0.93%.

### F8. The 2-year recall row (Y4) is rank-shuffle noise, and Y2 is a cancellation

- **Y4.** Removing the 15 names together gives +0.018 points. Removing each ALONE and adding up gives **−0.065**:
  10 negative, 3 positive, 2 zero (KVUE alone −0.030, ROKU alone +0.028). The effects do not add, so d is the
  chaotic re-ordering of the 50th place, not a property of dead names. "No bias, t 0.41" survives; any signed
  story about it does not.
- **Y2 ≈ 0 is two equal mechanical shifts cancelling, not proof that dead names repeat like kept ones.** The
  2-year repeat RATE is 0.66% higher in the survivor-style universe (mean d −0.0426 points, t −3.55, 373
  sessions; my POST-HOC cell, not among the 12), the same size as the base-rate shift (−0.65%). In ratio terms:
  −0.0098 from the repeat rate, +0.0097 from the base rate. 284 of 373 sessions are positive, yet the mean is
  −0.0001.
- Practical consequence that does survive: on a survivor-style universe every per-name rate (base, repeat) reads
  high by about the dropped share, and their ratio is left alone.

### F9. The tier gap and "survivorship does not explain it" (survives, with one number added)

- TRUE repeat ratio: 1.769 on Live session bars (52 sessions) against 1.516 on 2-year history bars (373
  sessions). Shown side by side, never pooled. Gap 0.253; Welch t 2.55 by session, 1.87 on 5-session blocks.
  Only 0.6% of the 52-session windows inside the 2-year tier reach the Live level (highest window 1.80; the last
  52 sessions before the tier change read 1.51). So the gap is suggestive, not firm, and it sits exactly at the
  change of basis (minute-built daily bars and a $75M floor, against `1day` packs and $95M).
- For survivorship to close it, survivors would have to UNDERSTATE the ratio by about 14%, which is about +6 per
  1% dropped at a 2.4% missing share. Upper ends measured here: +1.2 (L3, block bootstrap), +0.75 (Y2, entities).
  Survivorship of the kind seen here cannot be the explanation. The kind not seen (names in their last weeks,
  the hole before 2026-10-06) is untested.

### F10. Smaller points

- **Dropped names' own rates carry almost no information.** Live session bars: movers 3 of 56 (5.4%; exact 95%
  interval 1.1%..14.9%; kept 4.09%); repeats 0 of 8 (0%..36.9%). C's day t of −8.5 on the repeat-rate difference
  is eight zeros of one stock, as C says.
- **"0 movers in the last 0-5 sessions before the last pack"** (C, 2-year history bars): for P-GONE names it is
  0 of 54 rows, 9 names, against 2.1 expected (p about 0.12 even if rows were independent). Suggestive that a
  name's last week is quiet; not a result.
- **KH-04's lead (1.68 against 1.50) came from still-listed quiet names**: not recomputed by me. From C's own
  table the split is 118 of the 138 repeat movers in 98 still-active names (11.3%), 19 of 372 in the 10 off-list
  names (5.1%; simple 95% interval 3.1%..7.9%, wider by name). The composition claim stands; the off-list
  ratio of 1.02 is 10 names.
- **A5 basis check, L7, L8, put-back ranges:** reproduced where I re-ran them; nothing to correct.

## 2. Pre-registered rows, my numbers (all equal to the analysts')

| # | tier, universes | rate | sessions | full | survivor-style | mean d | relative | day t | block-5 t | NW t | w/o best / top 2 days | best-day share | my reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L1 | Live, TRUE vs S-LIST | base rate % | 57 | 4.0961 | 4.0996 | −0.0035 | −0.09% | −5.91 | −2.65 | −2.58 | −0.0034 / −0.0032 | 6% | arithmetic identity |
| L2 | Live, TRUE vs S-LIST | repeat rate % | 52 | 7.2773 | 7.2977 | −0.0205 | −0.28% | −1.41 | −1.49 | −1.15 | −0.0100 / +0.0002 | 52% | not measured (6 sessions differ) |
| L3 | Live, TRUE vs S-LIST | repeat ratio | 52 | 1.7691 | 1.7729 | −0.0038 | −0.22% | −1.10 | −1.23 | −0.92 | −0.0013 / +0.0011 | 66% | not measured, sign unknown |
| L4 | Live, TRUE vs S-LIST | opening-range lift | 57 | 5.3307 | 5.3165 | +0.0142 | +0.27% | 1.61 | 1.35 | 1.48 | +0.0055 / +0.0050 | 62% | arithmetic + one morning |
| L5 | Live, TRUE vs S-LIST | gap lift | 57 | 3.6318 | 3.6193 | +0.0126 | +0.35% | 1.44 | 1.27 | 1.37 | +0.0038 / +0.0035 | 70% | arithmetic + one morning |
| L6 | Live, TRUE vs S-LIST | recall@50 % | 57 | 23.800 | 23.762 | +0.037 | +0.16% | 1.00 | 1.00 | 1.06 | 0 / 0 | 100% | one session; not measured |
| L7 | Live, TRUE vs S-REBUILD | repeat ratio | 52 | 1.7691 | 1.7650 | +0.0041 | +0.23% | 1.19 | 1.17 | 0.98 | +0.0038 / +0.0035 | 11% | mostly arithmetic, not firm |
| L8 | Live, TRUE vs S-REBUILD | recall@50 % | 57 | 23.800 | 23.836 | −0.037 | −0.15% | −0.57 | −0.55 | −0.58 | +0.001 / +0.039 | 102% | three sessions; not measured |
| Y1 | 2-year, PACK vs P-GONE | base rate % | 373 | 4.2485 | 4.2762 | −0.0277 | −0.65% | −17.97 | −16.90 | −15.60 | −0.0271 / −0.0268 | 3% | arithmetic (349 of 373 sessions exact; the rest −0.0010, t −0.66) |
| Y2 | 2-year, PACK vs P-GONE | repeat ratio | 373 | 1.5161 | 1.5162 | −0.0001 | −0.01% | −0.04 | −0.02 | −0.04 | +0.0003 / +0.0007 | n/a (sum near 0) | no bias; two shifts cancel |
| Y3 | 2-year, PACK vs P-GONE | gap lift | 373 | 4.2387 | 4.1995 | +0.0392 | +0.93% | 5.01 | 4.41 | 4.52 | +0.0366 / +0.0347 | 7% | two thirds arithmetic |
| Y4 | 2-year, PACK vs P-GONE | recall@50 % | 373 | 28.193 | 28.174 | +0.018 | +0.06% | 0.41 | 0.43 | 0.43 | +0.010 / +0.002 | 44% | no bias; noise |

Dropped entities / name-sessions: S-LIST 5 / 56 (4 / 45 on L2, L3); S-REBUILD 12 / 352 (11 / 312 on L7); P-GONE
15 / 2,481. One small difference from B: my block-5 t for Y3 is 4.41 against B's 4.78 (I use 75 blocks, B 74;
the rule for the short last block is not in PREREG). No class depends on it.

## 3. What I scored (counted)

- 12 pre-registered configurations, recomputed (not new).
- 90 one-name-alone cells (5 names x 6 Live rates, 15 names x 4 2-year rates): robustness, they pass nothing.
  For the 2-year repeat ratio these skip the first 5 sessions (the warm-up lists are not in the builder file).
- POST-HOC, mine, 8: the pooled-ratio version of L3, L7, Y2 (3); the recall / pool split of L4, L5, Y3 (3, a
  recompute of B's); the 2-year repeat-rate difference (1); the tier-gap Welch t (1).
- MODEL bounds in F3 and F4 are arithmetic on the analysts' inputs, not measurements.
- Intervals: 20,000 resamples, seed fixed in the script. Sign-flip p is exact up to 18 non-zero sessions, Monte
  Carlo above that.

## 4. Limits of this review

- I did not re-derive the builder's eligibility, the entity map or the rename rule; those belong to the other
  skeptics. Everything here is conditional on the builder's strict rename rule (literal rule: 0 dropped).
- KH-04's PH6 cut and C's quote look PH-C1 were read, not recomputed.
- Entity bootstraps on 5 names are themselves rough; they are shown to make the point that 5 is the sample
  size, not to replace the session intervals.
- No fresh holdout exists (PREREG point 6); every number describes sessions KH-04 already scored.

## 5. Files

- `code/skeptic_stats_kh20.py` (about 1 minute; `/home/user/kh20-scratch/venv/bin/python`).
- `skeptic_stats/cells.csv` (12 rows, every statistic above), `skeptic_stats/per_session.csv`,
  `skeptic_stats/entity_alone.csv`, `skeptic_stats/family_holm.csv` (51 cells), `skeptic_stats/results.json`.

**Claims that survive:** the three analysts' per-session numbers and the exact Holm classes by the letter (L1, Y1, Y3 FIRM-SMALL; no MATERIAL row); the run verdict FAIL (5 entities / 56 name-sessions, 0-3 months, hole before 2026-10-06 projected not measured); base rate and every per-name rate read high on a survivor-style universe by about the dropped share, as arithmetic; Y3's +0.93% is two thirds pool-size arithmetic; no bias seen in the 2-year repeat ratio (−0.01%, about ±0.6 per 1% dropped); KH-04's 1.68-against-1.50 lead came mostly from still-listed quiet names; survivorship of the size seen cannot close the 1.77-against-1.52 tier gap; B's list effect on 2-year recall (+0.108 points). **Claims that do not survive:** "FIRM-NONE" on Live session bars read as "no bias" (L2, L3, L6, L8: not measured; L4, L5: firmly positive arithmetic); "the survivor-style universe overstates the repeat ratio, opposite to KH-04's lead" (sign unknown: 16 of 20 differing sessions positive, mean carried by 2 sessions); the model's "at most −0.19 points (−2.6%)" (range −2.4%..+9.8% at 2.4% missing, and the missing share is 0.8%..5.6%); the time slope quoted with t 10.3 / 5.7 (5 exits); "later-gone names are movers more often" as firm (Holm p 0.52, entity t 0.79); B's pool effect on 2-year recall (−0.090, Holm p 0.45) and so "each half visible"; L1's t of −5.91 and L6's t of 1.00 as measures of confidence.
