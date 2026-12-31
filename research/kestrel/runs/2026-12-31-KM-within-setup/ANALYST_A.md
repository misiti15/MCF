Educational only — not financial advice

# KM-03 — Kestrel-M v3 "within-setup ranking": analyst A, the registered run (2026-12-31)

**Verdict by the PREREG mapping: FAIL.** Leg 1 holds for neither primary model. Inside a setup, on unseen
sessions, the pooled model does not rank that setup's own lots better than chance at the registered bar
(W2: rank skill +0.023, day t 1.92, Holm p 0.063; W1: +0.018, day t 1.40, Holm p 0.085), and neither reaches R
(top quarter vs rest inside the cell: W1 −0.010R, W2 +0.008R per lot; bar +0.05R).

**Report only. A within-setup score is never a live per-setup filter (rule 26, STOP2).** Nothing here proposes
to gate, trim, cap or filter a setup, and no per-setup number is a verdict on a setup.

Every number is **Live** (paper fills), R after LR8 costs (`trades.meta` basis), out of sample, walk-forward by
session date; the session is the error unit ("day t"). Not a simulator.

- Out-of-sample (OOS) window: 36 sessions 2026-11-04..2026-12-24, 8 folds, 34,811 lots, 297 setups.
- Cells = (setup, session) with ≥ 5 lots: 1,576 of 3,350 cells, 31,301 lots (89.9% of OOS lots), 243 setups,
  8,018 "top quarter" lots, 36 of 36 sessions eligible (guard needs 20). Same as BUILD_CHECKS.md.
- Lots left out (setups with < 5 lots that session): 3,510 lots, avg −0.098R (−0.107 w/o best day, −0.114 w/o
  top 2 days, best-day share n/a (total negative), day-clustered t −4.11). Covered lots: avg −0.131R (−0.140 /
  −0.144, n/a, t −4.14). All OOS lots: −0.128R (−0.135 / −0.140, n/a, t −4.77).
- Rule-change context: ARENA from session 2026-12-02 splits the window (19 sessions before, 17 from; at 17
  sessions the two-sided 5% line for a day t is 2.12). LR8 costs effective 2026-11-12; LR8 basis on every row.
- Configurations: **11 registered, 11 run** (7 fits W1-W7 + N1 + N2 (30 refits each) + B0 (20 seeds) + B1);
  536 model fits; the script ran once on the real data. **Post-hoc: 0 fits; 1 random-score calibration check**
  (section 9), labelled, decides nothing.
- Script `research/kestrel/model/v3_train.py`; all metrics `research/kestrel/model/v3_results.json`; per-lot OOS
  scores `/tmp/claude-0/-home-user-MCF/7797cdf6-46b3-5937-af25-612b7766e19a/scratchpad/km03/v3_oos_scores.parquet`
  (lot_id, date, strategy, R (= `r`), every score, the 60 null and 20 random columns, the tie key; scratch, not in
  git); per-setup rows beside it in `v3_oos_scores_per_setup.csv`.

## 0. Minimum detectable effect (printed before the models were read)
From the 20 random-score seeds on the real cells (B0): standard error of the 36-session mean 0.0064 for the rank
skill and 0.0110R for the gap. **MDE: rank skill 0.018 (order-neutral 0.019); gap 0.032R (order-neutral 0.031R).**
The gap MDE is BELOW the +0.05R bar, so a true +0.05R gap would have been found more than 4 times in 5: the leg-3
miss is not a sample-size miss.

## 1. Failures first
1. **Leg 1 fails for both primaries.** W2 `s_w2`: mean ρ_d +0.0228, day t 1.92 (needed ≥ 2.0), one-sided p 0.031,
   Holm 0.063 (needed ≤ 0.05). W1 `s_w1`: +0.0183, day t 1.40, p 0.085, Holm 0.085. W1 sits at the MDE, W2 a little
   above it, neither clears the registered line.
2. **Both primaries are BELOW the geometry + cost control (leg 2 fails, wrong sign).** W1 − W3: ρ_d −0.024 (paired
   day t −1.75); W2 − W3: −0.020 (t −1.37). Order-neutral: −0.020 (t −1.37) and −0.015 (t −1.09). The 8 geometry /
   cost columns alone (W3) rank better than the 24-column models: adding the 16 stock / market / crowding columns
   made the ranking worse, not better.
3. **Leg 3 fails: no R.** W1 gap −0.010R per lot (t −0.57; −0.018 w/o best session; −0.023 w/o top 2). W2 +0.008R
   (t 0.54; +0.003 w/o best; −0.002 w/o top 2; one session, 2026-12-21, is 64% of the sum). Order-neutral gap:
   W1 −0.007R (t −0.42), W2 +0.007R (t 0.50).
4. **The top group still loses money for every score.** No top group has a positive avg R (section 3); every
   best-day share is n/a because every total is negative.
5. **State columns alone carry nothing.** W4 `s_state` (named in advance because v2's no-geometry fit looked
   best inside setups): ρ_d +0.013 (t 0.92), gap +0.002R (t 0.13). The v2 hint (+0.040R, t 1.37) did not repeat.
6. **W2's skill is only in the ARENA half.** W2 ρ_d: before ARENA +0.005 (t 0.33), from ARENA +0.043 (t 2.43).
   W1: +0.019 (t 1.30) / +0.017 (t 0.76). Gap: W1 −0.018 / −0.001; W2 −0.008 / +0.026 (t 0.98).
7. **Plain entry order (B1, no model) matches W2's raw rank skill, as Addendum A warned.** `s_early`: ρ_d +0.023
   (t 1.72), gap +0.022R (t 1.56); before ARENA −0.002 (t −0.10) / +0.008R, from ARENA **+0.051 (t 3.60)** /
   +0.037R (t 1.98). This is the selection effect of the −2R latch on which lots exist in a cell (it appears with
   ARENA, when the latch went everywhere). It is not a forecast and not a reason to cap, skip or stop later lots.
8. **Leak audit: two features over the 0.01 line.** Permuting `spread_bps` inside sessions moves W1's ρ_d by 0.021
   (more than W1's whole 0.018); `stop_pct_dec` by 0.012. Both are decision-time fields (`signals.info` quote,
   `signals` row stop and ref price). To be examined by the leak skeptic; my read: cost arithmetic, see 9.
9. **Decision-time scores track the fill slip (PREREG expected the opposite).** Rank correlation with `slip_r`
   (positive = paid worse than the decision price) inside cells: W1 −0.079 (t −7.8), W2 −0.093 (t −9.4), W3 −0.077
   (t −7.7), W7 −0.085 (t −7.8), W4 −0.039 (t −4.6); W5 (fill geometry) −0.008 (t −0.5), W6 +0.019 (t 1.1). The
   decision-time fits score low the lots that go on to slip more in R (wide spread, tight stop: `spread_bps` and
   `stop_pct_dec` are the two audit features above). The fields are known before entry, so this is not look-ahead
   by itself, but it says the geometry skill is largely "which lots will pay more slip in R".
10. **W2's inside-setup z-score often is not inside the setup for `stop_cost_r`.** The column is 48.6% missing
    in OOS and date-dependent (BUILD_CHECKS), so few setups have 30 training values: in fold 1 only 253 of 5,846
    test values got a setup-level z (1,635 family, 3,958 all rows); in the last fold 129 of 296. For
    `stop_pct_dec` it is 3,854 of 5,846 in fold 1. W2 is closer to W1 than its definition suggests.
11. **The 20 registered random seeds were an unlucky draw.** B0 mean ρ_d ranges −0.020..+0.024 with day t
    −2.29..+3.65 (seed 5006: +0.024, t 3.65; reproduced exactly). A post-hoc check with 600 other random scores
    (section 9) shows the day t is calibrated (|t| ≥ 2 in 4.3-4.7% of draws; sd of the mean 0.0065-0.0068 = the
    SE used for the MDE). The registered B0 range is kept as registered; it makes the "above the largest B0
    share" line harder, and no score passes it.
12. **Cost-basis lots are in OOS (PREREG 9.3 expected none or few).** 114 lots differ from the v2 basis, 65 in
    OOS (64 in eligible cells, 6 sessions 11-04..11-11). W1 on the v2 basis: ρ_d +0.0183 (t 1.40), unchanged to
    the fourth decimal.

## 2. Registered scores: within-setup rank skill and gap (Live, OOS, 36 sessions, 1,576 cells, 31,301 lots)
ρ_d = lot-weighted Spearman inside (setup, session) cells, per session. ρ° = the same with entry order taken out.
G_d = top quarter minus rest inside the cell, R per lot. G° = top quarter by the order-neutral score.

| score | ρ_d (day t; one-sided p) | sessions > 0 | ρ_d w/o best 1 / 2 sessions | ρ° (day t) | G_d R (day t) | G_d w/o best / top 2 sessions | best session share of ΣG_d | G° R (day t) |
|---|---|---|---|---|---|---|---|---|
| **W1 `s_w1` 24 columns — primary** | **+0.0183 (1.40; 0.085)** | 58% | +0.0141 / +0.0103 | +0.0289 (2.19) | **−0.0101 (−0.57)** | −0.0176 / −0.0233 | n/a (sum < 0) | −0.0070 (−0.42) |
| **W2 `s_w2` z inside setup — primary** | **+0.0228 (1.92; 0.031)** | 61% | +0.0191 / +0.0156 | +0.0338 (3.06) | **+0.0081 (0.54)** | +0.0030 / −0.0021 | 64% | +0.0068 (0.50) |
| W3 `s_geo` geometry + cost (control) | +0.0427 (4.51; < 0.001) | 81% | +0.0394 / +0.0364 | +0.0490 (5.17) | +0.0301 (2.49) | +0.0265 / +0.0231 | 14% | +0.0364 (2.45) |
| W4 `s_state` state only (diagnostic) | +0.0129 (0.92; 0.183) | 64% | +0.0068 / +0.0021 | +0.0174 (1.33) | +0.0020 (0.13) | −0.0041 / −0.0079 | 300% | +0.0025 (0.18) |
| W5 `s_fill` fill geometry (diagnostic) | +0.0324 (2.53; 0.008) | 67% | +0.0279 / +0.0231 | +0.0392 (3.26) | +0.0029 (0.17) | −0.0063 / −0.0121 | 309% | +0.0047 (0.28) |
| W6 `r_hat_v0` v0 re-fit (baseline; has setup form + whole-data family code) | +0.0352 (2.45; 0.010) | 67% | +0.0285 / +0.0228 | +0.0453 (3.71) | +0.0132 (0.80) | +0.0070 / +0.0004 | 49% | +0.0213 (1.75) |
| W7 `s_raw` raw target (diagnostic) | +0.0061 (0.51; 0.305) | 50% | +0.0025 / −0.0011 | +0.0207 (1.71) | −0.0121 (−0.82) | −0.0179 / −0.0232 | n/a | −0.0022 (−0.16) |
| B1 `s_early` entry order, no fit | +0.0230 (1.72; 0.047) | 64% | +0.0189 / +0.0151 | 0 by construction | +0.0218 (1.56) | +0.0159 / +0.0105 | 29% | −0.0035 (−0.28) |
| N1 whole-window shuffle, 30 refits | mean +0.0012, sd 0.0115, range −0.017..+0.021; 2 refits t ≥ 2 | | | mean +0.0025, sd 0.0100, max +0.024 | mean +0.0053, sd 0.0156, range −0.023..+0.034; 4 refits t ≥ 2 | | | mean +0.0048, sd 0.0127 |
| N2 within-setup shuffle, 30 refits | mean +0.0045, sd 0.0081, range −0.013..+0.021; 1 refit t ≥ 2 | | | mean +0.0051, sd 0.0092, max +0.019 | mean +0.0034, sd 0.0128, range −0.028..+0.030; 0 refits t ≥ 2 | | | mean +0.0033, sd 0.0144 |
| B0 random, 20 seeds | mean −0.0006, sd 0.0094, range −0.020..+0.024 (t −2.29..+3.65) | | | mean +0.0001, sd 0.0095 | mean +0.0003, sd 0.0097, range −0.016..+0.022 (t −1.54..+2.13) | | | mean −0.0001, sd 0.0105 |
| TRUE `r` as the score (uses the future) | | | | | +1.055 (34.2) | | | +0.988 |

Rank among the nulls (1 = above all 30): ρ_d — W1 3rd of 31 vs N1 (z 1.49), 2nd vs N2 (z 1.71); **W2 1st of 31
vs N1 (z 1.88) and vs N2 (z 2.26)**. ρ° — W1 and W2 1st vs both (z 2.6-3.1). G_d — W1 25th / 26th of 31, W2 15th /
14th: the gap is inside the nulls for both.

Cells with gap > 0 vs < 0: W1 780 / 796; W2 811 / 765; W3 810 / 766; B1 794 / 782.

## 3. Top group and rest group (descriptive: the setup mix differs between the groups, so top − rest here is NOT
the within-setup gap; only G_d / G° is)
8,018 top lots and 23,283 rest lots, 36 sessions each. Best-day share is n/a on every row (every total is
negative).

| score | top avg R | w/o best day | w/o top 2 days | best-day share | day-clustered t | rest avg R | rest w/o best day | rest w/o top 2 | rest day t |
|---|---|---|---|---|---|---|---|---|---|
| W1 | −0.143 | −0.152 | −0.158 | n/a | −3.84 | −0.127 | −0.136 | −0.141 | −4.01 |
| W2 | −0.129 | −0.133 | −0.141 | n/a | −3.95 | −0.132 | −0.141 | −0.146 | −4.03 |
| W3 geometry | −0.115 | −0.126 | −0.132 | n/a | −2.75 | −0.137 | −0.144 | −0.149 | −4.64 |
| W4 state | −0.129 | −0.139 | −0.147 | n/a | −4.13 | −0.132 | −0.140 | −0.145 | −3.95 |
| W5 fill | −0.123 | −0.134 | −0.144 | n/a | −3.98 | −0.134 | −0.142 | −0.147 | −3.94 |
| W6 v0 | −0.109 | −0.117 | −0.122 | n/a | −3.92 | −0.139 | −0.147 | −0.153 | −4.00 |
| W7 raw | −0.145 | −0.154 | −0.160 | n/a | −3.92 | −0.126 | −0.135 | −0.139 | −4.06 |
| B1 entry order | −0.120 | −0.126 | −0.131 | n/a | −2.99 | −0.135 | −0.144 | −0.148 | −4.46 |

Top group by ARENA half (lots; avg R; w/o best day; w/o top 2 days; day-clustered t; best-day share n/a):

| score | before ARENA (5,635 top lots, 19 sessions) | from ARENA (2,383 top lots, 17 sessions) |
|---|---|---|
| W1 | −0.183; −0.197; −0.213; t −5.92 | −0.048; −0.069; −0.088; t −0.95 |
| W2 | −0.170; −0.183; −0.194; t −6.05 | −0.031; −0.043; −0.057; t −0.68 |
| W3 geometry | −0.161; −0.179; −0.200; t −4.15 | −0.005; −0.017; −0.030; t −0.13 |
| W6 v0 | −0.136; −0.149; −0.162; t −5.28 | −0.045; −0.059; −0.076; t −1.17 |
| B1 entry order | −0.168; −0.181; −0.195; t −4.51 | −0.007; −0.019; −0.032; t −0.36 |
| rest group (W1's) | −0.164; −0.178; −0.196; t −4.91 (16,439 lots) | −0.039; −0.051; −0.064; t −1.20 (6,844 lots) |

## 4. ARENA halves (mean; day t)

| score | ρ_d before | ρ_d from | ρ° before | ρ° from | G_d before | G_d from | G° before | G° from |
|---|---|---|---|---|---|---|---|---|
| W1 | +0.019 (1.30) | +0.017 (0.76) | +0.042 (2.73) | +0.015 (0.66) | −0.018 (−1.07) | −0.001 (−0.03) | −0.005 (−0.29) | −0.009 (−0.31) |
| W2 | +0.005 (0.33) | +0.043 (2.43) | +0.022 (1.78) | +0.047 (2.50) | −0.008 (−0.53) | +0.026 (0.98) | +0.002 (0.15) | +0.013 (0.47) |
| W3 geometry | +0.019 (1.83) | +0.069 (4.94) | +0.030 (3.25) | +0.070 (4.37) | +0.010 (0.64) | +0.052 (3.00) | +0.013 (0.80) | +0.063 (2.53) |
| W4 state | +0.023 (1.31) | +0.002 (0.07) | +0.032 (2.04) | +0.001 (0.06) | +0.006 (0.32) | −0.002 (−0.09) | +0.003 (0.16) | +0.002 (0.09) |
| W5 fill | +0.039 (2.37) | +0.025 (1.23) | +0.051 (3.40) | +0.026 (1.36) | +0.016 (0.87) | −0.012 (−0.39) | +0.012 (0.70) | −0.004 (−0.13) |
| W6 v0 | +0.050 (2.47) | +0.018 (0.91) | +0.056 (3.89) | +0.034 (1.64) | +0.026 (1.14) | −0.001 (−0.04) | +0.023 (1.45) | +0.020 (1.01) |
| W7 raw | +0.008 (0.51) | +0.004 (0.23) | +0.038 (2.66) | +0.001 (0.07) | −0.028 (−1.72) | +0.005 (0.20) | −0.002 (−0.17) | −0.002 (−0.08) |
| B1 entry order | −0.002 (−0.10) | +0.051 (3.60) | 0 | 0 | +0.008 (0.41) | +0.037 (1.98) | −0.001 (−0.08) | −0.006 (−0.31) |

## 5. Paired comparisons (per-session difference; mean, paired day t)

| pair | ρ_d | ρ° | G_d (R) | G° (R) |
|---|---|---|---|---|
| **W1 − W3 (bar)** | **−0.0244 (−1.75)** | −0.0201 (−1.37) | −0.0402 (−2.01) | −0.0434 (−1.98) |
| **W2 − W3 (bar)** | **−0.0200 (−1.37)** | −0.0152 (−1.09) | −0.0220 (−1.35) | −0.0296 (−1.58) |
| W1 − W2 | −0.0044 (−0.31) | −0.0048 (−0.34) | −0.0182 (−0.92) | −0.0138 (−0.72) |
| W1 − W4 state | +0.0054 (0.55) | +0.0115 (1.33) | −0.0121 (−0.82) | −0.0095 (−0.72) |
| W1 − W5 fill | −0.0141 (−1.92) | −0.0103 (−1.43) | −0.0130 (−0.96) | −0.0116 (−1.18) |
| W1 − W6 v0 | −0.0169 (−1.34) | −0.0164 (−1.60) | −0.0233 (−1.37) | −0.0283 (−1.99) |
| W1 − W7 raw target | +0.0122 (1.85) | +0.0082 (1.28) | +0.0020 (0.16) | −0.0048 (−0.45) |
| W1 − B1 (not registered as a pair; shown for A1) | −0.0046 (−0.27) | = W1's ρ° | −0.0319 (−1.51) | −0.0034 (−0.17) |
| W2 − B1 (same) | −0.0002 (−0.01) | = W2's ρ° | −0.0138 (−0.61) | +0.0104 (0.58) |

W1 − W3 by half: before ARENA ρ_d +0.000 (t 0.01), from ARENA −0.052 (t −2.30).

## 6. vs v0 / v1 / v2 and baselines
- **v0** (W6, re-fit as published, scored on the v3 metrics): ρ_d +0.035 (t 2.45), ρ° +0.045 (t 3.71), gap
  +0.013R (t 0.80; +0.007 w/o best; 49% from one session), G° +0.021R (t 1.75). It out-ranks both v3 primaries
  inside setups (W1 − W6 −0.017, t −1.34) without reaching R. It carries the setup form columns and a whole-data
  family code (flagged), and its score follows entry order more than any other (rank correlation with entry order
  inside cells +0.063, t 2.72; later lots score higher), so it is not a clean inside-setup read.
- **v1 / v2** were not re-fit (not registered). Published inside-setup reads, different metric (worst tenth of all
  lots, setup-demeaned): v2 `p_nw` +0.014R (t 0.55) and rank correlation −0.015 (t −0.96); v2 geometry +0.015R;
  v2 no-geometry +0.040R (t 1.37); v1 `mhat60` −0.090R (t −1.47) (V2_RESULTS.md). The v3 state-only fit (W4) does
  not confirm the no-geometry hint.
- **Geometry + cost control (W3):** the best registered score on every metric (section 2), all of it from ARENA.
  It cannot earn a verdict (PREREG section 8); see section 10.
- **Entry order (B1):** as large as W2 on ρ_d and larger than both primaries on G_d; zero by construction once
  order is taken out.
- **Nulls and random:** section 2.

## 7. Setups with positive vs negative skill (169 setups with ≥ 30 covered lots; 40 families)
These rows describe the pooled score. They are not setup verdicts and not a list to filter from (STOP2).

| score | setups gap > 0 / < 0 (share) | median gap | quartiles | median of the + side / − side | setups ρ > 0 / < 0 | setups ρ° > 0 / < 0 | families gap > 0 / < 0 |
|---|---|---|---|---|---|---|---|
| W1 | 89 / 80 (52.7%) | +0.006R | −0.117 / +0.112 | +0.104 / −0.131 | 96 / 73 | 109 / 60 | 21 / 19 |
| W2 | 85 / 84 (50.3%) | +0.007R | −0.114 / +0.113 | +0.113 / −0.114 | 95 / 74 | 99 / 70 | 21 / 19 |
| W3 geometry | 85 / 84 (50.3%) | +0.002R | −0.070 / +0.098 | +0.098 / −0.071 | 106 / 63 | 110 / 59 | 18 / 22 |
| W4 state | 91 / 78 (53.8%) | +0.010R | −0.098 / +0.106 | +0.099 / −0.107 | 92 / 77 | 98 / 71 | 25 / 15 |
| W5 fill | 98 / 71 (58.0%) | +0.020R | −0.073 / +0.126 | +0.110 / −0.103 | 106 / 63 | 109 / 60 | 23 / 17 |
| W6 v0 | 104 / 65 (61.5%) | +0.050R | −0.046 / +0.153 | +0.132 / −0.105 | 111 / 58 | 123 / 46 | 24 / 16 |
| W7 raw | 77 / 92 (45.6%) | −0.020R | −0.114 / +0.121 | +0.134 / −0.107 | 92 / 77 | 102 / 67 | 16 / 24 |
| B1 entry order | 82 / 87 (48.5%) | −0.007R | −0.152 / +0.145 | +0.148 / −0.145 | 83 / 86 | n/a | 20 / 20 |
| B0 random, 20 seeds | share 43.8%..58.0% (mean 50.0%) | | | | share 40.2%..69.2% (mean 50.4%) | | share 42.5%..75.0% |

- Twins collapsed (155 setups with ≥ 30 covered lots): W1 78 / 77 (50.3%), W2 73 / 82 (47.1%).
- "Sum of gap × top lots" (spread inside cells, NOT R available, never an R-gained figure): W1 +388 on the
  positive side (3,740 top lots) vs −512 on the negative side (4,000); W2 +478 (3,910) vs −434 (3,830).
- Both primaries sit inside the random range: about as many setups get worse as improve, by the same size
  (W1: the worse side is larger, median −0.131R vs +0.104R).

## 8. Pass bar (PREREG section 8 + Addendum A), each leg yes / no
Better primary by day t on P-RHO: **W2**. Both shown.

| item | needed | W1 | W2 |
|---|---|---|---|
| Coverage guard | ≥ 20 eligible sessions | 36: yes | 36: yes |
| Leg 1 raw: ρ_d | > 0, day t ≥ 2.0, Holm p ≤ 0.05 | +0.018, t 1.40, Holm 0.085: **no** | +0.023, t 1.92, Holm 0.063: **no** |
| Leg 1 order-neutral: ρ° | > 0, day t ≥ 2.0 | +0.029, t 2.19: yes | +0.034, t 3.06: yes |
| **Leg 1** | both | **no** | **no** |
| Leg 2 raw: M − W3 | > 0, paired t ≥ 2.0 | −0.024, t −1.75: **no** | −0.020, t −1.37: **no** |
| Leg 2 order-neutral | > 0, paired t ≥ 2.0 | −0.020, t −1.37: **no** | −0.015, t −1.09: **no** |
| **Leg 2** | both | **no** | **no** |
| Leg 3 raw: G_d | ≥ +0.05R, t ≥ 2.0, > 0 w/o best session | −0.010R, t −0.57, −0.018: **no** | +0.008R, t 0.54, +0.003: **no** |
| Leg 3 order-neutral: G° | > 0 | −0.007R: no | +0.007R: yes |
| **Leg 3** | both | **no** | **no** |
| ρ_d above all 30 N1 refits | | 3rd of 31: no | 1st of 31: yes |
| G_d > 0 w/o top 2 sessions | | −0.023: no | −0.002: no |
| G_d > 0 in both ARENA halves | | −0.018 / −0.001: no | −0.008 / +0.026: no |
| Best session share of ΣG_d < 50% | | n/a (sum < 0): no | 64%: no |
| ρ_d > 0 with twins collapsed | | +0.022 (t 1.80): yes | +0.020 (t 1.77): yes |
| ρ_d > 0, first lot per (setup, symbol, session) | | +0.019 (t 1.48): yes | +0.024 (t 2.07): yes |
| Setup share gap > 0 above one half | | 52.7%: yes | 50.3%: yes |
| … also with twins collapsed | | 50.3%: yes | 47.1%: no |
| … and above the largest B0 share (58.0%) | | no | no |
| **Verdict** | | **FAIL** | **FAIL** |

The order-neutral ρ° is above the line for both (and above all 30 refits of both nulls), but Addendum A makes it
an extra hurdle only: it cannot stand in for the raw leg, and leg 2 and leg 3 fail on both forms anyway.

## 9. Pre-listed skeptic checks and secondary lines (none can upgrade a verdict)
**Robustness cell sets** (ρ_d (t) / ρ° (t) / G_d R (t)):

| cell set (cells; lots) | W1 | W2 | W3 geometry | B1 entry order |
|---|---|---|---|---|
| twins collapsed (1,410; 26,657) | +0.022 (1.80) / +0.033 (2.57) / +0.001 (0.08) | +0.020 (1.77) / +0.029 (2.66) / +0.002 (0.17) | +0.045 (5.38) / +0.055 (6.52) / +0.043 (3.22) | +0.034 (2.57) / 0 / +0.027 (1.85) |
| first lot per setup-symbol-session (1,532; 30,102) | +0.019 (1.48) / +0.029 (2.23) / −0.009 (−0.52) | +0.024 (2.07) / +0.036 (3.39) / +0.006 (0.42) | +0.044 (4.68) / +0.050 (5.22) / +0.031 (2.45) | +0.027 (2.09) / 0 / +0.023 (1.66) |
| longs (730; 16,393) | +0.022 (1.59) / +0.022 (1.82) / −0.007 (−0.31) | +0.024 (1.69) / +0.035 (2.70) / +0.009 (0.43) | +0.040 (3.30) / +0.040 (3.19) / +0.042 (2.31) | +0.052 (2.96) / 0 / +0.036 (1.79) |
| shorts (845; 14,902) | +0.027 (1.28) / +0.040 (2.06) / +0.020 (0.74) | +0.030 (1.64) / +0.043 (2.28) / +0.017 (0.81) | +0.055 (3.42) / +0.061 (3.71) / +0.014 (0.78) | −0.021 (−1.00) / 0 / −0.014 (−0.57) |
| Graveyard dropped (1,028; 19,394) | +0.006 (0.44) / +0.018 (1.20) / −0.027 (−1.34) | +0.020 (1.39) / +0.027 (2.14) / +0.003 (0.19) | +0.032 (2.69) / +0.038 (3.38) / +0.021 (1.25) | +0.007 (0.43) / 0 / +0.001 (0.03) |
| entries from 15:00 dropped (1,566; 31,058) | +0.017 (1.32) / +0.028 (2.07) / −0.013 (−0.73) | +0.023 (1.95) / +0.033 (3.00) / +0.009 (0.63) | +0.044 (4.59) / +0.051 (5.28) / +0.031 (2.59) | +0.021 (1.64) / 0 / +0.020 (1.48) |
| early closes dropped (1,537; 30,471; 34 sessions) | +0.020 (1.43) / +0.029 (2.05) / −0.009 (−0.46) | +0.025 (2.38) / +0.034 (3.21) / +0.006 (0.38) | +0.047 (4.93) / +0.052 (5.35) / +0.032 (2.53) | +0.023 (1.64) / 0 / +0.025 (1.69) |
| split-repaired dropped (1,573; 31,218) | +0.018 (1.40) / +0.029 (2.19) / −0.011 (−0.59) | +0.023 (1.93) / +0.034 (3.05) / +0.009 (0.57) | +0.043 (4.53) / +0.049 (5.19) / +0.032 (2.62) | +0.023 (1.72) / 0 / +0.021 (1.51) |
| ten largest setups dropped (1,444; 25,796) | +0.023 (1.62) / +0.031 (2.15) / +0.002 (0.11) | +0.025 (2.13) / +0.033 (3.15) / +0.015 (0.94) | +0.046 (4.73) / +0.052 (5.54) / +0.037 (3.08) | +0.017 (1.28) / 0 / +0.012 (0.79) |
| S1 cells ≥ 10 (942; 27,058) | +0.013 (0.89) / +0.025 (1.77) / −0.025 (−1.44) | +0.019 (1.42) / +0.029 (2.38) / +0.003 (0.19) | +0.041 (4.13) / +0.050 (5.08) / +0.034 (2.14) | +0.030 (1.92) / 0 / +0.032 (1.97) |
| S1 cells ≥ 20 (494; 20,962) | +0.014 (0.77) / +0.028 (1.70) / −0.040 (−1.64) | +0.021 (1.32) / +0.034 (2.25) / +0.012 (0.53) | +0.042 (3.45) / +0.052 (4.14) / +0.032 (1.55) | +0.045 (2.62) / 0 / +0.053 (2.45) |
| outcome on the v2 cost basis (1,576; 31,301) | +0.018 (1.40) / +0.029 (2.19) / −0.010 (−0.57) | +0.023 (1.92) / +0.034 (3.05) / +0.008 (0.55) | +0.043 (4.51) / +0.049 (5.16) / +0.030 (2.49) | +0.023 (1.72) / 0 / +0.022 (1.56) |

W1 − W3 and W2 − W3 on ρ_d are negative in every cell set (W1: −0.018..−0.029; W2: −0.012..−0.026). With
Graveyard-journal lots dropped W1 is at +0.006 (t 0.44).

- **Leak (check 1).** Permutation audit of W1 (base +0.0183): `spread_bps` 0.021, `stop_pct_dec` 0.012 (over the
  0.01 line), then `ret5d_prior` 0.010, `spy_vs_open` 0.009, `dist_vwap_atr_dec` 0.007; every other column under
  0.007; `mins_from_open` −0.003 and `or_pos` −0.006 (permuting them HELPS). The crowding / clock columns that
  rise through a cell move nothing (`setup_lots_today_before` 0.002, `day_lots_before` −0.001,
  `sym_lots_today_before` 0.000). `slip_r` correlations: failure 9. Feature bar end ≤ entry on every row; no form /
  identity / outcome column in W1-W5, W7 or the nulls (asserted in code).
- **Demeaning (check 2).** Training means from training rows only (asserted per fold by a second route). The
  demeaned target helps a little: W1 − W7 ρ_d +0.012 (t 1.85).
- **Cost basis (check 3).** Failure 12.
- **Twins (check 4).** 23.3% of OOS lots have a twin; 30,216 lots after the collapse. Slope of (R − cell mean) on
  the within-cell percentile rank of the score, R per full rank range: W1 −0.017 (t by lot −1.20 and by
  symbol-day −1.02, both OVERSTATED; by session −0.66); W2 −0.006 (−0.45 / −0.40 / −0.32); W3 +0.052 (3.67 /
  3.21 overstated; 2.05 by session); B1 +0.023 (1.63 / 1.43 / 0.54).
- **Family code (check 6).** No v3 fit uses one; W6 uses v0's whole-data code (flagged).
- **Upper bound that uses the future (check 7).** A perfect inside-setup ranker: gap +1.055R per lot (t 34.2); its
  top lots average +0.637R, the rest −0.396R. The size on offer is large; the models collect none of it.
- **Addendum A1.6 (descriptive; conditions on the outcome).** Rank correlation of each score with entry order
  inside cells (positive = later lots score higher): W1 −0.009 (t −0.34), W2 +0.023 (1.50), W3 +0.020 (1.55),
  W4 +0.020 (0.85), W5 −0.018 (−0.75), W6 +0.063 (2.72), W7 +0.043 (1.79). The fits do not lean toward early lots,
  so they did not collect the latch selection effect; taking order out raises every fit's ρ. Cells whose setup
  reached −2R closed that session (927 of 1,576; one row per identical signal, the real latch is per account) vs
  not (649): ρ_d W1 +0.011 (t 0.64) / +0.032 (1.93); W2 +0.035 (2.75) / −0.005 (−0.33); W3 +0.057 (3.96) / +0.016
  (1.11); B1 −0.007 (−0.42) / +0.068 (3.18).
- **S2 (v2's form: top tenth of ALL lots per session vs the rest, on `r_dm`; mostly an across-setup read).** W1
  +0.007R (t 0.14); **W2 +0.108R (t 3.01; +0.093 w/o best session)**; W3 +0.006 (0.19); W4 +0.069 (1.38); W5
  +0.037 (0.69); W6 −0.001 (−0.03); W7 −0.033 (−0.78); B1 −0.052 (−1.02). W2's top tenth: 3,500 lots, avg −0.030R,
  −0.043 w/o best day, −0.052 w/o top 2 days, best-day share n/a, day-clustered t −0.73: less negative than the
  rest, still a loss. Raw t, one of 8 scores, not the question of this run; decides nothing.
- **S3 (block cells, 468 cells, 29,358 lots, 8 blocks; also credits good days over bad days; descriptive only, no
  proposal can come from it).** Mean ρ (t over 8 blocks; order-neutral): W1 +0.023 (1.63; +0.017), W2 +0.050
  (2.17; +0.039), W3 +0.031 (1.21; +0.035), W4 +0.019 (0.95; 0.000), W5 +0.061 (3.61; +0.044), W6 +0.068 (3.10;
  +0.035), W7 +0.005 (0.26), B1 −0.038 (−1.31).
- **S4 (fifths of score inside cells, mean R minus the cell mean, lowest → highest; cells of 5-9 lots give one or
  two lots a fifth).** W1 −0.004 / +0.006 / +0.013 / +0.001 / −0.017 (the top fifth is the worst); W2 +0.005 /
  +0.006 / −0.003 / −0.014 / +0.006; W3 −0.013 / −0.030 / +0.009 / +0.017 / +0.016 (day t −2.5, −3.4, 1.6, 2.8,
  2.3); W6 −0.039 / +0.003 / +0.004 / +0.009 / +0.023.
- **Post-hoc, not pre-registered, decides nothing (1 check, 0 fits): calibration of the day t under random
  scores.** Because one registered B0 seed showed t 3.65, 600 further random scores (seeds 900000-900299 and
  5020-5319) were scored on the same cells: sd of the 36-session mean ρ_d 0.0065 and 0.0068 (median SE 0.0066), |t| ≥ 2 in 4.3% and 4.7% of draws,
  largest t 2.62 and 2.97 (smallest −3.12); first 300 only: mean ρ_d −0.0004, t ≥ 2 in 1.7%; gap sd 0.0109R, t ≥ 2 in
  3.0%. The day t
  is calibrated; the registered 20 seeds hold a tail draw.

## 10. What I read from it
- The registered question gets a **no**: a pooled model on 24 point-in-time columns does not rank a setup's own
  lots better than chance at the registered bar, and where there is a rank signal it does not turn into R.
- What ranking exists inside setups is **stop / target / cost geometry** (W3: ρ_d +0.043, t 4.51; G_d +0.030R,
  t 2.49, +0.023 w/o top 2 sessions, 14% from the best session; positive in both halves but only clear from
  ARENA: +0.052R, t 3.00, 17 sessions). It is a diagnostic control that cannot earn a verdict; its gap is below
  the +0.05R bar; it tracks the lots that slip more in R; and its top group still averages −0.115R (−0.126 w/o
  best day, −0.132 w/o top 2 days, best-day share n/a, day-clustered t −2.75). Post-hoc material for a new
  REGISTRY row at most (for example: a frozen W3 scored once on sessions from 2026-12-28), never a filter.
- The stock / market / crowding state adds nothing inside a setup and makes the geometry fit worse.
- The −2R latch leaves a visible selection footprint from ARENA (B1 ρ_d +0.051, t 3.60): any future
  inside-setup read needs the order-neutral form beside the raw one.

## 11. Implementation choices the PREREG left open (all fixed before the real run; listed in the json)
- N1 / N2 generators `default_rng(3000 + i)` / `default_rng(4000 + i)` are created fresh in every fold; N2 permutes
  inside each setup in sorted setup order.
- W2's sd is the sample sd (ddof 1).
- B0 random scores are drawn over OOS rows in fold order (each fold sorted by entry time); they are stored in the
  scores file.
- P-GAP ties: the lower tie key ranks first; order-neutral residuals are rounded to 1e-9 before the tie key.
- "W1 on the v2 basis" = the same W1 scores judged against `r_v2basis` (no refit).
- The code was smoke-tested once before the real run on SYNTHETIC outcomes (`r` replaced by random noise, 5
  boosting rounds, 2 null refits); no real outcome entered that test. Its cell counts matched BUILD_CHECKS.md.
- B1 uses `entry_time` itself (its ranks inside a cell are the entry order).
