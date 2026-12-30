Educational only — not financial advice

# KM-02 — Kestrel-M v2 "never-worked lots at entry": analyst A, the registered run (2026-12-30)

**Verdict by the PREREG mapping: FAIL (mechanical).** Never-worked lots can be ranked at entry (per-session AUC
0.598, day t 8.73), but no better than the stop / cost geometry alone already ranks them (0.600), and the flag
does not reach R: the flagged lots lost no more than the rest.

Every number is **Live** (paper fills), R after LR8 costs, out of sample, walk-forward by session date. Research
only, report only. Nothing was committed.

- Out-of-sample (OOS) window: 36 sessions 2026-11-04..2026-12-24, 8 folds, 34,811 lots.
- Scored on the primary label `nw_j` (journal `mfe_r` < 0.15): 34,656 lots (155 lots with no `mfe_r` left out).
- OOS never-worked rate 24.1%; OOS avg R −0.129 per lot.
- Rule-change context: ARENA from session 2026-12-02 sits inside the OOS window (19 sessions before, 17 from);
  LR8 costs effective 2026-11-12, LR8 basis on every row.
- Script `research/kestrel/model/v2_train.py`; all metrics `research/kestrel/model/v2_results.json`; per-lot OOS
  scores `/tmp/claude-0/-home-user-MCF/34cc748c-fa12-5b9f-b61c-db8f0f36d0f1/scratchpad/km02/oos_scores_v2.parquet`
  (scratch, not in git).

## 1. Failures first

1. **Leg 2 fails.** The full model does not beat the geometry + cost model: AUC difference M1 − M2 = −0.002,
   paired day t −0.31 (needed ≥ 2.03). Geometry alone scores 0.600; the full model 0.598.
2. **The combined baseline is not beaten.** M1 − M3 = −0.001, paired day t −0.12 (needed ≥ 2.0).
3. **Bridge V1 fails, wrong sign.** Flagged lots minus the rest: +0.018R per lot (day t 0.66); the bar was ≤ −0.10R.
4. **Bridge V2 fails, wrong sign.** Inside setups: +0.014R (day t 0.55); the bar was ≤ −0.05R.
5. **Bridge V2b fails.** Setup-mates: −0.013R (day t −0.53); V2 is positive, so "same sign" does not hold.
6. **The shuffled-label null is not centred on 0.5.** The 30 null refits average AUC 0.517, and 13 of 30 reach
   day t ≥ 2.0 against 0.5. Leg 1's bar (t ≥ 2.0 against 0.5) is therefore weak on its own. M1 is still above all 30.
7. **The score is higher on better lots, not worse ones.** Per-session rank correlation of `p_nw` with LR8 R is
   +0.052 (day t 2.31): a higher never-worked probability goes with slightly HIGHER R.
8. **Reliability is not monotone at the low end.** The lowest decile of `p_nw` (predicted 8%) realised 23%
   never-worked and the worst avg R of any decile (−0.384).
9. **Leak audit: one feature over the 0.02 line.** Permuting `tgt_r` moves M1's AUC by 0.0245 (section 9).
10. **`stop_cost_r` missingness carries label information.** Never-worked rate 21.0% where it is missing against
    26.2% where present, within session (day t −4.32); 48% of OOS lots lack it.

## 2. Pass-bar table (PREREG section 8)

| item | needed | result | pass |
|---|---|---|---|
| P1 leg 1: M1 per-session AUC | > 0.5, day t ≥ 2.0 | 0.598, day t 8.73, 32 of 36 sessions above 0.5 | yes |
| P1 leg 2: M1 − M2 (geometry + cost) | > 0, paired day t ≥ 2.03 | −0.002, t −0.31, p 0.620 (Holm 0.620) | **no** |
| P1 leg 3: M1 − B1 (setup's prior rate) | > 0, paired day t ≥ 2.03 | +0.044, t 3.39, p 0.0009 (Holm 0.0017) | yes |
| **P1 (all three legs)** | | | **no** |
| M1 − M3 (combined baseline) | paired day t ≥ 2.0 | −0.001, t −0.12 | no |
| M1 above all 30 null refits | | 0.598 against a null maximum of 0.540 | yes |
| Bridge V1 gap (pooled) | ≤ −0.10R, t ≤ −2.0, < 0 w/o most negative session | +0.018R, t 0.66, +0.032 without 2026-12-09 | no |
| Bridge V2 gap (inside setups) | ≤ −0.05R, t ≤ −2.0, < 0 w/o most negative session | +0.014R, t 0.55, +0.028 without 2026-12-09 | no |
| Bridge V2b (setup-mates) same sign | | −0.013R, t −0.53 (V2 is positive) | no |
| Brier skill of `p_nw` against B2 | > 0 | +0.037 pooled; per-session mean +0.045, day t 4.19 | yes |

Leg 1 holds and leg 2 does not: **FAIL (mechanical)**.

## 3. The primary number and the null

- **M1 `p_nw`: mean per-session AUC 0.598, day t 8.73** (36 sessions, 34,656 lots).
  - 0.595 without the best session, 0.592 without the best two; range 0.446..0.700; pooled AUC 0.579.
- **Null N1 (30 refits, labels shuffled within each training session):** mean 0.517, sd 0.013, range 0.487..0.540.
  - M1 ranks 1st of 31. Empirical p = 1/31 = 0.032 (the smallest value 30 refits can give). M1 sits 6.3 null sd above the null mean.
  - Null day t against 0.5 runs from −1.30 to +3.98; 13 of 30 refits have t ≥ 2.0.
  - Likely reason (not tested): the shuffle keeps each session's never-worked rate, so a null fit can still learn
    which kinds of lots fill high-rate sessions, and the lot mix carries into later sessions.
- Random scores (B3, 20 seeds): AUC 0.493..0.508.

## 4. Every registered score against the primary label

| id | score | per-session AUC | day t | sessions > 0.5 | pooled AUC | Brier skill | top-decile never-worked rate (base 23.7%) |
|---|---|---|---|---|---|---|---|
| **M1** | `p_nw` full model | **0.598** | 8.73 | 89% | 0.579 | +0.037 | 47.4% (2.03×) |
| M2 | `p_geo` geometry + cost only | 0.600 | 10.67 | 92% | 0.589 | +0.050 | 45.7% (1.95×) |
| M3 | `p_known` geometry + setup rate + family | 0.599 | 9.06 | 92% | 0.580 | +0.043 | 48.1% (2.06×) |
| M4 | `p_nogeo` M1 without geometry (diagnostic) | 0.558 | 4.11 | 78% | 0.539 | −0.005 | 40.2% (1.70×) |
| B1 | setup's prior never-worked rate | 0.554 | 4.70 | 75% | 0.557 | +0.036 | 40.4% (1.71×) |
| N1 | shuffled-label null, 30 refits | 0.517 (sd 0.013) | −1.30..+3.98 | | | | |
| B3 | random, 20 seeds | 0.493..0.508 | −1.72..+1.65 | | | | |

Paired per-session AUC differences (36 sessions):

| comparison | mean | paired day t | one-sided p |
|---|---|---|---|
| M1 − M2 | −0.002 | −0.31 | 0.620 |
| M1 − B1 | +0.044 | 3.39 | 0.0009 |
| M1 − M3 | −0.001 | −0.12 | 0.547 |
| M1 − M4 (diagnostic) | +0.040 | 6.52 | < 0.0001 |
| M3 − M2 | −0.002 | −0.21 | 0.584 |

- Adding the setup's rate and family to geometry adds nothing (M3 − M2), and adding the 22 state and form columns
  to that adds nothing (M1 − M3).
- Without geometry (M4) the model ranks about as well as the setup's prior rate alone (0.558 against 0.554).

Secondary labels (each fit scored on its own label):

| id | label | per-session AUC | day t | Brier skill |
|---|---|---|---|---|
| M5 | `nw_bar` (bar-rebuilt MFE), 34,811 lots | 0.569 | 6.17 | +0.036 |
| M6 | `nw_pct` (MarcoFlow form, under +0.15% of price), 34,656 lots | 0.657 | 20.02 | +0.053 |

- M6's label has the stop distance multiplied back in, so wide-stop lots are rarely never-worked by arithmetic. No
  geometry-only fit was registered for this label, so its 0.657 cannot be split into geometry and the rest here.
- Descriptive, same M1 fit, no refit (decides nothing): AUC 0.588 against a 0.10R threshold and 0.611 against 0.25R.

## 5. Calibration of `p_nw` (pooled OOS deciles, 34,656 lots)

| decile | mean predicted | realised never-worked | avg R (Live, LR8) | lots |
|---|---|---|---|---|
| 1 (lowest) | 8.2% | 23.3% | −0.384 | 3,466 |
| 2 | 11.5% | 22.1% | −0.233 | 3,466 |
| 3 | 13.9% | 19.2% | −0.137 | 3,465 |
| 4 | 15.9% | 19.0% | −0.102 | 3,466 |
| 5 | 17.9% | 20.0% | −0.078 | 3,465 |
| 6 | 20.1% | 20.3% | −0.090 | 3,466 |
| 7 | 22.6% | 21.0% | −0.051 | 3,465 |
| 8 | 25.9% | 21.4% | −0.055 | 3,466 |
| 9 | 31.7% | 25.3% | −0.069 | 3,465 |
| 10 (highest) | 54.6% | 49.2% | −0.091 | 3,466 |

- Only the top decile separates: deciles 1-9 all realise 19%..25%.
- Mean predicted 22.2% against 24.1% realised. Brier 0.1766 against 0.1833 for the constant base rate.
- The geometry model is the better calibrated of the two (Brier skill +0.050; its lowest decile realises 16.6%).

## 6. Bridge to R (Live, LR8 R; flagged = top tenth by score inside each session; 36 sessions)

Gaps are flagged minus the rest, per session. A flag that worked would be negative.

| score | V1 gap, pooled (day t) | V2 gap, inside setups (day t) | V2b gap, setup-mates (day t; share of flagged covered) |
|---|---|---|---|
| **M1 `p_nw`** | **+0.018 (0.66)** | **+0.014 (0.55)** | −0.013 (−0.53; 84%) |
| M2 `p_geo` | +0.016 (0.58) | +0.015 (0.54) | −0.044 (−2.63; 90%) |
| M3 `p_known` | −0.010 (−0.30) | −0.014 (−0.41) | −0.056 (−2.42; 82%) |
| B1 setup's prior rate | +0.025 (0.77) | +0.063 (2.06) | +0.057 (0.35; 29%, 28 sessions) |
| M4 `p_nogeo` (diagnostic) | +0.046 (1.53) | +0.040 (1.37) | −0.019 (−0.66; 71%) |
| random, 20 seeds | −0.018..+0.033 | −0.018..+0.032 | −0.022..+0.041 |
| TRUE label as the flag (uses the future) | −0.837 (−24.9) | −0.842 (−24.9) | −0.673 (−25.7; 96%) |

- M1 without its most negative session (2026-12-09, V1 gap −0.461): V1 +0.032, V2 +0.028. Without its most
  positive session: V1 +0.008, V2 +0.004. 47% of sessions have a negative gap.
- Paired V2 gap, M1 − M3: +0.028 (paired day t 1.39). M1 − M2: −0.001 (t −0.04). M1 − B1: −0.049 (t −1.52).

Groups of lots (Live, LR8 R):

| group | lots | sessions | total R | avg R | w/o best day | best-day share | w/o top 2 days | w/o worst day | day-clustered t |
|---|---|---|---|---|---|---|---|---|---|
| **M1 flagged (top tenth)** | 3,484 | 36 | −325.3 | **−0.093** | −0.099 | n/a (total negative) | −0.104 | −0.086 | −5.40 |
| M1 rest | 31,172 | 36 | −4,143.5 | −0.133 | −0.138 | n/a | −0.146 | −0.103 | −4.43 |
| M2 flagged | 3,486 | 36 | −331.4 | −0.095 | −0.102 | n/a | −0.110 | −0.083 | −4.11 |
| M3 flagged | 3,484 | 36 | −431.1 | −0.124 | −0.138 | n/a | −0.144 | −0.115 | −4.41 |
| B1 flagged | 3,678 | 36 | −233.1 | −0.063 | −0.076 | n/a | −0.085 | −0.051 | −2.99 |
| all scored lots | 34,656 | 36 | −4,468.8 | −0.129 | −0.136 | n/a | −0.141 | −0.102 | −4.76 |
| truly never-worked (uses the future) | 8,342 | 36 | −6,355.9 | −0.762 | −0.762 | n/a | −0.764 | −0.741 | −28.64 |
| all other lots (uses the future) | 26,314 | 36 | +1,887.2 | +0.072 | +0.064 | 16% | +0.057 | +0.093 | +3.66 |

- 47.6% of M1's flagged lots were truly never-worked (base 24.1%), and the group still lost less per lot than the
  rest. The flagged lots that did work earned enough to cover the extra dead ones.
- What is on offer is large: the true class is 24% of lots and costs −0.84R per lot inside setups (−0.67R
  against its own setup-mates). The entry-time flag captures none of it in R.

## 7. Comparison with v0 `r_hat` and v1 `mhat60` (re-fits, same 34,656 OOS lots)

Both were re-fitted on this dataset with their own scripts' settings (v0 `dist_vwap_atr`, whole-dataset family
codes). They are comparison fits, not v2 configurations. The re-fits reproduce the published numbers: v0 `r_hat`
against R +0.0153 (published +0.0153); v1 `mhat60` against the 60-minute move +0.0275 (published +0.027).
A low `r_hat` / `mhat60` is read as "predicted bad", so the scores are negated for the never-worked columns.

| score | AUC against never-worked (day t) | worst-tenth never-worked rate | rank correlation with LR8 R (day t) | worst-tenth V1 gap (day t) | worst-tenth avg R | w/o best day | w/o top 2 days | best-day share | day-clustered t |
|---|---|---|---|---|---|---|---|---|---|
| **v2 `p_nw`** | 0.598 (8.73) | 47.4% | +0.052 (2.31), wrong sign for a "bad lot" score | +0.018 (0.66) | −0.093 | −0.099 | −0.104 | n/a | −5.40 |
| v0 `r_hat`, negated | 0.482 (−1.29) | 19.5% | r_hat itself +0.014 (0.56) | −0.053 (−0.97) | −0.193 | −0.211 | −0.221 | n/a | −2.71 |
| v1 `mhat60`, negated | 0.519 (1.85) | 26.0% | mhat60 itself +0.013 (0.54) | −0.107 (−1.76) | −0.192 | −0.214 | −0.225 | n/a | −3.76 |

- Paired AUC: v2 − v0 +0.116 (day t 7.14); v2 − v1 +0.079 (day t 5.67). v2 ranks the label far better than either.
- Neither v0 nor v1 ranks the never-worked label, and none of the three ranks R in a usable way.
- v1's worst tenth has the most negative V1 gap of the three (−0.107R) but day t −1.76, and −0.073 without
  2026-12-09. Inside setups it is −0.090 (t −1.47); setup-mates +0.002 (t 0.04).

## 8. Why it fails the R bridge (reading of the registered numbers, not a new test)

- The label is in R units. A tight stop makes 0.15R a short distance but also takes the lot out early, and the same
  tight stop makes a working lot pay a large R multiple. The score mostly reads that geometry.
- `tgt_r` and `stop_atr` are the two features the model leans on most (section 9).
- This matches the trap named in PREREG section 2. The registered controls did their job.

## 9. Skeptic checks pre-listed in PREREG section 9 (none can upgrade a verdict)

1. **Leak audit.** Each feature permuted within session on the OOS rows, M1 re-predicted.
   - Largest AUC drops: `tgt_r` 0.0245 (over the 0.02 line), `stop_atr` 0.017, `mins_from_open` 0.008,
     `range_so_far_atr` 0.005. Every other feature is under 0.004.
   - `tgt_r` is a geometry column read from `signals.info`. Its missingness carries nothing (never-worked rate 23.2%
     missing against 23.8% present, day t −0.35), so the effect is in its value. It was not traced further here:
     the leak skeptic should confirm that `signals.info` holds the decision-time target on every exit path.
   - `stop_cost_r`: missing on 48% of OOS lots, never-worked rate 21.0% missing against 26.2% present (day t
     −4.32). Permuting it moves AUC by only 0.001, so M1 does not lean on it. The builder found its missingness
     depends on date (100% before 2026-10-30).
   - `spread_bps` is never missing OOS. `setup_avg_prior`: 22.6% against 23.9% (day t −0.39, 24 sessions).
   - Point in time asserted on every row (feature bars end at or before entry; label bars start at or after it).
2. **Label check.**
   - The primary fits scored against `nw_bar` on all 34,811 lots: M1 0.575 (t 6.53); M1 − M2 −0.001 (t −0.08);
     M1 − B1 +0.027 (t 2.03); M1 − M3 −0.001 (t −0.15). Same verdict.
   - No label bar (2,233 lots, 25 sessions): M1 0.642; M1 − M2 +0.005 (t 0.30). At least one label bar (32,423
     lots): M1 0.597; M1 − M2 −0.003 (t −0.34).
   - L-RULE sensitivity (155 missing labels filled from `nw_bar`): M1 0.597 (t 8.59); M1 − M2 −0.002 (t −0.28).
3. **Geometry strata** (thirds of the scored OOS lots; M1 AUC, then M1 − M2 with paired day t).
   - `stop_pct` low / mid / high: 0.558 / 0.566 / 0.645; M1 − M2 +0.006 (0.41) / −0.003 (−0.32) / −0.001 (−0.11).
   - `mins_from_open` early / mid / late: 0.646 / 0.584 / 0.579; M1 − M2 +0.012 (1.13) / −0.004 (−0.36) /
     −0.019 (−1.79).
   - The full model does not beat geometry inside any third.
4. **Splits** (M1 AUC; M1 − M2 paired t; V1 gap with day t).

   | split | lots | M1 AUC | M1 − M2 (t) | M1 − M3 (t) | V1 gap (t) | V2 gap (t) |
   |---|---|---|---|---|---|---|
   | before ARENA (19 sessions) | 23,737 | 0.596 | −0.012 (−1.23) | −0.010 (−0.75) | +0.078 (2.62) | +0.068 (2.27) |
   | from ARENA (17 sessions) | 10,919 | 0.601 | +0.008 (0.66) | +0.009 (1.20) | −0.050 (−1.20) | −0.046 (−1.17) |
   | longs | 17,998 | 0.629 | +0.019 (1.94) | +0.014 (1.74) | +0.002 (0.05) | −0.019 (−0.45) |
   | shorts | 16,658 | 0.588 | −0.020 (−1.90) | −0.009 (−0.90) | +0.040 (1.14) | +0.047 (1.37) |
   | Graveyard-journal lots dropped | 22,073 | 0.599 | −0.005 (−0.52) | 0.000 (−0.03) | +0.019 (0.69) | +0.030 (1.16) |
   | entries from 15:00 dropped | 34,350 | 0.598 | −0.002 (−0.24) | −0.001 (−0.14) | +0.018 (0.66) | +0.014 (0.54) |
   | early-close sessions dropped | 33,691 | 0.595 | −0.004 (−0.47) | −0.003 (−0.38) | +0.009 (0.32) | +0.007 (0.24) |
   | split-repaired lots dropped | 34,579 | 0.598 | −0.003 (−0.33) | −0.001 (−0.13) | +0.017 (0.62) | +0.013 (0.51) |

   No split reaches a bar. The ARENA halves differ in lot mix (a rule change, not a setup result).
5. **Overlap.** First lot per symbol-day-side (20,618 lots): M1 0.611 (t 10.17); M1 − M2 +0.002 (t 0.26).
   The same within-session slope of the label on the score has t 22.8 with lots independent, 19.2 clustered by
   symbol-day and 5.5 clustered by session. The session is the right error unit.
6. **Bridge honesty.** Flagging by the TRUE label gives a V2 gap of −0.842R (24% of lots). M1's top tenth gives
   +0.014R.

## 10. Configurations

- **Registered: 10. Run: 10.** 6 fits (M1-M6) + 1 null (N1, 30 refits) + 3 baselines (B1, B2, B3 with 20 random
  seeds as a range). Nothing tuned; no threshold, feature set or setting added.
- Model fits in total: 8 folds × (6 + 30) = 288, all inside the 10 configurations.
- Comparison fits, not v2 configurations: v0 `r_hat` and v1 `mhat60` re-fits (2 × 8 folds).
- **Post-hoc cells: 0.**
- sklearn 1.10.0; settings as PLAN.md section 8.

## 11. Choices the PREREG left open (made before any score was seen, stated for the other analysts)

1. Bridge and comparison rows use the 34,656 scored lots (missing-`mfe_r` lots are "left out of scoring").
2. The setup's training-window mean R for `r_dm` uses every training-day lot, labelled or not.
3. M5 and M6 use the NWFORM columns built from their own label ("the label in use") and that label's training rate.
4. Each null refit `i` uses `default_rng(1000 + i)`, restarted in every fold.
5. "Best day" for a group is the session with the largest total R; the pass bar uses the pooled Brier skill.
6. Empirical p = (1 + null refits at or above M1) / 31.
7. The count of null refits with day t ≥ 2.0 comes from the registered refits; PREREG asked only for their mean,
   sd and range.

## 12. Follow-up questions (unscored, outside the registration)

1. Is a never-worked label in price or ATR units, with geometry-only and setup-only controls, rankable beyond
   geometry? M6 scored 0.657 on the price-unit label, with no registered control to split it.
2. Why does the lowest decile of `p_nw` hold the worst R (−0.384) and a 23% never-worked rate?
3. Longs show M1 − M2 +0.019 (t 1.94) and shorts −0.020 (t −1.90). One of eight registered splits; noise is the
   default reading.
4. Why is the shuffled-label null centred at 0.517? If session mix is the cause, future nulls need a different
   shuffle (KM-13).
5. Is the `stop_cost_r` missingness pattern (48% of OOS lots, 5-point label gap) an account or runner-version
   effect?
6. v1's worst tenth by `mhat60` has the lowest R of any flag here (−0.192R, V1 gap −0.107, t −1.76). It is not a
   registered v2 cell and v1 already failed its own test.

## 13. Limits

- 36 OOS sessions, one market stretch, 8 folds (the last is one session, 296 lots); ARENA changes the lot mix
  mid-window.
- Paper fills. Lots are a selected sample and overlap within a session.
- The journal MFE is coarse (1-minute extremes, entry-minute effects).
- Report only. Nothing here is a skip rule, filter or gate (guardrail STOP2, rule 26: 0 of 31 such conditions
  passed, −58.2R, `research/crunch/w4_conditions/RESULTS.md`).
