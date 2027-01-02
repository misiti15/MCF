Educational only — not financial advice

# KQ-10 Partial pooling of edge by mechanism — NOTES (scored once, 2027-01-02, WK-05 weekend resume)

**Verdict: PROMISING by the letter, through one clause only, and it names no edge.** The clause: test (e) is
calibrated and groups that were reliably NEGATIVE before ARENA stayed negative after it (9 of 14 flagged groups kept
their sign and at least half their size; 4 did not, 1 has no December record). Everything that would show a MECHANISM effect failed: on market-adjusted R
the groups do not differ from each other (test a), the shrunk group numbers do not forecast December better than
zero or than a group's own raw average by the bar (test c), and the plain side average forecasts better than either.
**Registered reading (A1.5 / A3): a common offset from zero, not a mechanism difference.** A measurement only: no
action on any setup, account, day type or size follows (rule 26).

Source: **Live** closed paper lots, R after LR8 costs (one basis for the whole window), 49,056 lots, 253 copy
groups, 61 sessions 2026-10-06..12-31; Graveyard-journal lots IN (16,463; they are data here, not a result).
PRIMARY score = market-adjusted R (lot R minus side x point-in-time beta x SPY move); raw LR8 R beside it. Numbers
are equal-weighted over units per day (a group's day = the mean of its setups' per-lot averages), so they are NOT
account R and not a per-lot average. FIT = 10-06..12-01 (40 sessions, before ARENA); HOLDOUT = 12-02..12-31 (21
sessions, ARENA rulebook), scored once after `FIT_FROZEN.md` was pushed (commit d20e5f02d).
**Rule changes inside the window:** LR8 cost basis 11-12 (applied to all sessions); burst brake 11-23; ARENA 12-02
(1R = 0.125% equity, −2R per-setup daily stop, 400 slots: the FIT / HOLDOUT boundary); HALT-SCALE 12-03; account
moves 12-15 / 12-17. 11-25 (2,778 lots) is inside FIT. A miss across the boundary reads "did not carry across the
rule change", not "no edge".

## 1. The five tests, failures first

| test | result | bar | met |
|---|---|---|---|
| (a) groups differ from each other within a side (M1 tau, FIT, market-adjusted) | L1 mechanism 0.009 R (p 0.40 / 0.54 / 0.41 on label, sign-flip, label-within-generated placebos); L2 information source 0 (p 1.0 x 3); L3 family group 0.041 R (p 0.067 / 0.138 / 0.012) | p <= 0.0167 on all three placebos | **no, at no level** |
| (c) main test, L1, 14 groups: shrunk FIT number forecasts the HOLDOUT group mean | weighted MSE: pooled 0.0074, raw average 0.0089, zero 0.0139, side average 0.0051 | c1 pooled beats raw with 5th percentile > 0; c2 pooled beats zero the same way | **no**: c1 +0.0016 (5th pct −0.0050); c2 +0.0065 (5th pct −0.0022, positive in 88.8% of draws) |
| c3 pooled vs the side average (no bar) | −0.0023: the side average is better (pooled ahead in 17% of draws) | PASS needs > 0 | no |
| (b) groups that differ from zero (FIT; A1.1 t-point bar about 3.14-3.55; bootstrap interval; w/o best day, w/o top 2, best-day share < 50%; raw sign) | L1 3 of 14, L2 7 of 12, L3 4 of 13: **all negative** | — | 14 flags |
| sign hold of the flags on the HOLDOUT | L1 1 of 3 (short fail); L2 4 of 7 (1 not assessable: long gap has no December record); L3 4 of 4 | PASS needs >= half of L1 flags | L1 no (1 of 3) |
| (e) calibration, 500 shuffled worlds x 3 | nominal false alarms 4.8% (no plant); some group passes the full rule (b) in 1.6% of no-plant worlds | e1 2-8%; e2 <= 10% | **yes, both** |

- Not the named outcome "c2 met, c1 not" either: c2 is not met.
- Calibration slope of the pooled number 0.68 (FIT overshoots, as the structural-break warning said); rank
  correlation of the 14 pooled numbers with the HOLDOUT means −0.24 (the ORDER of groups did not carry at all);
  14 of 14 HOLDOUT means sit inside the FIT interval widened by the holdout error.
- Verdict rule A5, applied literally: INFRA no (14 walk-forward groups, e1 met, panel hash matches); PASS no;
  PROMISING yes by "e2 met AND a group at any level clears (b) and meets the sign hold"; the other three PROMISING
  routes are not met.

## 2. What the holdout could and could not show (A3 table, shuffled data; binding to print)

| planted truth | c1 met | c2 met | (c) met | c2 met, c1 not |
|---|---|---|---|---|
| nothing | 44% | 2% | 0% | 2% |
| group sd 0.05 R | 36% | 26% | 3% | 23% |
| group sd 0.10 R | 32% | 68% | 16% | 52% |
| group sd 0.20 R | 29% | 99% | 28% | 71% |
| every group −0.05 R, no differences | 36% | 18% | 2% | 16% |

A grade below PASS is NOT evidence that mechanism groups carry no edge: the main test could hardly be passed. What
the data do say: the spread BETWEEN groups after the market is taken out is at most about 0.01-0.04 R (tau), against
a level of about −0.13 R for everything before ARENA. Power check on FIT (test e): a planted +0.05 R group is seen
14.6% of the time at the nominal test and 0.4% by the full rule; +0.10 R 41.8% and 7.0%.

## 3. Group table, L1 = side x mechanism (market-adjusted R; equal-weighted units per day)

| group | units | FIT lots | FIT sessions | FIT mean | Day t | w/o best day | w/o top 2 | best-day share | shrunk | 95% interval | raw LR8 mean | flag | HOLDOUT mean (sessions, lots) | sign hold |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| long fail | 21 | 10,912 | 36 | −0.136 | −5.94 | −0.127 | −0.117 | 9% | −0.133 | −0.150..−0.063 | −0.180 | yes | −0.046 (21, 2,547) | no (kept sign, under half the size) |
| short flow | 16 | 4,254 | 38 | −0.188 | −5.30 | −0.175 | −0.163 | 9% | −0.155 | −0.232..−0.091 | −0.120 | yes | −0.076 (21, 1,878) | no (kept sign, under half the size) |
| short fail | 16 | 3,451 | 37 | −0.186 | −4.58 | −0.172 | −0.161 | 10% | −0.167 | −0.232..−0.066 | −0.161 | yes | −0.148 (19, 443) | yes |
| long mom | 10 | 1,981 | 35 | −0.149 | −3.48 | −0.134 | −0.122 | 13% | −0.108 | −0.181..+0.003 | −0.235 | no | +0.004 (17, 198) | — |
| long gap | 7 | 980 | 25 | −0.241 | −3.05 | −0.198 | −0.164 | 21% | −0.156 | −0.238..−0.069 | −0.266 | no | −0.066 (21, 553) | — |
| long revert | 35 | 2,298 | 40 | −0.109 | −3.04 | −0.095 | −0.080 | 15% | −0.076 | −0.136..−0.010 | −0.080 | no | −0.163 (21, 1,212) | — |
| short revert | 23 | 3,971 | 40 | −0.124 | −3.00 | −0.110 | −0.097 | 14% | −0.122 | −0.187..−0.042 | −0.089 | no | −0.116 (21, 1,048) | — |
| short gap | 15 | 4,435 | 37 | −0.133 | −2.35 | −0.115 | −0.097 | 16% | −0.152 | −0.229..−0.067 | −0.091 | no | −0.137 (21, 1,749) | — |
| long flow | 6 | 512 | 23 | −0.204 | −2.23 | −0.158 | −0.112 | 26% | −0.138 | −0.197..−0.037 | −0.253 | no | −0.148 (21, 480) | — |
| long vwap | 14 | 1,345 | 35 | −0.105 | −1.80 | −0.082 | −0.063 | 24% | −0.116 | −0.212..−0.042 | −0.122 | no | −0.022 (20, 548) | — |
| short vwap | 9 | 539 | 36 | −0.097 | −1.21 | −0.070 | −0.050 | 29% | −0.098 | −0.244..+0.069 | −0.041 | no | −0.133 (18, 250) | — |
| short other | 7 | 333 | 24 | −0.081 | −0.69 | −0.034 | 0.015 | 1 day (59%) | −0.039 | −0.146..+0.071 | −0.071 | no | −0.126 (20, 424) | — |
| long other | 16 | 1,453 | 29 | −0.018 | −0.16 | 0.028 | 0.057 | 1 day (251%) | −0.070 | −0.167..+0.022 | −0.042 | no | −0.190 (21, 868) | — |
| short mom | 4 | 298 | 16 | −0.041 | −0.15 | 0.039 | 0.118 | 1 day (189%) | −0.256 | −0.448..−0.012 | 0.057 | no | −0.056 (13, 96) | — |

13 of 14 HOLDOUT means are negative (session-weighted mean −0.104 R). With the Graveyard-journal lots OUT (S1) the
HOLDOUT means are closer to zero: session-weighted mean −0.059 R, 10 of 14 negative (long gap +0.011, long mom
+0.027, long vwap +0.034, short vwap +0.026), and there the pooled number no longer beats zero (c2 −0.0012).

Flags at the other levels (all negative; FIT mean / Day t / w/o best day / w/o top 2 / best-day share; HOLDOUT mean):
L2 long level −0.136 / −5.61 / −0.128 / −0.121 / 8% (−0.140, held); long market −0.156 / −3.44 / −0.126 / −0.109 /
22% (−0.084, held); short level −0.140 / −3.15 / −0.126 / −0.111 / 12% (−0.078, held); short price −0.168 / −3.18 /
−0.144 / −0.131 / 16% (−0.169, held); short flow −0.170 / −4.86 / −0.157 / −0.144 / 10% (−0.070, not held); long
volume −0.159 / −3.64 / −0.144 / −0.128 / 12% (+0.047, not held); long gap −0.153 / −4.24 / −0.138 / −0.121 / 13%
(no December record). L3 long CWT −0.159 / −5.14 / −0.141 / −0.133 / 14% (−0.097, held); long GEN −0.167 / −3.72 /
−0.136 / −0.120 / 21% (−0.093, held); short MF −0.248 / −5.20 / −0.234 / −0.221 / 8% (−0.207, held); short RW −0.123
/ −3.29 / −0.110 / −0.100 / 13% (−0.136, held). On the raw score the flags are fewer (L1 long fail; L2 long gap,
long level, long market; L3 long CWT, long GEN).

## 4. Raw score, secondary levels, sensitivities (none can lift the grade)

- **Raw LR8 R shows group differences that the market adjustment removes.** M1 tau on raw R: L1 0.034 R (p 0.14),
  L2 0.136 R (p 0.001 on all three placebos), L3 0.137 R (p 0.001-0.002). On market-adjusted R: 0.009 / 0 / 0.041,
  none cleared. So most of what looks like "information source" or "family" spread in raw R was shared market
  exposure over these 40 sessions. In the ARENA era (S7, descriptive) M1 tau is 0 at all three levels on the primary
  score and 0.010 / 0.020 / 0 on raw.
- (c) at L2 / L3, primary score: not met (c2 positive in 94% / 95% of draws, 5th percentile −0.0002 at both). Raw
  score: c2 met at L1 and L3, c1 nowhere; c3 negative or zero everywhere.
- S1 Graveyard-journal lots out: (a) not cleared (tau 0 / 0 / 0.044); P7 c1 +0.0060 (5th pct −0.0007), c2 −0.0012.
- S4 FIT without 11-25: same picture (tau 0 / 0 / 0.038; c1 +0.0019, c2 +0.0070, neither met).
- S5 split inside ARENA (11 / 10 sessions, too few for a verdict): c1 met, c2 not, side average better.
- S6 units present in both windows (150 units): c1 AND c2 met (+0.0065, +0.0097; 5th pct +0.0018, +0.0037), c3 still
  negative: the same setups stayed about as negative as before; again a level, not a group difference.
- S8 penalised tau where tau = 0 (L2): 0.020 R. S10 beta-1 adjustment: c1 +0.0018, c2 +0.0062, neither met.
- (a2) day type, whole window, descriptive: does not move group results (mean F 0.99, p 0.44 at L1; 0.86, p 0.67 at
  L2; raw 0.91 / 0.80, p 0.50 / 0.68). A measurement only; no day-type reading of any group is made.

## 5. Sessions needed (test d; error bars of GROUP averages, never a per-setup verdict or reps)

Sessions until a true +0.05 R is seen with 80% power, whole-window sd of the group day series, market-adjusted:

| group (L1) | at z 1.96 | at the study bar z 2.95 (headline) | median single unit at z 2.95 (units with 10+ sessions) |
|---|---|---|---|
| long fail | 91 | 165 | 1,542 (18 units) |
| long revert | 133 | 243 | 2,437 (24) |
| short flow | 185 | 338 | 1,758 (15) |
| short revert | 199 | 365 | 4,846 (18) |
| short gap | 307 | 562 | 3,329 (12) |
| short fail | 346 | 634 | 3,181 (13) |
| long vwap | 351 | 643 | 6,230 (11) |
| long gap | 624 | 1,143 | 2,988 (6) |
| long flow | 635 | 1,162 | 1,980 (4) |
| long mom | 681 | 1,246 | 3,031 (6) |
| long other | 892 | 1,634 | 3,323 (8) |
| short vwap | 986 | 1,806 | 7,937 (7) |
| short other | 1,004 | 1,838 | 8,833 (6) |
| short mom | 5,218 | 9,557 | 27,887 (1) |

Median over the 14 groups: 893 sessions for a group against 3,252 for its median single setup (a group needs about
a fifth of the sessions). Only the four broadest groups get under a trading year at z 1.96. KQ-09 put a single setup
at 465-708 sessions; this panel's equal-weighted unit series are noisier than that. +0.10 R needs a quarter of
these figures, +0.02 R about six times as many (full table in `results/holdout.json`, L2 / L3 included).

## 6. Configurations, deviations

- **Scored: 61 of the <= 80 registered.** Primary 7 (P1-P7); raw 7; secondary (c) 4; day type 4; calibration 3; S1
  7; S4 7; S5 1; S6 1; S7 6; S8 1; S10 1; extra placebos 12. **Not run: S2 (prior mean −0.10, 4), S3 (method of
  moments, 7), S9 (one-stage fit, 3).** Post hoc: 0. HOLDOUT scored once (`code/holdout.py` refuses a second run).
- **One scorer, not three analysts and two skeptics** (the swarm run ended with 0 configurations scored). In place
  of analyst B: the closed-form likelihoods were checked against a dense-covariance likelihood (max difference
  3e-13 over 15 points x 2 models). No independent skeptic pass was made, so treat the grade as unreviewed; the
  registered rule "unresolved skeptic findings lower the grade one step" would make it FAIL, and on substance
  (no group difference, no forecast gain) FAIL is the fair plain-English reading.
- Bootstrap and placebo refits use 3 optimiser starts (5 for point fits); (e) uses 400 bootstrap draws (registered).
- FIT lots entered 12-01 and closed 12-02 were not dropped (the panel is setup x session).
- The HOLDOUT was not untouched (PREREG section 3 disclosure stands).

## 7. What is kept

- Use market-adjusted R when comparing groups: raw-R group spread (0.14 R) was market exposure.
- Group labels (mechanism, information source, family) add nothing beyond side for forecasting the next block:
  agrees with A4 / MECHPLATEAU for verdict prediction.
- A group average reaches an error bar about 5x sooner than a single setup, but still takes 90-350 sessions for
  +0.05 R in the broadest groups. Group sessions are not reps for any setup (rules 24, 26).
- No PROPOSALS.md: nothing to propose.

Files: `PREREG.md` (+ Addendum A), `FIT_FROZEN.md`, `code/kq10_lib.py`, `code/fit.py`, `code/calib.py`,
`code/holdout.py`, `results/fit_frozen.json`, `results/calib_e.json`, `results/holdout.json`.
