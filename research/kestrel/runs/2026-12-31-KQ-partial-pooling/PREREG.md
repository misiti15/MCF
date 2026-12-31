Educational only — not financial advice

# KQ-10 partial pooling of edge by mechanism — PRE-REGISTRATION

Run 2026-12-31-16 KQ, lane Q, area KQ-10. Written 2026-12-31 BEFORE anything is scored. Research only, a MEASUREMENT:
no setup / account verdict, no rule change, no day-type switch, per-setup filter, sizing tilt or book by green %
(rule 26). Inputs read: SOURCES.md, BUILD.md, the prior work named in section 9. No group-level average R, t or model
fit on real R was computed to write this file; the only run was a null simulation on SYNTHETIC R
(`code/prereg_null_sim.py`, output `data/prereg_null_sim.txt`; it loads lot counts and tags, never an R column).

## 1. Question and mechanism
**Question.** Shrinking setups to their group (side, family group, mechanism tag, information source, day type known
at 09:50): which groups differ from zero with honest error bars, and how many sessions does each need?
**Mechanism tested (plain English).** Setups that share how they get their information or what they bet on share a
common edge component. If that is true, (i) groups differ from each other by more than relabelled groups do, (ii) a
group's shrunk record from the earlier sessions predicts its later sessions better than "zero" and better than its own
raw average, and (iii) a group's pooled record reaches a verdict in far fewer sessions than a single setup's 465-708
(KQ-09 figure). If it is false, group labels add nothing beyond the side average ("no lift" is a valid result; prior
work A4 / MECHPLATEAU points that way for verdict prediction).

## 2. Data, unit, scores
- **Source: Live** (closed paper lots, run 1), **R after LR8 costs** (`mcf.costs.cost_r_lr8`, one basis for the whole
  window), `data/setup_session.csv` exactly as built (hashes in `data/hashes.json`). 61 sessions 2026-10-06..12-31.
- **Unit = copy group x session.** A copy group (id without -FD / -WB / -RQ suffix) is ONE unit; its session value
  x(u,d) = sum of R of all member setups' lots that session ÷ their lot count. Unit tags = the parent member's tags;
  if no parent is in the panel (12 groups), the alphabetically first member's. (7 copy groups mix mech, 2 mix
  info_source; this rule decides.) The 7 "both"-side setups (312 lots) are left out of every model and listed apart.
  Result: 253 units, 4,047 unit-sessions.
- **Group day series (the one number per day).** For group g and session d: y(g,d) = EQUAL-weighted mean of x(u,d)
  over the group's units active that day. Group raw mean = mean of y over its active sessions; **Day t** = that mean ÷
  (sd of y ÷ sqrt(sessions)), compared with t on (sessions − 1) df. Every bar below uses this estimator and no other.
- **Graveyard-journal lots: IN for the primary** (16,463 of 49,368 lots; leaving them out worsens survivor selection,
  KQ-30). Arena-only (Graveyard out) is sensitivity S1. Every table says which cut it uses.
- **Two scores.** **PRIMARY = market-adjusted R** (`mean_r_adjb` basis: lot R minus side x point-in-time beta x SPY
  move, KQ-09 method, 100% coverage). **Secondary = raw LR8 R**, same tests, shown next to it. A claim needs the
  primary score; the raw score must agree in sign.
- Groupings (all WITHIN side; side is a fixed 2-level split, never a random effect): **L1 side x mech** (14 groups),
  **L2 side x info_source** (13), **L3 side x family_group** (23). `mech_fine` is not an inference level. Tags frozen
  as in `code/tags.py`; no relabelling.

## 3. Windows (walk-forward by date)
| Window | Dates | Sessions | Units | Unit-sessions | Lots | Use |
|---|---|---|---|---|---|---|
| **FIT** | 2026-10-06..12-01 (before ARENA) | 40 | 199 | 2,614 | 36,762 | variance components, group verdicts, shrunk estimates |
| **HOLDOUT** | 2026-12-02..12-31 (ARENA era) | 21 | 204 | 1,433 | 12,294 | scored ONCE, test (c) and the sign-hold check |
| Whole | 10-06..12-31 | 61 | 253 | 4,047 | 49,056 | DESCRIPTIVE only: day-type test, sessions needed, robustness tables |

- **The 12-02 ARENA boundary is the split.** Nothing is fitted across it. The holdout therefore asks the practical
  question: does a group edge measured under the old rulebook carry into the new one? S2 (Chen-Dim) warns a prior fitted
  before a break overshoots; test (c) reports the calibration slope so overshoot is measured, not hidden.
  A split inside the ARENA era (FIT 12-02..12-16, 11 sessions; HOLDOUT 12-17..12-31, 10 sessions) is sensitivity S5
  only: too few sessions to carry a verdict.
- **Purge:** 0 sessions (lots are intraday; session = ET date of the entry fill). The 24 overnight lots stay with
  their entry session; any FIT lot entered 12-01 and closed 12-02 is dropped from FIT and counted.
- **Eligibility (from counts, fixed now).** FIT-eligible group = >= 3 units AND >= 10 active FIT sessions.
  Walk-forward-eligible = FIT-eligible AND >= 2 units AND >= 5 active sessions in HOLDOUT. Counts: L1 14 / 14;
  L2 12 / 10 (long price has 1 unit; long gap and short volume have no holdout record); L3 13 / 13 (long CWT, GEN,
  LD, NM, ST; short CWT, GEN, L3, MF, NM, NS, RW, ST). **FIT-eligible groups: 39.** A group's holdout record includes
  units that first traded after 12-01 (the claim is about the mechanism group, not about the same setups).
- **Disclosure — the holdout is not untouched.** Earlier studies scored setup-level and some mechanism-level figures
  on December sessions (MECHPLATEAU to 12-22, the 12-26 review, KQ-02 / KQ-07 to 12-30) and the dashboard shows them
  daily. No one in this run has computed a group x level figure on the ARENA era. "Scored once" binds from this file on.

## 4. Models
**Stage 1 (per unit, per window, per score).** m(u) = mean of x(u,d) over its D(u) active sessions. Variance
v(u) = sig2(u) ÷ D(u) with sig2(u) = ((D(u) − 1) x s2(u) + 4 x s2pool) ÷ (D(u) + 3); s2(u) = sample variance of the
unit's session values (0 when D = 1); s2pool = median s2(u) over units with D >= 5. All units are kept.

**Stage 2, fitted separately for L1, L2, L3** (all units, every group of the level incl. small ones):
- **M0 (zero-centred; verdicts and prediction).** m(u) = b(g) + e(u) + noise; b(g) ~ N(0, tau²) per group,
  e(u) ~ N(0, omega²) per unit, noise ~ N(0, v(u)). No fixed effect (shrinks toward 0 R, S1). tau², omega² >= 0 by
  maximum likelihood (no fixed effects, so ML = REML), numeric maximisation from 5 starts.
  Shrunk group mean: theta(g) = tau² ÷ (tau² + V(g)) x ybar(g), with w(u) = 1 ÷ (omega² + v(u)), ybar(g) = sum w m ÷
  sum w, V(g) = 1 ÷ sum w.
- **M1 (side-centred; variance components only).** m(u) = mu(side) + b(g) + e(u) + noise, same priors, REML. tau from
  M1 measures "groups differ from EACH OTHER within a side"; M0's tau also absorbs a common offset from zero.
- **Shared days.** Stage 2 treats units as independent, which they are not (13,351 twin lots, common sessions). So the
  registered error bars are day-based: (i) the Day t of section 2, and (ii) a **whole-session bootstrap**: redraw the
  window's sessions with replacement (all groups together, 2,000 draws, seed 20261231), rebuild stage 1 and refit stage 2
  each draw; **shrunk 95% interval = 2.5th-97.5th percentile of theta(g)**. A group needs >= 90% valid draws.
  The primary score (market-adjusted R) removes most of the common market move on top of that.
- **Secondary views (reported, never a bar):** modified Hartung-Knapp interval for the group mean (t on k − 1 df,
  q* = max(1, q)); profile-likelihood 95% interval on tau and omega.
- **Boundary rule.** If tau² = 0: every theta(g) of that level = 0, reported as such ("complete pooling to zero").
  The penalised estimate (maximise likelihood x tau, S7) is then shown next to it, labelled "penalised"; **no bar, flag
  or verdict uses the penalised tau.**
- **Day type (known by 09:50; `day_type3` = flat 32 / up 16 / down 13 sessions) is NOT a model level.** FIT has only
  7 up and 7 down sessions, so group x day-type cells cannot be fitted and tested forward. It gets one descriptive test
  (a2) and a table; no day-type cell receives a verdict.

## 5. Tests and bars (all fixed now)
**(a) Variance components — FIT, PRIMARY score, one test per level (3).** Statistic = M1 tau². Placebo: permute the
level's group labels across units WITHIN side, each unit keeping its whole record, **1,000** permutations (seed
20261231); p = (1 + count of placebo tau² >= real) ÷ 1,001; real tau² = 0 gives p = 1. **Bar: p <= 0.0167**
(0.05 ÷ 3 levels). Raw score: same test, reported, not required.
**(a2) Day type — whole window, descriptive.** For L1 (14 groups) and L2 (12 eligible groups): residual = y(g,d) minus
the group's mean in that era (before / since ARENA); statistic = mean over groups (>= 3 sessions in every day type)
of the one-way F of the residual on `day_type3`. Placebo: shuffle `day_type3` across sessions within era (class
counts and era mix kept; same shuffle for all groups), 1,000 times. Bar for "day type moves group results": p <= 0.05.
Reported for both scores (4 configurations). It never enters the verdict except as a stated measurement.

**(b) Group verdicts — FIT.** N = 39 FIT-eligible groups x 2 scores = **78**, bar = max(1.5, sqrt(2 ln 78)) = **2.95**.
A group "differs from zero" only if ALL hold on the PRIMARY score:
1. |Day t| >= 2.95 on its FIT day series;
2. the shrunk 95% session-bootstrap interval of theta(g) (M0) excludes 0, same sign as the raw mean;
3. the mean of y keeps its sign without the best day and without the top 2 days ("best" = the session with the
   largest y x sign of the mean), and best-day share (that day's y ÷ sum of y) < 50%;
4. the raw-score group mean has the same sign.
Negative groups count (a reliably negative mechanism is knowledge too). Every group row shows: n lots, active
sessions, avg R (per lot and the day-series mean), avg R w/o best day, best-day share, Day t, avg R w/o top 2 days.

**(c) Walk-forward validity — THE MAIN TEST. Primary configuration: L1 (side x mech), 14 groups, PRIMARY score.**
Prediction for each group from FIT only: P_pool = theta(g) (M0); P_zero = 0; P_grand = the FIT mean of the whole
side's day series; P_raw = the group's raw FIT day-series mean. Target H(g) = the group's HOLDOUT day-series mean.
Loss = weighted MSE over the groups, weight = the group's HOLDOUT active sessions (a count).
Interval: redraw the 21 HOLDOUT sessions with replacement, 2,000 draws (seed 20261231), FIT held fixed.
- **c1 (beats its own raw average):** MSE(P_raw) − MSE(P_pool) > 0 with the 5th percentile of the draws > 0.
- **c2 (beats zero):** MSE(P_zero) − MSE(P_pool) > 0 with the 5th percentile > 0.
- c3 reported, no bar: the same against P_grand; calibration slope (weighted regression of H on P_pool through the
  origin; 1 = calibrated, < 1 = FIT overshoots); Spearman rank correlation; share of H(g) inside the FIT shrunk
  95% interval widened by the holdout SE.
- **(c) is met = c1 AND c2.** If tau² = 0, P_pool = P_zero and c2 fails by construction: that is the "no lift" result.
- **Sign hold:** each group flagged in (b): H(g) has the same sign as theta(g) AND |H(g)| >= 0.5 x |theta(g)|, PRIMARY
  score. Reported for every flagged group at every level.
- Secondary (counted, same bars, cannot make a PASS): (c) for L2 (10 groups) and L3 (13 groups), and all three levels
  on the raw score.

**(d) Sessions needed — measurement, no bar.** Per FIT-eligible group, whole window and by era:
`mcf.analytics.madj.sessions_needed(sd of y(g,d), edge, power 0.8, z_alpha 1.96, active_rate = active ÷ window
sessions)` at edge +0.02 / +0.05 / +0.10 R, both scores; and the same function on each unit's own session series
(D >= 10), median and quartiles per group; ratio group ÷ median single unit. Stated next to KQ-09's 465-708.

**(e) Calibration and positive control — FIT, PRIMARY score, L1 + L2 + L3.** Null worlds: permute group labels within
side AND flip the sign of every unit-session value of a session together, each session ±1 at random (keeps same-day
dependence, makes every true mean 0). **500 worlds** each for: no plant; +0.05 R and +0.10 R added to every
unit-session of ONE randomly drawn FIT-eligible group.
- **Bar e1:** false alarms of the nominal test (|Day t| >= the two-sided 5% point of t on sessions − 1 df, over all
  39 groups, no plant) inside **2-8%**.
- **Bar e2:** share of no-plant worlds in which ANY group passes the full rule (b) <= **10%** (bootstrap draws may be
  cut to 400 inside (e), stated).
- Reported, no bar: how often each plant is flagged by the nominal test and by rule (b).
- Synthetic pre-check already run here (made-up R on the real activity pattern, 1,000 worlds, with and without one
  5x session): nominal false alarms 4.7% / 4.5% (5.6% / 5.4% with 1.96 instead of the t point); **Day t >= 2.95 alone
  fires somewhere in 14.8% / 13.1% of null worlds**, which is why (b) needs conditions 2-4 and e2 exists; a planted
  +0.05 R is seen 27% of the time at nominal and 10% at the bar, +0.10 R 64% and 40%. **So expect low power for
  +0.05 R in 40 sessions: "no group clears" will not prove there is no group edge.**

## 6. Verdict rule (applied literally, in this order)
1. **INFRA** if any: fewer than 8 walk-forward-eligible L1 groups after the build is re-checked; e1 outside 2-8%;
   analysts A and B still disagree after one bug-fix round on the sign of c1 or c2, on the set of (b) flags, or on M1
   tau (sd) by more than max(0.005 R, 25%); the panel hashes do not match.
2. **PASS** if all: (c) met (c1 AND c2) on the primary configuration; at least one L1 group clears (b); that group
   meets the sign hold; e2 met.
3. **PROMISING** if not PASS and any: (a) cleared at >= 1 level; c1 met and MSE(P_zero) − MSE(P_pool) > 0 as a point
   value; a group at any level clears (b) and meets the sign hold; or PASS conditions hold except e2.
4. **FAIL** otherwise (no variance component beats its placebo, pooling no better than zero, no group clears).
A result on the raw score alone, on a secondary level alone, on a sensitivity, or on the penalised tau never lifts
the grade. Unresolved skeptic findings lower the grade one step, never raise it. Whatever the grade, the output is
knowledge (group error bars, sessions needed): no action on setups follows from this study.

## 7. Work split
- **Analyst A — registered model end to end:** stage 1, M0 / M1 by ML / REML (scipy optimiser), tests (a), (a2), (b),
  (c), all sensitivities, the seven-column tables. Seed 20261231.
- **Analyst B — independent re-implementation from this text alone** (does not read A's code): closed-form
  method-of-moments (DerSimonian-Laird style, two levels: units in groups) for tau² and omega², modified
  Hartung-Knapp intervals, own bootstrap and permutation code (seed 20261232; >= 500 permutations, >= 1,000 draws);
  tests (a)-(c). Plus one cross-check per level: a one-stage fit on unit-session rows with a session x side random
  effect (statsmodels or own likelihood), tau compared with M1. Tolerances in section 6.
- **Analyst C — calibration:** test (e), test (d), the label-shuffle and day-type placebo distributions re-drawn
  (seed 20261233), concentration tables (best day, top 2 days, the 11-25 session, Graveyard share and twin-lot share
  per group, units present in both windows).
- **Skeptic 1 attacks the statistics:** unit independence in stage 2; whether the session bootstrap interval is too
  narrow with 40 / 21 sessions; small-D variance smoothing; tau at the boundary; whether c1 is trivially easy;
  the 14.8% family-wise rate of the bare bar; rebuilds one number of each test from the csv.
- **Skeptic 2 attacks the data and the story:** tag tangling (market = 88% Setup Generator, flow mech = flow
  source, family nested in mech); survivor selection and Graveyard cut; group membership turnover across 12-02;
  day type confounded with era; holdout already seen by earlier work; split-basis and short-pack lots; any reading
  that sounds like a day-type switch, filter or tilt.

## 8. Configurations counted
| # | Block | Configurations | Count |
|---|---|---|---|
| P1-P3 | (a) M1 tau vs label placebo, FIT, primary score, L1 / L2 / L3 | primary | 3 |
| P4-P6 | (b) M0 group verdicts, FIT, primary score, L1 / L2 / L3 | primary | 3 |
| P7 | (c) walk-forward, L1, primary score | primary | 1 |
| | **Primary total** | | **7** |
| R1-R7 | P1-P7 on the raw LR8 score | secondary | 7 |
| C1-C4 | (c) for L2 and L3, both scores | secondary | 4 |
| D1-D4 | (a2) day type, L1 / L2 x 2 scores | secondary, descriptive | 4 |
| E1-E3 | (e) no plant / +0.05 / +0.10 | calibration | 3 |
| S1 | Graveyard-journal lots OUT, P1-P7 | sensitivity | 7 |
| S2 | prior mean −0.10 R instead of 0 (house shrink value), P4-P7 | sensitivity | 4 |
| S3 | B's method-of-moments estimator, P1-P7 | sensitivity | 7 |
| S4 | FIT without its largest session by lot count (11-25), P1-P7 | sensitivity | 7 |
| S5 | split inside the ARENA era, P7 | sensitivity | 1 |
| S6 | P7 on units present in both windows only | sensitivity | 1 |
| S7 | M1 tau in the ARENA era, 3 levels x 2 scores (descriptive) | sensitivity | 6 |
| S8 | penalised tau where tau² = 0 (up to 3 levels x 2 scores) | sensitivity | <= 6 |
| S9 | B's one-stage session-effect fit, 3 levels | sensitivity | 3 |
| S10 | P7 with the beta-1 market adjustment (`mean_r_adj1`) | sensitivity | 1 |
| | **All configurations** | | **<= 68** |

Multiple-testing N for the group bar = 78 (39 groups x 2 scores), bar 2.95. (d) fits nothing and is not counted.
Null simulation in this file: 1 design, 2 variants (with / without a giant session), synthetic R, no threshold was
changed after seeing it (it added bar e2 and the low-power warning).

**Post hoc = anything not in this table or changed from this text**, including: another grouping or merged / split
tag level, `mech_fine` or the `reads_*` flags as levels, another eligibility cut, another weight or loss, another
window or split date, a day-type cell verdict, the 9-level day tag or gap tag, dropping a session other than S4's,
winsorising R, lot-weighted group means as the test estimator, one-sided reading of (b), any bar moved. Post hoc work
is allowed only if labelled "post hoc, not pre-registered", counted, and it moves no bar and no grade.

## 9. Context every table carries
- **Rule changes inside the window** (research/ledger.jsonl effective dates): one LR8 cost basis for all sessions
  (LR8 introduced 11-12); BRAKE-BURST 11-23 (inside FIT); **ARENA 12-02** (1R = 0.125% equity, −2R per-setup daily stop
  on closed R, 400 slots, SHOCK-V: the FIT / HOLDOUT boundary); HALT-SCALE 12-03; account moves 12-15 / 12-17 (inside
  HOLDOUT). Half-days 11-27, 12-24; short bar packs 12-02, 12-15 (SPY patched); 12-31 has no stock pack.
- **11-25** (2,778 lots, 107 setups, a down day) is inside FIT: S4 and the w/o-best-day columns cover it.
- **Day type and era are confounded** (before ARENA 65% flat; since: up 9, flat 6, down 6): group differences between
  FIT and HOLDOUT may be day mix, not rulebook; (a2) is within-era for that reason.
- **Tags are tangled** (BUILD.md limitation 2): L1, L2, L3 are three views of overlapping setups, not three independent
  findings. "flow" = signed-volume share from 1-minute bars, not MarcoFlow. Tags were written from definitions before
  outcomes; the builder saw result notes for MF3, CWT14-failbrk-orl-p05-long, NS3, heat_fade_short (disclosed, no tag
  changed).
- **Survivor selection (KQ-30)** applies to both cuts; Graveyard-journal lots are data here, never "reasons to be
  excited".
- **Prior work built on, not repeated:** factory96_1220 a4_hier_bayes (taus 0.06 / 0.03, verdict prediction);
  fastval_1222 MECHPLATEAU (family and side flat, mechanism-within-family tau² ~ 0.017, no gain for verdict
  prediction); fable_review_1226 (market-adjusted R, between-setup true spread ~0.012 R); KQ-02 shared-day t (name
  the estimator in every bar; one number per day; 12-02 is a boundary; test on a giant-session world — all done above);
  KQ changepoint-decay (survivor selection). New here: group-level inference with day-based error bars, a forward
  test across the ARENA boundary, market-adjusted R as the primary score, day type and information source added.
- **Sources:** SOURCES.md (S1 zero prior mean; S2 forward calibration and the structural-break warning; S3 side is
  not a random effect; S5 REML over DerSimonian-Laird; S6 modified Hartung-Knapp; S7 boundary rule). 5 of the 7 were
  search-confirmed only, so every formula is re-derived in code, not copied.

---

## Addendum A (design review, before scoring) — 2026-12-31

Written by the design reviewer after reading PREREG.md, BUILD.md and SOURCES.md and BEFORE any real group outcome was
computed (configurations scored so far = 0). Findings and evidence: `PREREG_REVIEW.md`. The registered text above is
unchanged. This addendum only TIGHTENS or CLARIFIES; where it differs from the text above, **this addendum is the
binding version**. Numbers quoted here come from a simulation on SHUFFLED data only (labels permuted within side and
every session's sign flipped, so every true mean is 0; effects then planted): `code/review_null_sim.py`,
`data/review_null_sim.txt` (400 worlds for test (c), 1,000 for the bar).

### A1. Binding changes to bars (tightenings)
1. **(b) condition 1 — the bar is a t point, not a normal point.** Binding: |Day t| >= the two-sided t point on
   (FIT active sessions − 1) df at p = 0.00318 (the p of the normal 2.95 for N = 78). That is 3.14 at 40 sessions,
   3.22 at 30, 3.38 at 20, 3.55 at 15, 3.99 at 10. Never below 2.95. Reason: with 10-25 sessions a fixed 2.95 is far
   too easy; on shuffled data "some group clears the bare bar" drops from 14.8% of null worlds to 8.2%.
2. **(a) needs three placebos, not one.** "(a) cleared at a level" = p <= 0.0167 on ALL of:
   (i) the registered label permutation within side;
   (ii) **session sign-flip placebo**: real labels kept, every unit-session value of a FIT session multiplied by the
   same random ±1 (1,000 draws, seed 20261231), stage 1 and M1 refitted, p = (1 + count of flipped tau² >= real) ÷
   1,001. Reason: twin lots sit inside groups (FIT twin-lot share 50% long fail, 51% long CWT, 53% short MF, 65% long
   volume against 3% for Setup Generator) and groups trade different calendars (long flow 23 FIT sessions, long GEN 31,
   long revert 40), so shared days can look like a group effect that a label shuffle does not reproduce;
   (iii) **label permutation within side x is_gen** (same 1,000, same seed). Reason: Setup Generator share runs from
   0.07 to 1.00 across L1 groups and "market" / "GEN" are nearly the same units, so (i) alone cannot tell "mechanism"
   from "generated vs hand-built".
   All three p values are reported for both scores; only the primary score counts.
3. **e2 now gates every use of a (b) flag.** If e2 is not met (computed with the A1.1 bar), (b) flags are printed as
   "uncalibrated" and count toward neither PASS nor PROMISING. The PROMISING clause "PASS conditions hold except e2" is
   withdrawn.
4. **Sign hold needs a record.** A flagged group with fewer than 30 HOLDOUT lots or fewer than 5 HOLDOUT sessions is
   "sign hold not assessable" = not met. (Counts: long index has 18 HOLDOUT lots; short mom 96; long mom 198.) For
   PASS, at least one flagged L1 group must meet the sign hold AND at least half of all flagged L1 groups must meet it.
5. **PASS also needs the pooled prediction to beat the side grand mean as a point value** (c3: MSE(P_grand) −
   MSE(P_pool) > 0). Reason: M0 is zero-centred, so a common "everything is a little negative after costs" offset
   makes tau > 0 and can pass c2 with no group differing from another (shuffled worlds with a flat −0.05 R offset and
   no group differences: c2 met in 18%). If c1 and c2 hold but c3 does not, the grade is PROMISING and the text must
   say "common offset from zero, not a mechanism difference".
6. **PROMISING route "c1 met and MSE(P_zero) − MSE(P_pool) > 0 as a point value"** additionally needs that
   difference > 0 in >= 80% of the HOLDOUT bootstrap draws. Null rate of the route: 4% as registered, 0% with this
   (400 shuffled worlds); with real group spread tau 0.10 it is 29% and 26%.

### A2. Clarifications (binding wording of ambiguous terms)
- **"Raw mean" in (b) condition 2** = the group's FIT day-series mean on the PRIMARY score (unshrunk). **Condition 4**
  = the group's FIT day-series mean on the raw LR8 score. "Excludes 0" is strict: 2.5th percentile > 0 or 97.5th < 0;
  draws with tau² = 0 count as theta = 0. A valid draw = the group has at least 1 active unit and the fit converged.
- **tau² = 0** means the fitted tau (sd) < 0.0005 R. Then every theta of that level is 0, condition 2 fails for every
  group of that level and c2 fails, as registered. Shuffled-null worlds hit this boundary 28% of the time at L1, so it
  is an expected outcome, not a fault.
- **P_grand** = for each FIT session the equal-weighted mean of x(u,d) over ALL units of the side active that day
  (eligible or not), then the mean over FIT sessions.
- **Best day** is defined on the group day series y(g,d), not on lots; "without top 2" removes the two sessions with
  the largest y x sign(mean).
- **Eligibility lists are frozen from counts** (section 3: 39 FIT-eligible; 14 / 10 / 13 walk-forward-eligible). In
  (e) worlds eligibility is recomputed by the same count rule after the label permutation.
- **A / B tolerance.** The INFRA comparison is on the REGISTERED estimator: B also codes M0 / M1 by ML / REML
  independently; method-of-moments is S3 only. Two taus both below 0.005 R agree.
- **"Scored once" and order of work (binding).** (1) All FIT-side results — (a), (b), (e), FIT thetas and
  P_pool / P_grand / P_raw for every level — are written to a file and hashed BEFORE any HOLDOUT R is aggregated by
  any tag. (2) P7 is computed once by A and once by B from that frozen file. A re-run is allowed only for a documented
  code bug, and both values are reported. (3) S5 (which fits on HOLDOUT sessions), S6, S7, S10 and all secondary (c)
  rows run only after P7 is written down.
- **(d) sessions needed** is reported at z_alpha = 1.96 (registered) AND at the study bar z_alpha = 2.95; the 2.95
  figure is the headline (underestimate, do not overestimate). (d) is a statement about error bars of GROUP averages:
  it is never a per-setup verdict, never a reason to judge a setup before 15 active days and 30 trades, and group
  sessions are not "reps" for any setup (rule 26, rule 24).
- **Reading across the ARENA boundary.** FIT is the old rulebook, HOLDOUT the new one (−2R per-setup daily stop on
  closed R everywhere except the Graveyard, which cuts large negative unit-sessions; 1R = 0.125% of equity; ARENA-MAP
  moved 26 setups; 17-64% of the HOLDOUT lots of 13 of the 14 L1 groups are Graveyard-journal lots, which are NOT under
  the new rulebook).
  So a miss on (c) or on a sign hold reads "did not carry across the rule change", not "the mechanism has no edge";
  a hit is conservative. The S1 (Graveyard out) row of P7 is shown next to P7 for this reason.
- **Wording guard (rule 26).** Results are written as "group X's average differs / does not differ from zero by
  this much, with this error bar". No output may say or imply that a group or a day type should be traded, skipped,
  gated, benched, sized up or down, or retired; a "reliably negative" group is a measurement, not a filter proposal.
  (a2) reports only whether day type moves group results, never which day type favours which group as an action.

### A3. What the holdout can and cannot show (power, shuffled data, L1, 14 groups, 21 sessions)
| Planted truth (persists across both windows) | c1 met | c2 met | (c) = c1 AND c2 | c2 met, c1 not |
|---|---|---|---|---|
| nothing (null) | 44% | 2% | 0% | 2% |
| group sd 0.03 R | 38% | 11% | 1% | 10% |
| group sd 0.05 R | 36% | 26% | 3% | 23% |
| group sd 0.10 R | 32% | 68% | 16% | 52% |
| group sd 0.20 R | 29% | 99% | 28% | 71% |
| one group +0.10 R, rest 0 | 39% | 6% | 0% | 6% |
| every group −0.05 R, no differences | 36% | 18% | 2% | 16% |

- **The registered main test (c) almost cannot be passed**: c1 ("beats its own raw average") gets HARDER as the true
  group spread grows (the shrunk and raw numbers converge), while c2 ("beats zero") needs a large spread. Even at a
  group sd of 0.20 R — far above anything prior work found — (c) is met 28% of the time. An addendum may not loosen
  a bar, so (c) and the verdict rule stay as registered.
- **Binding reading rule:** a grade below PASS is NOT evidence that mechanism groups carry no edge. The report must
  print this table next to the verdict and must report **"c2 met, c1 not"** as a named descriptive outcome ("pooling
  beats zero; not distinguishable from the raw group average"); it lifts no grade. c2 alone is the informative half:
  2% false alarms, and it sees a group sd of 0.10 R about two times in three, 0.05 R one time in four.
- The sign hold and tests (a) / (b) have the FIT power stated in section 5(e) (a planted +0.05 R seen about 10% of the
  time at the bar, +0.10 R about 40%; slightly less with the A1.1 t point).

### A4. Configurations counted (update to section 8)
| # | Block | Count |
|---|---|---|
| section 8 as registered | | <= 68 |
| A-a | (a) session sign-flip placebo, 3 levels x 2 scores (primary required, raw reported) | 6 |
| A-b | (a) label permutation within side x is_gen, 3 levels x 2 scores | 6 |
| | **All configurations** | **<= 80** |

The group-bar N stays 78 (39 groups x 2 scores). Simulations so far, none on real outcomes and none counted as a scored
configuration: the PREREG synthetic null (1 design, 2 variants) and the review's shuffled-data simulation (1 design,
8 planted scenarios for (c), 1 bar comparison). The 80% draw share in A1.6 and the t point in A1.1 were chosen with
that shuffled-data simulation in view; no real group figure existed when they were set.
**Configurations scored on real R so far = 0.**

### A5. Final binding verdict rule (replaces section 6 items 2-3; items 1 and 4 unchanged)
- **PASS** if all: c1 AND c2 on the primary configuration; c3 point value > 0; e2 met; at least one L1 group clears
  (b) with the A1.1 bar; at least one flagged L1 group meets the sign hold (A1.4) and at least half of the flagged L1
  groups do.
- **PROMISING** if not PASS and any: (a) cleared at >= 1 level under all three placebos (A1.2); c1 met AND
  MSE(P_zero) − MSE(P_pool) > 0 as a point value AND > 0 in >= 80% of HOLDOUT draws; e2 met AND a group at any level
  clears (b) and meets the sign hold; c1 AND c2 met but c3 not ("common offset").
- **INFRA** and **FAIL** as registered. Whatever the grade: a measurement only, no action on setups, accounts, day
  types or sizing follows from this study.
