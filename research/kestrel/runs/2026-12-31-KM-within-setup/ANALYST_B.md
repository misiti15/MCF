Educational only — not financial advice

# KM-03 — Analyst B: blind replication of the primary configuration (2026-12-31)

Written from PREREG.md (with Addendum A) and the builder's dataset alone. `v3_train.py`, `ANALYST_A.md` and
`v3_results.json` were not read before sections 1-7 were written. Code: `replicate_b.py` in this folder
(`python replicate_b.py <ds_v3.parquet> <out.json> [<scores.parquet>]`, 23 s).

**Source for every number: Live** (paper fills), LR8 costs in (`r`, `trades.meta` basis), sessions
2026-10-06..2026-12-24, out of sample (OOS) 36 sessions 2026-11-04..2026-12-24, walk-forward by session date.
Rule-change context: ARENA from session 2026-12-02 splits the OOS window (19 sessions before, 17 from); LR8 costs
effective 2026-11-12 (the LR8 basis is applied to every row).

**Report only.** Nothing here is a filter, gate, cap or setup verdict (rule 26 STOP2). An entry-order effect inside
cells is a selection effect of the −2R latch, not a forecast.

## 1. What was replicated
- Fits (3 configurations × 8 folds, counted): **W1** (24 columns, target `y_dm`), **W2** (W1 z-scored inside the
  setup), **W3** (GEOD only, 8 columns: the geometry + cost control).
- No-fit references: **B0** (20 random scores, for the MDE) and **B1** `s_early` (earlier lot = higher).
- Metrics: P-RHO, P-GAP, the order-neutral ρ° and G° of Addendum A1, paired differences, Holm, legs 1-3.
- Not replicated: W4-W7, N1, N2, S1-S4, the section 9 robustness lines, the per-setup reading. The PASS-only
  conditions that need them were therefore not evaluated; with leg 1 failing they do not come into play.

## 2. Coverage (matches BUILD_CHECKS.md exactly)
| item | value |
|---|---|
| OOS lots / sessions / setups | 34,811 / 36 / 297 |
| (setup, session) cells, all / eligible (≥ 5 lots, non-constant r) | 3,350 / 1,576 (0 cells with ≥ 5 lots and constant r) |
| covered lots | 31,301 (89.9%) from 243 setups |
| eligible sessions | 36 of 36 (19 before ARENA, 17 from); guard needs 20 |
| top lots (Σ k) / cells with k = 1 | 8,018 / 164 |
| cells whose lots all share one entry time | 0 |

Folds (train sessions / train lots / test lots): 20 / 12,274 / 5,846; 25 / 17,563 / 7,043; 30 / 24,348 / 6,169;
35 / 30,796 / 5,571; 40 / 36,900 / 3,482; 45 / 40,306 / 3,242; 50 / 43,596 / 3,162; 55 / 47,077 / 296.
Test lots whose setup has 0 training lots: 515, 162, 1,090, 232, 285, 220, 241, 6 (the builder's counts).
Training mean of clipped r per fold: −0.174, −0.173, −0.144, −0.143, −0.166, −0.157, −0.149, −0.143; sd of `y_dm`
0.83-0.87.

Lots by coverage (Live, avg R after LR8 costs):
| group | lots | sessions | avg R | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| covered, all | 31,301 | 36 | −0.131 | −0.140 | −0.144 | n/a (total < 0) | −4.14 |
| covered, before ARENA | 22,074 | 19 | −0.169 | −0.183 | −0.199 | n/a | −5.32 |
| covered, from ARENA | 9,227 | 17 | −0.041 | −0.051 | −0.061 | n/a | −1.19 |
| left out, all | 3,510 | 36 | −0.098 | −0.107 | −0.114 | n/a | −4.11 |
| left out, before ARENA | 1,815 | 19 | −0.073 | −0.089 | −0.104 | n/a | −2.41 |
| left out, from ARENA | 1,695 | 17 | −0.124 | −0.138 | −0.157 | n/a | −3.40 |

Best-day share is not meaningful where the group's total R is negative (the raw ratio is in the JSON).

## 3. Minimum detectable effect (B0, read first)
20 random scores on the real cells, 36 sessions; multiplier t(0.975, 35) + t(0.80, 35) = 2.882.
| metric | mean of the 20 seed means | sd | range | SE0 (median) | **MDE** |
|---|---|---|---|---|---|
| ρ_d | −0.0006 | 0.0094 | −0.0198..+0.0240 | 0.0064 | **0.0183** |
| ρ° | +0.0001 | 0.0095 | −0.0164..+0.0226 | 0.0065 | **0.0187** |
| G_d | +0.0003R | 0.0097R | −0.0163..+0.0219R | 0.0110R | **0.0318R** |
| G° | −0.0001R | 0.0105R | −0.0154..+0.0271R | 0.0109R | **0.0315R** |

The G_d MDE (0.032R) is below the +0.05R bar, so a leg-3 miss is not only a sample-size statement. Note the sd of
the 20 seed means of ρ_d (0.0094) is larger than SE0 (0.0064): session values are noisier across seeds than one
seed's sd / √n suggests, so day t values near 2 deserve caution.

## 4. Primary metrics
### P-RHO — within-setup rank skill (session values, 36 sessions)
| score | mean ρ_d | day t | one-sided p | sessions > 0 | w/o best 1 | w/o best 2 | before ARENA (19): mean, t | from ARENA (17): mean, t |
|---|---|---|---|---|---|---|---|---|
| **W1** `s_w1` | +0.0183 | 1.40 | 0.0850 | 58.3% | +0.0141 | +0.0103 | +0.0192, 1.30 | +0.0173, 0.76 |
| **W2** `s_w2` | +0.0228 | 1.92 | 0.0313 | 61.1% | +0.0191 | +0.0156 | +0.0051, 0.33 | +0.0425, 2.43 |
| W3 `s_geo` (control) | +0.0427 | 4.51 | 0.00003 | 80.6% | +0.0394 | +0.0364 | +0.0190, 1.83 | +0.0692, 4.94 |
| B1 `s_early` (no fit) | +0.0230 | 1.72 | 0.0471 | 63.9% | +0.0189 | +0.0151 | −0.0021, −0.10 | +0.0510, 3.60 |

Holm over the two primary p values: W2 0.0627, W1 0.0850. Neither reaches day t ≥ 2.0 or Holm p ≤ 0.05.

### Order-neutral P-RHO (ρ°, Addendum A1)
| score | mean ρ° | day t | one-sided p | sessions > 0 | w/o best 1 | w/o best 2 | before ARENA: mean, t | from ARENA: mean, t |
|---|---|---|---|---|---|---|---|---|
| W1 | +0.0289 | 2.19 | 0.0177 | 66.7% | +0.0245 | +0.0207 | +0.0417, 2.73 | +0.0146, 0.66 |
| W2 | +0.0338 | 3.06 | 0.0021 | 72.2% | +0.0300 | +0.0269 | +0.0222, 1.78 | +0.0467, 2.50 |
| W3 | +0.0490 | 5.17 | 0.000005 | 80.6% | +0.0451 | +0.0414 | +0.0302, 3.25 | +0.0699, 4.37 |
| B1 | 0 by construction | — | — | — | — | — | — | — |

Within-cell rank correlation of each score with entry order o (later = higher), session mean and day t:
W1 −0.009 (t −0.34); W2 +0.023 (t 1.50); W3 +0.020 (t 1.55). W2 and W3 lean slightly toward LATER lots, while the
latch-selection baseline B1 favours earlier lots from ARENA (+0.051, t 3.60; −0.002 before). So taking order out
raises, not lowers, the models' rank skill here: the Addendum-A1 artefact does not inflate W1 / W2 in this data.

### P-GAP — within-setup top-vs-rest gap (R per lot, LR8 costs in)
| score | mean G_d | day t | w/o best session | w/o top 2 | best session's share of Σ G_d | sessions > 0 | before ARENA: mean, t | from ARENA: mean, t |
|---|---|---|---|---|---|---|---|---|
| W1 | −0.0101R | −0.57 | −0.0176R | −0.0233R | n/a (Σ < 0) | 36.1% | −0.0182R, −1.07 | −0.0011R, −0.03 |
| W2 | +0.0081R | 0.54 | +0.0030R | −0.0021R | 63.7% | 52.8% | −0.0079R, −0.53 | +0.0259R, 0.98 |
| W3 | +0.0301R | 2.49 | +0.0265R | +0.0231R | 14.5% | 61.1% | +0.0101R, 0.64 | +0.0524R, 3.00 |
| B1 | +0.0218R | 1.56 | +0.0159R | +0.0105R | 29.4% | 58.3% | +0.0084R, 0.41 | +0.0368R, 1.98 |

### Order-neutral P-GAP (G°)
| score | mean G° | day t | w/o best session | w/o top 2 | best share | before ARENA: mean, t | from ARENA: mean, t |
|---|---|---|---|---|---|---|---|
| W1 | −0.0070R | −0.42 | −0.0122R | −0.0175R | n/a (Σ < 0) | −0.0048R, −0.29 | −0.0094R, −0.31 |
| W2 | +0.0068R | 0.50 | +0.0022R | −0.0009R | 68.3% | +0.0016R, 0.15 | +0.0127R, 0.47 |
| W3 | +0.0364R | 2.45 | +0.0306R | +0.0261R | 18.4% | +0.0131R, 0.80 | +0.0625R, 2.53 |
| B1 | −0.0035R | −0.28 | −0.0093R | −0.0130R | n/a | −0.0013R, −0.08 | −0.0060R, −0.31 |
(B1's G° is a random pick by the tie key: its residual is constant.)

### Paired per-session differences (mean, paired day t; 36 sessions)
| pair | ρ_d | ρ° | G_d | G° |
|---|---|---|---|---|
| **W1 − W3** (bar) | −0.0244, t −1.75 | −0.0201, t −1.37 | −0.0402R, t −2.01 | −0.0434R, t −1.98 |
| **W2 − W3** (bar) | −0.0200, t −1.37 | −0.0152, t −1.09 | −0.0220R, t −1.35 | −0.0296R, t −1.58 |
| W1 − W2 | −0.0044, t −0.31 | −0.0048, t −0.34 | −0.0182R, t −0.92 | −0.0138R, t −0.72 |
| W1 − B1 | −0.0046, t −0.27 | +0.0289, t 2.19 | −0.0319R, t −1.51 | −0.0034R, t −0.17 |
| W2 − B1 | −0.0002, t −0.01 | +0.0338, t 3.06 | −0.0138R, t −0.61 | +0.0104R, t 0.58 |

Pooled rank correlation between the scores over all OOS lots: W1~W2 0.339, W1~W3 0.193, W2~W3 0.177.

## 5. Top and rest groups (descriptive, setup mix differs — not the within-setup gap)
All top lots / all rest lots of eligible cells. Live, avg R after LR8 costs. Best-day share is n/a where total R < 0.
| score | group | window | lots | sessions | avg R | w/o best day | w/o top 2 days | day t |
|---|---|---|---|---|---|---|---|---|
| W1 | top | all | 8,018 | 36 | −0.143 | −0.152 | −0.158 | −3.84 |
| W1 | top | before ARENA | 5,635 | 19 | −0.183 | −0.197 | −0.213 | −5.92 |
| W1 | top | from ARENA | 2,383 | 17 | −0.048 | −0.069 | −0.088 | −0.95 |
| W1 | rest | all | 23,283 | 36 | −0.127 | −0.136 | −0.141 | −4.01 |
| W1 | rest | before ARENA | 16,439 | 19 | −0.164 | −0.178 | −0.196 | −4.91 |
| W1 | rest | from ARENA | 6,844 | 17 | −0.039 | −0.051 | −0.063 | −1.20 |
| W2 | top | all | 8,018 | 36 | −0.129 | −0.133 | −0.141 | −3.95 |
| W2 | top | before ARENA | 5,635 | 19 | −0.170 | −0.183 | −0.194 | −6.05 |
| W2 | top | from ARENA | 2,383 | 17 | −0.031 | −0.043 | −0.057 | −0.68 |
| W2 | rest | all | 23,283 | 36 | −0.132 | −0.141 | −0.146 | −4.03 |
| W2 | rest | before ARENA | 16,439 | 19 | −0.169 | −0.183 | −0.201 | −4.95 |
| W2 | rest | from ARENA | 6,844 | 17 | −0.045 | −0.058 | −0.068 | −1.28 |
| W3 | top | all | 8,018 | 36 | −0.115 | −0.126 | −0.132 | −2.75 |
| W3 | top | before ARENA | 5,635 | 19 | −0.161 | −0.179 | −0.200 | −4.15 |
| W3 | top | from ARENA | 2,383 | 17 | −0.005 | −0.017 | −0.030 | −0.13 |
| W3 | rest | all | 23,283 | 36 | −0.137 | −0.144 | −0.149 | −4.64 |
| W3 | rest | before ARENA | 16,439 | 19 | −0.172 | −0.184 | −0.199 | −5.70 |
| W3 | rest | from ARENA | 6,844 | 17 | −0.054 | −0.064 | −0.073 | −1.58 |
| B1 | top | all | 8,018 | 36 | −0.120 | −0.126 | −0.131 | −2.99 |
| B1 | top | before ARENA | 5,635 | 19 | −0.168 | −0.181 | −0.195 | −4.51 |
| B1 | top | from ARENA | 2,383 | 17 | −0.007 | −0.019 | −0.032 | −0.36 |
| B1 | rest | all | 23,283 | 36 | −0.135 | −0.144 | −0.148 | −4.46 |
| B1 | rest | before ARENA | 16,439 | 19 | −0.169 | −0.184 | −0.202 | −5.32 |
| B1 | rest | from ARENA | 6,844 | 17 | −0.053 | −0.062 | −0.073 | −1.51 |

Every group is negative after costs; no group is a "good lots" list.

## 6. Legs and verdict (from what was replicated)
| leg | W1 | W2 |
|---|---|---|
| 1 rank skill: mean ρ_d > 0, day t ≥ 2.0, Holm p ≤ 0.05 | **no** (t 1.40, Holm p 0.085) | **no** (t 1.92, Holm p 0.063) |
| 1 order-neutral: mean ρ° > 0, day t ≥ 2.0 (extra hurdle only) | yes (t 2.19) | yes (t 3.06) |
| 2 beats geometry + cost: paired ρ_d M − W3 > 0, t ≥ 2.0 | **no** (−0.024, t −1.75) | **no** (−0.020, t −1.37) |
| 2 order-neutral | no (−0.020, t −1.37) | no (−0.015, t −1.09) |
| 3 reaches R: G_d ≥ +0.05R, t ≥ 2.0, > 0 w/o best session | **no** (−0.010R) | **no** (+0.008R, t 0.54) |
| 3 order-neutral: mean G° > 0 | no | yes (+0.007R) |

Better primary by day t on P-RHO: W2. **Verdict by the registered table: FAIL** — leg 1 holds for neither W1 nor W2
(raw ρ_d: W2 misses t ≥ 2.0 by 0.08 and Holm p by 0.013; W1 is further away). The ρ° lines cannot upgrade it
(Addendum A1 item 4: "can only downgrade").

What sits beside the verdict, without changing it:
- Had leg 1 held, leg 2 would have failed on both forms: the geometry + cost control W3 ranks a setup's lots BETTER
  than either primary (ρ_d +0.043, t 4.51; G_d +0.030R, t 2.49, 14.5% best-session share), and the 16 state columns
  add nothing on top of it — they take skill away (W1 − W3 on G_d −0.040R, t −2.01). W3 cannot earn a verdict;
  this is post-hoc material for a new REGISTRY row at most, and W3's G_d is still below the +0.05R bar and the
  top group it picks still loses money after costs (−0.115R).
- W3's skill is concentrated from ARENA (ρ_d +0.069, t 4.94 vs +0.019, t 1.83 before), as is the no-fit entry-order
  baseline B1 (+0.051, t 3.60 vs −0.002): the latch-selection effect of Addendum A1 is visible in the real cells
  from 2026-12-02. W3's ρ° stays at +0.049 (t 5.17), so order alone does not explain W3.
- All of this is "no lift from surroundings inside setups" on 36 sessions and one market stretch. Not a filter,
  not a cap on later lots, not a setup verdict.

## 7. Where PREREG was ambiguous, and the choice made
1. **W2 sd**: sample sd (ddof 1). Mean and sd both come from the same level (setup → family → all training rows).
   "< 30 such values" counted per column on non-missing values. A setup (or family) absent from training falls
   through to the next level. sd < 1e-9 or undefined → the all-rows sd with the level's own mean. Missing values
   stay missing. Share of test values by source, folds 1-8: setup 63-86%, family 14-33%, all rows 0.3-9%.
2. **Column order** handed to the learner: the PREREG table order, GEOD (8) then STATE (16); `side` numeric.
3. **Tie key** (A2): `default_rng(6000).random(N)` on ALL 34,811 OOS lots sorted by `lot_id` (string order); among
   equal scores the SMALLER key ranks first into the top group (direction not stated).
4. **G° pick**: residual of rank(score) on rank(o), rounded to 1e-9 before the tie key applies (so B1's all-equal
   residuals fall to the key). A cell with constant o would use the centred rank (0 such cells).
5. **ρ°**: 0 when either residual has no spread (range < 1e-9).
6. **Entry order o**: mid-rank of `entry_time` (microseconds) inside the cell.
7. **Holm**: adjusted p of the smaller = 2 × p, of the larger = max(that, its own p).
8. **Best session's share of Σ G_d**: best session value / sum of the 36; shown as n/a when the sum is ≤ 0.
9. **Robust columns for lot groups**: best day = the session with the largest total R (`mcf/analytics/robust.py`
   form); day t = t of the per-session mean R; best-day share n/a when the group's total R is negative.
10. **Top / rest groups** are taken over eligible sessions (all 36 are eligible, so no lot is dropped by this).
11. **Folds**: 0-indexed sorted session dates, s = 21, 26, …; train = days[:s−1] (20 sessions in fold 1), one
    purged session, test = days[s:s+5].
12. **Leg 3 order-neutral** read as "mean G° > 0" only (no t requirement), as A1 item 4 says.
13. **m(setup)** needs no fallback: the target exists only for training rows.

## 8. Match / mismatch with Analyst A
**Not possible yet.** Checked after sections 1-7 were written (2026-12-31): neither
`…/scratchpad/km03/v3_oos_scores.parquet` nor `v3_results.json` (scratch or `research/kestrel/model/`) exists, and
the remote branch holds no `v3_train.py` / `ANALYST_A.md`. No comparison was made, so there is no match verdict.
For whoever compares later: B's per-lot scores (`lot_id`, `s_w1`, `s_w2`, `s_geo`, tie key, o, covered flag) are in
`…/scratchpad/km03/replicate_b_scores.parquet` and every number above in `…/scratchpad/km03/replicate_b.json`
(per-session ρ_d, ρ°, G_d, G° included). W1 and W3 use no free choice beyond column order, so their scores should
match to rounding; W2 depends on choice 1 of section 7 (sd form, fallback levels) and P-GAP / G° on choice 3 (tie
direction), which are the likely places for small differences.
