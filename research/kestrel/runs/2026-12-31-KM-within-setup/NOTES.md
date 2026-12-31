Educational only — not financial advice

# KM-03 — Kestrel-M v3 "within-setup ranking" (2026-12-31)

**Verdict: FAIL.** A pooled model does not rank a setup's own lots better than chance at the registered bar, and
what ranking there is does not reach R. Research only, report only. **A within-setup score is never a live
per-setup filter (rule 26 STOP2); nothing here is one or proposes one.**

## In plain English (Live, paper fills, R after LR8 costs; 36 unseen sessions 2026-11-04..12-24)
1. **The model did not pass.** Inside a setup, on the same day, its rank skill was +0.018 (day t 1.40) for the
   plain model and +0.023 (day t 1.92) for the version that measures each fact against the setup's own usual
   (0 = coin flip, 1 = perfect; needed day t ≥ 2.0 and a corrected p ≤ 0.05, got 0.085 and 0.063).
2. **It is worth nothing in R.** The quarter of a setup's lots the model liked best made −0.010R (t −0.57) and
   +0.008R (t 0.54) per lot against the setup's other lots that day; +0.05R was needed and a true +0.05R is ruled
   out. Every "best quarter" still lost money: −0.143R and −0.129R per lot (−0.152 / −0.133 w/o best day).
3. **Eight stop / target / spread facts alone did better than the 24-fact model** (+0.043, t 4.51; +0.030R,
   t 2.49). But that is mostly the cost of getting in: measured from the decision price instead of the fill it
   falls to +0.011 (t 1.17), its R gap sits in one family (without GEN −0.011R), it picks no more winners
   (win-rate gap −0.2 points), and its best quarter still averages −0.115R (−0.126 w/o best day).
4. **Why the full model was worse: two market-drift columns.** All lots of one session share one SPY path, so a
   lot entered "with the market so far" has less of that move left than its setup-mates. With the two columns out
   (after the fact) both models equal the eight-fact control exactly (+0.044 / +0.043 against +0.043). Same
   answer as v2: nothing beyond stop / target / cost geometry.
5. **About as many setups got worse as better** (89 up / 80 down and 85 / 84 of 169 setups; a random score gives
   44%..58% up). The prize is still large: a perfect within-setup ranker (uses the future) would open a +1.06R
   gap per lot. The next steps are a cleaner yardstick and a forward read, not a bigger model.

## 1. The question
REGISTRY row KM-03: inside each setup, does a pooled model rank that setup's own lots (setup-demeaned R after LR8
costs) better than chance on unseen sessions? v0 (R), v1 (60-minute move) and v2 (never-worked) ranked lots mostly
ACROSS setups (3.3% of within-session lot pairs are same-setup); their inside-setup reads were side lines (v2:
+0.014R, t 0.55). v3 trains for the inside-setup question and scores a lot only against the same setup's other
lots of the same session. Prior result on the neighbouring idea: hand-made per-setup rules, 0 of 31 passed
(research/crunch/w4_conditions; rule 26 STOP2). Pre-registration: `PREREG.md` with Addendum A, pushed before any
dataset or outcome number existed.

## 2. What was done
- **Source: Live** only (paper fills; ten journals incl. Graveyard as data, identical signals once), R on the LR8
  cost basis with `trades.meta` handed to `cost_r_lr8` (v2 correction); entry-time quote fields from
  `signals.info`, never `trades.meta`; Alpaca SIP daily + 5-minute bars for features (GET only, 293 pages at 5.6
  pages a minute, no 1-minute pull). No simulator.
- **47,822 lots, 306 setups, 57 sessions 2026-10-06..2026-12-24** (the v2 rows exactly). **Out of sample (OOS):
  36 sessions 2026-11-04..12-24, 8 walk-forward folds by session date (20 training sessions, 1-session purge,
  5-session test blocks), 34,811 lots.**
- **Cells.** A cell = one setup's lots in one session, used when it has ≥ 5 lots. 1,576 of 3,350 cells qualify:
  31,301 lots (89.9% of OOS lots), 243 of 297 setups, all 36 sessions (guard: 20). Covered lots avg −0.131R
  (−0.140 w/o best day, −0.144 w/o top 2 days, best-day share n/a: total negative, day-clustered t −4.14). Lots
  left out (setups with < 5 lots that day): 3,510, avg −0.098R (−0.107 / −0.114, n/a, day t −4.11). Rare-trigger
  setups are outside the test; nothing here speaks for them.
- **Target** for training: R clipped to ±3 minus the setup's training-window mean (shrink weight 20). Scoring is
  on true R inside cells, where the setup's level cancels.
- **Model:** the v0 boosted trees, untuned. 24 point-in-time inputs: 8 "geometry + cost at the decision" (stop %,
  stop in ATRs, target in R, price, spread, stop cost, clock, side) + 16 "state" (gap, volatility, volume, VWAP
  and range position, SPY drift, running lot counts). No setup identity, no setup record.
- **Scores.** W1 = the 24 inputs (primary). W2 = the same with each input z-scored inside the setup (primary).
  W3 = the 8 geometry + cost inputs (required control). W4 state only, W5 fill-built geometry, W6 the v0 model
  re-fit, W7 raw target (diagnostics). B1 = entry order, no fit. Nulls: 30 whole-window and 30 within-setup
  shuffled-target refits; 20 random scores.
- **Measures.** ρ_d = rank correlation of score and R inside cells, lot-weighted per session. ρ° = the same with
  entry order taken out (Addendum A1: the −2R latch decides which later lots exist). G_d = top quarter minus rest
  inside the cell, R per lot; G° its order-neutral form. Day t = t over the 36 session values.
- **Rule-change context:** ARENA from session 2026-12-02 (1R = 0.125% of equity, −2R per-setup stop on closed R in
  every account, −20R halt, SHOCK-V, cost filter 0.15R) splits the OOS window: 19 sessions / 22,074 covered lots
  before, 17 / 9,227 from. At 17 sessions the 5% line for a day t is 2.12. LR8 costs effective 2026-11-12; the
  LR8 basis is applied to every row. Every headline number is shown for both halves.
- No session after 2026-12-24 was loaded (kept for KM-09 / KM-11 / KM-17); the locked block was not read.

## 3. Results (Live, OOS 36 sessions, 1,576 cells, 31,301 lots)

### Pass bar (PREREG section 8 + Addendum A)
| item | needed | W1 | W2 | pass |
|---|---|---|---|---|
| Coverage guard | ≥ 20 eligible sessions | 36 | 36 | yes |
| **Leg 1: rank skill ρ_d** | > 0, day t ≥ 2.0, Holm p ≤ 0.05 | +0.0183, t 1.40, Holm 0.085 | +0.0228, t 1.92, Holm 0.063 | **no / no** |
| Leg 1, order-neutral ρ° (extra hurdle, cannot upgrade) | > 0, t ≥ 2.0 | +0.0289, t 2.19 | +0.0338, t 3.06 | yes / yes |
| **Leg 2: beats geometry + cost (M − W3)** | > 0, paired t ≥ 2.0 | −0.0244, t −1.75 (ρ° −0.0201, t −1.37) | −0.0200, t −1.37 (ρ° −0.0152, t −1.09) | **no / no** |
| **Leg 3: reaches R (G_d)** | ≥ +0.05R, t ≥ 2.0, > 0 w/o best session; G° > 0 | −0.0101R, t −0.57; G° −0.0070R | +0.0081R, t 0.54; +0.0030 w/o best; G° +0.0068R | **no / no** |
| ρ_d above all 30 whole-window null refits | | 3rd of 31 | 1st of 31 | no / yes |
| G_d > 0 w/o top 2 sessions | | −0.0233R | −0.0021R | no / no |
| G_d > 0 in both ARENA halves | | −0.018R / −0.001R | −0.008R / +0.026R | no / no |
| Best session's share of the G_d sum < 50% | | n/a (sum negative) | 64% | no / no |
| ρ_d > 0 with twins collapsed | | +0.022 (t 1.80) | +0.020 (t 1.77) | yes / yes |
| ρ_d > 0, first lot per setup-symbol-session | | +0.019 (t 1.48) | +0.024 (t 2.07) | yes / yes |
| More than half of setups with gap > 0, also with twins collapsed and above the largest random share (58.0%) | | 52.7%; 50.3%; below 58.0% | 50.3%; 47.1%; below 58.0% | no / no |
| **Verdict** | | **FAIL** | **FAIL** | |

Leg 1 holds for neither primary: **FAIL**. Had W2's leg 1 held, the word would have been FAIL (mechanical),
because leg 2 has the wrong sign.

### All registered scores
| score | ρ_d (day t) | ρ_d w/o best 1 / 2 sessions | ρ° (t) | G_d, R per lot (t) | G_d w/o best / top 2 sessions | best-session share of the G_d sum | G° (t) |
|---|---|---|---|---|---|---|---|
| **W1 (primary)** | **+0.0183 (1.40)** | +0.0141 / +0.0103 | +0.0289 (2.19) | **−0.0101 (−0.57)** | −0.0176 / −0.0233 | n/a | −0.0070 (−0.42) |
| **W2 (primary)** | **+0.0228 (1.92)** | +0.0191 / +0.0156 | +0.0338 (3.06) | **+0.0081 (0.54)** | +0.0030 / −0.0021 | 64% | +0.0068 (0.50) |
| W3 geometry + cost control | +0.0427 (4.51) | +0.0394 / +0.0364 | +0.0490 (5.17) | +0.0301 (2.49) | +0.0265 / +0.0231 | 14% | +0.0364 (2.45) |
| W4 state only | +0.0129 (0.92) | +0.0068 / +0.0021 | +0.0174 (1.33) | +0.0020 (0.13) | −0.0041 / −0.0079 | 300% | +0.0025 (0.18) |
| W5 fill-built geometry | +0.0324 (2.53) | +0.0279 / +0.0231 | +0.0392 (3.26) | +0.0029 (0.17) | −0.0063 / −0.0121 | 309% | +0.0047 (0.28) |
| W6 v0 `r_hat` re-fit | +0.0352 (2.45) | +0.0285 / +0.0228 | +0.0453 (3.71) | +0.0132 (0.80) | +0.0070 / +0.0004 | 49% | +0.0213 (1.75) |
| W7 raw target | +0.0061 (0.51) | +0.0025 / −0.0011 | +0.0207 (1.71) | −0.0121 (−0.82) | −0.0179 / −0.0232 | n/a | −0.0022 (−0.16) |
| B1 entry order (no fit) | +0.0230 (1.72) | +0.0189 / +0.0151 | 0 by construction | +0.0218 (1.56) | +0.0159 / +0.0105 | 29% | −0.0035 (−0.28) |
| Null: whole-window shuffle, 30 refits | mean +0.0012, sd 0.0115, −0.017..+0.021 | | max +0.024 | mean +0.0053, sd 0.0156, −0.023..+0.034 | | | |
| Null: within-setup shuffle, 30 refits | mean +0.0045, sd 0.0081, −0.013..+0.021 | | max +0.019 | mean +0.0034, sd 0.0128, −0.028..+0.030 | | | |
| Random, 20 seeds | mean −0.0006, sd 0.0094, −0.020..+0.024 | | | mean +0.0003, sd 0.0097, −0.016..+0.022 | | | |
| TRUE R as the score (uses the future) | | | | +1.055 (34.2); +1.043 / +1.033; share 4% | | | +0.988 |

A share above 100% means the other 35 sessions sum to less than zero. On G_d both primaries sit inside the nulls
(W1 25th / 26th of 31, W2 15th / 14th).

### Top group and rest group (descriptive: the setup mix differs, so top − rest here is NOT the within-setup gap)
| group (Live, LR8 R, 36 sessions) | lots | avg R | w/o best day | w/o top 2 days | best-day share | day-clustered t |
|---|---|---|---|---|---|---|
| W1 top quarter | 8,018 | −0.143 | −0.152 | −0.158 | n/a | −3.84 |
| W1 rest | 23,283 | −0.127 | −0.136 | −0.141 | n/a | −4.01 |
| W2 top quarter | 8,018 | −0.129 | −0.133 | −0.141 | n/a | −3.95 |
| W2 rest | 23,283 | −0.132 | −0.141 | −0.146 | n/a | −4.03 |
| W3 top quarter | 8,018 | −0.115 | −0.126 | −0.132 | n/a | −2.75 |
| W3 rest | 23,283 | −0.137 | −0.144 | −0.149 | n/a | −4.64 |
| B1 (earliest quarter) | 8,018 | −0.120 | −0.126 | −0.131 | n/a | −2.99 |
| W4 / W5 / W6 / W7 top quarter | 8,018 each | −0.129 / −0.123 / −0.109 / −0.145 | −0.139 / −0.134 / −0.117 / −0.154 | −0.147 / −0.144 / −0.122 / −0.160 | n/a | −4.13 / −3.98 / −3.92 / −3.92 |
| W1 / W2 top quarter, SPY columns out (post-hoc) | 8,018 each | −0.124 / −0.125 | −0.127 / −0.132 | −0.131 / −0.137 | n/a | −3.64 / −2.82 |
| TRUE-R top quarter (uses the future) | 8,018 | +0.637 | +0.635 | +0.625 | 6% | +19.1 |

Best-day share is n/a wherever the group's total R is negative. **No top group is positive, in the whole window
or in either half.** From ARENA (2,383 top lots, 17 sessions; avg R / w/o best day / w/o top 2 days / day t):
W1 −0.048 / −0.069 / −0.088 / −0.95; W2 −0.031 / −0.043 / −0.057 / −0.68; W3 −0.005 / −0.017 / −0.030 / −0.13.
Before ARENA: W1 −0.183, W2 −0.170, W3 −0.161 (−0.179 / −0.200, day t −4.15).

### ARENA halves (before: 19 sessions; from 2026-12-02: 17 sessions; mean (day t))
| score | ρ_d before | ρ_d from | ρ° before | ρ° from | G_d before | G_d from |
|---|---|---|---|---|---|---|
| W1 | +0.019 (1.30) | +0.017 (0.76) | +0.042 (2.73) | +0.015 (0.66) | −0.018R (−1.07) | −0.001R (−0.03) |
| W2 | +0.005 (0.33) | +0.043 (2.43) | +0.022 (1.78) | +0.047 (2.50) | −0.008R (−0.53) | +0.026R (0.98) |
| W3 | +0.019 (1.83) | +0.069 (4.94) | +0.030 (3.25) | +0.070 (4.37) | +0.010R (0.64; +0.004 / −0.003 w/o best / top 2; share 63%) | +0.052R (3.00; +0.046 / +0.040; 18%) |
| B1 entry order | −0.002 (−0.10) | +0.051 (3.60) | | | +0.008R (0.41) | +0.037R (1.98) |

The W3 halves differ at p 0.007 raw, 0.23 after correcting over the 32 half-comparisons. ARENA changes which lots
exist; a difference between the halves is a rule-change effect on the lot mix, not a setup result.

### How many setups improve, how many get worse (169 setups with ≥ 30 covered lots; description of the pooled score, not setup verdicts, never a list to filter from)
| score | gap > 0 / < 0 (share) | median gap | quartiles | median of the + side / − side | rank skill > 0 / < 0 | families (40) gap > 0 / < 0 |
|---|---|---|---|---|---|---|
| W1 | 89 / 80 (52.7%) | +0.006R | −0.117 / +0.112 | +0.104 / −0.131 | 96 / 73 | 21 / 19 |
| W2 | 85 / 84 (50.3%) | +0.007R | −0.114 / +0.113 | +0.113 / −0.114 | 95 / 74 | 21 / 19 |
| W3 | 85 / 84 (50.3%) | +0.002R | −0.070 / +0.098 | +0.098 / −0.071 | 106 / 63 | 18 / 22 |
| B1 entry order | 82 / 87 (48.5%) | −0.007R | −0.152 / +0.145 | +0.148 / −0.145 | 83 / 86 | 20 / 20 |
| random, 20 seeds | 43.8%..58.0% | | | | 40.2%..69.2% | 42.5%..75.0% |

Twins collapsed (155 setups): W1 78 / 77, W2 73 / 82. Equal weight per setup (statistics skeptic): rank skill W1
+0.028 (56.8% above 0, sign p 0.09), W2 +0.017, W3 +0.042 (62.7%, p 0.001); gap W1 +0.005R, W2 −0.009R, W3
+0.039R (median +0.002R). Among the 30 busiest setups no setup, family or side stands out (0 of 480 cells survive
a false-discovery correction). The spread of gaps inside cells is not R available and is never added up.

### Paired differences (per session; mean, paired day t)
W1 − W3: ρ_d −0.0244 (−1.75), G_d −0.040R (−2.01). W2 − W3: ρ_d −0.0200 (−1.37), G_d −0.022R (−1.35). W1 − W2
−0.004 (−0.31); W1 − W4 +0.005 (0.55); W1 − W5 −0.014 (−1.92); W1 − W6 −0.017 (−1.34); W1 − W7 +0.012 (1.85).
"Not better than the control" is shown; "worse" is not (Holm 1.0).

### v3 beside v0 / v1 / v2
- v0 re-fit (W6), read inside setups: ρ_d +0.035 (t 2.45), gap +0.013R (t 0.80; 49% from one session). It carries
  setup-record columns and follows entry order more than any other score (+0.063, t 2.72), so it is not a clean
  inside-setup read; it does not reach R either.
- v1 / v2 were not re-fit. Published inside-setup lines on a different measure (worst tenth of all lots,
  setup-demeaned): v2 +0.014R (t 0.55); v2 geometry +0.015R; v2 no-geometry +0.040R (t 1.37); v1 −0.090R (t −1.47).
  v3's state-only fit (W4: +0.013, t 0.92; +0.002R) does not confirm the v2 no-geometry hint.
- Secondary S2 (v2's form: top tenth of ALL lots per session, mostly across setups, decides nothing): W2 +0.108R
  (t 3.01; +0.093 w/o best session); that top tenth still averages −0.030R (−0.043 w/o best day, −0.052 w/o top 2
  days, share n/a, day t −0.73). W1 +0.007R, W3 +0.006R, W4 +0.069R (t 1.38), W6 −0.001R. One of 8 scores, raw t.
- Other secondary lines: cells of ≥ 10 lots W1 +0.013 (0.89), W2 +0.019 (1.42), W3 +0.041 (4.13); ≥ 20 lots
  +0.014 / +0.021 / +0.042 (3.45). Block cells (S3, 8 blocks, also credits good days over bad days, descriptive):
  W1 +0.023 (1.63), W2 +0.050 (2.17), W3 +0.031 (1.21). By fifth of score inside cells (S4) W1's top fifth is its
  worst (−0.017R against the cell mean).

## 4. What held, what broke
Two skeptics (leaks / data: `SKEPTIC_LEAK.md`; statistics: `SKEPTIC_STATS.md`). Both hold the FAIL. Where they
differ from an analyst, their numbers are used in this file.

**Held**
- **Reproduction.** Analyst B's blind scores (from PREREG + dataset only) equal analyst A's to 1e-16; both
  skeptics' own engines and re-fits match (largest difference 0.0 / 1e-17); analyst C's re-implementation matches.
- **No look-ahead.** Bar features rebuilt after deleting every later bar (three intraday cuts and 4 daily cuts):
  largest difference 0.0. Quote fields equal the `signals` row on 47,819 of 47,819 lots (3 have no row, none OOS);
  the signal row is written before the fill on every lot. Folds, purge, date fence, training-only setup means and
  z-scores: all pass. No cell mixes missing and present values (except `or_pos`: 5 lots).
- **The measures are unbiased and the day t is honest.** A score permuted inside cells, 2,000 draws: mean ρ_d
  0.0000, G_d +0.0002R; day t ≥ 2.0 in 2.8% / 3.0% of draws. The session must be the error unit: a lot-level
  permutation p would have PASSED both primaries (0.0025 / 0.0010). Session sign-flip p agrees with the day t
  (W1 0.083, W2 0.029; Holm 0.059).
- **Cost basis, price basis, twins, repeats, special exits:** v2 cost basis W1 +0.0183 / W2 +0.0228 / W3 +0.0427
  (unchanged); split-repaired lots dropped: unchanged; one lot per twin group W1 +0.022 (1.80), W2 +0.020 (1.77),
  W3 +0.045 (5.38); only stop / target / flatten exits W1 +0.020, W2 +0.027 (2.29), W3 +0.047.
- **Leg 3 is an informative no.** 95% ranges for G_d: W1 −0.046..+0.026R, W2 −0.022..+0.038R; the test had 80% /
  91% power to see a true +0.05R. A +0.03R gap is not ruled out for W2.
- **W3's rank skill is not noise:** 1st of 21 against its own 20 shuffled-target refits (5.2 null sd); Holm 0.022
  over all 329 registered cells with a t; day t 3.5-4.8 under every clustering; without GEN +0.038 (t 2.62).

**Broke or corrected (the skeptics' wording wins)**
- **"State columns add nothing and hurt" (analyst A) is wrong as worded.** The whole deficit is `spy_vs_open` and
  `spy_vs_0950`. Side × SPY drift used as a score inside cells: ρ_d −0.114 (t −9.98), G_d −0.136R (t −7.71). The
  slope is −1.08R inside cells and +0.80R between a setup's sessions: the fits learn the between-session sign and
  are marked down inside cells. Post-hoc re-fits with the two columns out: W1 ρ_d +0.0443 (t 3.66; +0.0393 /
  +0.0354 w/o best 1 / 2), G_d +0.020R (t 1.11; +0.013 / +0.005; share 38%); W2 +0.0434 (t 4.13; +0.0395 /
  +0.0357), G_d +0.028R (t 2.13; +0.023 / +0.018; share 21%); minus W3 +0.0016 (t 0.14) and +0.0007 (t 0.06).
  With them out the word would be FAIL (mechanical); the registered FAIL is not changed by a post-hoc fit. The
  other 14 state columns add nothing to geometry + cost and take nothing away. This is not a reason to read tape
  columns "the other way": the comparison group is only known after the session, and acting on a session's tape
  would be a day-type switch (rule 26, ask first). Nothing is proposed.
- **"W3 is the only score that ranks" is weaker than written.** It ranks how expensive a lot is to get into per R
  of stop: with `spread_bps` and `stop_cost_r` out it is +0.019 (t 2.23), G_d +0.021R (t 1.76); on R measured from
  the decision's reference price, before costs, +0.011 (t 1.17; +0.0067 / +0.0028), G_d +0.013R (t 1.18; share
  33%). It is not the LR8 cost model (before costs it keeps +0.0349, t 3.66, and +0.027R, t 2.30). Its R gap is
  one family: GEN only +0.070R (t 2.65), without GEN −0.011R (t −0.52); outside the Graveyard journal +0.021R
  (t 1.25; +0.015 / +0.009; share 30%). No score has a win-rate gap (top quarter minus rest: W3 −0.2 points, W2
  +0.2, W1 −2.0 with t −2.00).
- **W2's rank skill ranks the size of R, not winners.** Its rank correlation with |R| is −0.046 (t −4.46); its
  gap is +0.037R (t 2.37) in losing cells and −0.030R (t −1.21) in winning cells. With an average of −0.13R,
  ranking lots whose R sits nearer zero lifts R with no information on which lots win. The same reading covers
  most of the single-column results below.
- **Minimum detectable effect.** As registered (random scores): ρ_d 0.018, G_d 0.032R. Fitted scores are 1.4-2.0
  times as spread across sessions: at each score's own spread W1 0.038 / 0.051R, W2 0.034 / 0.043R (statistics
  skeptic); 0.022-0.031 / 0.030-0.044R from shuffled-target refits (leak skeptic). Analyst A's "the gap MDE is
  below the bar" is wrong for W1; the leg-3 conclusion stands on the 95% ranges above.
- **Leg 1 is an underpowered no, not an absence.** 95% ranges for ρ_d: W1 −0.008..+0.045, W2 −0.001..+0.047. A
  true 0.02 passes one time in three; 0.027 needs about 60-70 sessions. W2's near miss is GEN plus one session
  (without GEN +0.014, t 0.80; before ARENA +0.005, t 0.33).
- **Entry order (the latch footprint) is not "an ARENA effect" but a Graveyard-journal effect:** B1 ρ_d +0.054
  (t 3.69), G_d +0.047R (t 2.19; +0.040 / +0.032 w/o best / top 2; share 18%) on Graveyard-journal lots (11,907)
  against +0.007 (t 0.43), +0.001R on the other 19,394. It is a selection effect of which later lots a latched
  setup was allowed to take, never "earlier lots are better", and never a reason to cap or stop a setup's later
  lots (rule 26). The fits do not lean on it (ρ° is above ρ_d for every fit). Graveyard lots are data here, not a
  case for any Graveyard setup.
- **"The fill is not known at the decision" (PREREG) is too strong:** the paper fill equals the quote stored at
  the decision on 69.3% of lots and is within 1 cent on 86.4%. The "fill-built" five are mostly quote-built.
- **Decision-time scores rank against entry slip** (W1 −0.079, W2 −0.093, W3 −0.077 inside cells; PREREG expected
  none). It is cost arithmetic (spread ranks with slip at +0.194, t 21.0), not look-ahead.
- **Analyst C's pockets (time of day, family, lot-count third, busiest setups) do not stand as findings:** 2 of
  1,104 slice cells survive a false-discovery correction, both W3 with twins collapsed.
- **Builder's note "the `stop_cost_r` missing flag carries a date" is too simple:** it is a setup / account flag,
  mixed in all 36 OOS sessions.

**Single columns inside setups (analyst C, no fit; post-hoc; order-neutral rank skill, day t; Holm over 26)**
`atr_pct_prior` +0.089 (5.85), gap +0.067R (3.39; +0.059 / +0.050 w/o best / top 2; share 14%); `stop_pct_dec`
+0.083 (5.36), +0.058R (2.91; +0.050 / +0.042; 17%); `log_adv` +0.067 (6.17), +0.021R (1.50); `spread_bps` −0.055
(−5.01), −0.044R (−3.83); `sym_lots_today_before` +0.042 (5.31); `rvol_so_far` +0.036 (3.81). 8 of 26 pass Holm,
6 after removing the two SPY columns (the shared-path artefact). The statistics skeptic: mostly the R unit (gap
+0.082R, t 4.01 in cells with mean R < 0 against +0.023R, t 0.68 in the others; rank corr with |R| −0.110).
`spread_bps` is the one column not explained that way. No signal from VWAP distance, range position, gap or
target columns.

**Size on offer (analyst C; uses the future):** share of clipped-R variance against a pure-noise expectation:
between setups 7.3% vs 0.8%; setup × day 27.4% vs 4.3%; between symbols inside a cell 64.3% vs 91.5%. The
structure above noise is setup × day, which a within-cell measure cannot credit. Rank skill converts to R at
about 1.04R per unit: the +0.05R bar needs a rank skill near 0.05; the primaries sit at 0.02-0.03.

## 5. Configurations and looks (all agents)
- **Registered: 11. Run: 11** (7 fits W1-W7 + 2 nulls of 30 refits each + random B0 + no-fit B1; 536 model fits;
  the scoring script was run once on real data). Nothing tuned; no cell size, top fraction, threshold or bar
  changed. `PLAN_V3.md` says 10: Addendum A added B1 before any data existed.
- **Replication fits (not new configurations):** analyst B 24 (W1-W3); leak skeptic 40.
- **Post-hoc fit configurations, labelled, deciding nothing: 8** (5 feature sets: W3 without `stop_cost_r` and
  with the signal clock, W3 without quote fields, W1 without counts and clock, W1 without SPY, W2 without SPY;
  3 shuffled-target nulls for W3 / W1 / W2). 368 further model fits, all by the leak skeptic (408 with its
  reproduction fits); one stopped run wrote nothing (at most 16 fits). Analysts A, C and the statistics skeptic:
  0 fits.
- **Post-hoc reads without a fit:** analyst A 1 calibration check (600 random scores); analyst C 494 numbers by
  its own count (its JSON holds 1,204 t values, 159 with |t| ≥ 2, about 64 expected by chance); leak skeptic
  about 230; statistics skeptic 1,458 t values and 3,100 null draws. Only C's single-column table and the
  statistics skeptic's slice table are corrected for the number of looks.
- **Multiple testing over the registered output:** 329 cells carry a t; 55 have |t| ≥ 2 (about 17 expected);
  8 survive Holm (five entry-slip audit lines and W3's ρ_d, ρ° and ρ_d from ARENA).

## 6. Deviations from the pre-registration
1. PREREG 9.3 expected "none or few" cost-basis differences in OOS: 65 of the 114 corrected lots are OOS (0.19% of
   OOS lots). The pre-listed check covers it: W1 on the v2 basis +0.0183 (t 1.40), unchanged.
2. Bars were re-pulled on 2026-12-31 into an empty cache with v2's pull unchanged (split adjustments as of that
   date). Journals were fetched at depth 1 per branch.
3. `mcf.research.meta.entry_meta` does not exist; `cost_r_lr8` was handed `trades.meta` directly, then the frame's
   `meta` was reset to `signals.info` before any feature function ran.
4. v2's label columns were not built; running-record columns use the v3 R (W6 only); five extra audit columns.
5. The first run of `build_checks.py` issued one SQL row COUNT of trades dated after 2026-12-24 per journal (1,075
   in total; a count only, no row content, no outcome). The builder removed the query and the line before
   committing. No row after 12-24 was selected or loaded by anyone.
6. The registered random seeds held a tail draw (seed 5006: t 3.65); 600 more random scores show the day t is
   calibrated (|t| ≥ 2 in 4.3% / 4.7%).
7. Analyst B finished before analyst A's output existed, so B wrote no match table; the leak skeptic made the
   comparison (equal to 1e-16).
8. Choices PREREG left open (null generators per fold, sample sd in W2, tie direction) were fixed before the real
   run and are listed in ANALYST_A.md section 11 and ANALYST_B.md section 7; A and B chose alike. W2's "inside
   the setup" z-score falls back to family or all rows for most `stop_cost_r` values.

## 7. Limits
- 36 OOS sessions, one market stretch, 8 folds; ARENA at session 20 changes the lot mix.
- Paper fills; lots are a selected sample (only moments a setup fired, and only lots a latch allowed).
- The measure covers busy setups only (≥ 5 lots in a session); 54 of 297 OOS setups never qualify.
- A within-cell measure compares lots entered at different times of one session. Entry order (Addendum A1) and the
  shared market path (found in this run) both bias it for scores that follow the clock or the tape. The
  order-neutral form fixes the first; nothing registered fixes the second.
- "R from the reference price" is not an attainable outcome; it only separates entry friction from what happens
  after the fill. The oracle and variance lines use the future.

## 8. Verdict: FAIL
Honest reading: on 24 point-in-time facts a pooled model cannot tell a setup's better lots from its worse ones
well enough to pass, and what it does see is stop / spread / volatility arithmetic that makes R smaller in size,
not more often positive. A within-setup gap of +0.05R from these models is shown absent. A small rank skill
(about 0.02-0.03) is not shown absent; it is smaller than what the stop and spread columns give alone. This is
v0's, v1's and v2's answer on a fourth question, and the third run in which "geometry + cost" is the whole story.

## 9. What v4 should try (hopeful, not inflated)
- **Fix the yardstick first (KM-20, tool).** This run found a second fault in every inside-setup read MCF has
  made: lots of one session share one tape. A path-neutral within-cell measure, with the win-rate gap and the
  |R| rank beside the R gap, makes every later model read cleaner and lets v0-v3 be re-read at no cost.
- **One forward read, frozen (KM-19).** The eight-fact control and a no-fit friction rank are the only scores that
  ranked. Read them once on sessions from 2026-12-28, net and gross and from the reference price, with the bars
  set in advance, to learn whether "expensive to get into per R of stop" is a stable fact about MCF's lots. It
  would be a measurement of entry friction, not a filter.
- **Train on what is scored (KM-21).** The target here was demeaned by setup, the score by (setup, session); a
  small ranker trained on cell-demeaned pairs, with no clock, count or tape column, is the direct test, one
  configuration.
- **Names in play (KM-22).** The only state columns with a within-setup signal are "this symbol already traded
  today" and relative volume. Whether a symbol-day carries a common component across different setups is a
  Move Hunt question ("who moves") asked from MCF's own lots.
- The size on offer is real (+1.06R per lot between a perfect top quarter and the rest inside setups); the open
  question is whether any entry-time fact other than friction reaches it. Sessions from 2026-12-28 stay unread
  for the frozen re-scores (KM-09 / KM-11 / KM-17 / KM-19).
- Files: `PREREG.md`, `BUILD_CHECKS.md`, `ANALYST_A.md`, `ANALYST_B.md`, `ANALYST_C.md`, `SKEPTIC_LEAK.md`,
  `SKEPTIC_STATS.md`, `PROPOSALS.md` and the scripts beside them; model files `research/kestrel/model/v3_*`,
  `PLAN_V3.md`, `V3_RESULTS.md`.

Report only. No order, filter, gate, skip rule, exit, size, setup or config change follows from this run.
