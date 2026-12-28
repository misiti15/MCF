Educational only — not financial advice

# KM-01 — Analyst B: blind independent replication (2026-12-28)

**Verdict (my numbers): FAIL — P1 does not pass. The entry features do not rank the signed 60-minute move. No lift.**

Written from PREREG.md alone (commit 6a5593e); `v1_train.py`, `ANALYST_A.md` and `v1_results.json` were not opened.
Code: `replicate_b.py` (this folder). Numbers: `results/replicate_b.json`. Nothing committed.
Source for every number: **Live** lots (paper fills, 10 journals incl. Graveyard as data, identical signals once)
+ Alpaca SIP 5-minute bars. R = LR8 after costs. No simulator. OOS = 36 sessions 2026-11-04..2026-12-24,
34,811 lots, 8 folds. Run with `OMP_NUM_THREADS=1`.

**Rule-change context:** ARENA from session 2026-12-02 (1R = 0.125% equity, −2R per-setup stop everywhere, −20R halt,
SHOCK-V, cost filter 0.15R) sits inside the OOS window; LR8 costs effective 2026-11-12 (LR8 basis on every row).

## 1. Targets recomputed from the bar cache vs the builder's columns
Recomputed from `m5.parquet` + the lot's entry time / entry fill / side / stop (ATR$ = atr_pct_prior/100 × prev_close),
with my own split-basis detection (entry fill outside the containing bar's low/high by > 3%, ratio snapped to k or 1/k).

| target | lots (mine / builder) | NaN mismatch | Pearson | Spearman | max abs diff |
|---|---|---|---|---|---|
| move60_atr (primary) | 47,820 / 47,820 | 0 | 1.000 | 1.000 | 0.0 |
| move30_atr | 47,820 / 47,820 | 0 | 1.000 | 1.000 | 0.0 |
| move60_r | 47,820 / 47,820 | 0 | 1.000 | 1.000 | 0.0 |
| move60_atr_adj (SPY-adjusted) | 47,820 / 47,820 | 0 | 1.000 | 1.000 | 0.0 |
| move60_atr_raw / move30_atr_raw / move60_r_raw (literal PREREG) | 47,820 / 47,820 | 0 | 1.000 | 1.000 | 0.0 |
| r_gross | 47,822 / 47,822 | 0 | 1.000 | 1.000 | 0.0 |
| px_factor | 47,822 / 47,822 | 0 | 1.000 | 1.000 | 0.0 |

- **No disagreement with the builder.** Split-basis lots: 195 by my detection, 195 by the builder, same rows, same 17
  symbols, same factors. trunc_60 578 = 578, stale_60 13 = 13, trunc_30 155, stale_30 4. NaN targets: 2 lots.
- The split repair is needed: literal move60_atr has std 4.66 and max |value| 294.7 ATR; repaired std 0.203, max 2.42.
  It is a post-registration correction (recorded as such); it does not move the result (section 4).
- One bug of my own, fixed before these numbers: my first run dropped the 35 Live lots traded in SPY itself
  (I had excluded SPY bars from the stock-label lookup). See section 5 for what that run showed.

## 2. Primary test P1 and the confirmatory family (Y = the model's own target, unclipped)
Pass level for P1: day t ≥ 2.22 (Bonferroni α/3, 36 sessions).

| test | per-session Spearman | day t | one-sided p | sessions > 0 | pooled Spearman | top-decile − rest gap (t) | gap w/o best session |
|---|---|---|---|---|---|---|---|
| **P1: M2 `mhat60` vs move60_atr** | **+0.0275** | **1.24** | 0.112 | 53% | −0.018 | +0.018 ATR (1.88) | +0.015 |
| P2: M1 `mhat30` vs move30_atr | +0.0307 | 1.66 | 0.053 | 50% | −0.020 | +0.011 ATR (1.57) | +0.008 |
| P3: M3 `mhat60r` vs move60_r | +0.0206 | 0.96 | 0.171 | 53% | −0.023 | +0.043 R (1.06) | +0.037 |
| R1: `mhat60` vs move60_atr_adj | +0.0078 | 0.51 | 0.307 | 53% | −0.029 | +0.011 ATR (1.44) | +0.007 |
| M6 null (labels shuffled in training) | +0.0121 | 0.68 | | 61% | −0.007 | −0.005 | −0.006 |
| B1 setup's prior mean move | −0.0171 | −0.91 | | 50% | −0.007 | −0.007 | −0.009 |
| B3 `r_hat` vs move60_atr | +0.0015 | 0.08 | | 56% | −0.032 | +0.008 | +0.004 |
| B2 random, 20 seeds (range) | −0.011..+0.013 | −2.20..+2.41 | | | | −0.006..+0.009 | |

- **P1 fails** (t 1.24 vs 2.22 needed). Holm: P2 p 0.053 > 0.0167, so none of P1 / P2 / P3 passes.
- **R1 does not hold** (+0.008, t 0.51): what little there is shrinks by about 70% once SPY's move is taken out.
- Top decile by `mhat60` (3,500 lots): avg signed move60 +0.001 ATR, −0.005 w/o best session, −0.010 w/o top 2
  sessions, day-clustered t 0.29; total +3.7 ATR with the best session (2026-11-06) larger than the whole total
  (share > 100%). Rest: −0.015 ATR.
- The M6 null (+0.012) sits inside the random range; P1 (+0.028) sits above the random range of means but its day t
  (1.24) is well inside the random range of t (−2.20..+2.41).
- Size-only check (KQ-01): |`mhat60`| vs |move60_atr| per-session Spearman **+0.068, day t 4.46** (75% of sessions > 0);
  signed `mhat60` vs |move| −0.060 (t −4.00). The model learns how BIG the move is, not which WAY. KQ-01 re-found,
  not lift.
- Within side: longs only +0.010 (t 0.46), shorts only −0.020 (t −0.80).
- Horizon agreement: M1 and M2 have the same sign and similar size (+0.031 / +0.028); neither is significant.

## 3. The R-bridge (Y = realised LR8 R, all 34,811 OOS lots; OOS avg −0.128R, day t −4.77, −0.135 w/o best day)
| score | per-session Spearman (day t) | top-decile − rest gap (t) | gap w/o best | top-decile avg R | w/o best day | w/o top 2 days | best-day share | top-decile day t |
|---|---|---|---|---|---|---|---|---|
| **`mhat60`** | **+0.0127 (0.53)** | +0.040R (0.81) | +0.018 | −0.067 | −0.096 | −0.126 | n/a (total −236R) | −1.57 |
| `mhat30` | +0.0252 (1.29) | +0.038R (0.81) | +0.005 | −0.098 | −0.143 | −0.160 | n/a (total −341R) | −1.56 |
| `mhat60r` | +0.0094 (0.43) | +0.004R (0.11) | −0.008 | −0.137 | −0.154 | −0.174 | n/a (total −479R) | −2.33 |
| M4 `r_hat` (v0 re-fit) | +0.0153 (0.59) | +0.003R (0.05) | −0.024 | −0.068 | −0.101 | −0.126 | n/a (total −236R) | −1.99 |
| B4 setup running avg | +0.0024 (0.12) | −0.048R (−1.01) | −0.075 | −0.150 | −0.197 | −0.221 | n/a (total −581R) | −3.11 |
| B5 shrunk avg | +0.0014 (0.06) | −0.017R (−0.28) | −0.049 | −0.124 | −0.179 | −0.200 | n/a (total −493R) | −2.12 |
| random, 20 seeds (range) | −0.012..+0.009 | | | | | | | |

**M4 reproduces v0:** per-session Spearman vs r +0.0153 (v0 +0.015), gap +0.003R (t 0.05), top decile −0.0675R — the
same as V0_RESULTS.md, so my walk-forward is the v0 walk-forward.

Paired per-session Spearman difference (vs r): `mhat60` − `r_hat` **−0.003 (t −0.12)**; − B4 +0.010 (t 0.33);
− B5 +0.011 (t 0.35).

| bridge item | needed | mine | pass |
|---|---|---|---|
| 1 | Spearman vs r > 0, day t ≥ 2.0 | +0.013, t 0.53 | no |
| 2 | gap ≥ +0.10R, t ≥ 2.0, > 0 w/o best | +0.040R, t 0.81, +0.018 | no |
| 3 | beats B4 and B5, paired t ≥ 1.5 | t 0.33 / 0.35 | no |
| 5 | top-decile total R > 0, best-session share < 50% | total −236R | no |
| 6 | `mhat60` − `r_hat` > 0, t ≥ 1.5 | −0.003, t −0.12 | no |

Bridge: 0 of 5. The move-trained score is no better at ranking R than the v0 R-trained score, and both sit at the
edge of the random range.

## 4. Sensitivities of P1 (reported; none can upgrade a verdict)
| variant | lots | per-session Spearman | day t |
|---|---|---|---|
| registered (repaired labels) | 34,811 | +0.0275 | 1.24 |
| 77 OOS split-basis lots dropped | 34,734 | +0.0276 | 1.24 |
| literal-PREREG label as Y, model trained on repaired | 34,811 | +0.0283 | 1.27 |
| literal-PREREG label for training AND scoring | 34,811 | +0.0297 | 1.36 |
| builder's move60_atr column as Y | 34,811 | +0.0275 | 1.24 |
| trunc_60 lots dropped | 34,371 | +0.0246 | 1.11 |
| entries ≥ 15:00 dropped | 34,505 | +0.0265 | 1.19 |
| two early-close sessions dropped | 33,843 (34 sessions) | +0.0298 | 1.30 |
| stale_60 lots dropped | 34,801 | +0.0276 | 1.24 |
| Graveyard lots dropped from scoring | 22,184 | +0.0264 | 1.00 |
| OOS before 2026-12-02 | 23,889 (19 sessions) | +0.0310 | 0.97 |
| OOS from 2026-12-02 (ARENA) | 10,922 (17 sessions) | +0.0235 | 0.74 |

The split repair decides nothing: with the literal labels the verdict is the same FAIL (t 1.27 / 1.36). Bridge with
the split lots dropped: +0.0128 (t 0.53), gap +0.040R (t 0.80).

Descriptive, pooled OOS signed move after entry (Live): move30_atr −0.015 (day t −3.87, −0.016 w/o best day);
move60_atr −0.019 (day t −2.67, −0.022 w/o best day, −0.024 w/o top 2); move60_r −0.079 (day t −2.43, −0.090 w/o best
day). Best-day share n/a (totals negative). On average the stock moved slightly AGAINST the lot in the hour after entry.

## 5. Fragility note (from my own bug, worth keeping)
My first run wrongly left out the 35 SPY lots (14 in training, 21 in the OOS window, 0.07% of rows). On that run P1
was **+0.0214 (t 1.00)** and the bridge Spearman **+0.0044 (t 0.19)**, against +0.0275 (t 1.24) and +0.0127 (t 0.53)
with them in. A 0.07% change in rows moved the headline by about a quarter of its size: the score is mostly fit noise,
which is what a t near 1 says. Analyst A's numbers should match the corrected run (all 47,822 rows); differences in
the third decimal would not be surprising if any tie-breaking or thread setting differs.

## 6. Not run / not shown here
- M5 (no-form diagnostic), the permutation leak audit, the missingness audit, the symbol-day-side collapse and the
  per-family descriptive table are analyst A's / the skeptic's; my task was the primary configuration and the bridge.
- The gap decomposition is registered to run only if P1 passes. P1 fails, so it decides nothing; the JSON carries it
  for completeness (top-decile − rest: move60_r +0.060R, r_gross +0.039R, r +0.040R; none with day t ≥ 2).
- No filter, gate, skip rule, exit or size change is proposed. Report-only.
