Educational only — not financial advice

# KQ-10 partial pooling — pre-registration design review (before scoring)

Run 2026-12-31-16 KQ, lane Q, area KQ-10. Reviewer stage, 2026-12-31. Read as a hostile reviewer: PREREG.md, BUILD.md,
SOURCES.md, `code/build.py` (day tags), `code/prereg_null_sim.py`, `mcf/report/c3score.py day_type`,
`mcf/analytics/madj.py sessions_needed`. **No real group outcome was computed or looked at; configurations scored on
real R so far = 0.** Research only, a measurement: nothing here proposes a setup, filter, switch, tilt or rule change.

Evidence used:
- **Counts only** (units, sessions, lots, twin-lot share, Graveyard share, Setup Generator share per group and
  window) from `data/setup_session.csv` + `data/setup_tags.csv`. Source: Live, 2026-10-06..12-31, Graveyard-journal
  lots included, both-side setups excluded.
- **A simulation on SHUFFLED data only**: `code/review_null_sim.py` -> `data/review_null_sim.txt` (seed 20261234).
  Each world permutes the L1 labels across units within side AND flips the sign of all unit-session values of a
  session together, so every true mean is 0 and no real group average exists in any world; effects are then planted.
  Primary score (market-adjusted R). 400 worlds x 8 planted scenarios for test (c) with a 1,000-draw holdout
  bootstrap; 1,000 worlds x 3 levels for the bar. (The two files are in the run folder but NOT in this commit, which
  is limited to PREREG.md and this file; the next committing stage should add them.)

Resolution of every finding is in PREREG.md "Addendum A (design review, before scoring)". The addendum only tightens
or clarifies; the registered text is unchanged.

## Verdict of the review
The design is sound on look-ahead, units and the ARENA split. It had **one structural weakness that an addendum cannot
repair** (finding 1: the main test (c) can almost never be passed), **three places where a null result could have been
graded PROMISING or a flag over-read** (findings 2-4, tightened), and a set of ambiguous terms (finding 9, fixed
wording). Binding changes: 6 tightenings (A1.1-A1.6), a new verdict text (A5), 12 added configurations (<= 80 total).

## Findings

### 1. SERIOUS — the main test (c) has almost no power; c1 and c2 pull in opposite directions
Shuffled data, L1, 14 groups, FIT 40 sessions -> HOLDOUT 21 sessions, planted effects that persist across both windows:

| Planted truth | fitted tau² = 0 | c1 met | c2 met | (c) = c1 AND c2 | c2 met, c1 not | PROMISING route "c1 + c2 point > 0" | same, >= 80% of draws > 0 | c3 point > 0 |
|---|---|---|---|---|---|---|---|---|
| nothing (null) | 28% | 44% | 2% | 0% | 2% | 4% | 0% | 66% |
| group sd 0.03 R | 7% | 38% | 11% | 1% | 10% | 10% | 4% | 72% |
| group sd 0.05 R | 1% | 36% | 26% | 3% | 23% | 20% | 9% | 84% |
| group sd 0.10 R | 0% | 32% | 68% | 16% | 52% | 29% | 26% | 96% |
| group sd 0.20 R | 0% | 29% | 99% | 28% | 71% | 29% | 28% | 100% |
| one group +0.10 R, rest 0 | 12% | 39% | 6% | 0% | 6% | 9% | 3% | 72% |
| every group −0.03 R, no differences | 14% | 40% | 8% | 1% | 8% | 8% | 3% | 52% |
| every group −0.05 R, no differences | 4% | 36% | 18% | 2% | 16% | 18% | 7% | 42% |

- The holdout is not too short for c2 at large effects (0.10 R group sd: seen 68%), but it is blind below 0.05 R
  (26%) and to a single +0.10 R group (6%).
- c1 ("pooled beats the raw group average, 5th percentile > 0") is met in only 29-44% of worlds whatever the truth,
  and LESS often as the true spread grows, because shrunk and raw predictions converge. So (c) = c1 AND c2 tops out
  near 28% even at a group sd of 0.20 R. Under the null it is met 0% (no false-pass risk).
- **Resolution:** a bar may not be loosened after registration, so (c) and PASS stay. Addendum A3 makes the power
  table part of the registration and adds a binding reading rule: a grade below PASS is not evidence of "no group
  edge"; "c2 met, c1 not" is reported as a named descriptive outcome that lifts no grade. **Next stage must know:
  PASS is effectively out of reach; the informative results are c2, the three-placebo (a) and the group error bars.**

### 2. SERIOUS — the bare Day-t bar 2.95 is too easy for groups with few sessions
Eligible groups have 10-40 FIT sessions; 2.95 is a normal point. Shuffled data, 3 levels, 1,000 worlds: nominal false
alarms 5.0% (fine), but **some group clears |Day t| >= 2.95 in 14.8% of null worlds** (the PREREG's synthetic figure
was also 14.8%). With the t point at the same two-sided p (0.00318) on sessions − 1 df: **8.2%**.
**Resolution (A1.1, binding):** condition 1 uses the t point (3.14 at 40 sessions ... 3.99 at 10).

### 3. SERIOUS — test (a)'s label shuffle does not reproduce shared days, twin lots or the generated / hand-built split
- Twin lots are concentrated INSIDE groups (FIT twin-lot share: long fail 50%, long CWT 51%, short MF 53%, long
  "volume" 65%, long "gap" source 58%; Setup Generator 3%). Units of such a group partly hold the same trade.
- Groups trade different calendars (FIT sessions: long flow 23, long gap 25, long other 29, long GEN 31, long revert
  40; short mom 16), so a day shock shared by a group's units looks like a group effect in stage 2.
- Setup Generator share differs sharply by group (L1: 0.07 short gap ... 1.00 long flow; L2 "market" 0.84-0.92; L3 GEN
  is its own group). A label shuffle within side cannot tell "mechanism" from "generated vs hand-built".
- The size of the resulting bias was NOT simulated (nested REML fits were out of budget); the argument is structural.
**Resolution (A1.2, binding):** "(a) cleared" needs p <= 0.0167 under three placebos: the registered label shuffle,
a whole-session sign flip with real labels kept, and a label shuffle within side x is_gen. +12 configurations.

### 4. MEDIUM — a null or common-offset world could be graded PROMISING / PASS
- The route "c1 met and c2 difference > 0 as a point value" fires in 4% of null worlds and 18% of worlds where every
  group is −0.05 R with no differences. **A1.6:** also needs the difference > 0 in >= 80% of holdout draws (null 0%).
- M0 is zero-centred, so a common after-cost offset makes tau > 0 and can pass c2 (18% at −0.05 R) with no mechanism
  difference. **A1.5:** PASS also needs c3 (beats the side grand mean) > 0 as a point value; otherwise PROMISING,
  worded "common offset". (c3 alone is weak: positive in 66% of null worlds, so it is a label, not proof.)
- "PASS conditions hold except e2" gave PROMISING to flags the calibration had just rejected. **A1.3:** withdrawn;
  if e2 fails, (b) flags are "uncalibrated" and count for nothing.

### 5. MEDIUM — sign hold on groups with almost no holdout record
HOLDOUT lots by walk-forward-eligible group (counts): long index 18 lots / 8 sessions; short mom 96 / 13; long LD 25;
short ST 38; long mom 198. A same-sign check on 18 lots means
nothing. **A1.4:** fewer than 30 HOLDOUT lots or 5 sessions = "not assessable" = not met; for PASS at least half of
the flagged L1 groups must hold, not just one.

### 6. PASS (checked) — look-ahead
- **Day type is known at 09:50.** `build.py` hands the whole session to `c3score.day_type`, but the function uses
  only the 09:30 open, the prior session's close and the close of the 09:49 bar; default bands set 2026-11-18. All
  61 sessions have a 09:30 bar and 20 bars before 09:50. Entries before 09:50: 0. Day type is not a model level and
  gets no cell verdict (FIT has 7 up and 7 down sessions) — correct.
- **Tags come from definitions**, not outcomes (id tokens, config keys, module source). Three soft spots, all
  disclosed, none changed: side read from journal lot side for 12 setups (a definition fact); the builder saw
  retirement notes for 4 setups; -WB / -FD copies exist BECAUSE of earlier results (survivor selection, KQ-30) —
  collapsed into their parent's unit, which limits but does not remove it.
- **Market-adjusted R** subtracts SPY's move over the lot's own holding minutes with a beta fitted on prior sessions
  only. That is an outcome adjustment, not a forecast input: no look-ahead.
- Eligibility uses activity counts only. Walk-forward eligibility uses HOLDOUT activity counts (not R): acceptable.

### 7. PASS with notes — units, copies, twin lots
- No copy group mixes side, generated / hand-built or family group (checked: 0 / 0 / 0), so "parent's tags" only
  decides mech (7 groups) and info_source (2), as registered. Identical signals across accounts are counted once.
- Twin lots across DIFFERENT units remain (13,351 lots). Every bar uses the day series or a whole-session resample,
  which is the right protection; stage 2's independence assumption still makes omega too small and theta too
  confident for high-twin groups. Covered for (a) by A1.2; for (b) by condition 1 + e2; disclosed for (c).
- Group membership turns over at the boundary (long GEN 58 FIT units, 80 HOLDOUT, 44 in both; long mom 10 / 8 / 4).
  S6 (units in both windows) is the registered check; it runs after P7 (A2 order of work).

### 8. PASS with a reading rule — the ARENA 12-02 boundary
The split at the boundary is right and nothing is fitted across it. But FIT and HOLDOUT differ by rulebook (−2R
per-setup daily stop on closed R now in every non-Graveyard account, 1R = 0.125% of equity, ARENA-MAP moved 26 setups,
HALT-SCALE 12-03, account moves 12-15 / 12-17), and 17-64% of the HOLDOUT lots of 13 of the 14 L1 groups are
Graveyard-journal lots that are not under the new rulebook at all. **A2:** a miss reads "did not carry across the rule
change", never "no mechanism edge"; P7's Graveyard-out row (S1) is printed beside it. Also in FIT: LR8 basis from 11-12
(one basis used throughout), BRAKE-BURST 11-23, the 11-25 session (S4). HOLDOUT has a half-day (12-24), two short bar
packs (12-02, 12-15) and 12-31 without a stock pack (betas from prior sessions).

### 9. Ambiguous terms that could be re-argued — fixed wording (A2)
"Raw mean" in (b) 2 and 4; strict exclusion of 0 and what a valid draw is; tau² = 0 threshold (tau < 0.0005 R) and
its consequences (shuffled-null worlds hit the boundary 28% of the time at L1, so "complete pooling to zero" is an
expected outcome); P_grand; best day defined on the day series; eligibility lists frozen; the A / B tolerance compared
on the registered estimator (method of moments and REML legitimately differ near zero, which would have produced a
false INFRA or an argument); and what "scored once" means with two analysts and holdout-touching sensitivities
(FIT results frozen and hashed first; P7 once each; S5 / S6 / S7 / S10 only after P7).

### 10. Crossed levels and cell counts — PASS
L1, L2, L3 are fitted separately within side; no crossed cell is estimated; day type is outside the model. Counts
re-derived: 39 FIT-eligible (14 + 12 + 13); walk-forward 14 / 10 / 13 — match. The three levels are overlapping views
of the same units (flow mech ⊂ flow source; market ≈ GEN), so three "passes" are not three findings; the 0.05 ÷ 3 split
in (a) is conservative and PASS depends on L1 only.

### 11. Configuration counts — completed
Registered <= 68; + 12 (finding 3) = **<= 80**. Group-bar N stays 78. Not counted as scored configurations (no real
outcome): PREREG synthetic null (2 variants), this review's shuffled simulation (8 scenarios + 1 bar comparison).
Two thresholds (the t point, the 80% draw share) were set with the shuffled simulation in view — stated in A4.

### 12. Rule-26 guardrail check
Nothing in the PREREG proposes an action, but three outputs invite one: "reliably negative mechanism" (reads like a
filter), "day type moves group results" (reads like a switch) and "sessions needed, group ÷ single unit" (reads like
an early verdict / group sessions as reps). **A2 wording guard:** results are stated only as averages with error
bars; no trade / skip / gate / bench / size / retire language; (d) is never a per-setup verdict and never shortens
15 active days and 30 trades. (d) is also reported at the study bar (z 2.95), which is the headline.

### 13. Not fixable here, disclosed
- The holdout is a first group-level scoring, not a blind one (December setup-level figures were seen by earlier
  studies and the dashboard) — already disclosed in section 3.
- Power on FIT is low (planted +0.05 R seen about 10% of the time at the bar, +0.10 R about 40%, synthetic figures
  from the PREREG; a little lower with the t point). "No group clears" will not prove there is no group edge.
- Survivor selection (KQ-30) biases FIT group means upward in both cuts.
