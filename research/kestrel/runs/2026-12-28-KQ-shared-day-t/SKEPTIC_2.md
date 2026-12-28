Educational only — not financial advice

# KQ-02 Shared-day t — SKEPTIC 2 (method and wording)

Run 2026-12-28-04 KQ. Research only; nothing here is a setup, family or account verdict.
**Source of every number:** Live closed lots (paper accounts) or **Live, resampled sessions**; **R after LR8 costs**.
Arena = Testing A-H + Setup Generator as one pool, no account leads; Graveyard separate and not used in my re-runs.
**Rule-change note (applies to every table below):** ARENA rulebook from session 12-02 (1R = 0.125% of equity, −2R
per-setup daily stop, 400 slots, SHOCK-V), so W-ALL pools two regimes and is never one regime; LR8 costs re-costed on
one basis for the whole window; ledger batches 11-12 / 11-17 / 11-19 sit inside W-PRE as well.

**DEVIATION (mine, stated first):** my re-runs are reproductions at reduced size with my own seeds (9028xx), not
registered configurations: calibration cells at K = 500 worlds (registered 2,000), inner B = 999 (as registered);
selection null at B = 3,000 (registered 9,999), one seed; block-world day t at K = 4,000 × 3 seeds. Monte-Carlo
noise is printed next to each. About 59 figures, all "post hoc, not pre-registered"; none can move the verdict by
themselves — they only test whether the analysts' registered numbers reproduce. Code `code/s2_check.py` (own code,
imports nothing from the analysts; 5 seconds), results `results/s2_rerun.csv`, `s2_selection.csv`, `s2_pl3_day_t.csv`.

## In plain words (5 lines)

1. The analysts' numbers reproduce. I rebuilt them from the lots with separate code and got the same answers.
2. The tool does **not** earn a PASS. Two of the four PASS bars are missed, and the registered FAIL line is tripped
   for one of the tool's three averages (the lot-weighted one).
3. The headline "the lot-level t is 6.5 times too big" is carried by **one session (11-25)**. Without it the factor
   is 3.9. Honest wording: "roughly 4 to 7 times too big".
4. "MCF's day t is honest" is true about setups sharing a day (by arithmetic), but it is **not** shown for the whole
   window: in worlds where good and bad days come in runs it false-alarms about 10% of the time, not 5%.
5. Three "agreeing" analysts are mostly one calculation done three ways, so their agreement checks the code, not the
   finding. The independent evidence is the placebo sizes.

## Failures first — what my re-run found

Arena book, Live, resampled sessions, R after LR8. Rule-change note above applies (W-ALL = two regimes pooled).

| Check | Analysts | My re-run | Reading |
|---|---|---|---|
| H1 IR_a, W-ALL (lot-level t) | A 6.55, B 6.82, C 6.72 | 6.59-6.65 bootstrap (3 seeds), 6.82 closed form | reproduces |
| H2 IR_b, W-ALL (setup-day t) | 1.28 / 1.30 / 1.31 | 1.29 bootstrap, 1.30 closed form | reproduces |
| H3 IR_c, W-ALL (day t) | 0.98 / 1.000 / 1.005 | 0.99 | reproduces (forced by arithmetic) |
| H4, W-PRE: IR_a / IR_b / IR_c | A 6.87 / 1.32 / 0.99 | 6.82-6.90 / 1.33-1.34 / 0.98-0.99 | reproduces |
| t's, W-ALL: lot / setup-day / day / session-clustered | −28.5 / −8.5 / −6.18 / −4.18 | −28.51 / −8.52 / −6.18 / −4.18 | reproduces |
| H7 (d) size, lot-weighted, PL1 / PL2, W-ALL | 0.35% / 12.05% | 0.8% / 10.8% (noise ±1.0 / ±1.4) | reproduces: **fails** |
| H7 (d) size, day-weighted, PL1 / PL2 | 4.30% / 4.85% | 5.0% / 5.8% (±1.0) | reproduces: holds |
| H7 (d) size, setup-day average, PL1 / PL2 | 4.90% / 5.55% | 5.2% / 4.4% (±1.0) | reproduces: holds |
| H8 day t vs t(D − 1), PL1 / PL2 | 4.25% / 5.35% | 5.6% / 5.6% (±1.0) | reproduces: holds |
| Same cells, W-PRE: lot / day, PL2 | 11.40% / 5.10% | 12.2% / 4.6% (±1.4 / ±1.0) | reproduces |
| Block worlds (PL3), day t, W-ALL book | 9.3% (K = 2,000) | 9.9-10.0% (K = 4,000 × 3 seeds, ±0.5) | reproduces: **does not hold 3-8%** |
| Block worlds, day t, W-PRE book (post hoc at C) | 5.9% | 5.5-6.3% | reproduces: holds |
| H6 sd ratio of count(t > 2), N1 ÷ N2 | 1.247 (1.230-1.264) | 1.229 (B = 3,000, one seed) | reproduces |
| Board: setups above +2 / below −2; best / worst t | 1 / 9; 2.44 / −2.69 | 1 / 9; 2.44 / −2.69 | reproduces |
| p for 9 below −2 under N1 | 0.008 | 0.008 | reproduces |
| Romano-Wolf: smallest adjusted p; number < 0.10 | 0.77; 0 of 75 | 0.755; 0 of 75 (slow, obvious coding) | reproduces |

Two things my re-run adds (post hoc, not pre-registered):

- **The lot-weighted failure is a one-session switch.** In PL2 worlds that happen not to contain 11-25 (36% of
  worlds) the lot-weighted bootstrap-t false-alarms **29%** of the time; in worlds that contain it, **0.6%**. The
  "12%" is the mix of those two. W-PRE is the same: 32% / 0.6%. The real sample contains 11-25, so on the real data
  that test sits in the 0.6% state: it almost cannot reject, whatever the truth.
- **H1 is a one-session number.** Leaving out one session at a time, IR_a (closed form) is 6.7-7.0 for 56 of the 57
  sessions and **3.87 without 11-25** (W-PRE: 4.00). Three sessions carry 76% of the session-clustered variance
  (79% in W-PRE). B and C both report this; A's headline table does not.

## Findings

Status: CONFIRMED = analyst claim stands; CORRECTED = stands with the changed wording given; REFUTED = does not
stand; UNVERIFIED = I could not check it.

### 1. Pre-registration compliance

**1.1 K, B, seeds, windows, thresholds, units — CONFIRMED.** I found no reduced K or B, no re-windowing, no moved
threshold and no dropped unit in the code: A B = 9,999 with seeds 2026122801..05; C K = 2,000 / 1,000, inner
B = 999, nulls B = 9,999 × seeds 2026122831..35, worlds 2026122821, inner 2026122822; SYN seed 2026122824.
Reading bands and the 3-8% bar are used as written.

**1.2 A's configuration count is wrong — CORRECTED.** A states 2,645. By the prereg's own section 8 arithmetic A's
share (a, b, c and d at 3 estimators × L) is **3,635** (4,820 total minus B's 1,185 for e, f1, f2). A's 2,645 counts
one (d) estimator per setup instead of three. No work is missing: `a_units.csv` has all 928 rows (340 unit-windows
× L). Corrected statement: "A scored 3,635 registered statistics". B's 2,036 includes a, b, c a second time; the
integrator must not add A and B (the unique total is 4,820).

**1.3 Post hoc work is large and it carries the main explanation — CORRECTED.** Counted post hoc figures: A 12,
B 54, C 56, mine about 59 = about 181, against 5,233 registered. Each is labelled. But the one sentence all three
analysts lean on — "the W-ALL block-length miss is the 12-02 rulebook change, not day-to-day carry-over" — rests
**only** on post hoc checks (A's regime-demeaned IR_c 0.98, B's Newey-West 1.19 vs 1.05, C's PL3 on W-PRE 5.9%).
Three post hoc checks by three people who each saw the miss first are not a registered test. Corrected statement:
"the registered result is that the day t does not hold its size in W-ALL block worlds (9-10%); a post hoc reading,
not tested, is that the 12-02 change causes it". A's plain-words line 3 and C's plain-words line 5 should say
"post hoc" in the same sentence (C does, A says "seems to be").

**1.4 Choices made where the prereg was silent — CONFIRMED as disclosed, one CORRECTED.** B's headline IR_a uses
the CR1 factor D / (D − 1) (6.82) and prints the bootstrap-comparable 6.76 beside it; either is inside tolerance.
C scores a unit in a world only with >= 8 distinct active sessions and >= 200 valid inner draws; lowest unit 88%
of worlds, book 100% — disclosed, and it cannot touch a book headline. C's inner validity rule counts distinct
**slots** of the resampled world, not distinct real sessions, so a draw can pass with fewer than 8 different real
days; this affects thin units only and is not disclosed. Corrected statement for the SETUP-class sizes: "scored on
98% of worlds on average; the validity rule inside a world counts repeated days as different days".

**1.5 C's deviation 1 ((f2) by random flips where the prereg says all 2^D patterns) — CONFIRMED** as stated;
Monte-Carlo noise only.

**1.6 Isolation — UNVERIFIED.** Each analyst says no other analyst's files were read. I cannot check that. B and C
both say they saw file names. The three write-ups do use different code (three different sufficient-statistic
layouts), which is consistent with the claim.

### 2. The calibration

**2.1 PL2 does test a true null — CONFIRMED.** `c_placebo.py` centres every test at the real sample's own value
(`th0 = O0`), draws a world of D sessions with replacement, then runs the inner bootstrap on that world's slots with
the session-clustered SE recomputed in each draw and p = (1 + count) / (valid + 1), as registered. Sizes are divided
by worlds scored, per unit, then averaged over units of a class. My own code gives the same sizes (table above).

**2.2 PL1 is close to uninformative for the day-weighted tests, and misleading for the lot-weighted one —
CORRECTED.** A whole-day sign flip keeps every |m_d| and makes the world symmetric, which is the textbook case where
a t on day means is right. So "holds under PL1" adds little; the harder test is PL2, and the hardest is PL3.
For the lot-weighted average PL1 gives 0.35%: with one session dominating, |t| is capped near 1 and the test cannot
reject. Corrected statement: "PL2 is the calibration that counts; PL1 mainly shows that the lot-weighted test has
almost no power on this sample".

**2.3 Bar 1 / the FAIL line — the estimator question was settled after the numbers — CORRECTED.** Section 6 lists
(d) as three tests ("theta_lot, theta_cell, theta_day") and section 9's FAIL line says "(d) L = 1 size for the arena
W-ALL book is outside 2-10% under PL2". The lot-weighted (d) is 12.05% (mine 10.8% ± 1.4). By the letter the FAIL
line is tripped. C says so and hands the decision to the integrator; A's file does not mention it (A filed before
C). Choosing now that the line "means" the day-weighted estimator would be a threshold reading chosen after seeing
the result. Corrected statement: "the day bootstrap FAILS calibration for the lot-weighted average of the book
(0.35% / 12.05%) and holds for the day-weighted (4.30% / 4.85%) and setup-day (4.90% / 5.55%) averages".

**2.4 "The mean over the pooled classes holds" hides the range — CORRECTED.** For the lot-weighted (d) the
43-unit mean is 7.94% under PL2 ("inside 3-8"), but single units run 2.1% to 40.2%, and it is 0.07 points from the
edge with Monte-Carlo noise of the same order. FG and FG × SIDE also share units (a one-sided family is in both),
so the 43 are not 43 separate units. Corrected statement: "the lot-weighted bootstrap-t does not hold its size for
pooled units (2-40%, mean 7.9%); the day-weighted one does (2.7-6.6%, mean 4.9%)".

**2.5 SYN recovers a known truth, but not the kind of data that broke the tool — CORRECTED.** `a_syn.py` is sound:
truth = sd of the estimate over 2,000 panels ÷ root-mean-square naive SE (12.67), tool mean 12.03, ratio 0.95, bar
10%. But the panels are Gaussian with mild busy / quiet days. They contain no session like 11-25, so SYN passing
says nothing about the lot-weighted failure seen on the real panel. SYN's lot-weighted (d) size of 5.1% and the
real panel's 0.35% / 12.05% are both correct; they describe different data. Corrected statement: "SYN: PASS on
well-behaved simulated panels; it does not cover a panel where one session carries most of the variance". Also, at
rho = 0.2 the day-level tests sit at 6.0-6.1% (noise ±0.5), i.e. measurably above 5% though inside the bar.

**2.6 A's formula check at L = 1 is not a check — CONFIRMED** (A says so: identical draws from the same seed). The
L = 2 / 3 comparison with arch and the closed forms against statsmodels are real checks. The wild cluster bootstrap
and the Meff formulas were checked against nothing outside (B says so).

**2.7 Monte-Carlo noise — CONFIRMED where stated, CORRECTED for the seed spread.** Sizes: ±0.5 point at K = 2,000,
stated. But the "5-seed spread 0.9%" on H1 is only the noise of the random draws. It is not the uncertainty of the
number. The sampling uncertainty is the one-session dependence above (6.8 vs 3.9). Bar 2 ("a clear numeric answer")
is met by its letter and not by its meaning for H1.

### 3. The selection null

**3.1 N1 is joint, N2 is independent — CONFIRMED.** `joint_boot` builds one count matrix per draw and applies it to
all 75 setups; `indep_boot` draws a separate multinomial per setup; both centre each setup at its own mean and drop
a setup from a draw below 8 distinct active days. My separate code gives sd 1.86 vs 1.52, ratio 1.23 (C 1.247).

**3.2 Romano-Wolf step-down — CONFIRMED as coded, CORRECTED as worded.** The step-down (max over the setups ranked
at or below, running maximum of p) is right; my slow version gives the same smallest adjusted p (0.755 vs 0.77).
But the column cannot find anything on this panel: the null "best |t|" is fat-tailed because thin setups give wild
t's when a draw keeps 8-12 of their days. In my re-run **57% of the null's largest |t| come from the 30 setups with
20 or fewer active days** (40% of the setups), and the null 95th percentile of the best t is 5.2-5.3 against 3.7
under the sign-flip null. Corrected statement: "the Romano-Wolf column is uninformative here (its null is driven by
thin setups); '0 of 75' is not a result". The same applies to "the best-t line is not moved by shared days (5.30 vs
5.29)": both numbers are the thin-setup tail, so that comparison shows nothing either way.

**3.3 H6 is real but small, and depends on the null — CORRECTED.** 1.247 is over the 1.15 line. In practice the
5-95% no-edge band moves from 0-5 to 0-6 setups, and with the sign-flip null in place of the day bootstrap the
ratio is 1.105 (grey band; C labels that read-out post hoc). Corrected statement: "the count of setups above t 2
is about 1.1-1.25 times more variable than an independent reading says: one more setup at the top of the band".

**3.4 "9 below −2, p 0.008" — CONFIRMED as a pool statement only.** It reproduces. It says the pool has more
negative day t's than a no-edge world, which the pool's negative average R already says. It is not evidence about
any one of the nine, it is W-ALL (two regimes pooled), and it must not be carried into a FOOTRACE / RETIRE reading:
those rules have their own thresholds, which this study reads and does not question.

### 4. Over-reading

**4.1 "The lot-level t is 6.5× too big" — CORRECTED.** See above. Corrected statement: "about 4 to 7 times too big
for the arena book: 6.6-6.8 on the full sample, 3.9 without the 11-25 session". The direction (far above 1.15) is
safe: it holds without that session, in B's design effect (5.35), and in the placebo (a lot t rejects 78-91% of
no-edge worlds).

**4.2 W-PRE is not a second confirmation — CORRECTED.** W-PRE is 40 of W-ALL's 57 sessions and contains the same
11-25 session. H4 agreeing with H1-H3 is the same data again, not a replication. Calling W-PRE "the one-regime
window" (prereg wording) is true for the ARENA rulebook only: the 11-12 / 11-17 / 11-19 ledger batches and the LR8
booking date sit inside it. Corrected statement: "W-PRE: same reading on the pre-ARENA subset (not independent)".

**4.3 "The three analysts agree" — CORRECTED.** For H1 and H2, B's number is the closed-form version of the same
session-resampling variance A bootstraps, and C's "third estimate" is the spread of the estimator over 2,000
resampled-session worlds — A's bootstrap with another seed and a slightly different denominator. For H3 all three
are forced by arithmetic to about sqrt((D − 1) / D), as A and B both say. Bar 3 is met (H1 6.55 / 6.82 / 6.72,
within 2.5% of the median; H2 within 2.3%; H3 within 0.02; my rebuild inside), but it is a code cross-check, not
three lines of evidence.

**4.4 "MCF's day-clustered t is honest" (C line 1, A line 2) — CORRECTED.** The registered "already honest" result
needs all four conditions. Conditions 1 and 2 are forced by arithmetic at L = 1 (no evidence). Condition 4 holds
(4.25% / 5.35% W-ALL, 4.65% / 5.35% W-PRE). Condition 3 **fails**: IR_c at L = 3 is 1.19 for the W-ALL book (A,
5 seeds 1.18-1.20; my block worlds 1.17-1.19), above 1.15. So the registered "already honest" result is **not**
established. Corrected statement: "the day t is not inflated by setups sharing a day (true by construction) and
holds its size when days are exchangeable (5%); read over the whole window it false-alarms about 10% in block
worlds; inside the pre-ARENA subset about 6%".

**4.5 A's short-side paragraph turns one row into a finding — REFUTED as worded.** "Arena short side, W-ALL: ...
session-clustered lot t −1.6 (bootstrap p 0.22) while the day t is −2.9 (bootstrap p 0.006)". The prereg says no
unit is a finding from its own row. Worse, the p of 0.22 comes from the lot-weighted bootstrap-t, the test C shows
is not calibrated for sides (2.0% / 8.9%). Corrected statement: drop both p-values; keep only "lot-weighted and
day-weighted averages are different estimators and can disagree when a few busy days dominate".

**4.6 A's "honest version" column — CORRECTED.** The table turns −28.5 into −4.35, −8.5 into −6.66 and −6.18 into
−6.29. These are three different averages (per lot, per setup-day, per day), so they do not converge on one "true
t", and the first rests on the error bar that 2.3 shows is unreliable. For W-ALL the registered L = 3 reading of
the day t is −6.18 ÷ 1.19 = about −5.2. Corrected statement: one line — "day t −6.2 (about −5.2 if runs of days are
kept; two regimes pooled)" — and no "honest lot t".

**4.7 B's "under about 10 effective sessions use the sign-flip p" — REFUTED.** The 10 comes from G_eff bins that
were not registered, and C's placebo contradicts the rule: the arena book has G_eff 41 of 57 and its lot-weighted
tests still fail under PL2, the sign-flip one included ((f1) 13.2%, (f2) 12.0%, (d) 12.05%). G_eff counts lots per
session; the problem is R per session. Corrected statement: "no session-clustered p on a lot-weighted average is
shown calibrated here, at any G_eff; G_eff does not detect the problem".

**4.8 B's parent-copy line — CORRECTED.** "+0.70, close to one bet" rests on 5 pairs (3 in W-PRE). B says
"direction only", which is right; "close to one bet" goes further than 5 pairs allow and touches the owner's rule
that a tweaked copy is judged on its own record. Corrected statement: "5 parent-copy pairs average +0.70 (band
+0.53..+0.83); too few to say more, and not a reason to compare a copy with its parent".

**4.9 B's rule-33 line reads the wrong N — CORRECTED.** Rule 33's line is sqrt(2 ln N) with N = configurations
tried in a setup's lineage. B's table (2.94 → 2.68) puts the number of live setups (75, or Meff) in N. That is a
different quantity; the table does not describe what rule 33 would read. The prereg's own wording invited this.
Corrected statement: "Meff of the 75 live setups is 37-72 depending on the formula (the cap of 56 binds); this says
nothing about rule 33, whose N is a try count".

**4.10 W-POST — CONFIRMED with one wording fix.** All three label W-POST "cannot tell yet". C's W-POST table still
prints p-values to three decimals (0.048, 0.042, 0.024) and a worst t of −3.87 for 17 sessions and 31 setups, 25
of which have fewer than 15 active days. It is registered as descriptive, but the row "min t −3.87, p 0.048" is
one setup's t on 9 active days (I checked: below the 15-active-day line) read against a band. Corrected statement: keep the band widths only
("joint band 0-3, independent 0-3; sd ratio 1.15") and drop the observed column for W-POST.

**4.11 "The flat 2.0 line is too low at 17 sessions" (A) — CORRECTED.** C's placebo measures the cost: 5.8-7.1%
with the flat 2.0 against 4.6-5.8% with t(D − 1) at 17 sessions — about one point, inside 3-8%. Corrected statement:
"at 17 sessions a flat 2.0 costs about one point of false alarms (6-7% instead of 5-6%)".

**4.12 No setup or family is named, ranked or given a verdict in the three .md files — CONFIRMED.** I searched the
three files for the 305 setup ids in `data/setups.csv`: no hit. `results/c_romano_wolf_arena_ALL.csv` holds 75 setup ids with their day t (registered column,
sorted by name). It must not be copied into any brief or board. No rule-26 guardrail item (gates, caps, day-type
switches, early kills) is proposed anywhere.

**4.13 "Expected by chance" lines — CORRECTED.** A and B print "6 of 22 units vs 1.1 expected by chance". The
1.1 assumes the 22 tests are independent, which this study shows they are not, and the units are nested. Corrected
statement: "1.1 expected on average; the spread around it is wider than independent tests give (H6)".

### 5. Reporting proposals and protected items

**5.1 No proposal has been filed yet, but three are implied — CORRECTED.** (i) B section 11 and A line 2: read the
day t against t(D − 1), not 2.0. (ii) B section 11: show G_eff beside a lot-weighted clustered t. (iii) C: never
quote a session-clustered p on the lot-weighted book average; add a joint band to "count of setups above t". If
any goes forward it must name what it touches, and none of the three files does:
- the "Day t" column of rule 38 (WW-CLUSTER, owner 2026-11-20) — on the FOOTRACE review lists, the dashboard
  leaderboard, the daily-post leaderboard and the blueprint record;
- FOOTRACE-EXIT's threshold "day-clustered t <= −1.5" (rule 28) and the rule-33 try-count line — a t(D − 1) line or
  a bootstrap p printed next to Day t sits beside those thresholds and must say it does not change them;
- the owner's standing note that the leaderboard already has many columns (REPS2-LANE): a new column or band is a
  conflict to ask about first, not to assume.
A grep of `docs/PROTECTED.md` found no PROT row naming the Day t column — UNVERIFIED beyond that grep.

**5.2 Under the verdict the evidence supports, no proposal is allowed — see below.** Proposals are permitted only on
PASS or PROMISING.

## Which verdict the evidence supports (section 9)

- **PASS: not available.** Bar 4 is missed: IR_c at L = 3 is 1.19 vs 0.98 at L = 1 for the W-ALL book (21% apart,
  bar 15%), and the fallback is missed too — PL3 does not show (d) L = 3 holding 3-8% (8.1% day, 8.8% setup-day,
  9.7% lot). Bar 1 is missed for the lot-weighted estimator (0.35% / 12.05%). Bars 2 and 3 are met by their letter.
- **PROMISING: not available by its wording.** It requires bar 1 to hold for the book and lists three permitted
  misses; a bar-4 miss is not one of them, and bar 1 holds for the book only if the lot-weighted (d) is read out of
  the bar after the fact.
- **FAIL: tripped by the letter.** "(d) L = 1 size for the arena W-ALL book is outside 2-10% under PL2": the
  lot-weighted (d), one of the three registered (d) tests, is 12.05% (my re-run 10.8% ± 1.4; W-PRE 11.40%, mine
  12.2%). SYN passes and the analysts agree on direction, so only this one arm trips it.
- **INFRA: no.** Panel and unit counts reproduce; invalid draws for the book are at most 0.3%.

My view: the registered verdict is **FAIL (tool not calibrated as registered), with a narrow cause that should be
stated in full** — the day bootstrap is not usable for lot-weighted averages on a panel where one session carries
most of the variance; for the day-weighted and setup-day averages it holds 3-8% under PL1 and PL2. Under FAIL no
t-stat reporting proposal is made from this run. If the integrator instead reads the FAIL line as covering the
day-weighted estimator only, that reading was chosen after the numbers and must be said in the first lines; even
then the result is neither PASS nor a listed PROMISING case, because bar 4 and its PL3 fallback are missed.

What survives any verdict, as measurement and not as a tool grade (Live / Live, resampled sessions, arena book):
- a lot-level t is too big by roughly 4-7× and a setup-day t by about 1.3× (2.2-2.4× inside one side); on no-edge
  worlds they "find" something 78-91% and 14-25% of the time;
- the day t is not inflated by shared days and holds 4-6% when days are exchangeable; it runs about 10% across the
  two pooled regimes in block worlds — so the pre-registered "already honest" result is not established;
- the optimistic next step is a small registered follow-up, not a rescue of this verdict: fix the estimator in
  advance (day-weighted only), register the regime split as the test (W-PRE and, once it has 30+ sessions, W-POST
  separately), and add a synthetic panel with one dominant session.

## What I did not check

- B's pairwise correlation, ICC, Meff and Driscoll-Kraay numbers (section 4) — read, not recomputed.
- PL4, Graveyard and W-POST placebo cells — read, not re-run.
- A's L = 2 / 3 stationary-bootstrap IRs through A's own tool — I reproduced the L = 3 book figure only through my
  block worlds (1.17-1.19 vs A's 1.19).
- Whether the analysts kept isolation.

Housekeeping: nothing committed, nothing written outside this run folder; my scratch under /tmp/kq02_scratch/S2 is
deleted; I left no `__pycache__`.

Educational only — not financial advice.
