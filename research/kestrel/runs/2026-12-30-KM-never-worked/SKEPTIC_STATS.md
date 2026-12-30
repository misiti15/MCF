Educational only — not financial advice

# KM-02 skeptic: statistics and value (2026-12-30)

**Verdict: the scorer's FAIL (mechanical) HOLDS.** Every number I re-computed matches analyst A's. Never-worked
lots are rankable at entry, the full model adds nothing over the stop / target / cost columns alone, and the flag
does not reach R. Three parts of the scorer's reading are weaker than written, and one sentence is wrong:

1. **The 0.598 overstates the foresight.** 1,012 lots (2.9%) have a target closer than 0.15R, so they cannot reach
   0.15R before the target closes them. 74% of them are labelled "never worked" and 57% of those are winners.
   Without them M1 is 0.570 (post-hoc read).
2. **Leg 3 (M1 beats the setup's prior rate) passes its own registered two-test family (Holm p 0.0017) but not a
   Holm over all 120 registered cells that carry a t (adjusted p 0.14).** It is the only "pass" that depends on
   which family is used.
3. **"No value" is a tight null for the pooled window, not for the current rulebook.** The R gap changes sign at
   ARENA (+0.078R before, −0.050R from 2026-12-02). With 17 sessions the later half cannot rule out the −0.10R bar.
4. **Wrong sentence:** "the score mostly reads tight-stop geometry, and the flagged lots that did work paid large
   R multiples". The flagged lots have WIDE stops and SHORT targets (median stop 2.30% against 1.27%; median target
   0.18R against 0.78R). Their never-worked lots lose little (−0.33R against −0.87R); 1.6% of them make more than
   1R against 8.2% of the rest.

Source for every number: **Live** lots (paper fills), R after LR8 costs, out of sample, walk-forward by session
date, 36 sessions 2026-11-04..2026-12-24, 34,656 scored lots (34,811 OOS lots, 155 without `mfe_r`).
Rule-change context: ARENA from session 2026-12-02 is inside the window (19 sessions before, 17 from); LR8 basis on
every row. Nothing after 2026-12-24 was loaded; the locked block was not read; no Alpaca request was made.
Report only: nothing here is a filter, gate or skip rule (guardrail STOP2, rule 26).

## 1. Primary statistic, re-computed

| statistic (per-session AUC against `nw_j`) | value | day t | session bootstrap 95% | w/o best 1 / 2 sessions | fold t (8 folds / 7 blocks) |
|---|---|---|---|---|---|
| M1 `p_nw` | 0.598 | 8.73 | 0.576..0.619 | 0.595 / 0.592 | 8.78 / 8.39 |
| M2 `p_geo` | 0.600 | 10.67 | 0.582..0.618 | 0.598 / 0.596 | 12.40 / 12.18 |
| M3 `p_known` | 0.599 | 9.06 | 0.577..0.619 | 0.596 / 0.594 | 12.11 / 10.80 |
| B1 setup's prior rate | 0.554 | 4.70 | 0.531..0.576 | 0.550 / 0.547 | 4.58 / 4.18 |
| **leg 2: M1 − M2** | **−0.002** | **−0.31** | −0.017..+0.013 | −0.006 / −0.009 | +0.10 / −0.36 |
| **leg 3: M1 − B1** | **+0.044** | **3.39** | +0.019..+0.069 | +0.038 / +0.033 | 4.20 / 3.93 |
| M1 − M3 | −0.001 | −0.12 | −0.017..+0.013 | −0.003 / −0.004 | +0.31 / −0.18 |

- 32 of 36 sessions have M1 above 0.5; lag-1 autocorrelation of the session AUC is 0.00, so the day t is not
  inflated by runs of similar sessions. Fold means of M1: 0.551, 0.588, 0.645, 0.577, 0.625, 0.595, 0.596, 0.644.
- Lot-weighted instead of session-weighted: M1 0.589, M2 0.597, M1 − M2 −0.008. Pooled AUC: M1 0.579, M2 0.589.
  Geometry alone is at least as good on every weighting.
- **Symbol-day clustering changes nothing.** Two-stage bootstrap (sessions, then symbol-days inside each session,
  2,000 draws): M1 0.574..0.622 (se 0.0119 against 0.0112 from sessions alone); M1 − M2 −0.018..+0.015; M1 − B1
  +0.018..+0.071. Slope t of the label on the score: 22.8 by lot, 19.2 by symbol-day, 5.5 by session, 5.7 by fold.
  First lot per symbol-day only (17,716 lots): M1 0.615 (t 10.15), M1 − M2 +0.005 (t 0.58), M1 − B1 +0.055 (t 3.62).
- The session (or fold) is the right error unit; lot-level and symbol-day t values overstate by about 4×.

### The shuffled-label null
| null | mean AUC | sd over refits | range | refits with day t ≥ 2.0 |
|---|---|---|---|---|
| N1 registered: labels shuffled inside each training session (30 refits) | 0.517 | 0.013 | 0.487..0.540 | 13 of 30 (t from −1.30 to +3.98, mean +1.75) |
| post-hoc: labels shuffled over the whole training window (10 refits) | 0.500 | 0.011 | 0.487..0.514 | 0 of 10 (t from −1.96 to +1.65, mean −0.05) |
| labels shuffled inside each OOS session, M1's own score (500 draws) | 0.500 | 0.0045 | max 0.511 | n/a |

- **N1 is not centred on 0.5, and the cause is session mix, not a leak.** Shuffling inside a session keeps that
  session's never-worked rate, and sessions differ in lot mix, so the null still learns which kinds of lots fill
  high-rate sessions. The average of the 30 null scores ranks the label at 0.538 (day t 3.16) and correlates +0.14
  with `p_geo` inside a session (day t 7.0). Shuffling over the whole training window removes it: 0.500.
  My re-fit of N1 seed 0 matches the analyst's column to the last digit (max difference 0.0), so the pipelines agree.
- The spread of the null (0.011..0.013) is the same size as the session standard error behind the claimed t
  (0.0112). The claimed t is honest: M1 is 6.3 null sd above N1 and 9.0 above the empty null; M1 minus the
  per-session N1 mean is +0.081 (day t 7.40).
- For later runs (KM-13): N1 as registered is a "session-mix" null. A leak / noise null needs the whole-window
  shuffle.

## 2. Multiple testing

`v2_results.json` holds **120 registered cells with a t** (PREREG sections 4, 7, 8, 9) and the write-up cites
**20 more that PREREG does not list**. 53 of the 120 have |t| ≥ 2; **36 survive Holm at 0.05 across all 120**.

| claim the scorer reports as significant | t | raw two-sided p | Holm, registered family | survives |
|---|---|---|---|---|
| leg 1: M1 AUC > 0.5 | 8.73 | 3e-10 | 3e-8 (all 120) | yes |
| M2, M3, M4, B1 AUC > 0.5 | 10.67, 9.06, 4.11, 4.70 | ≤ 0.0002 | ≤ 0.020 | yes |
| M5, M6 on their own labels | 6.17, 20.02 | ≤ 5e-7 | ≤ 5e-5 | yes |
| Brier skill per session; top-decile lift | 4.19; 11.37 | ≤ 0.0002 | ≤ 0.016 | yes |
| `stop_cost_r` missingness carries label information | −4.32 | 0.0001 | 0.011 | yes |
| **leg 3: M1 − B1** | 3.39 | 0.0017 | **0.0017 in its registered 2-test family; 0.14 across all 120** | in its own family only |
| label check: M1 − B1 on `nw_bar` | 2.03 | 0.050 | 1.0 | no |
| B1's bridge V2 gap +0.063R | 2.06 | 0.047 | 1.0 | no |
| before ARENA: V1 gap +0.078R, V2 gap +0.068R | 2.62, 2.27 | 0.017, 0.036 | 1.0 | no |
| longs M1 − M2 +0.019; shorts −0.020 | 1.94, −1.90 | 0.060, 0.066 | 1.0 | no |

Cells with a t that PREREG sections 6-9 do not list (20; 8 with |t| ≥ 2). They are by-products of the bridge
function or comparison rows asked for by the lane brief, so "post-hoc cells: 0" in ANALYST_A.md should read
"20 unregistered descriptive cells":

| unregistered cell | value | t |
|---|---|---|
| M1 − v0 `r_hat` (paired AUC) | +0.116 | 7.14 |
| M1 − M4 (paired AUC; M4 is registered, the paired test is not) | +0.040 | 6.52 |
| M1 − v1 `mhat60` (paired AUC) | +0.079 | 5.67 |
| bridge V2b, M2 `p_geo` | −0.044R | −2.63 |
| rank correlation with R, B1 | +0.048 | 2.52 |
| rank correlation with R, M4 | +0.058 | 2.50 |
| bridge V2b, M3 `p_known` | −0.056R | −2.42 |
| **rank correlation of `p_nw` with R** | **+0.052** | **2.31** |

Also unregistered: the count "13 of 30 null refits reach t ≥ 2", the avg R column of the pooled reliability
table, M3 − M2, the paired V2 gaps M1 − M2 and M1 − B1, and the v0 / v1 bridge rows. None of these decides
anything. The two V2b cells (−2.63, −2.42) would not survive any correction and their V1 / V2 partners are near 0.

## 3. Is the lift only "bad setups have more never-worked lots"? No.

Only 3.3% of the within-session (never-worked, other) pairs are two lots of the same setup, so the headline AUC is
almost all between setups. Scoring ONLY the same-setup, same-session pairs (254,128 pairs, 36 sessions):

| score | AUC inside setups | day t | session bootstrap 95% | w/o best 1 / 2 | AUC between setups only (cell mean as the score) |
|---|---|---|---|---|---|
| M1 `p_nw` | 0.590 | 8.45 | 0.570..0.612 | 0.586 / 0.581 | 0.566 (t 5.02) |
| M2 `p_geo` | 0.583 | 9.69 | 0.567..0.600 | 0.579 / 0.576 | 0.574 (t 6.05) |
| M3 `p_known` | 0.594 | 9.29 | 0.575..0.614 | 0.589 / 0.584 | n/a |
| M4 `p_nogeo` | 0.543 | 3.31 | 0.518..0.569 | 0.538 / 0.534 | n/a |
| B1 setup's prior rate | 0.434 | −6.98 | 0.416..0.452 | n/a | n/a |

- M1 ranks lots inside a setup as well as across setups (0.590), so the lift is not a setup-identity effect.
  Geometry alone does the same (0.583). **Inside setups M1 − M2 is +0.007 (day t 0.70)**; setup-demeaned
  correlation of score rank and label: M1 +0.102, M2 +0.094, difference +0.009 (t 0.86). Inside families:
  M1 0.585, M2 0.590, M1 − M2 −0.006 (t −0.53). Same verdict at every level.
- B1 is BELOW 0.5 inside a setup (0.434, t −7.0). That is arithmetic: after a never-worked lot the setup's
  running rate goes up for its later lots, so within a setup-day the rate is highest after the bad lots, not on
  them. It does not weaken leg 3 (which is across setups), but B1 should not be used as an inside-setup score.
- Compared with the setup's prior rate per session: M1 − B1 +0.044 (t 3.39), 27 of 36 sessions positive; M2 − B1
  +0.046 (t 4.51). Geometry alone already beats the setup's rate; the rest of the model adds nothing to that.

## 4. Value honesty: a higher P(never-worked) does NOT mean a lower R

Average LR8 R by decile of `p_nw` inside each session (best-day share is n/a everywhere: every total is negative):

| decile (1 = lowest `p_nw`) | lots | never-worked rate | avg R | w/o best day | w/o top 2 days | day t | avg R of its never-worked lots | median stop % |
|---|---|---|---|---|---|---|---|---|
| 1 | 3,484 | 18.7% | −0.230 | −0.255 | −0.287 | −3.61 | −0.98 | 1.15 |
| 2 | 3,464 | 21.7% | −0.215 | −0.225 | −0.234 | −3.48 | −0.94 | 1.20 |
| 3 | 3,461 | 21.0% | −0.188 | −0.197 | −0.211 | −3.40 | −0.98 | 1.24 |
| 4 | 3,460 | 21.0% | −0.146 | −0.153 | −0.161 | −3.52 | −0.92 | 1.25 |
| 5 | 3,468 | 20.3% | −0.110 | −0.117 | −0.124 | −2.82 | −0.89 | 1.26 |
| 6 | 3,458 | 19.7% | −0.070 | −0.085 | −0.098 | −2.10 | −0.85 | 1.27 |
| 7 | 3,457 | 21.8% | −0.071 | −0.083 | −0.092 | −2.00 | −0.83 | 1.27 |
| 8 | 3,464 | 22.6% | −0.078 | −0.089 | −0.097 | −2.97 | −0.82 | 1.32 |
| 9 | 3,461 | 26.0% | −0.088 | −0.103 | −0.111 | −3.48 | −0.68 | 1.50 |
| 10 (flagged) | 3,479 | 47.7% | −0.094 | −0.099 | −0.104 | −5.45 | −0.33 | 2.30 |

- **The worst R sits at the LOW end of the score.** Decile 10 minus decile 1: +0.098R per session (day t 1.77,
  bootstrap −0.011..+0.203). Decile 10 minus the rest (bridge V1): +0.018R (t 0.66, −0.034..+0.069; +0.008 w/o
  its best session, +0.032 w/o its worst).
- Only decile 10 separates on the label (47.7%); deciles 1-8 are flat at 19%..23%.
- **Rank correlation with LR8 R, same lots, per session:**

| score | rank correlation with R | day t | bootstrap 95% | fold t |
|---|---|---|---|---|
| v2 `p_nw` (a "bad lot" score should be negative) | +0.052 | 2.31 | +0.008..+0.095 | 2.43 |
| v2 `p_nw` inside setups | −0.015 | −0.96 | −0.045..+0.017 | −1.63 |
| v0 `r_hat` | +0.014 | 0.56 | −0.036..+0.064 | 1.06 |
| v1 `mhat60` | +0.013 | 0.54 | −0.032..+0.060 | 1.05 |
| paired: (−`p_nw`) − `r_hat`, as "good lot" scores | −0.066 | −1.97 | −0.132..−0.003 | −2.27 |
| paired, sign ignored: `p_nw` − `r_hat` | +0.037 | 1.08 | −0.032..+0.102 | 1.12 |

  As a warning score v2 is worse than v0 by 0.066 (t −1.97, not past 2); with the sign ignored the two cannot be
  told apart. The positive sign of `p_nw` is between setups; inside setups it is about zero. Against gross R
  (before costs) it is +0.037 (t 1.69), so part of it is cost: low-`p_nw` lots carry 0.063R of cost, flagged lots
  0.023R.

### What the flag actually picks (the scorer's "tight stop" reading is the wrong way round)
| group (Live, LR8 R) | lots | median stop % | median stop in ATRs | median target (R) | never-worked rate | avg R of never-worked lots | never-worked lots that WON | exits at the stop | lots above +1R | sd of R |
|---|---|---|---|---|---|---|---|---|---|---|
| M1 flagged (top tenth) | 3,484 | 2.30 | 0.40 | 0.18 | 47.6% | −0.33 | 33.3% | 13.1% | 1.6% | 0.55 |
| rest | 31,172 | 1.27 | 0.26 | 0.78 | 21.4% | −0.87 | 4.5% | 34.5% | 8.2% | 0.91 |

- Inside a session `p_nw` rises with the stop distance (rank correlation +0.43 with `stop_atr`, +0.20 with
  `stop_pct`) and falls with the target (−0.48 with `tgt_r`). The label itself moves the same way (+0.16, +0.09,
  −0.13). A wide stop makes 0.15R a long way; a near target closes the lot before it gets there.
- Splitting the pooled gap of +0.040R: more never-worked lots −0.246R; never-worked lots that lose less +0.259R;
  working lots that pay a little more +0.027R. If flagged lots were otherwise typical, a flag this precise would
  cost −0.246R; the observed V1 gap is 9.8 standard errors away from that.
- By stop-distance fifth (per session), tightest to widest: never-worked rate 20.4%, 21.6%, 23.1%, 24.3%, 30.9%;
  avg R −0.217, −0.149, −0.137, −0.085, −0.057 (day t −5.04, −4.42, −4.34, −2.35, −1.87); avg R of the
  never-worked lots −1.04, −0.91, −0.82, −0.71, −0.47. In R, "never worked" is worst where it is rarest.

### Post-hoc: the target caps the label (3 no-fit reads; not pre-registered; decides nothing)
| target distance (`tgt_r`) | lots | never-worked rate | never-worked lots that won | avg R | share in M1's flagged tenth |
|---|---|---|---|---|---|
| under 0.15R | 1,012 | 73.9% | 56.7% | −0.112 | 91.0% |
| 0.15..0.30R | 2,079 | 32.4% | 23.8% | −0.126 | 34.2% |
| 0.30..0.60R | 6,884 | 23.7% | 3.3% | −0.152 | 6.4% |
| 0.60..1.0R | 8,648 | 21.9% | 3.3% | −0.138 | 3.8% |
| 1.0..2.0R | 5,090 | 18.8% | 0.7% | −0.195 | 1.7% |
| 2.0R and up | 798 | 14.5% | 0.0% | −0.358 | 2.4% |
| missing | 10,145 | 22.9% | 6.2% | −0.057 | 9.7% |

- A lot whose target is under 0.15R is closed at the target before it can show 0.15R, so the label calls its
  winners "never worked". Those 1,012 lots are 2.9% of the sample and 26% of the flagged tenth. This is why
  permuting `tgt_r` moves M1's AUC the most (0.0245): **label arithmetic, not look-ahead**. (Capped group: avg R
  −0.112, w/o best day −0.117, w/o top 2 days −0.119, day t −3.70, 34 sessions.)
- Read 1, those lots left out (33,644 lots): M1 0.570 (t 5.89), M2 0.573, M1 − M2 −0.003 (t −0.37), M1 − B1
  +0.034 (t 2.55), V1 gap +0.017R (t 0.57), rank correlation with R +0.054 (t 2.45).
- Read 2, targets under 0.30R left out (31,565 lots): M1 0.560 (t 4.62), M1 − M2 −0.005 (t −0.51), M1 − B1
  +0.033 (t 2.30), V1 gap +0.017R (t 0.45).
- Read 3, label = never worked AND lost (21.6% of lots), same fits: M1 0.561 (t 5.53), M2 0.562, M1 − M2 −0.001
  (t −0.14), M1 − B1 +0.032 (t 2.34).
- About 0.03 of M1's 0.098 edge over 0.5 is this artefact. What is left is real, smaller, and still no better
  than geometry; the R bridge is unchanged.

## 5. Stability

| slice | lots | sessions | M1 AUC (t) | M1 − M2 (t) | M1 − B1 (t) | V1 gap, R (t) | rank correlation with R (t) |
|---|---|---|---|---|---|---|---|
| before ARENA (to 2026-12-01) | 23,737 | 19 | 0.596 (5.38) | −0.012 (−1.23) | +0.035 (2.11) | **+0.078 (2.62)** | +0.086 (2.57) |
| from ARENA (2026-12-02 on) | 10,919 | 17 | 0.601 (7.39) | +0.008 (0.66) | +0.054 (2.64) | **−0.050 (−1.20)** | +0.014 (0.51) |
| Graveyard lots | 12,583 | 36 | 0.586 (6.49) | −0.007 (−0.58) | +0.074 (3.15) | +0.001 (0.01) | +0.047 (2.05) |
| non-Graveyard lots | 22,073 | 36 | 0.599 (7.81) | −0.005 (−0.52) | +0.032 (2.48) | +0.019 (0.69) | +0.048 (1.82) |
| longs | 17,998 | 36 | 0.629 (11.11) | +0.019 (1.94) | +0.055 (3.90) | +0.002 (0.05) | 0.000 (0.01) |
| shorts | 16,658 | 36 | 0.588 (6.46) | −0.020 (−1.90) | +0.057 (3.69) | +0.040 (1.14) | +0.056 (2.30) |

- The label ranking (leg 1) and leg 2's "no lift" are stable in every slice. Leg 3 is positive in every slice.
- **The R gap is not stable.** Before minus from ARENA: +0.128R (Welch t 2.51, p 0.018); first 18 minus last 18
  sessions: +0.135R (t 2.71, p 0.011). V1 gap by fold: +0.052, +0.076, +0.050, +0.139, −0.080, −0.056, −0.084,
  +0.160 (the last fold is one early-close session). The sign turns where ARENA starts. ARENA changes which lots
  exist (cost filter 0.15R, −2R per-setup stop), so this is a rule-change effect on the lot mix, not a setup result.
- Longs minus shorts in M1 − M2: +0.039 (paired day t 2.66, p 0.012).
- I computed 24 slice-difference cells; the smallest raw p is 0.011, Holm-adjusted 0.26 (the ARENA difference:
  0.37). **None is established.**
  They are the two things to watch if anything is re-scored forward.
- Graveyard lots behave like the rest (differences: M1 −0.012, t −0.77; M1 − M2 −0.003, t −0.19; V1 gap −0.018R,
  t −0.35). Inside the Graveyard the setup's prior rate ranks nothing (B1 0.513, t 0.63).

## 6. Detectable effect: how tight is "no lift"?

80% power, one-sided 2.5% (the registered level), from the observed session-to-session spread:

| test | observed | se | 95% interval | smallest effect seen 80% of the time | reading |
|---|---|---|---|---|---|
| leg 2: M1 − M2 (AUC) | −0.002 | 0.0079 | −0.019..+0.014 | 0.023 (0.032 on fold spread) | **tight**: an edge half the size of leg 3's (+0.044) would have been seen; anything above +0.014 is excluded |
| M1 − M3 (AUC) | −0.001 | 0.0079 | −0.017..+0.015 | 0.023 | tight |
| leg 3: M1 − B1 (AUC) | +0.044 | 0.0129 | +0.018..+0.070 | 0.037 | detected |
| bridge V1 gap, all 36 sessions | +0.018R | 0.027 | −0.037..+0.073 | 0.078R | **tight against its bar**: 95% power at −0.10R; −0.10R rejected (t 4.36, p 0.0001) |
| bridge V2 gap, all 36 sessions | +0.014R | 0.026 | −0.038..+0.067 | 0.075R | **underpowered for its own bar**: 47% power at −0.05R; −0.05R still rejected (p 0.009); −0.03R is not |
| bridge V1 gap, from ARENA only | −0.050R | 0.041 | −0.138..+0.038 | 0.124R | **underpowered**: 17 sessions, 62% power at −0.10R, −0.10R not rejected (p 0.12); −0.024R w/o its most negative session |
| bridge V2 gap, from ARENA only | −0.046R | 0.039 | −0.130..+0.038 | 0.118R | underpowered: 22% power at −0.05R |
| rank correlation of `p_nw` with R | +0.052 | 0.022 | +0.006..+0.097 | 0.065 | wrong sign for a warning score |

- Halving any of these needs about 4× the sessions (about 144).
- **"No lift beyond geometry" is a tight null.** "No R value" is a tight null for the 36-session blend and an
  open question under the ARENA rulebook alone, where the sample is 17 sessions.

## 7. Headline numbers for NOTES

All Live (paper fills), LR8 R, OOS walk-forward, 36 sessions 2026-11-04..2026-12-24, 34,656 lots; ARENA from
2026-12-02 inside the window.

1. **Verdict stands: FAIL (mechanical).** M1 per-session AUC 0.598 (day t 8.73; session bootstrap 0.576..0.619;
   0.595 / 0.592 w/o best 1 / 2 sessions; fold t 8.78; symbol-day clustering changes nothing).
2. **No lift over geometry, and that null is tight:** M1 − M2 −0.002 (t −0.31; 95% −0.019..+0.014; an edge of
   0.023 would have been seen 80% of the time). Also inside setups (+0.007, t 0.70) and inside families (−0.006).
3. **Beats the setup's prior rate:** M1 − B1 +0.044 (t 3.39; Holm 0.0017 in its registered family, 0.14 across all
   120 registered cells). Geometry alone beats it by the same amount (M2 − B1 +0.046, t 4.51).
4. **Not a setup-identity effect:** inside the same setup and session M1 still ranks at 0.590 (t 8.45).
5. **The label is partly arithmetic:** 2.9% of lots have a target under 0.15R; 74% are "never worked", 57% of those
   won. Without them M1 is 0.570 (post-hoc). `tgt_r`'s importance is this, not a leak.
6. **No R value, wrong sign:** flagged tenth −0.093R per lot (w/o best day −0.099, w/o top 2 days −0.104, day t
   −5.40, best-day share n/a) against −0.133R for the rest; V1 gap +0.018R (t 0.66), the −0.10R bar rejected
   (p 0.0001). Rank correlation of `p_nw` with R +0.052 (t 2.31, unregistered cell); v0 `r_hat` +0.014 (t 0.56).
7. **Why:** the flag picks wide-stop, near-target lots (stop 2.30% against 1.27%; target 0.18R against 0.78R)
   whose never-worked lots lose −0.33R against −0.87R. Replace the scorer's "tight stop / large R multiples" line.
8. **Null:** N1 sits at 0.517 because the within-session shuffle keeps session mix; a whole-window shuffle gives
   0.500 (sd 0.011, 0 of 10 refits with |t| ≥ 2). No leak signal. Use the whole-window shuffle next time.
9. **Open, not established:** the R gap turns negative from ARENA (−0.050R, t −1.20, 17 sessions; before +0.078R,
   t 2.62; difference p 0.018 raw, 0.37 after Holm over 24 slice cells). Underpowered: do not read it either way.

## 8. What is salvageable (questions only; nothing here is a filter or a rule)

- **The label, not the model, is the weak part.** In R units "never worked" mixes three things: a real dead
  trade, a wide stop that makes 0.15R far away, and a near target that closes a winner early. A target-aware
  label (never worked AND closed at a loss, or excursion measured against the lot's own target) with a
  geometry-only control would test the MarcoFlow idea cleanly. Read 3 above is the no-refit preview: 0.561, still
  equal to geometry.
- **The R loss is concentrated where the score is LOW:** tight-stop lots (tightest fifth −0.217R per lot, day t
  −5.04, w/o best day −0.226; 0.083R of cost per lot). That is a description of cost and stop geometry, already
  known from the LR8 cost work, not a new signal.
- **The ARENA half** (17 sessions, V1 gap −0.050R, t −1.20) is the only place the flag leans the expected way.
  It needs about 4× the sessions to be read.

## 9. Configurations and files

- **Fits by this skeptic: 1 post-hoc configuration** (whole-window shuffle null, 10 refits × 8 folds = 80 fits)
  plus 8 fits re-making N1 seed 0 as a reproduction check. Not pre-registered; decides nothing.
- **Post-hoc no-fit reads: 3** (section 4, target cap). Everything else is a re-computation or a check asked for in
  the skeptic brief (inside-setup AUC, deciles, slices, power).
- Analyst A's 10 registered configurations were not re-fitted; their OOS scores were re-scored from
  `oos_scores_v2.parquet`.
- Script: `research/kestrel/runs/2026-12-30-KM-never-worked/skeptic_stats.py`
  (`python <script> <oos_scores_v2.parquet> <ds_v2.parquet> <out.json> fit`, then the same line without `fit`;
  set `OMP_NUM_THREADS=2` on a busy machine).
- Tables: `research/kestrel/runs/2026-12-30-KM-never-worked/results/skeptic_stats.json` and
  `results/skeptic_stats_globalnull.json` (metrics only, no lot data).
- Nothing committed. v0 / v1 / v2 model files were not edited.
