Educational only — not financial advice

# KQ-02 Shared-day correlation in our t-stats (tool) — PRE-REGISTRATION

Run 2026-12-28-04 KQ, lane Q, area KQ-02. Written 2026-12-28, committed and pushed BEFORE any t-stat, correlation or
bootstrap is computed. REPORT ONLY, and a statistics TOOL study: its only possible proposals are about how t-stats are
computed and shown. Nothing here is a gate, filter, setup verdict or rule change.
Outside methods: `SOURCES.md`. The Live panel and its flags: `BUILD.md`.

**In plain words (5 lines).**
1. Every setup trades the same sessions. When the tape helps longs, dozens of long setups have a good day together.
   So 3,424 arena setup-days are not 3,424 independent results; the independent unit is closer to the session (57).
2. We measure how much too big a t-stat gets when it is computed as if lots or setup-days were independent, for the
   book, each side, each family and each setup with enough record, against a reference that resamples whole sessions
   with every setup's lots kept together.
3. We also ask the leaderboard question: with the setups' shared days kept, how many setups would show a day t above
   2, and how big would the best t be, if no setup had any edge? Then we compare with what the board shows.
4. The tool is trusted only if it is right on data where we know the answer (placebo worlds with zero edge): a test
   that claims 5% false alarms must give 3-8%.
5. "No inflation found: MCF's day-clustered t is already honest" is a valid result, defined in section 9 before we look.

**What was looked at before this file was written:** `SOURCES.md`, `BUILD.md`, the header of `data/setup_day.csv`, row
counts, and counts of lots / active sessions / setups per unit (`data/prereg_units.csv`, made by
`code/prereg_units.py`, which reads no R column). No t-stat, correlation, variance, bootstrap or per-unit R figure was
computed. Configurations scored so far: 0.

---

## 1. Question and mechanism

**Question.** Are MCF's t-stats for a book, side, family or setup too large because setups share sessions, by how
much, and what does the cross-setup link do to "how many setups have t > 2" and "the best setup's t"?

**Mechanism (falsifiable).** A common market / side tide moves many setups' daily R together (KNOWLEDGE: long and short
daily totals correlate −0.87 raw, −0.37 market-adjusted; `BUILD.md`: 27% of lots share symbol + minute + side with
another setup's lot, 72% sit on a symbol-day traded by more than one setup). Pooling S setups over D sessions then
gives far fewer than S × D independent setup-days, and a t computed as if lots or setup-days were independent is too
big by about sqrt(1 + (m − 1) × rho) (m = results per session, rho = their within-session correlation).

**What the literature already says (SOURCES.md, formulas from memory, to be verified):** one setup's own day t
(`mcf.analytics.robust.day_t`, a t on per-session means) should NOT be biased by other setups sharing its days. The
places shared days can bite are (i) pooled t's computed on lots or setup-days, (ii) the count and the best of many
setup t's, (iii) the 5% line with few sessions (2.12 at 17 sessions, not 2.0).

**What would falsify the mechanism:** inflation ratios near 1.0 for the lot-level and setup-day t's (within-session
correlation is too small to matter), and a joint no-edge band for the count of setups above t 2 that is no wider than
the independent band.

## 2. Data, source label, units

- **Source: Live** (paper accounts' closed lots), **R after LR8 costs** (`r`, rule 32), from `data/lots.csv.gz`
  (47,843 rows; use `dup == 0` → 47,822 lots) and `data/setup_day.csv` (4,525 session × setup × pool rows). No Alpaca
  call, no bars, no data from the locked block (everything is dated 2026-10-06..2026-12-24).
- Every resampled figure is labelled **"Live, resampled sessions"**. No trade, fill or exit is simulated (rule 31: no
  new simulator; only whole sessions of booked lots are redrawn or sign-flipped).
- **Secondary basis (dependence measures only):** market-adjusted R (`r_adjb`; `sum_r_adjb / n_adj` per cell), to show
  how much of the shared-day link is the tape. Never used for a headline.
- **Populations:** ARENA = Testing A-H + Setup Generator, accounts pooled, no account leads (primary).
  GRAVEYARD separately, never mixed with the arena, never a "reason to be excited".
- **Windows** (session date = ET date of the entry fill):

  | window | arena sessions | arena lots | Graveyard sessions | Graveyard lots |
  |---|---|---|---|---|
  | W-ALL 10-06..12-24 | 57 | 31,831 | 46 (from 10-21) | 15,991 |
  | W-PRE 10-06..12-01 | 40 | 24,865 | 29 | 12,035 |
  | W-POST 12-02..12-24 (since ARENA) | 17 | 6,966 | 17 | 3,956 |

- **Rule changes inside the windows (must be printed next to every result):** ARENA rulebook from session 12-02
  (1R = 0.125% of equity, −2R per-setup daily stop on closed R, 400 slots, SHOCK-V, one rulebook) — it changes both the
  size of a setup-day and how setups co-move, so W-ALL is two regimes pooled and is never read as one; LR8 costs
  booked from 11-12 (re-costed here on one basis); 17 / 29 / 27 ledger entries effective 11-12 / 11-17 / 11-19;
  HALT-SCALE 12-03 and lineup moves 12-03 / 12-09 / 12-15 / 12-21. Half days 11-27 and 12-24 are kept as sessions.
- **Kept as booked:** cross-setup twin lots and re-entries (they ARE the dependence under study), outliers, overnight
  lots, the 114 multi-part lots costed as one part (`BUILD.md`).

**Units (cuts), frozen in `data/prereg_units.csv`.** Classes: BOOK; SIDE (lot side long / short); ORIGIN × SIDE
(generator / hand-built × long / short); FG (`family_group`, 19 name-based groups); FG × SIDE; SETUP.
One eligibility rule for every class, per population and window: **>= 30 lots AND >= 15 active sessions**.
Eligible units (340 of 1,308 unit-windows):

| population | window | BOOK | SIDE | ORIGIN×SIDE | FG | FG×SIDE | SETUP |
|---|---|---|---|---|---|---|---|
| arena | W-ALL | 1 | 2 | 4 | 15 | 22 | 75 |
| arena | W-PRE | 1 | 2 | 4 | 12 | 18 | 42 |
| arena | W-POST | 1 | 2 | 4 | 8 | 8 | 6 |
| Graveyard | W-ALL | 1 | 2 | 4 | 9 | 13 | 25 |
| Graveyard | W-PRE | 1 | 2 | 2 | 7 | 9 | 21 |
| Graveyard | W-POST | 1 | 2 | 4 | 5 | 5 | 0 |

Family labels are names, not tested mechanisms; GEN is one group (58% of since-ARENA arena lots). Units below the
line get no t-stat comparison and no comment of any kind (rule 26: nothing here is an early verdict).

**Stat line carried by every unit that is cited** (file `results/unit_lines.csv`, analyst A; definitions of
`mcf/analytics/robust.py`): n lots, active days, avg R, avg R w/o best day, best-day share (best session's total R ÷
total R; "n/a" when total R <= 0), day-clustered t, avg R w/o top 2 days.

## 3. The statistics compared (per eligible unit and window)

Notation for a unit U: lots i with R_i; sessions d with n_d lots and total T_d; cells (setup s, session d) with mean
m_sd; N lots, D active sessions, C cells, S setups. Sessions in which U has no lot are skipped (as `day_t_daily` does).

Three estimators of "average R", each with its own naive error bar:

| code | t-stat | estimator | standard error (rows treated as independent) |
|---|---|---|---|
| (a) | naive lot-level t | theta_lot = sum T_d / N | SE_lot = sd(R_i) / sqrt(N) |
| (b) | setup-day t | theta_cell = mean of m_sd over cells | SE_cell = sd(m_sd) / sqrt(C) (pooled units only; for a single setup (b) = (c)) |
| (c) | MCF's day-clustered t | theta_day = mean of m_d = T_d / n_d over active sessions | SE_dayw = sd(m_d) / sqrt(D) — exactly `day_t` |

sd uses n − 1. Reference and corrections:

- **(d) Joint day block bootstrap (the reference).** Draw the population's window sessions with replacement (57 / 40 /
  17; Graveyard 46 / 29 / 17) — ONE draw of dates applied to every setup and unit; a drawn session brings all its lots;
  a session drawn twice counts as two clusters. **B = 9,999** draws. Block lengths: **L = 1** (plain day draw, primary)
  and stationary bootstrap (Politis-Romano; geometric block, mean **L = 2** and **L = 3**, circular over the sessions in
  calendar order) as sensitivity in W-ALL and W-PRE; W-POST runs L = 1 only (17 sessions cannot support blocks).
  A draw is valid for a unit when it holds >= 8 distinct active sessions of that unit; the invalid share is reported.
  For each estimator theta in {lot, cell, day}:
  - SE_boot = sd of theta*_b over valid draws; **t_(d) = theta_hat / SE_boot**.
  - **p-value = null-centred bootstrap-t:** t*_b = (theta*_b − theta_hat) / SE*_b, where SE*_b is the session-clustered
    SE recomputed inside the draw (theta_lot: CR1 below; theta_cell: sqrt(D/(D−1) × sum_d (sum over the session's
    cells of (m_sd − theta))²) / C; theta_day: SE_dayw). t_hat uses the same session-clustered SE on the real sample.
    p = (1 + #{|t*_b| >= |t_hat|}) / (B_valid + 1), two-sided symmetric. Also reported: c95 = 95th percentile of |t*|
    ("the bootstrap's own 5% line", to compare with 2.0 and t(D − 1)).
  - Seed: `numpy.random.default_rng(2026122801)`; the headline units are repeated with seeds 2026122802..05 and the
    spread across the 5 seeds is stated.
- **(e) Two-way cluster-robust t (setup and session; Thompson / Cameron-Gelbach-Miller)** on theta_lot, residual
  u_i = R_i − theta_lot: V_g = G/(G−1) × sum over clusters (sum u)² / N² for g = session, setup, cell;
  V = V_session + V_setup − V_cell; if V_setup < V_cell or V <= 0, SE_session is reported and flagged. Compared with
  t(min(D, S) − 1). Units with >= 2 setups only.
- **(f) Few-clusters corrections** on the session-clustered t:
  - (f1) CR1: SE_day = sqrt(D/(D−1) × sum_d (T_d − theta_lot × n_d)²) / N, compared with **t(D − 1)** (5% two-sided
    lines: 2.120 at 17 sessions, 2.048 at 29, 2.023 at 40, 2.014 at 46, 2.003 at 57). Also G_eff = N² / sum n_d².
  - (f2) wild cluster bootstrap-t, null imposed, Rademacher weights per session (a whole-day sign flip), for theta_lot
    (T*_d = w_d × T_d, n_d fixed, CR1 inside each draw) and for theta_day (m*_d = w_d × m_d). All 2^D patterns when
    D <= 17, else 9,999 draws (seed 2026122806). p = share of |t*| >= |t_hat|.

**Inflation ratio (the answer to "how inflated").** For x in {a, b, c}: **IR_x = t_x / t_(d) = SE_boot(same
estimator) / SE_x**, at L = 1 (headline) and at L = 2, 3. For (e) and (f1): IR = SE_boot(theta_lot) / SE of that
method. For (f1), (f2) and (d) the p-values are shown side by side. IR 1.0 = honest; 1.5 = the t is 50% too big.
Reading bands fixed now: **>= 1.15 inflated; 1.10-1.15 grey; 0.90-1.10 honest; < 0.90 conservative.**

## 4. Cross-setup dependence measures (analytic route)

All per population and window, on raw R and on market-adjusted R.
- **Pairwise daily correlations between setups.** P1: Pearson correlation of m_sd over sessions where BOTH setups
  traded, **minimum 15 shared sessions** (10 in W-POST). P2: correlation of daily totals T_sd with 0 on inactive
  sessions, over the sessions between the later first day and the earlier last day of the two setups, minimum 15
  such sessions (10 in W-POST) and >= 8 active sessions each. Reported: number of pairs, mean, median, 5 / 25 / 75 /
  95th percentile, share above +0.3 and below −0.3 — for all pairs and split **within `family` / within
  `family_group` / across groups**, **same side (long-long, short-short) / opposite side**, and parent-copy pairs
  (same `copy_of`) on their own. One pair is noise (1 SE about 0.14 at 57 sessions, 0.27 at 17): only distributions
  and averages are reported, the average with a day-bootstrap band (B = 2,000, seed 2026122811) and next to a
  no-link reference (each setup's days permuted independently, 200 permutations, seed 2026122812).
- **Intraclass correlation / design effect** (one-way ANOVA estimator, unequal sizes, SOURCES recipe 3) at two levels:
  lots within a session, and setup-day cells within a session; deff = 1 + (sum n_d² / N − 1) × rho; N_eff = N / deff;
  cross-check deff against (SE_day / SE_lot)². Units: book, long, short. With and without the largest-|T_d| session.
- **Effective number of independent setups (Meff, eigenvalue methods):** Nyholt, Li-Ji and Galwey (all three shown)
  on the correlation matrix of daily totals of (i) the eligible FG × SIDE units and (ii) the eligible setups
  (zero-filled on inactive sessions; Meff is capped at D − 1 by arithmetic and the cap is printed). Arena W-ALL,
  arena W-PRE, Graveyard W-ALL. Plus the equal-weight figure S_eff = S / (1 + (S − 1) × rho_bar). Descriptive only;
  what rule 33's sqrt(2 ln N) line would read with Meff in place of N is shown as information, the rule is untouched.
- **Driscoll-Kraay ratio** SE_DK / SE_day (Bartlett, m = 3) for book, long, short in arena W-ALL, arena W-PRE and
  Graveyard W-ALL: does day-to-day carry-over add to the session-clustered error bar? Not run on 17 sessions.

## 5. The selection question (leaderboard)

Set: the eligible SETUP units (arena W-ALL 75; arena W-PRE 42; Graveyard W-ALL 25). Statistic per setup: day t (c).
Summaries: **max t, min t, count(t > 2), count(t > 1.5), count(t < −2), count(t < −1.5)**.
Null worlds (no setup has edge), B = 9,999 each, seeds 2026122831..35 (5 seeds; spread reported):
- **N1 joint day bootstrap, null-centred per setup** (m_sd minus the setup's own mean of m_sd; one date draw for all
  setups; a setup counts in a draw with >= 8 distinct active sessions, share dropped reported) — Fama-French style.
- **N2 independent arm:** the same with a separate date draw per setup (Kosowski et al. baseline).
- **N3 joint whole-day sign flip** (same w_d for every setup, raw m_sd, null imposed).
- Arena W-POST (6 eligible setups; a day draw keeps about 11 of 17 sessions): N3 and an independent sign flip only,
  on the 31 setups with >= 30 lots and >= 8 active sessions, labelled "descriptive — cannot tell yet", never a verdict.
- Sensitivity: N1 with L = 3 on arena W-ALL.

Read-out: observed value next to each null's mean and 5%-95% band; p = share of draws at or beyond the observed
value; **selection inflation = sd of count(t > 2) under N1 ÷ under N2**, and the 95th percentile of max t under N1 vs
N2. One reporting column: Romano-Wolf step-down family-adjusted p on |t| from the N1 draws (arena W-ALL). A setup "not
significant after adjustment" is NOT evidence of no edge and is never worded as a verdict; both tails are shown
because the arena's average R is negative.

## 6. Calibration (the tool must be right where the truth is known)

Each placebo run scores 11 tests at nominal 5% two-sided on every eligible unit: (a) vs 1.96; (b) vs 1.96; (c) vs
2.0 flat (how MCF reads it today); (c) vs t(D − 1); (d) L = 1 bootstrap-t p < 0.05 for theta_lot, theta_cell,
theta_day; (e); (f1); (f2) × 2. Size = share of placebo worlds rejecting; reported per unit class (mean and range)
and split into "too high" / "too low" rejections. Inside a placebo world the (d) bootstrap uses B = 999.
- **PL1 joint day sign flip:** K = 2,000 worlds; one w_d = ±1 per session multiplies every lot's R that day, for all
  setups together. True average is 0; within-day links and magnitudes kept; symmetric by construction. (f2) is exact
  here by construction and is reported as not informative.
- **PL2 resampled-sessions world:** K = 2,000 worlds, each = D sessions drawn with replacement from the real panel;
  the truth in that world is the real sample's own value, so each test is H0: theta = theta_hat(real). Keeps skew and
  big days. Known in advance: a world holds about 63% distinct sessions, so it is lumpier than reality; passing here
  is the harder test.
- PL1 and PL2 run on arena W-ALL, W-PRE, W-POST and Graveyard W-ALL (seeds 2026122821 worlds, 2026122822 inner).
- **PL3 block world:** PL2 with stationary blocks L = 3 on arena W-ALL, adding the (d) L = 3 tests: do the L = 1 tools
  hold their size when good and bad days come in runs?
- **PL4 shuffled family labels** (arena W-ALL, K = 1,000, seed 2026122823): `family_group` labels permuted across
  setups within setup side; for every pseudo-group passing the eligibility rule, the contrast "group minus the rest
  of the same side" is tested three ways: Welch lot-level t; day-paired t (d_d = m_d(group) − m_d(rest), `day_t`, vs
  t(D − 1)); (d) bootstrap-t on the mean of d_d. True contrast is 0 on average, so size should be 5%.
- **SYN synthetic check (tool unit test):** a simulated panel shaped like the arena (50 setups, 57 sessions, Poisson
  lots, zero mean) with a common session shock giving within-session rho = 0.2, and one with rho = 0; 2,000 panels
  each (seed 2026122824). The tool must return IR_a within 10% of the simulated truth, IR near 1.0 (0.90-1.10) at
  rho = 0, and (d) size 3-8%.
- **Formula check:** SOURCES.md formulas are from memory. Before any number is published, the session-clustered and
  two-way SEs and the stationary bootstrap are checked on the arena book against an open implementation if one can
  be installed outside the repo (`statsmodels` cluster covariance, `arch.bootstrap.StationaryBootstrap`); if not,
  the SYN check is the stated substitute and the gap is written in NOTES.

**Bar: a test "holds its size" when its placebo rejection rate is 3-8% at nominal 5%** (Monte-Carlo noise at
K = 2,000 is about ±0.5 point).

## 7. Analyst assignments (independent; each starts from `data/setup_day.csv` and `data/lots.csv.gz` only)

- **A = joint day block bootstrap tool + all book / family / side cuts.** Writes the tool (`code/shared_day_boot.py`:
  one function taking lots or cells + a unit mask + L + B + seed, returning theta, the naive SEs, SE_boot, bootstrap-t
  p, c95, invalid-draw share), the SYN check, `results/unit_lines.csv`, and section 3's table for all 340
  unit-windows (statistics a, b, c, d at L = 1 / 2 / 3, and the IRs).
- **B = analytic route.** Section 4 (pairwise correlations, ICC / design effect, Meff, Driscoll-Kraay) and the
  closed-form side of section 3: (e) two-way cluster, (f1) CR1 with t(D − 1) and G_eff, (f2) wild cluster bootstrap;
  B's own analytic inflation numbers SE_day / SE_lot, SE_day / SE_cell and sqrt(deff) for every pooled unit.
- **C = calibration by placebo simulation + max-t / count-of-winners null for the leaderboard.** Sections 6
  (PL1-PL4) and 5 (N1-N3, Romano-Wolf column), with C's own implementation of every test; C's placebo also yields a
  third inflation estimate (sd of theta across PL2 worlds ÷ the mean naive SE).

No analyst reads another's code or results before filing. Each files `ANALYST_<X>.md` (first line "Educational only —
not financial advice", failures first, plain English, source label and rule-change note on every table, configurations
run counted against section 8), code under `code/`, small CSVs under `results/` (< 2 MB each). Analysts do not commit.
After all three file, the integrator re-runs section 5's N1 read-out with A's tool as the cross-check of C, and a
separate skeptic pass rebuilds the headline numbers from `lots.csv.gz`.

## 8. Configurations (exact count) and multiple-testing control

| block | count | how |
|---|---|---|
| Section 3 core | **4,820** | per pooled unit-window: a, b, c, f1 (4) + f2 (2) + d (3 estimators × L: 9 in W-ALL / W-PRE, 3 in W-POST) + e where >= 2 setups; per setup: a, c, f1, f2 × 2, d. Arena 1,751 / 1,177 / 278, Graveyard 814 / 630 / 170 (ALL / PRE / POST) |
| Section 4 dependence | **213** | pairwise 2 definitions × 2 R bases × 6 population-windows = 24; ICC 2 levels × 2 bases × 2 (with / without largest day) × 3 units × 6 = 144; Meff 3 formulas × 2 unit sets × 2 bases × 3 = 36; Driscoll-Kraay 3 units × 3 = 9 |
| Section 5 selection | **73** | 11 null runs (arena ALL 3, arena PRE 3, arena POST 2, Graveyard ALL 3) × 6 summaries = 66; L = 3 sensitivity 6; Romano-Wolf 1 |
| Section 6 calibration | **127** | PL1, PL2 × 4 population-windows × 11 tests = 88; PL3 14; PL4 3; SYN 2 worlds × 11 = 22 |
| **Total** | **5,233** | 16 statistics repeated over 340 unit-windows, plus 413 dependence / selection / calibration figures |

Nothing may be added, dropped or re-windowed after the first score; anything extra an analyst runs is labelled
"post hoc, not pre-registered", counted, and cannot move the verdict.

**Multiple-testing control.**
- The verdict rests on **8 pre-named headline numbers and fixed thresholds, not on any p-value search**. Arena, L = 1:
  H1 IR_a, H2 IR_b, H3 IR_c for the BOOK in W-ALL; H4 the same three in W-PRE (the one-regime window); H5 median
  IR_c over eligible FG × SIDE units and over eligible SETUP units (W-ALL); H6 selection inflation (sd ratio N1 / N2
  of count(t > 2), W-ALL); H7 placebo size of (d) (PL1, PL2, W-ALL); H8 placebo size of (c) vs t(D − 1) (same).
- Per-unit rows are descriptive. Wherever per-unit p-values are tabulated, the table also shows the number expected
  by chance (5% of rows) and, for setups, the Romano-Wolf adjusted p; no unit is named a "finding" from its own row.
- W-POST and Graveyard results are reported in full but cannot rescue or sink the verdict.
- No holdout exists or is needed: nothing is fitted or selected; every threshold is fixed here.

## 9. Verdict bars (decided now)

The verdict grades the TOOL. "Inflated" vs "honest" is the finding, reported either way.

- **PASS (tool)** = all of:
  1. calibrated: (d) at L = 1 has placebo size 3-8% under BOTH PL1 and PL2 in arena W-ALL, for the book alone and as
     the mean over the pooled classes (SIDE, ORIGIN × SIDE, FG, FG × SIDE), and passes the SYN check;
  2. a clear numeric answer: H1, H2, H3 each stated with a 5-seed spread under 5% of its value;
  3. the three analysts agree: A's bootstrap IR, B's analytic IR and C's placebo IR are within **±15% of their median
     for H1 and H2, and within ±0.10 (absolute) for H3**, and the skeptic's rebuild lands inside the same tolerance;
  4. block length does not change the reading: IR at L = 3 within 15% of IR at L = 1 for the book — or, if it is not,
     the L = 3 number is the headline, PL3 shows (d) L = 3 holding 3-8%, and that is said in the first lines.
- **PROMISING** = bar 1 holds for the book but one of: a pooled-class mean size is in 2-10% but outside 3-8%; one
  headline misses the analyst tolerance; SETUP-class size is outside 3-8% (tool usable for books and families only).
  The tool is published with that limit stated and a follow-up row is opened.
- **FAIL** = (d) L = 1 size for the arena W-ALL book is outside 2-10% under PL2, or the SYN check fails, or analysts
  disagree on direction for H1 or H2 (one >= 1.15, another <= 1.05). No t-stat reporting proposal is made.
- **INFRA** = the panel cannot be reproduced (lot counts differ from `BUILD.md`, eligible units differ from
  `data/prereg_units.csv`), more than 20% of draws are invalid for the book, or a compute failure leaves a headline
  unscored. Reported as such, no reading.
- W-POST (17 sessions): whatever the sizes are, they are reported; if (d) is outside 3-8% there, the read is "the day
  bootstrap is not usable at 17 sessions; use the sign-flip (f2) p", not a FAIL.

**The result that means "MCF's current day-clustered t is already honest"** — all of:
1. IR_c at L = 1 is in 0.90-1.10 for the arena book and both sides (W-ALL and W-PRE);
2. the median IR_c over eligible FG × SIDE units and over eligible SETUP units is in 0.90-1.10, with at least 80% of
   those units inside 0.80-1.25;
3. IR_c at L = 3 is <= 1.15 for the book and both sides (no hidden day-to-day carry-over);
4. placebo size of (c) read against t(D − 1) is 3-8% under PL1 and PL2 (W-ALL and W-PRE).
If these hold while IR_a or IR_b >= 1.15, the finding is: "the day-clustered t is honest; lot-level and setup-day t's
are too big by ×IR and should not be quoted". Whether (c) read against a flat 2.0 holds its size (expected to run hot
at 17 sessions) is reported as a separate line. The selection question is separate too: each setup's day t can be
honest while "N setups above t 2" still has a wide no-edge band; H6 answers that (>= 1.15 = the count needs a joint
band; 0.90-1.10 = the independent reading is fine).

**Proposals allowed if PASS / PROMISING (reporting only, to the owner as proposals, never applied here):** which t to
show for pooled cuts, a t(D − 1) line or bootstrap p next to day t, an "effective setups" figure, a no-edge band next
to "count of setups above t". Each names the report it would touch.

## 10. Out of scope and guardrails

- No gates, filters, entry / exit / sizing ideas, no setup, family or account verdicts, no early-kill reading of any
  record below 15 active days / 30 lots, no ranking of setups, no rule changes (rules 23, 33, 38 and FOOTRACE / RETIRE
  thresholds are read, not questioned). Protected items (docs/PROTECTED.md) are re-measured only.
- No change to config, setups, exits, workflows, trading code, `docs/live/*`, `research/owner_inbox/*`,
  `research/backlog.jsonl`, `research/ledger.jsonl`, `mcf/` (the tool lives in this run folder; moving it into
  `mcf/analytics/` would be a separate reviewed proposal). No orders, no PRs, no owner messages.
- A bootstrap cannot show a kind of day the 57 sessions never held: every band here is a floor on the uncertainty, not
  a ceiling. All methods change the ERROR BAR only; avg R, total R and the concentration columns stay the primary read.
- Journals read-only (already extracted into `data/`); scratch outside the repo, deleted after use.
- Reporting follows the 2026-12-20 one-arena rule (no single account leads). KESTREL.md's older line "Primary
  (Testing H) leads any live summary" conflicts with it; the charter is not edited here, the conflict is flagged.
