Educational only — not financial advice

# KM-01 — Kestrel-M v1 "predict the move, not R": analyst A, the registered main run (2026-12-28)

**Verdict per the pass bar: FAIL. The move is not ranked. No lift.**

- Source: **Live** lots only (paper fills, ten journals incl. Graveyard as data, run 1, identical signals once), R on
  the LR8 cost basis, plus cached Alpaca SIP 5-minute bars. Move labels are returns measured on bars, not a simulator.
- Out of sample: 36 sessions 2026-11-04..2026-12-24, 34,811 lots, 8 walk-forward folds (the v0 folds and rows).
  OOS avg R −0.128 per lot. No session after 2026-12-24 was read; the locked block was not read.
- Pre-registration: `PREREG.md` (commit 6a5593e). Configurations run: **11** (6 model fits + 5 baselines; random = 20
  seeds as a range). Nothing else was fitted, nothing was tuned.
- Rule-change context: ARENA rules from session 2026-12-02 and LR8 costs (effective 2026-11-12, applied to every row)
  sit inside the window.
- Code: `research/kestrel/model/v1_train.py`; all numbers: `research/kestrel/model/v1_results.json`; per-lot scores:
  `/tmp/claude-0/-home-user-MCF/aae3b514-eaf8-5218-9d5c-ec02694358a8/scratchpad/v1_oos.parquet` (scratch, not in git).
- Post-registration correction (builder's, made before any score existed): the registered target columns hold the
  split price-basis repair on 195 lots (77 in OOS). Scoring `mhat60` against the literal unrepaired target gives the
  same answer (+0.028, t 1.27). The models were trained on the repaired target only.

## In plain English
1. The model trained on the 60-minute move ranks that move no better than chance allows: per-session rank correlation
   +0.027, day t 1.24, where 2.22 was needed. The 30-minute model (+0.031, t 1.66) and the R-unit model (+0.021,
   t 0.96) also miss.
2. What little there is disappears once the market's own move is taken out: +0.008, t 0.51 against the SPY-adjusted
   move. Inside longs only it is +0.010 (t 0.46) and inside shorts only −0.020 (t −0.80).
3. The score does rank the SIZE of the move (|score| vs |move| +0.068, t 4.46), which is the known direction-free
   result KQ-01, not new lift.
4. Nothing carries to realised R: `mhat60` vs LR8 R is +0.013 (t 0.53), the same as v0's `r_hat` (+0.015, t 0.59).
   Its top decile loses −0.067R per lot (−0.095R without the best day).
5. M4 reproduces v0 (+0.0153 vs v0's +0.0153), so the pipeline is the same one.

## Tests and pass bar (evaluated literally)
| test | needed | result | pass |
|---|---|---|---|
| **P1** `mhat60` vs `move60_atr`, per-session Spearman | > 0, one-sided p ≤ 0.0167 (t ≥ 2.22, 36 sessions) | +0.027, t 1.24, p 0.112, 53% of sessions > 0 | **no** |
| P2 `mhat30` vs `move30_atr` (Holm rank 1, α 0.0167) | t ≥ 2.22 | +0.031, t 1.66, p 0.053 | no |
| P3 `mhat60r` vs `move60_r` (Holm rank 3, α 0.05) | t ≥ 1.69 | +0.021, t 0.96, p 0.171 | no |
| R1 `mhat60` vs `move60_atr_adj` (SPY-adjusted) | > 0, t ≥ 2.0 | +0.008, t 0.51 | no |
| Bridge 1: Spearman vs LR8 R | > 0, t ≥ 2.0 | +0.013, t 0.53 | no |
| Bridge 2: top-decile − rest gap in R | ≥ +0.10R, t ≥ 2.0, > 0 w/o best session | +0.040R, t 0.81, +0.018 w/o best | no |
| Bridge 3: beats B4 and B5, paired | t ≥ 1.5 both | +0.010 (t 0.33) / +0.011 (t 0.35) | no |
| Bridge 5: top decile total R > 0, best-day share < 50% | | total −236.0R | no |
| Bridge 6: paired `mhat60` − `r_hat` vs R | > 0, t ≥ 1.5 | −0.003, t −0.12 | no |

Holm step-down stops at the first step (smallest p is P2 at 0.053 > 0.0167): none of the three is rejected.
P1 fails, so the registered verdict is **FAIL**. The gap decomposition was registered to run only if P1 passed and
was not run.

## Full OOS table 1 — the move targets (Live lots + bars; 36 sessions, 34,811 lots, no NaN target in OOS)
Gap = top decile of the score within a session minus the rest, in the target's units. "Top avg" is the top decile's
average target; best session = the largest top-decile sum.

| target | score | pooled Spearman | per-session Spearman | day t | sessions > 0 | top-decile gap | gap t | gap w/o best | top avg | top avg w/o best | rest avg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| move60_atr | **M2 `mhat60` (primary)** | −0.018 | **+0.027** | **1.24** | 53% | +0.018 | 1.88 | +0.014 | +0.001 | −0.005 | −0.015 |
| move60_atr | M5 `mhat60_noform` (diagnostic) | −0.042 | −0.005 | −0.25 | 42% | −0.002 | −0.22 | −0.003 | −0.028 | −0.033 | −0.013 |
| move60_atr | M6 `mhat60_shuf` (null fit) | −0.056 | −0.028 | −1.58 | 53% | −0.006 | −0.76 | −0.007 | −0.028 | −0.030 | −0.012 |
| move60_atr | B1 `b_setup_move60` | −0.007 | −0.017 | −0.91 | 50% | −0.007 | −0.78 | −0.009 | −0.028 | −0.031 | −0.012 |
| move60_atr | B3 `r_hat` (M4) as a move score | −0.032 | +0.002 | 0.08 | 56% | +0.008 | 0.75 | +0.004 | −0.004 | −0.008 | −0.014 |
| move60_atr | B4 `b_setup_avg` | −0.019 | −0.032 | −2.02 | 33% | −0.005 | −0.64 | −0.009 | −0.023 | −0.028 | −0.012 |
| move60_atr | B5 `b_shrunk` | −0.022 | −0.035 | −1.99 | 33% | −0.003 | −0.27 | −0.008 | −0.020 | −0.027 | −0.013 |
| move60_atr | M1 `mhat30` (cross-horizon) | −0.034 | +0.028 | 1.48 | 58% | +0.012 | 1.46 | +0.008 | −0.009 | −0.014 | −0.014 |
| move60_atr | M3 `mhat60r` (cross-unit) | −0.017 | +0.025 | 1.18 | 56% | +0.012 | 1.32 | +0.011 | −0.012 | −0.017 | −0.014 |
| move60_atr | B2 random, 20 seeds (range) | −0.012..+0.013 | −0.011..+0.013 | −2.20..+2.41 | | −0.006..+0.009 | | | −0.025..−0.012 | | |
| move30_atr | **M1 `mhat30`** | −0.020 | **+0.031** | **1.66** | 50% | +0.011 | 1.57 | +0.008 | −0.008 | −0.012 | −0.013 |
| move30_atr | B1 `b_setup_move30` | +0.020 | −0.004 | −0.33 | 56% | −0.007 | −1.15 | −0.009 | −0.023 | −0.026 | −0.011 |
| move30_atr | B3 `r_hat` | −0.018 | +0.008 | 0.48 | 61% | +0.006 | 0.82 | +0.003 | −0.004 | −0.008 | −0.012 |
| move30_atr | M2 `mhat60` (cross-horizon) | −0.016 | +0.023 | 1.19 | 53% | +0.013 | 1.69 | +0.009 | −0.002 | −0.008 | −0.013 |
| move30_atr | B2 random (range) | −0.008..+0.014 | −0.009..+0.013 | −1.75..+2.25 | | −0.005..+0.007 | | | −0.017..−0.010 | | |
| move60_r | **M3 `mhat60r`** | −0.023 | **+0.021** | **0.96** | 53% | +0.043 | 1.06 | +0.037 | −0.055 | −0.076 | −0.056 |
| move60_r | B1 `b_setup_move60` (ATR-unit prior) | −0.007 | −0.018 | −0.95 | 47% | −0.017 | −0.40 | −0.042 | −0.099 | −0.113 | −0.049 |
| move60_r | B3 `r_hat` | −0.033 | +0.002 | 0.08 | 58% | +0.032 | 0.78 | +0.018 | −0.018 | −0.032 | −0.055 |
| move60_r | M2 `mhat60` (cross-unit) | −0.023 | +0.023 | 1.02 | 47% | +0.060 | 1.54 | +0.048 | −0.007 | −0.028 | −0.058 |
| move60_r | B2 random (range) | −0.012..+0.013 | −0.011..+0.013 | −2.07..+2.37 | | −0.053..+0.035 | | | −0.125..−0.049 | | |
| move60_atr_adj | **R1: M2 `mhat60`** | −0.029 | **+0.008** | **0.51** | 53% | +0.011 | 1.44 | +0.007 | −0.005 | −0.011 | −0.013 |
| move60_atr_adj | M6 `mhat60_shuf` | −0.030 | −0.001 | −0.09 | 47% | +0.013 | 1.91 | +0.009 | −0.008 | −0.011 | −0.013 |
| move60_atr_adj | B1 `b_setup_move60` | −0.014 | −0.025 | −1.82 | 47% | −0.012 | −1.64 | −0.013 | −0.029 | −0.031 | −0.010 |
| move60_atr_adj | B3 `r_hat` | −0.039 | −0.006 | −0.37 | 56% | +0.000 | 0.00 | −0.003 | −0.011 | −0.014 | −0.012 |
| move60_atr_adj | B2 random (range) | −0.010..+0.011 | −0.012..+0.012 | −1.80..+2.05 | | −0.006..+0.008 | | | −0.019..−0.009 | | |

Best-session share of the top decile is not defined in any row but one: every other top-decile total is negative.
For `mhat60` vs move60_atr the total is barely above zero (+0.001 ATR per lot), so the share (5.25) has no meaning.

B1 had no prior lot of the setup on 723 OOS lots at 60 min (634 at 30 min); those take the fold's training mean.

## Full OOS table 2 — the bridge to realised LR8 R (Live, 34,811 lots, 36 sessions)
Top decile = the top 10% of lots by the score in each session. Best day = the top decile's largest daily R sum.

| score | per-session Spearman vs R (t) | top-decile − rest gap, R (t) | gap w/o best | top-decile lots | top total R | top avg R | avg R w/o best day | avg R w/o top 2 days | best-day share | day-clustered t (top decile) | paired vs v0 `r_hat` (t) | paired vs B4 (t) | paired vs B5 (t) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **M2 `mhat60`** | +0.013 (0.53) | +0.040 (0.81) | +0.018 | 3,500 | −236.0 | −0.067 | −0.095 | −0.126 | n/a (total < 0) | −1.57 | −0.003 (−0.12) | +0.010 (0.33) | +0.011 (0.35) |
| M1 `mhat30` | +0.025 (1.29) | +0.038 (0.81) | +0.005 | 3,500 | −341.3 | −0.098 | −0.143 | −0.160 | n/a | −1.56 | +0.010 (0.44) | +0.023 (0.86) | +0.024 (0.84) |
| M3 `mhat60r` | +0.009 (0.43) | +0.004 (0.11) | −0.008 | 3,501 | −478.7 | −0.137 | −0.154 | −0.174 | n/a | −2.33 | −0.006 (−0.26) | +0.007 (0.23) | +0.008 (0.25) |
| M4 `r_hat` (v0 re-fit) | +0.015 (0.59) | +0.003 (0.05) | −0.024 | 3,500 | −236.3 | −0.068 | −0.101 | −0.126 | n/a | −1.99 | — | +0.013 (0.38) | +0.014 (0.39) |
| M5 `mhat60_noform` | +0.008 (0.33) | −0.014 (−0.37) | −0.024 | 3,500 | −524.2 | −0.150 | −0.176 | −0.194 | n/a | −2.89 | −0.008 (−0.29) | +0.005 (0.20) | +0.006 (0.24) |
| M6 `mhat60_shuf` | −0.021 (−0.97) | −0.041 (−0.96) | −0.050 | 3,500 | −628.7 | −0.180 | −0.203 | −0.218 | n/a | −2.87 | −0.036 (−0.95) | −0.023 (−0.68) | −0.022 (−0.63) |
| B1 `b_setup_move60` | +0.001 (0.03) | −0.016 (−0.48) | −0.024 | 3,837 | −620.7 | −0.162 | −0.171 | −0.182 | n/a | −3.53 | −0.015 (−0.47) | −0.002 (−0.12) | −0.001 (−0.04) |
| B4 `b_setup_avg` | +0.002 (0.12) | −0.048 (−1.01) | −0.075 | 3,867 | −580.7 | −0.150 | −0.197 | −0.221 | n/a | −3.11 | −0.013 (−0.38) | — | +0.001 (0.16) |
| B5 `b_shrunk` | +0.001 (0.06) | −0.017 (−0.28) | −0.049 | 3,961 | −492.9 | −0.124 | −0.179 | −0.200 | n/a | −2.11 | −0.014 (−0.39) | −0.001 (−0.16) | — |
| B2 random, 20 seeds (range) | −0.012..+0.009 | −0.018..+0.033 | | | | −0.143..−0.098 | −0.157..−0.110 | | | −4.90..−2.46 | | | |

- The rest of the lots average −0.110R (per-session mean), all lots −0.128R. Every top decile loses money after costs.
- `mhat60`'s top decile (−0.067R) is the same as v0's `r_hat` top decile (−0.068R). They are different lots (1,124 of
  3,500 shared); the near-equal totals are a coincidence.
- M4 reproduces v0: per-session Spearman vs R +0.0153 (v0 +0.0153), top decile −0.067R, gap +0.003R.

## Calibration of the move prediction by decile (predicted → realised, Live OOS)
`mhat60`, deciles ranked inside each session (what the per-session tests see):

| decile | predicted move60 (ATR) | realised move60 (ATR) | realised move60 (R, no costs) | realised gross R | realised LR8 R |
|---|---|---|---|---|---|
| 1 (lowest) | −0.118 | −0.029 | −0.149 | −0.143 | −0.193 |
| 2 | −0.074 | −0.028 | −0.135 | −0.107 | −0.153 |
| 3 | −0.048 | −0.021 | −0.078 | −0.071 | −0.111 |
| 4 | −0.031 | −0.013 | −0.039 | −0.058 | −0.097 |
| 5 | −0.017 | −0.013 | −0.044 | −0.047 | −0.087 |
| 6 | −0.005 | −0.022 | −0.074 | −0.072 | −0.112 |
| 7 | +0.008 | −0.027 | −0.114 | −0.106 | −0.150 |
| 8 | +0.022 | −0.020 | −0.077 | −0.097 | −0.140 |
| 9 | +0.039 | −0.022 | −0.080 | −0.127 | −0.169 |
| 10 (highest) | +0.075 | +0.001 | −0.006 | −0.026 | −0.067 |

`mhat60`, deciles pooled over all OOS lots (across sessions):

| decile | predicted (ATR) | realised move60 (ATR) | realised LR8 R |
|---|---|---|---|
| 1 | −0.144 | −0.018 | −0.131 |
| 2 | −0.073 | −0.032 | −0.163 |
| 3 | −0.047 | −0.018 | −0.125 |
| 4 | −0.029 | −0.014 | −0.100 |
| 5 | −0.016 | −0.010 | −0.067 |
| 6 | −0.004 | −0.008 | −0.069 |
| 7 | +0.008 | −0.007 | −0.102 |
| 8 | +0.022 | −0.015 | −0.120 |
| 9 | +0.043 | −0.029 | −0.173 |
| 10 | +0.092 | −0.041 | −0.229 |

- Predictions span −0.14..+0.09 ATR; realised moves stay between −0.04 and 0.00 ATR in every decile. The model is
  badly over-spread (sd of prediction 0.065 against a pooled Pearson of −0.022 with the realised move).
- Pooled, the highest predicted decile has the WORST realised move and R. The pooled ranking is inverted (pooled
  Spearman −0.018); only the within-session top decile stands out (+0.001 ATR), and that is not significant.
- Both ends lose more than the middle (an inverted U). That is the size pattern of item 3 above: big predicted moves
  in either direction mark volatile lots, and those lose more.
- `mhat30` (within session): predicted −0.087 → realised −0.021; predicted +0.046 → realised −0.008. Pooled top decile:
  predicted +0.060 → realised −0.034.
- `mhat60r` (within session): predicted −0.44R → realised −0.18R; predicted +0.31R → realised −0.06R. Pooled top
  decile: predicted +0.36R → realised −0.23R.
- All decile tables are in `v1_results.json` under `calibration`.

## Descriptive (no configuration, no verdict)
Average signed move after entry, OOS, pooled over 34,811 Live lots:

| quantity | mean per lot | day t | w/o best day | w/o top 2 days | best-day share |
|---|---|---|---|---|---|
| move30_atr | −0.015 | −3.87 | −0.016 | −0.017 | n/a (total < 0) |
| move60_atr | −0.019 | −2.67 | −0.022 | −0.024 | n/a |
| move60_atr_adj (SPY-adjusted) | −0.015 | −3.13 | −0.017 | −0.019 | n/a |
| move60_r (no costs) | −0.079 | −2.43 | −0.090 | −0.096 | n/a |
| r_gross | −0.085 | −2.95 | −0.092 | −0.097 | n/a |
| r (LR8) | −0.128 | −4.77 | −0.135 | −0.140 | n/a |

The average lot moves slightly AGAINST its side in the 30 and 60 minutes after entry, before any stop, target or
cost. The by-family table (40 families with ≥ 15 active days and ≥ 30 lots, alphabetical, no ranking, no verdict) is
in `v1_results.json` under `descriptive.by_family_alphabetical`.

## Pre-listed skeptic checks computed in the same run (PREREG §9; none can change the verdict)
| check | result |
|---|---|
| 1. Permutation audit (31 features) | no feature removes more than 0.03 from P1; largest drop 0.009 (`spy_vs_open`). No leak signature. |
| 1. Missingness audit | no missing-vs-present difference beyond noise (largest: `tgt_r` on R, t 1.20). |
| 1. Null fit M6 | **outside the random range, on the negative side**: −0.028 (t −1.58) vs −0.011..+0.013. See concerns. |
| 2. Overlap | feature bar end ≤ t0 < first label bar end; label bar end ≤ session close; train days before test days: asserted. |
| 3a. One row per symbol-day-side (20,694 rows) | +0.036, t 1.40 |
| 3b. First lot per symbol-day-side | +0.029, t 1.27 |
| 4. Longs only / shorts only | +0.010 (t 0.46) / −0.020 (t −0.80). Top decile is 52.7% long vs 53.0% of all lots. |
| 5. Size only | `mhat60` vs \|move\| −0.060 (t −4.00); \|`mhat60`\| vs \|move\| +0.068 (t 4.46). KQ-01 re-found. |
| 6a. Entries from 15:00 dropped | P1 +0.027, t 1.19; vs R +0.012, t 0.52 |
| 6b. `trunc_60` lots dropped | P1 +0.025, t 1.11; vs R +0.010, t 0.43 |
| 6c. Two early-close sessions dropped | P1 +0.030, t 1.30; vs R +0.013, t 0.56 |
| 7. Before 12-02 (19 sessions) / ARENA from 12-02 (17) | P1 +0.031 (t 0.97) / +0.024 (t 0.74); vs R +0.001 (t 0.04) / +0.025 (t 0.67) |
| 8. Graveyard lots dropped from scoring (22,184 lots) | P1 +0.026, t 1.00; vs R +0.013, t 0.54 |
| 9. Horizon agreement | same sign at 30 and 60 min (+0.031 / +0.027); the two scores correlate 0.72. |
| Literal PREREG target, no basis repair (scoring only) | P1 +0.028, t 1.27 |

Rows 6d (stale lots) and the split-fix-dropped sensitivity are in `v1_results.json` (`skeptic.6_late_truncation`).
I did not copy those two into this table. SPY's open-to-close return per session is not in the dataset, so the §9.4
"next to SPY's session return" column was not produced; the JSON holds the top decile's long share per session.

## Concerns
1. **The null fit is not inside the random range.** M6 (target shuffled within each training session) scores −0.028
   on P1, further from zero than any of the 20 random seeds and as large in size as the real model's +0.027. A
   shuffled-target model still learns each session's average move from the features, so it is not a pure null, and
   model scores are clustered by symbol and setup in a way random numbers are not. Either way the honest noise band
   for a fitted score is at least ±0.03, and the real model's +0.027 sits inside it.
2. Random scores alone reach day t of −2.2..+2.4 on these 36 sessions, so a day t under 2 is ordinary here.
3. The top-decile gap of `mhat60` on the move (+0.018 ATR, t 1.88; +0.014 w/o best session) is the closest thing to a
   signal. It is not a registered test, it is below t 2, and it shrinks to +0.011 (t 1.44) once SPY is removed.
4. `dist_vwap_atr` is wrong on the 195 split lots (left as v0 has it). The audit shows it does not carry the result.
5. One market stretch, 36 sessions, paper fills; the last fold is a single session.

## What is worth keeping
- The descriptive line is the most useful number here: lots move against their side by about 0.02 ATR in the first
  hour, before stop geometry and costs. The entry itself is slightly adverse on average; geometry is not what hides
  an edge.
- v0's reading stands on a second, geometry-free target: the entry features rank the size of the move and not its
  direction.

Report only. No filter, gate, exit or size change is proposed. Nothing was committed.
