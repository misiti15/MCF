Educational only — not financial advice

# KM-03 skeptic: statistics (2026-12-31)

**Verdict: FAIL (PREREG section 8: leg 1 holds for neither W1 nor W2). The scorer's verdict HOLDS.** Every number
I re-computed with my own metric code matches analyst A's (largest difference 1e-17). The verdict survives every
attack tried here. Four parts of the write-ups are weaker than written, and one argument is wrong:

1. **The minimum detectable effect was understated about 2×.** It was taken from random scores. A fitted score's
   session values are 1.4-2.0× as spread as a random score's, so the honest MDE is rank skill 0.034-0.038 (not
   0.018) and gap 0.043-0.051R (not 0.032R). "No rank skill" is therefore **not** shown absent: a true rank skill
   of 0.02 would be found only 1 time in 3. "No +0.05R gap" **is** still informative: the 95% range of the gap
   ends at +0.026R (W1) and +0.038R (W2).
2. **A lot-level permutation test would have passed both primaries** (p 0.002 and 0.001). It is the wrong test:
   it treats sessions as fixed. The registered day t is the right one and is calibrated at the real cells.
3. **The geometry control's R gap (+0.030R) is one family.** Without GEN lots it is −0.011R (t −0.52). Its rank
   skill is broad (+0.038, t 2.62 without GEN). The gap also does not survive a correction over the registered
   cells (Holm 1.0, BH 0.19); the rank skill does.
4. **No score picks winners.** The top quarter by W3 wins 0.2 points LESS often than the rest (t −0.33); W2 +0.2
   points; W1 −2.0 points (t −2.00). The rank skill that exists is in the SIZE of R, not its sign: the scores
   lean toward lots whose R is small in absolute size, and with an average R below zero that alone lifts R.
5. **None of analyst C's time-of-day, family or setup pockets survives a false-discovery correction** (best
   q 0.069); its single-column table does (8 of 26, re-computed).

Source for every number: **Live** lots (paper fills), R after LR8 costs (trades.meta basis), out of sample,
walk-forward by session date, 36 sessions 2026-11-04..2026-12-24, 1,576 eligible (setup, session) cells, 31,301
lots, 243 setups, 8,018 top-quarter lots. Rule-change context: ARENA from session 2026-12-02 is inside the window
(19 sessions before, 17 from); LR8 costs effective 2026-11-12 (the LR8 basis is on every row). Nothing after
2026-12-24 was loaded, the locked block was not read, no Alpaca request was made.
**Post-hoc fits: 0.** Post-hoc numbers with a t in this file's JSON: 1,458 (all descriptive; none decides anything).
Report only: nothing here is a filter, gate, cap or skip rule, and a within-setup score is never a live per-setup
filter (rule 26 STOP2). An entry-order effect inside cells is a selection effect of the latch, not a forecast.

Code: `skeptic_stats.py` (this folder). Output (scratch, not in git):
`/tmp/claude-0/-home-user-MCF/7797cdf6-46b3-5937-af25-612b7766e19a/scratchpad/km03/skeptic_stats/skeptic_stats.json`.

Terms: ρ_d = lot-weighted rank correlation of score and R inside cells, one value per session; ρ° = the same with
entry order taken out; G_d = top quarter minus rest inside the cell, R per lot; G° = its order-neutral form.
"w/o best 1 / 2" = mean without the best one / two sessions; "share" = best session's share of the sum.

## Claims

| # | claim (who) | result |
|---|---|---|
| 1 | Analyst A's headline numbers are right (A, B, C) | **HELD** — exact match, independent code |
| 2 | Verdict FAIL: leg 1 holds for neither primary (A, B) | **HELD** |
| 3 | The metrics are unbiased under the null at the real cell sizes (PREREG A0) | **HELD** |
| 4 | The day t is honest; the session is the right error unit (PREREG) | **HELD** — and it matters: lot-level tests overstate 2× |
| 5 | MDE: rank skill 0.018, gap 0.032R (A, B) | **BROKEN** — 0.034-0.038 and 0.043-0.051R at the fitted scores' own spread |
| 6 | "The gap MDE is below the +0.05R bar, so the leg-3 miss is not a sample-size miss" (A) | **WEAKENED** — the argument is wrong for W1 (MDE 0.051R), the conclusion stands (95% range ends at +0.026R / +0.038R) |
| 7 | Leg 1 raw fails; W2 misses narrowly (t 1.92) (A, B) | **HELD** — the near miss is GEN and one session; no clustering choice rescues W1 |
| 8 | Order-neutral ρ° > 0 for both primaries (t 2.19 / 3.06) (A, B) | **HELD** for W2 (every clustering, t ≥ 2.6); **WEAKENED** for W1 (t 1.69-2.19 by block; 1.91 w/o best session) |
| 9 | Leg 2 fails: neither primary beats geometry + cost (A, B) | **HELD** |
| 10 | "Both 24-column models are worse than W3" (A) | **WEAKENED** — "not better" holds; "worse" is not shown (paired t −1.37..−2.01, Holm 1.0) |
| 11 | "State columns add nothing" (A) | **WEAKENED** — W2 carries rank information W3 does not (partial ρ° +0.034, t 2.76, post-hoc); it never reaches R |
| 12 | Leg 3 fails: no primary gap in R (A, B) | **HELD** — and tight enough to exclude +0.05R |
| 13 | W3 (geometry + cost) ranks inside setups: ρ_d +0.043, t 4.51 (A, B, C) | **HELD** — survives Holm over 329 registered cells, every clustering, every carry line |
| 14 | W3 reaches R: G_d +0.030R, t 2.49 (A, B) | **WEAKENED** — one family (GEN); −0.011R without it; Holm 1.0 |
| 15 | W3's lift is "clear only from ARENA" (A, C) | **WEAKENED** — the halves differ at p 0.007 (rank skill) uncorrected, 0.23 after correction over the 32 half-comparisons |
| 16 | Entry order (B1) shows the latch selection from ARENA (A) | **HELD** as a description (from ARENA +0.051, t 3.60); the half difference has p 0.042 uncorrected |
| 17 | W3's skill is "friction per R, not direction" (C) | **HELD and sharpened** — not LR8 cost arithmetic (80% of the rank skill is there before costs); it is R-unit scale, with no win-rate gap |
| 18 | Single columns inside cells: 8 of 26 pass Holm (C) | **HELD** — re-computed, same values; all 8 hold under two-way clustering and without GEN |
| 19 | "atr_pct_prior / stop_pct_dec alone give a bigger gap than either fitted primary" (C) | **WEAKENED** — the gap is +0.08R in cells with a negative mean R and +0.02R (t 0.7) in the others: mostly a scale effect; on gross R neither survives BH |
| 20 | Time-of-day, family, tercile, score-spread and busiest-setup pockets (C) | **BROKEN as findings** — 0 of 80 time-of-day cells, 0 of 480 busiest-setup cells and 0 family cells pass BH at 0.05 |
| 21 | Counts: A "11 configurations, post-hoc 1"; C "494 numbers" (A, C) | **WEAKENED** — A's JSON holds 329 cells with a t; C's JSON holds 1,204 |

## 1. Reproduction (claim 1)

Independent, vectorised metric code on analyst A's per-lot score file. Largest absolute difference from
`v3_results.json` over 8 scores × 4 metrics: 1e-17.

| score | ρ_d (day t; one-sided p) | w/o best 1 / 2; share | 95% range | ρ° (day t) | G_d R per lot (day t) | w/o best 1 / 2; share | 95% range | G° (day t) |
|---|---|---|---|---|---|---|---|---|
| W1 `s_w1` (primary) | +0.0183 (1.40; 0.085) | +0.0141 / +0.0103; 25% | −0.008..+0.045 | +0.0289 (2.19) | −0.0101 (−0.57) | −0.0176 / −0.0233; n/a | −0.046..+0.026 | −0.0070 (−0.42) |
| W2 `s_w2` (primary) | +0.0228 (1.92; 0.031) | +0.0191 / +0.0156; 18% | −0.001..+0.047 | +0.0338 (3.06) | +0.0081 (0.54) | +0.0030 / −0.0021; 64% | −0.022..+0.038 | +0.0068 (0.50) |
| W3 `s_geo` (control) | +0.0427 (4.51; <0.001) | +0.0394 / +0.0364; 10% | +0.024..+0.062 | +0.0490 (5.17) | +0.0301 (2.49) | +0.0265 / +0.0231; 14% | +0.006..+0.055 | +0.0364 (2.45) |
| B1 `s_early` (no fit) | +0.0230 (1.72; 0.047) | +0.0189 / +0.0151; 20% | −0.004..+0.050 | 0 by construction | +0.0218 (1.56) | +0.0159 / +0.0105; 29% | −0.007..+0.050 | −0.0035 (−0.28) |

Holm over the registered primary family {W1, W2}: 0.085 / 0.063. Leg 1 fails for both.

Top group (8,018 lots, 36 sessions; descriptive, setup mix differs; best-day share n/a on every row because every
total is negative): avg R / w/o best day / w/o top 2 days / day-clustered t —
W1 −0.143 / −0.152 / −0.158 / −3.84; W2 −0.129 / −0.133 / −0.141 / −3.95; W3 −0.115 / −0.126 / −0.132 / −2.75;
B1 −0.120 / −0.126 / −0.131 / −2.99. Rest groups (23,283 lots): W1 −0.127 / −0.136 / −0.141 / −4.01;
W2 −0.132 / −0.141 / −0.146 / −4.03; W3 −0.137 / −0.144 / −0.149 / −4.64; B1 −0.135 / −0.144 / −0.148 / −4.46.
From ARENA (2,383 top lots, 17 sessions): W1 −0.048 / −0.069 / −0.088 / −0.95; W2 −0.031 / −0.043 / −0.057 /
−0.68; W3 −0.005 / −0.017 / −0.030 / −0.13. **No top group is positive in any half.**

## 2. Is the metric biased under the null at the real cell sizes? No (claims 3, 4)

| null (real cells, real R) | draws | mean ρ_d | sd of the 36-session mean | day t ≥ 2.0 (nominal 2.7%) | \|t\| ≥ 2 (nominal 5.3%) | mean G_d | sd | day t ≥ 2.0 |
|---|---|---|---|---|---|---|---|---|
| score permuted inside each cell | 2,000 | +0.0000 | 0.0067 | 2.8% | 5.4% | +0.0002R | 0.0111R | 3.0% |
| order-neutral forms, same draws | 2,000 | −0.0000 | 0.0069 | 2.4% | 4.4% | +0.0006R | 0.0109R | 2.5% |
| R shuffled over the whole OOS window, W1 / W2 / W3 scores fixed | 300 each | −0.0005 / −0.0003 / −0.0002 | 0.0067-0.0070 | 2.3% / 3.3% / 3.3% | 5.0% / 6.0% / 5.3% | −0.0011 / +0.0004 / −0.0012R | 0.013R | 3.0% / 2.3% / 1.7% |
| R shuffled inside each session across cells | 300 each | −0.0003 / +0.0002 / −0.0004 | 0.0065-0.0067 | 1.3% / 2.7% / 1.0% | 5.0% / 4.3% / 3.0% | ≈ 0 | 0.012R | 2.7% / 1.0% / 0.7% |

- Both metrics are centred on zero with cells of 5-6 lots, k = 1 cells (164) and tied scores included. G° has a
  null mean of +0.0006R (0.05 null sd): negligible.
- **The day t is calibrated** for an information-free score: 5.4% two-sided against 5.3% nominal.
- Analyst A's 60 refits on shuffled targets (scores that have a fitted structure but no information):
  \|day t\| ≥ 2 on ρ_d in 5 of 60 (N1 4 of 30, N2 1 of 30; 3.2 expected). Mild, and on ρ° 3 of 60. The 20
  registered random seeds held 3 of 20 on ρ_d (seed 5006: t 3.65), a tail draw: the 2,000-draw table above is
  the reference.
- **A lot-level permutation p is not a valid test here.** Against the "score permuted inside cells" null, W1's
  ρ_d has p 0.0025, W2's 0.0010, B1's 0.0010: all three would "pass". The reason is in the spread of the session
  values: random score 0.031-0.052 (sd of the 36 values), shuffled-target refit 0.055 (median), W3 0.057,
  W2 0.071, W1 0.078, W4 0.084. A fitted score is the same function of the same tape for every lot of a session,
  so its within-cell correlation with R swings by session (analyst C's shared-tape fault is one visible part).
  Sessions are random effects; the permutation holds them fixed. The session-level sign-flip p agrees with the
  day t: W1 0.083, W2 0.029 (Holm 0.059), W3 < 0.0001.
- Rank against the null refits (ρ_d): W1 3rd of 31 against N1 (1.5 null sd), 2nd against N2; W2 1st against
  both (1.9 / 2.3 null sd); W3 1st (3.6 / 4.7). On G_d: W1 25th-26th, W2 14th-15th, W3 4th / 2nd.

## 3. Session, block, setup and two-way clustering (claims 4, 7, 8, 13)

The estimate is the registered one in every column (session-equal, lot-weighted inside the session); only the
standard error changes. Sandwich errors on the cell values; two-way = session + setup − cell
(Cameron-Gelbach-Miller). t values:

| statistic | value | session (registered) | fold (8) | ISO week (8) | setup (243) | family | two-way session × setup | two-way session × family | lag-1 autocorr | Newey-West (3 lags) | session bootstrap 95% |
|---|---|---|---|---|---|---|---|---|---|---|---|
| W1 ρ_d | +0.0183 | 1.40 | 1.00 | 1.56 | 1.97 | 1.88 | 1.38 | 1.57 | −0.14 | 1.53 | −0.008..+0.043 |
| W1 ρ° | +0.0289 | 2.19 | 1.69 | 2.08 | 3.24 | 3.88 | 2.14 | 2.73 | −0.05 | 2.29 | +0.004..+0.054 |
| W1 G_d | −0.0101R | −0.57 | −0.35 | −0.52 | −0.74 | −0.69 | −0.57 | −0.60 | +0.11 | −0.50 | −0.044..+0.024 |
| W2 ρ_d | +0.0228 | 1.92 | 2.20 | 2.14 | 2.63 | 2.46 | 1.94 | 1.99 | −0.14 | 2.13 | +0.000..+0.045 |
| W2 ρ° | +0.0338 | 3.06 | 4.00 | 3.35 | 3.96 | 6.50 | 3.08 | 4.59 | −0.14 | 3.45 | +0.012..+0.055 |
| W2 G_d | +0.0081R | 0.54 | 0.79 | 0.47 | 0.64 | 0.67 | 0.56 | 0.65 | −0.23 | 0.61 | −0.021..+0.036 |
| W3 ρ_d | +0.0427 | 4.51 | 3.49 | 3.75 | 4.80 | 3.92 | 4.19 | 3.96 | +0.05 | 4.02 | +0.025..+0.061 |
| W3 ρ° | +0.0490 | 5.17 | 4.98 | 4.68 | 5.90 | 5.52 | 5.07 | 5.39 | −0.13 | 5.06 | +0.032..+0.068 |
| W3 G_d | +0.0301R | 2.49 | 3.22 | 4.02 | 2.22 | 1.60 | 2.24 | 1.72 | −0.30 | 3.26 | +0.007..+0.053 |
| W3 G° | +0.0364R | 2.45 | 3.77 | 3.13 | 3.03 | 2.35 | 2.38 | 2.17 | −0.27 | 3.03 | +0.008..+0.065 |
| B1 ρ_d | +0.0230 | 1.72 | 1.31 | 1.33 | 1.82 | 1.28 | 1.52 | 1.29 | +0.23 | 1.38 | −0.004..+0.048 |
| W1 − W3 ρ_d | −0.0244 | −1.75 | −1.23 | −1.52 | −2.45 | −2.68 | −1.76 | −2.25 | +0.02 | −1.67 | −0.052..+0.002 |
| W1 − W3 G_d | −0.0402R | −2.01 | −1.60 | −1.98 | −2.54 | −3.04 | −2.00 | −2.51 | −0.06 | −1.95 | −0.079..−0.002 |
| W2 − W3 ρ_d | −0.0200 | −1.37 | −1.86 | −2.83 | −1.93 | −4.10 | −1.35 | −2.07 | −0.18 | −1.94 | −0.048..+0.010 |
| W2 − W3 ρ° | −0.0152 | −1.09 | −1.76 | −1.89 | −1.43 | −2.34 | −1.07 | −1.57 | −0.26 | −1.52 | −0.042..+0.012 |

- **The session is the binding unit.** Setup- and family-clustered t values are larger than the session t almost
  everywhere, and the two-way t is within 0.1-0.3 of the session t: there is no extra setup-level dependence the
  registered test missed. Session values are not autocorrelated (lag-1 −0.30..+0.23, none significant at 36).
- **W1 leg 1 fails under every error model** (1.00-1.97). **W2 leg 1** is 1.92-2.20 by session, fold, week and
  two-way and 2.5-2.6 only when sessions are ignored. A t of 2.2 on 8 blocks (7 df) has a one-sided p of 0.03,
  no better than the registered 0.031, so no honest clustering crosses the Holm line (0.025).
- Equal weight per setup instead of per session (169 setups with ≥ 30 covered lots; t over setups ignores that
  setups share sessions and is overstated): ρ_d W1 +0.028 (t 2.61; 56.8% of setups above 0, sign p 0.09),
  W2 +0.017 (t 1.49; 56.2%, p 0.12), W3 +0.042 (t 4.03; 62.7%, p 0.001). Over 39 family means: W1 t 1.37,
  W2 0.61, W3 1.22. Gap by setup: W1 +0.005R (t 0.32), W2 −0.009R (t −0.52), W3 +0.039R (t 2.63), median +0.002R,
  50.3% of setups above 0. The primaries do not rank better under a setup-equal reading either.

## 4. Carry: one day, one setup, one family, one fold (claims 7, 8, 13, 14)

Busiest setups by covered lots: CWT14-failbrk-orl-p05-long 1,251, RW7-gapdn-bounce-early-short-FD 1,049, a GEN
setup 687. Busiest families: GEN 12,294 lots (39%), CWT14 6,161 (20%), L3 2,346. Value (day t):

| statistic | all | w/o best session | w/o top 2 sessions | leave-one-session-out t range | w/o busiest setup | w/o 10 busiest setups | w/o GEN | w/o CWT14 | GEN only | leave-one-fold-out t range |
|---|---|---|---|---|---|---|---|---|---|---|
| W1 ρ_d | +0.0183 (1.40) | +0.0141 (1.11) | +0.0103 (0.82) | 1.11..1.84 | +0.0182 (1.38) | +0.0193 (1.30) | +0.0174 (1.04) | +0.0272 (2.00) | +0.0357 (2.25) | 0.50..2.54 |
| W1 ρ° | +0.0289 (2.19) | +0.0245 (1.91) | +0.0207 (1.64) | 1.91..2.66 | +0.0294 (2.18) | +0.0326 (2.22) | +0.0341 (2.37) | +0.0360 (2.55) | +0.0379 (2.43) | 1.42..3.65 |
| W1 G_d | −0.0101R (−0.57) | −0.0176 (−1.07) | −0.0233 (−1.47) | −1.07..−0.28 | −0.0076 (−0.44) | −0.0044 (−0.24) | −0.0154 (−0.65) | +0.0023 (0.13) | +0.0207 (0.94) | −1.83..0.64 |
| W2 ρ_d | +0.0228 (1.92) | +0.0191 (1.65) | +0.0156 (1.37) | 1.65..2.64 | +0.0213 (1.85) | +0.0255 (2.14) | **+0.0140 (0.80)** | +0.0250 (2.14) | +0.0282 (2.03) | 1.36..2.53 |
| W2 ρ° | +0.0338 (3.06) | +0.0300 (2.81) | +0.0269 (2.55) | 2.81..3.71 | +0.0327 (3.11) | +0.0383 (3.39) | +0.0350 (2.21) | +0.0321 (2.91) | +0.0258 (1.73) | 2.44..3.32 |
| W2 G_d | +0.0081R (0.54) | +0.0030 (0.21) | −0.0021 (−0.16) | 0.21..1.18 | +0.0047 (0.32) | +0.0084 (0.55) | +0.0231 (1.07) | +0.0086 (0.52) | −0.0073 (−0.31) | 0.11..0.89 |
| W3 ρ_d | +0.0427 (4.51) | +0.0394 (4.32) | +0.0364 (4.10) | 4.28..4.98 | +0.0437 (4.44) | +0.0441 (4.02) | +0.0381 (2.62) | +0.0462 (4.36) | +0.0500 (3.39) | 3.60..4.76 |
| W3 ρ° | +0.0490 (5.17) | +0.0451 (5.06) | +0.0414 (4.96) | 4.93..5.43 | +0.0501 (5.15) | +0.0507 (4.61) | +0.0498 (3.75) | +0.0512 (4.94) | +0.0525 (3.52) | 4.29..5.38 |
| W3 G_d | +0.0301R (2.49) | +0.0265 (2.23) | +0.0231 (1.97) | 2.23..2.87 | +0.0291 (2.32) | +0.0283 (2.03) | **−0.0111 (−0.52)** | +0.0354 (2.50) | **+0.0702 (2.65)** | 1.83..2.80 |
| W3 G° | +0.0364R (2.45) | +0.0306 (2.17) | +0.0261 (1.90) | 2.17..2.81 | +0.0360 (2.33) | +0.0369 (2.28) | +0.0184 (0.96) | +0.0400 (2.39) | +0.0662 (2.79) | 2.00..2.57 |
| B1 ρ_d | +0.0230 (1.72) | +0.0189 (1.44) | +0.0151 (1.17) | 1.44..2.72 | +0.0159 (1.17) | +0.0093 (0.67) | +0.0209 (0.98) | +0.0066 (0.49) | +0.0291 (1.85) | 0.80..2.85 |

- **W1** has no single carrier and no rescue: no session, setup, family or fold removal moves ρ_d to a pass
  except dropping fold 6 (t 2.54), which is choosing the data.
- **W2's near miss is GEN plus one session.** Without GEN lots ρ_d is +0.014 (t 0.80); without its best session
  (2026-12-14) t is 1.65; its largest fold mean is the single-session last fold (2026-12-24, +0.139). Fold means:
  +0.013, +0.006, +0.011, −0.020, +0.031, +0.065, +0.030, +0.139.
- **W3's rank skill has no carrier** (lowest t 2.62, without GEN). **W3's R gap is GEN:** +0.070R inside GEN,
  −0.011R in the other 61% of lots. Analyst C said the same from the family table; it holds on the session test.
- B1 (entry order) loses its rank skill without CWT14 (+0.007, t 0.49) and without the ten busiest setups (+0.009):
  the latch-selection effect sits in the busiest setups, as expected of a rule that binds on busy setups.

## 5. Multiple testing (claims 13, 14, 20, 21)

- **Registered primary family** (2 one-sided tests): Holm p 0.063 (W2), 0.085 (W1). Fails.
- **Everything analyst A's JSON holds with a t:** 329 cells (scores, halves, paired, robustness lines, S2, S3,
  skeptic lines). 55 have \|t\| ≥ 2 (17.5 expected by chance). **8 survive Holm at 0.05, 11 survive BH.** The 8:
  the five `slip_r` rank correlations (audit lines), W3 ρ_d (Holm 0.022), W3 ρ° (0.003), W3 ρ_d from ARENA (0.047).
- Does not survive Holm over the 329: W3 G_d (t 2.49; Holm 1.0, BH 0.19), W3 G° (BH 0.20), W2 ρ° (t 3.06; Holm
  1.0, BH 0.086), W1 ρ° (BH 0.25), W6 ρ° (t 3.71; Holm 0.23, BH 0.024), B1 ρ_d from ARENA (t 3.60; Holm 0.76,
  BH 0.062), S2 for W2 (+0.108R, t 3.01; Holm 1.0, BH 0.089), W1 − W3 G_d (t −2.01; Holm 1.0, BH 0.33).
- **Counts for NOTES.md.** Registered configurations 11 (536 fits). Analyst A: 329 cells with a t, 1 post-hoc
  calibration check (600 random scores), 0 post-hoc fits. Analyst B: 0 post-hoc. Analyst C: 0 fits; its JSON
  holds **1,204 t values** (it reports "494 numbers looked at": the 494 counts rows, each row carries up to four
  metrics). This file: 0 fits, 1,458 t values, 3,100 null draws.

## 6. Power: is "no lift" informative? Partly (claims 5, 6, 12)

The registered MDE uses the session standard error of a RANDOM score (SE0). A fitted score has a larger one:

| score | metric | SE0 (random score) | own session SE | ratio | MDE registered | **MDE at own SE** | 95% range | chance to reach day t ≥ 2 if the truth were … |
|---|---|---|---|---|---|---|---|---|
| W1 | ρ_d | 0.0067 | 0.0131 | 1.96 | 0.018 | **0.038** | −0.008..+0.045 | 0.02: 33% · 0.03: 62% · 0.05: 96% |
| W2 | ρ_d | 0.0067 | 0.0118 | 1.77 | 0.018 | **0.034** | −0.001..+0.047 | 0.02: 39% · 0.03: 70% · 0.05: 99% |
| W3 | ρ_d | 0.0067 | 0.0095 | 1.42 | 0.018 | **0.027** | +0.024..+0.062 | 0.02: 55% · 0.03: 88% |
| W1 | G_d | 0.0108R | 0.0176R | 1.63 | 0.032R | **0.051R** | −0.046..+0.026R | +0.03R: 39% · +0.05R: 80% |
| W2 | G_d | 0.0108R | 0.0148R | 1.37 | 0.032R | **0.043R** | −0.022..+0.038R | +0.03R: 52% · +0.05R: 91% |
| W3 | G_d | 0.0108R | 0.0121R | 1.12 | 0.032R | **0.035R** | +0.006..+0.055R | +0.03R: 68% · +0.05R: 98% |

(My SE0 is the median session SE over 2,000 within-cell permutations; analyst A's from 20 seeds is 0.0064 / 0.0110R.)

- **Leg 3 ("reaches R") is an informative no.** The upper end of the 95% range is +0.026R (W1) and +0.038R (W2);
  one-sided 95% bounds +0.020R and +0.033R. A true +0.05R gap is excluded for both primaries, and the test had
  80% / 91% power to see one. A gap of +0.03R is NOT excluded for W2.
- **Leg 1 ("rank skill") is an underpowered no, not an absence.** The ranges reach +0.045 / +0.047. Analyst C's
  ladder puts the +0.05R bar at a rank skill of about 0.05; that is at the edge of both ranges. A true rank skill
  of 0.02 (what the point estimates say) would pass leg 1 one time in three. The order-neutral form is above
  zero (W2 t 3.06 under every clustering). The fair sentence is: "a small rank skill inside setups probably
  exists (about 0.02-0.03); it is smaller than what stop / spread / volatility columns give alone, and it does
  not reach R".
- At the primaries' session spread (sd 0.071-0.078), a true ρ_d of 0.027 needs about 60-70 sessions for 80%
  power and 0.02 needs about 105-130. The reserved sessions from 2026-12-28 cannot settle W1 / W2 on their own.

## 7. ARENA halves (claims 15, 16)

| score | metric | before (19 sessions) mean (t); w/o best | from 2026-12-02 (17) mean (t); w/o best | from − before | Welch t; p |
|---|---|---|---|---|---|
| W1 | ρ_d | +0.0192 (1.30); +0.0111 | +0.0173 (0.76); +0.0095 | −0.0019 | −0.07; 0.94 |
| W1 | ρ° | +0.0417 (2.73); +0.0337 | +0.0146 (0.66); +0.0060 | −0.0271 | −1.01; 0.32 |
| W1 | G_d | −0.0182R (−1.07); −0.0249 | −0.0011R (−0.03); −0.0169 | +0.0171R | 0.46; 0.65 |
| W2 | ρ_d | +0.0051 (0.33); −0.0006 | +0.0425 (2.43); +0.0358 | +0.0374 | 1.60; 0.12 |
| W2 | ρ° | +0.0222 (1.78); +0.0165 | +0.0467 (2.50); +0.0394 | +0.0245 | 1.09; 0.28 |
| W2 | G_d | −0.0079R (−0.53); −0.0153 | +0.0259R (0.98); +0.0159 | +0.0338R | 1.11; 0.28 |
| W3 | ρ_d | +0.0190 (1.83); +0.0136 | +0.0692 (4.94); +0.0635 | +0.0502 | 2.88; 0.007 |
| W3 | ρ° | +0.0302 (3.25); +0.0251 | +0.0699 (4.37); +0.0628 | +0.0397 | 2.14; 0.042 |
| W3 | G_d | +0.0101R (0.64); +0.0040 | +0.0524R (3.00); +0.0459 | +0.0423R | 1.80; 0.082 |
| B1 | ρ_d | −0.0021 (−0.10); −0.0104 | +0.0510 (3.60); +0.0438 | +0.0531 | 2.13; 0.042 |
| B1 | G_d | +0.0084R (0.41); −0.0022 | +0.0368R (1.98); +0.0247 | +0.0284R | 1.02; 0.31 |

- **No primary is stable across the halves, and none is significantly unstable.** W1's ρ° is all before ARENA;
  W2's ρ_d is all from ARENA; neither difference is distinguishable from noise (p 0.12-0.94). No primary has a
  positive gap with \|t\| ≥ 1 in either half.
- W3's rank skill is larger from ARENA (p 0.007 uncorrected; × 32 half-comparisons = 0.23). Suggestive only. Its
  order-neutral form is positive in both halves (t 3.25 / 4.37): the skill is not an ARENA product, its size may be.
- B1: the selection effect of the −2R latch is visible only from ARENA, as Addendum A1 predicted (p 0.042,
  uncorrected). It is a selection effect, never a reason to cap or skip later lots.

## 8. Is the lift geometry, cost arithmetic, or the R unit? (claims 11, 17, 19)

**Not LR8 cost arithmetic.** Inside a cell the cost in R varies by 0.045R (sd) against 0.71R for net R (mean cost
0.043R, median 0.028R).

| score | net R: ρ_d (t) / G_d (t) | gross R (before costs): ρ_d (t); w/o best 1 / 2; share / G_d (t); w/o best 1 / 2; share | "minus cost" alone: ρ_d (t) / G_d |
|---|---|---|---|
| W1 | +0.0183 (1.40) / −0.0101R (−0.57) | +0.0143 (1.18); +0.0104 / +0.0064; 29% / −0.0131R (−0.77); n/a | +0.045 (3.14) / +0.0030R |
| W2 | +0.0228 (1.92) / +0.0081R (0.54) | +0.0198 (1.67); +0.0163 / +0.0132; 20% / +0.0045R (0.31); −0.0004 / −0.0053; 109% | +0.084 (5.76) / +0.0036R |
| W3 | +0.0427 (4.51) / +0.0301R (2.49) | +0.0349 (3.66); +0.0314 / +0.0283; 12% / +0.0275R (2.30); +0.0240 / +0.0207; 15% | +0.090 (5.43) / +0.0027R |
| W4 state | +0.0129 (0.92) / +0.0020R (0.13) | +0.0053 (0.40) / −0.0013R (−0.08) | +0.083 (5.51) / +0.0032R |
| W6 v0 | +0.0352 (2.45) / +0.0132R (0.80) | +0.0231 (1.71) / +0.0060R (0.38) | +0.134 (6.78) / +0.0073R |

- Every fitted score ranks the cost of a lot well (ρ 0.04-0.13) and that is worth 0.002-0.007R of gap: real,
  tiny. W3 keeps 82% of its rank skill and 91% of its gap before costs.
- **What W3 is.** Partial order-neutral rank correlation with R inside cells (net R; gross R in brackets):
  W3 given `stop_pct_dec` +0.032 (t 3.61) [+0.033]; given `spread_bps` +0.040 (t 3.96) [+0.027]; given both
  **+0.014 (t 1.55) [+0.009, t 1.12]**; given `atr_pct_prior` +0.032 (t 3.50). W3 is mostly two columns: how wide
  the stop is in percent, and the spread. And the stop width is the name's volatility: `stop_pct_dec` given
  `atr_pct_prior` is −0.018 (t −2.02), `atr_pct_prior` given `stop_pct_dec` +0.024 (t 2.79), and the stop in ATR
  units carries nothing (+0.007, t 0.51). Inside a setup-day, lots in more volatile, more liquid, tighter-spread
  names have the higher R. That is not stop / target placement.
- **Scale, not direction.** R is counted in stop distances, so a lot with a wide stop has a compressed R; with an
  average R of −0.13 compression alone lifts R. Compression cannot change which lots win:

| score / column | win-rate gap, top quarter − rest (t) | same on gross R | rank corr with \|R\| (t) | G_d in cells with mean R < 0 (942) | G_d in cells with mean R ≥ 0 (634) |
|---|---|---|---|---|---|
| W1 | −2.0 pts (−2.00) | −1.9 pts (−1.88) | −0.022 (−1.76) | −0.010R (−0.50) | +0.002R (0.08) |
| W2 | +0.2 pts (0.21) | +0.3 pts (0.44) | **−0.046 (−4.46)** | **+0.037R (2.37)** | **−0.030R (−1.21)** |
| W3 | −0.2 pts (−0.33) | −0.2 pts (−0.27) | −0.023 (−2.11) | +0.017R (1.16) | +0.032R (1.32) |
| W6 v0 | −0.3 pts (−0.25) | −0.3 pts | −0.085 (−6.29) | +0.036R (1.78) | −0.001R (−0.04) |
| B1 entry order | +2.1 pts (2.41) | +2.2 pts (2.51) | +0.063 (5.46) | +0.023R (1.38) | +0.025R (0.92) |
| `atr_pct_prior` | +2.2 pts (2.29) | +2.0 pts (2.09) | **−0.110 (−7.41)** | **+0.082R (4.01)** | +0.023R (0.68) |
| `stop_pct_dec` | +2.0 pts (1.84) | +1.7 pts (1.63) | **−0.109 (−7.45)** | **+0.073R (3.49)** | +0.015R (0.41) |
| `log_adv` | +1.1 pts (1.14) | +0.9 pts | −0.037 (−3.57) | +0.024R (1.28) | +0.034R (1.25) |
| − `spread_bps` | +1.6 pts (1.73) | +1.7 pts (1.72) | +0.030 (2.60) | +0.002R (0.08) | +0.109R (3.85) |

  (Covered lots win 48.3% of the time. The split by the cell's mean R conditions on the outcome; under "no
  information" the gap is zero in both groups, so the split is a valid diagnostic, not a result.)
  - **W2's rank skill is the compression signature:** no win-rate gap, a strong lean to small \|R\|, a positive gap
    in losing cells and a negative one in winning cells. It "ranks" by picking lots whose R is closer to zero.
  - **W3 does not pick winners either** (−0.2 points). Its gap is in the size of wins and losses.
  - Analyst C's volatility columns are mostly scale (rank corr with \|R\| −0.11; gap +0.08R in losing cells,
    +0.02R in winning cells) with a small, uncorrected direction part (+2 points of win rate, t 2.3).
  - The spread is the one column whose gap is in winning cells (+0.109R, t 3.85) and that goes with larger \|R\|:
    not compression. One of 9 uncorrected rows; noted for KM-19, decides nothing.
- **Do the 24-column models hold anything W3 does not?** Partial ρ° given W3's rank: W1 +0.017 (t 1.33; w/o best
  1 / 2 +0.013 / +0.009; share 26%), **W2 +0.034 (t 2.76; +0.027 / +0.023; share 21%; before / from ARENA +0.019 /
  +0.051)**; W3 given W1 +0.038 (t 4.19), given W2 +0.035 (t 3.43). W2 and W3 are close to independent inside
  cells, so "state columns add nothing" is too strong for W2: it carries its own small rank signal. Given the
  table above that signal is scale, and it is worth +0.008R. Post-hoc, 26 partial lines, none corrected.

## 9. Analyst C's post-hoc pockets under BH (claims 18, 19, 20)

All t values in analyst C's JSON: 1,204 (480 busiest-setup cells, 368 family, 80 time-of-day, 48 score-spread,
48 tercile, 32 ARENA, 32 side, 16 twins, 50 single-column, 50 single-column on gross R). 159 have \|t\| ≥ 2
(about 64 expected by chance). BH at 0.05 over all 1,204: 39 survive; Holm: 19.

**Slices only (1,104 cells: everything except the single columns): 2 survive BH at 0.05**, both W3 with twins
collapsed (ρ_d and ρ°, t 6.52). Nothing else:

| pocket (analyst C) | value | t | sessions | BH q, slices |
|---|---|---|---|---|
| 20-30 min from the open, W2 ρ° | +0.107 | 4.09 | 27 | 0.069 |
| 20-30 min, W1 ρ° | +0.130 | 2.53 | 27 | 0.33 |
| 61-120 min, W1 ρ° | +0.067 | 3.70 | 36 | 0.069 |
| 61-120 min, W3 ρ° | +0.080 | 3.99 | 36 | 0.069 |
| 61-120 min, W3 gap / order-neutral gap | +0.079R / +0.077R | 2.38 / 2.58 | 36 | 0.34 / 0.30 |
| GEN, W3 ρ° | +0.052 | 3.52 | 36 | 0.089 |
| GEN, W3 gap / order-neutral gap | +0.070R / +0.066R | 2.65 / 2.79 | 36 | 0.28 / 0.23 |
| mid lot-count tercile, W2 ρ° / W3 ρ° | +0.049 / +0.068 | 2.95 / 3.06 | 36 | 0.18 / 0.15 |
| widest score spread, W3 ρ° | +0.096 | 2.93 | 36 | 0.19 |
| from ARENA, W3 ρ° / gap | +0.070 / +0.052R | 4.37 / 3.00 | 17 | 0.069 / 0.23 |
| shorts, W3 ρ° | +0.061 | 3.71 | 36 | 0.069 |
| twins collapsed, W3 gap | +0.043R | 3.22 | 36 | 0.12 |

- 0 of 80 time-of-day cells, 0 of 480 busiest-setup cells, 0 of 368 family cells pass. No R gap in any pocket
  has a q below 0.12. The pockets are where a real, small W3 effect would show first, so q 0.07 rows are not
  evidence against W3; they are not evidence FOR a time-of-day, family or side pocket.
- **Single columns (re-computed here from the dataset, same values as analyst C):** order-neutral ρ° inside cells,
  Holm over C's family of 26.

| column | ρ° (day t) | w/o best 1 / 2; share | before / from ARENA (t) | two-way session × setup t | w/o GEN (t) | Holm 26 | gap° R (t); w/o best 1 / 2; share | on gross R: ρ° (t); gap° (t) |
|---|---|---|---|---|---|---|---|---|
| `spy_vs_0950` (shared-tape artefact, C §5) | −0.075 (−8.25) | n/a | −0.083 (−7.18) / −0.065 (−4.61) | −7.51 | −0.094 (−5.63) | <0.001 | −0.085 (−4.91) | −0.074 (−8.61); −0.083 (−4.92) |
| `log_adv` | +0.067 (6.17) | +0.062 / +0.059; 9% | +0.055 (4.61) / +0.081 (4.33) | 6.15 | +0.079 (4.66) | <0.001 | +0.021 (1.50); +0.014 / +0.010; 37% | +0.057 (5.33); +0.014 (1.00) |
| `atr_pct_prior` | +0.089 (5.85) | +0.085 / +0.080; 8% | +0.079 (4.93) / +0.100 (3.70) | 6.22 | +0.104 (4.23) | <0.001 | +0.067 (3.39); +0.059 / +0.050; 14% | +0.041 (2.77); +0.049 (2.46) |
| `stop_pct_dec` | +0.083 (5.36) | +0.078 / +0.074; 9% | +0.076 (4.75) / +0.091 (3.24) | 5.59 | +0.090 (3.69) | <0.001 | +0.058 (2.91); +0.050 / +0.042; 17% | +0.035 (2.35); +0.040 (2.02) |
| `sym_lots_today_before` | +0.042 (5.31) | +0.039 / +0.035; 10% | +0.038 (3.68) / +0.046 (3.75) | 5.41 | +0.051 (3.22) | <0.001 | +0.014 (1.44); +0.010 / +0.007; 28% | +0.033 (4.45); +0.009 (0.99) |
| `spread_bps` | −0.055 (−5.01) | n/a | −0.045 (−3.77) / −0.066 (−3.46) | −5.21 | −0.067 (−3.09) | <0.001 | −0.044 (−3.83) | −0.092 (−8.62); −0.055 (−4.90) |
| `rvol_so_far` | +0.036 (3.81) | +0.033 / +0.031; 10% | +0.050 (4.79) / +0.021 (1.31) | 4.06 | +0.035 (2.00) | 0.010 | +0.005 (0.39); +0.001 / −0.004; 83% | +0.037 (3.95); +0.006 (0.44) |
| `range_so_far_atr` | −0.026 (−2.71) | n/a | −0.019 (−1.60) / −0.034 (−2.17) | −2.49 | −0.000 (−0.02) | 0.19 | −0.017 (−1.05) | −0.019 (−2.18); −0.011 (−0.73) |

  - 8 of 26 pass Holm (all 8 are registered inputs; two are the SPY artefact). All but `rvol_so_far` (from ARENA
    t 1.31) hold in both halves, and all hold under two-way clustering and without GEN, so the rank relations are real features of this sample.
  - Only three reach R at all (gap° t ≥ 2.9: the two volatility columns and the spread). Section 8 shows the
    volatility gap is mostly the R unit. On gross R the volatility columns fall to ρ° +0.04 / +0.035 and do not
    survive BH over C's tests (q 0.16 / 0.28); `log_adv` and `spread_bps` do.
  - `range_so_far_atr` is GEN only (−0.000 without it). `ret5d_prior` (−0.027, t −2.15) is before-ARENA only.
- For any KM-19 "friction rank" row: register the win-rate gap and the \|R\| rank beside the R gap, read gross and
  net, and state in advance that a gap which sits only in losing cells is the R unit, not a ranking of trades.
  Report-only either way (STOP2).

## 10. Bottom line

- **PREREG verdict: FAIL** — leg 1 holds for neither primary (Holm 0.085 / 0.063); legs 2 and 3 fail as well.
  Had W2's leg 1 held, the verdict would have been FAIL (mechanical): it does not beat geometry + cost.
- What is shown absent: a within-setup gap of +0.05R or more from W1 or W2.
- What is not shown absent: a small rank skill (about 0.02-0.03). It is under-powered here, is real in the
  order-neutral form for W2, and is a ranking of the SIZE of R (lots whose R sits closer to zero), not of which
  lots win.
- What geometry + cost shows: a rank skill of +0.043 that survives every check (Holm over 329 cells, two-way
  clustering, no carrier), a gap of +0.030R that is one family and no correction, no win-rate edge, and a top
  group that still averages −0.115R (w/o best day −0.126, w/o top 2 −0.132, day t −2.75).
- Nothing in this file supports a filter, gate, cap or skip rule on any setup (rule 26 STOP2).

## Limits

36 sessions, one market stretch, ARENA at session 20, paper fills. Every number beyond the two registered
primary tests is descriptive. Sections 4, 6-9 are post-hoc reads (0 fits, 1,458 t values); the split by a cell's
mean R and the "latch" lines condition on outcomes and are diagnostics only. Leak questions (the `slip_r` rank
correlations, fill versus decision price) belong to the leak skeptic and are not judged here.
