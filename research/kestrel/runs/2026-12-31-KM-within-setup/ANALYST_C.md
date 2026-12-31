Educational only — not financial advice

# KM-03 — Kestrel-M v3 "within-setup ranking": analyst C, diagnostics (2026-12-31)

**Every number on this page is post-hoc and descriptive. It decides nothing and does not change analyst A's
verdict (FAIL: neither primary holds leg 1).** Nothing here is a filter, gate, skip rule or setup verdict. A
within-setup score is never a live per-setup filter (rule 26 STOP2); the per-setup and per-family rows describe the
pooled score only and are not a list to filter from.

- Source: **Live** lots (paper fills), R after LR8 costs on the `trades.meta` basis. Not a simulator.
- Out of sample (OOS): 36 sessions 2026-11-04..2026-12-24, 34,811 lots; 1,576 eligible (setup, session) cells
  (>= 5 lots) holding 31,301 lots in 243 setups. Whole window 57 sessions 2026-10-06..2026-12-24. Nothing after
  12-24 was loaded; the locked block was not read; no Alpaca request was made (SPY 5-minute bars from the scratch cache).
- Rule-change context: ARENA from session 2026-12-02 (19 OOS sessions before, 17 from); LR8 basis on every row.
- **No model was fitted here.** The scores are analyst A's registered walk-forward scores (`v3_oos_scores.parquet`):
  W1 `s_w1`, W2 `s_w2` (primaries), W3 `s_geo` (geometry + cost control), W4 `s_state` (state only).
- Metrics as registered: ρ = rank correlation of score with R inside a cell, lot-weighted per session; gap = top
  quarter minus rest inside a cell, per session; ρ° / G° = the same with entry order taken out (addendum A1).
  "t" = day t (t of the per-session value). In sub-groups a session counts when it has at least one eligible cell.
- My re-implementation reproduces analyst A exactly: W1 ρ +0.0183 (t 1.40), ρ° +0.0289 (t 2.19), gap −0.010R
  (t −0.57); W2 ρ +0.0228 (t 1.92), ρ° +0.0338 (t 3.06), gap +0.008R (t 0.54); W3 ρ +0.0427 (t 4.51), gap +0.030R
  (t 2.49); twins collapsed W1 ρ +0.0224 (t 1.80).
- **Post-hoc count: 494 numbers looked at, 0 fits** (oracle 9, variance 5, ARENA 8, lot-count tercile 12, family 92,
  side 8, time of day 20, twins 4, score spread 12, 30 busiest setups 120, single columns 106, the same on R before
  costs 30, within / between slopes 52, SPY path 16). Nothing is corrected for that count except section 6 (Holm / BH).
- Script `analyst_c.py` (this folder); output
  `/tmp/claude-0/-home-user-MCF/7797cdf6-46b3-5937-af25-612b7766e19a/scratchpad/km03/analyst_c/analyst_c.json` (scratch).

## Short answers

1. **Size on offer.** A perfect within-setup ranker (uses the future) would put +1.06R per lot between a cell's top
   quarter and the rest. One point of rank skill (ρ 0.01) is worth about 0.010R of gap, so the +0.05R bar needs
   ρ near 0.05. The primaries sit at 0.02-0.03.
2. **Where the skill is.** In the geometry + cost columns, not the stock / market state columns. W3 (8 columns) ranks
   inside setups at ρ +0.043 (t 4.5), gap +0.030R (t 2.5; +0.043R, t 3.2 with twins collapsed; +0.052R, t 3.0
   from ARENA). Adding the 16 state columns (W1) lowers it. W3 is a control and cannot earn a verdict.
3. **Which columns.** 8 of 26 single columns pass Holm inside cells. Four are slow, symbol-level friction columns:
   `atr_pct_prior` +0.089, `stop_pct_dec` +0.083, `log_adv` +0.067, `spread_bps` −0.055 (all |t| ≥ 5). About half of
   the stop / ATR effect is still there on R before costs. Signs agree with the 21 earlier sessions on 18 of 24 columns.
4. **A second metric fault.** The two SPY columns show the largest "signal" (ρ° −0.075, t −8.3), and it is not a
   forecast: lots of one session share one tape, so the lot entered at SPY's better level has the worse SPY move
   left. Given the lot's own later SPY move it is −0.0005 (t −0.04). Across sessions the sign is the opposite
   (+0.80R, t 4.1). The fitted models lean the across-session way and lose about 0.006-0.008 of ρ° to this.
5. **No setup, family or side stands out.** Of the 30 busiest setups 14-18 are positive on any primary measure
   (sign test p 0.36-1.0). Skill is thin and spread out, not held by a few setups.

## 1. Oracle bound — uses the future (post-hoc)

Score = the lot's own true R. Same cells, same top quarter (k = round(n / 4)).

| Live, OOS 36 sessions | value |
|---|---|
| gap top − rest, per session | **+1.055R** (t 34.2); w/o best session +1.043; w/o top 2 +1.033; best-session share 4% |
| order-neutral gap | +0.988R (t 33.2) |
| before ARENA (19 sessions) / from ARENA (17) | +1.000R (t 22.3) / +1.116R (t 29.4) |

| group (descriptive, setup mix differs) | lots | sessions | avg R | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| oracle top quarter | 8,018 | 36 | +0.637 | +0.635 | +0.625 | 6% | 19.1 |
| oracle rest | 23,283 | 36 | −0.396 | −0.399 | −0.402 | n/a | −15.1 |
| all covered lots | 31,301 | 36 | −0.131 | −0.140 | −0.144 | n/a | −4.14 |

**Partial skill ladder (uses the future).** Score = a × (rank of true R in the cell) + noise, 5 seeds a level:

| rank skill ρ reached | 0.00 | 0.015 | 0.045 | 0.093 | 0.188 | 0.366 |
|---|---|---|---|---|---|---|
| gap top − rest, R per lot | −0.004 | +0.015 | +0.046 | +0.096 | +0.194 | +0.380 |

Gap ≈ 1.04 × ρ. So: the +0.05R bar = ρ about 0.05; the run's detectable ρ (0.018) = about 0.019R; W3's ρ of 0.043
should give about +0.045R and gave +0.030R. These are spreads inside cells, not R available: no trade is added
or removed by any of this.

## 2. Where the outcome variance sits (covered OOS lots, R clipped at ±3; uses outcomes)

| share of variance | observed | expected from pure noise (same cell sizes) |
|---|---|---|
| between setups | 7.3% | 0.8% |
| between a setup's sessions (setup × day) | **27.4%** | 4.3% |
| between symbols inside a cell | 64.3% | 91.5% |
| between lots of one symbol inside a cell | 1.0% | 3.4% |

- Median cell: 12 lots in 11 symbols; 90% of cells have no repeated symbol. Within-cell sd of R 0.71.
- The lot-level differences this run tried to rank are, in size, close to what noise alone gives. The structure above
  noise is the **setup × day** level: a setup's lots of one session move together. A within-cell metric cannot credit
  that by design, and predicting it is close to day-type switching (rule 26 ask-first; nothing is proposed from it).

## 3. Splits of the registered scores (post-hoc; "gap" columns in R per lot)

ρ° and G° shown as value (day t). Gap columns: mean, w/o best session, w/o top 2 sessions, best-session share (n/a
when the sum is not positive).

### ARENA half, side, twins, setup lot-count tercile

| group | sessions | cells | lots | W1 ρ° | W2 ρ° | W3 ρ° | W4 ρ° | W2 G° | W3 gap | W3 gap w/o best | w/o top 2 | best share | W3 G° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all (registered) | 36 | 1,576 | 31,301 | +0.029 (2.19) | +0.034 (3.06) | +0.049 (5.17) | +0.017 (1.33) | +0.007 (0.50) | +0.030 (2.49) | +0.026 | +0.023 | 14% | +0.036 (2.45) |
| before ARENA | 19 | 942 | 22,074 | +0.042 (2.73) | +0.022 (1.78) | +0.030 (3.25) | +0.032 (2.04) | +0.002 (0.15) | +0.010 (0.64) | +0.004 | −0.003 | 63% | +0.013 (0.80) |
| from ARENA | 17 | 634 | 9,227 | +0.015 (0.66) | +0.047 (2.50) | +0.070 (4.37) | +0.001 (0.06) | +0.013 (0.47) | +0.052 (3.00) | +0.046 | +0.040 | 18% | +0.062 (2.53) |
| longs | 36 | 730 | 16,393 | +0.022 (1.82) | +0.035 (2.70) | +0.040 (3.19) | +0.004 (0.28) | +0.010 (0.57) | +0.041 (2.31) | +0.035 | +0.030 | 18% | +0.028 (1.49) |
| shorts | 36 | 845 | 14,902 | +0.040 (2.06) | +0.043 (2.28) | +0.061 (3.71) | +0.035 (1.80) | +0.016 (0.67) | +0.014 (0.78) | +0.007 | −0.000 | 51% | +0.044 (1.81) |
| twins collapsed | 36 | 1,410 | 26,657 | +0.032 (2.57) | +0.029 (2.66) | +0.055 (6.52) | +0.022 (1.62) | +0.006 (0.38) | +0.043 (3.22) | +0.038 | +0.033 | 14% | +0.048 (3.58) |
| setups 5-32 covered lots (81) | 33 | 150 | 1,256 | +0.043 (0.91) | +0.083 (1.88) | −0.016 (−0.38) | +0.067 (1.57) | +0.009 (0.19) | −0.038 (−0.70) | −0.055 | −0.070 | n/a | −0.007 (−0.12) |
| setups 35-115 (81) | 36 | 495 | 5,880 | +0.027 (1.42) | +0.049 (2.95) | +0.068 (3.06) | +0.026 (1.22) | −0.008 (−0.27) | +0.049 (2.07) | +0.039 | +0.032 | 22% | +0.056 (1.96) |
| setups 117-1,251 (81) | 36 | 931 | 24,165 | +0.027 (1.94) | +0.024 (1.86) | +0.041 (3.40) | +0.012 (0.90) | +0.014 (0.93) | +0.026 (1.67) | +0.019 | +0.013 | 28% | +0.027 (1.62) |

- W1 and W2 gaps (raw): W1 −0.018R before / −0.001R from ARENA; W2 −0.008R / +0.026R (t 0.98). Neither primary
  reaches R in any row.
- W3 keeps its sign in every row except the smallest setups, and is larger from ARENA (ρ° +0.070 against +0.030).
  ARENA made the cost filter (0.15R) and 1R = 0.125% the rule in every account, so the lot mix changed; 17 sessions.
- Twins do not carry it: with one lot per twin group W3 is higher, not lower.
- Seven setups hold lots of both sides; side rows rebuild the cells from one side's lots.

### Time of day (cells rebuilt from the bucket's lots)

| minutes from open | sessions | cells | lots | W1 ρ° | W2 ρ° | W3 ρ° | W4 ρ° | W3 gap | w/o best | w/o top 2 | best share | W3 G° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20-30 | 27 | 132 | 1,594 | +0.130 (2.53) | +0.107 (4.09) | +0.065 (1.33) | +0.085 (1.75) | −0.000 (−0.00) | −0.077 | −0.107 | n/a | −0.000 (−0.00) |
| 31-60 | 36 | 280 | 4,413 | +0.041 (0.99) | +0.071 (1.94) | +0.048 (1.39) | +0.001 (0.03) | −0.008 (−0.18) | −0.021 | −0.031 | n/a | −0.002 (−0.04) |
| 61-120 | 36 | 542 | 8,641 | +0.067 (3.70) | +0.045 (2.46) | +0.080 (3.99) | +0.044 (1.90) | +0.079 (2.38) | +0.064 | +0.055 | 21% | +0.077 (2.58) |
| 121-240 | 36 | 514 | 8,541 | +0.025 (1.55) | +0.036 (2.37) | +0.041 (1.92) | +0.018 (1.13) | +0.008 (0.23) | −0.003 | −0.014 | n/a | +0.022 (0.77) |
| 241-400 | 34 | 379 | 4,776 | +0.009 (0.35) | +0.044 (2.17) | +0.032 (1.33) | −0.011 (−0.49) | +0.033 (1.86) | +0.027 | +0.021 | 20% | +0.039 (1.56) |

ρ° is positive in every bucket for W1-W3. The one bucket where rank skill reaches R is 61-120 minutes for W3
(+0.079R, t 2.4): one of 20 bucket × score reads, not corrected, a slice chosen after the fact. Primary gaps by
bucket: W1 +0.126 / −0.033 / +0.025 / −0.046 / +0.060R; W2 −0.018 / −0.044 / +0.008 / −0.014 / +0.003R (none with |t| ≥ 2).

### Cells by how far the score itself is spread inside the cell (thirds of cells)

| score spread in the cell | W1 ρ° | W1 gap | W2 ρ° | W2 gap | W3 ρ° | W3 gap | W4 ρ° |
|---|---|---|---|---|---|---|---|
| low | +0.043 (3.18) | +0.020 (0.93) | +0.002 (0.10) | −0.006 (−0.18) | +0.012 (0.57) | +0.003 (0.13) | +0.031 (1.42) |
| mid | +0.020 (1.19) | +0.012 (0.39) | +0.051 (3.69) | +0.057 (2.46) | +0.031 (1.57) | +0.015 (0.56) | −0.005 (−0.21) |
| high | −0.012 (−0.37) | −0.040 (−1.04) | +0.032 (1.79) | −0.042 (−1.50) | +0.096 (2.93) | +0.014 (0.30) | +0.021 (0.57) |

W3 ranks where the geometry differs most inside the cell (ρ° +0.096). W1 does the opposite: where it is most
"confident" it ranks worst. That is the pattern of a model spending its spread on columns the cell metric cannot
credit (section 5).

### Families (23 with ≥ 200 covered lots) and the 30 busiest setups

| count of positive / negative (sign test p) | W1 | W2 | W3 | W4 |
|---|---|---|---|---|
| families, ρ | 11 / 12 (1.00) | 15 / 8 (0.21) | 17 / 6 (0.035) | 11 / 12 (1.00) |
| families, ρ° | 15 / 8 (0.21) | 15 / 8 (0.21) | 16 / 7 (0.093) | 13 / 10 (0.68) |
| families, gap | 10 / 13 (0.68) | 13 / 10 (0.68) | 7 / 16 (0.093) | 11 / 12 (1.00) |
| families with ρ° t ≥ 2 / ≤ −2 | 2 / 0 | 1 / 0 | 5 / 0 | 2 / 0 |
| 30 busiest setups, ρ | 14 / 16 (0.86) | 16 / 14 (0.86) | 17 / 13 (0.58) | 13 / 17 (0.58) |
| 30 busiest setups, ρ° | 17 / 13 (0.58) | 18 / 12 (0.36) | 20 / 10 (0.099) | 14 / 16 (0.86) |
| 30 busiest setups, gap | 13 / 17 (0.58) | 15 / 15 (1.00) | 11 / 19 (0.20) | 11 / 19 (0.20) |
| 30 busiest setups, G° | 14 / 16 (0.86) | 13 / 17 (0.58) | 12 / 18 (0.36) | 13 / 17 (0.58) |
| 30 busiest, own day t ≥ 2 / ≤ −2 on ρ° | 1 / 4 | 2 / 0 | 1 / 0 | 2 / 3 |

- The 30 busiest setups are 9 families (11 are CWT14, 8 GEN); twin copies and Workbench variants move together, so
  30 is fewer than 30 independent reads. Counting each family once: W2 ρ° 8 of 9 positive (p 0.039, one of 16 such
  counts), every other count inside chance.
- W3's pooled gap is positive while most single setups and families have a negative gap (7 of 23 families): the gap
  comes from the large GEN family, not from breadth. GEN (12,294 lots, 36 sessions): W3 ρ° +0.052 (t 3.52), G°
  +0.066R (t 2.79), w/o best session +0.059, w/o top 2 +0.051, best-session share 14%. CWT14 (6,161 lots): W3 ρ°
  +0.032 (t 0.77), G° +0.004R. GEN setups carry no mechanism of their own (rule 26); this is a description only.

Largest families (ρ° value (day t); G° = order-neutral gap):

| family | covered lots | sessions | W1 ρ° | W2 ρ° | W2 G° | W3 ρ° | W3 G° | W3 G° w/o best | w/o top 2 | best share |
|---|---|---|---|---|---|---|---|---|---|---|
| GEN | 12,294 | 36 | +0.038 (2.43) | +0.026 (1.73) | −0.008 (−0.36) | +0.052 (3.52) | +0.066 (2.79) | +0.059 | +0.051 | 14% |
| CWT14 | 6,161 | 34 | +0.021 (0.78) | +0.044 (1.30) | +0.005 (0.18) | +0.032 (0.77) | +0.004 (0.09) | −0.013 | −0.030 | n/a |
| L3 | 2,346 | 31 | +0.128 (1.64) | −0.014 (−0.20) | −0.044 (−0.43) | +0.068 (0.93) | +0.028 (0.35) | −0.010 | −0.044 | n/a |
| RW7 | 1,355 | 30 | +0.011 (0.27) | +0.051 (1.11) | +0.009 (0.13) | +0.099 (2.00) | +0.052 (0.76) | +0.013 | −0.012 | 75% |
| ULT | 1,154 | 23 | −0.044 (−1.07) | −0.007 (−0.11) | −0.023 (−0.90) | −0.042 (−0.90) | −0.019 (−0.60) | −0.036 | −0.052 | n/a |
| heat_fade_short | 617 | 17 | +0.096 (1.43) | +0.061 (1.02) | −0.018 (−0.30) | +0.020 (0.31) | −0.098 (−0.97) | −0.165 | −0.201 | n/a |
| RW3S | 586 | 15 | −0.016 (−0.22) | +0.067 (1.22) | +0.041 (0.60) | +0.027 (0.39) | −0.071 (−0.80) | −0.109 | −0.152 | n/a |
| RW3 | 520 | 30 | −0.032 (−0.41) | +0.006 (0.11) | +0.034 (0.38) | +0.025 (0.35) | −0.044 (−0.46) | −0.076 | −0.106 | n/a |

The other 15 families (200-491 lots each) and the 30 setup rows are in `analyst_c.json` (`splits.*.family`,
`splits.*.top30.rows`). Rows with |t| ≥ 2 among those 15 families: W1 MF4 +0.227 (3.01); W2 MF2 +0.282 (2.81); W3
MF3 +0.193 (2.67), CWT09 +0.179 (2.01), MF2 +0.281 (2.04): 5 of 45, about what chance gives twice over, all under
500 lots.

## 4. Single columns inside setups (no fit; ρ° = order-neutral rank correlation with LR8 R inside cells)

26 columns: the 24 W1 inputs plus two entry-time facts built only from lots already closed before the entry
(`sym_closed_r` = mean R of the same symbol's closed lots from other setups that session; `book_recent_r` = mean R of
all same-side lots closed in the prior 30 minutes). Two-sided p from the day t, Holm and BH over the 26. "Early" = the
21 sessions 10-06..11-03 that no OOS number uses (11,900 lots in cells). "Gross" = R before costs.

| column | OOS ρ° (t) | Holm p | BH p | w/o best / w/o top 2 sessions | before / from ARENA | G°, R (t) | G° w/o best / top 2 / best share | early ρ° (t) | gross ρ° (t) | gross G°, R (t) |
|---|---|---|---|---|---|---|---|---|---|---|
| `spy_vs_open` | −0.075 (−8.28) | <0.001 | <0.001 | −0.079 / −0.082 | −0.083 / −0.066 | −0.085 (−4.92) | −0.092 / −0.097 / n/a | −0.027 (−0.82) | −0.074 (−8.63) | −0.084 (−4.92) |
| `spy_vs_0950` | −0.075 (−8.25) | <0.001 | <0.001 | −0.079 / −0.082 | −0.083 / −0.065 | −0.085 (−4.91) | −0.092 / −0.097 / n/a | −0.047 (−2.58) | −0.074 (−8.61) | −0.083 (−4.92) |
| `log_adv` | +0.067 (6.17) | <0.001 | <0.001 | +0.062 / +0.059 | +0.055 / +0.081 | +0.021 (1.50) | +0.014 / +0.010 / 37% | +0.052 (2.04) | +0.057 (5.33) | +0.014 (1.00) |
| `atr_pct_prior` | +0.089 (5.85) | <0.001 | <0.001 | +0.085 / +0.080 | +0.079 / +0.100 | **+0.067 (3.39)** | +0.059 / +0.050 / 14% | +0.061 (2.02) | +0.041 (2.77) | +0.049 (2.46) |
| `stop_pct_dec` | +0.083 (5.36) | <0.001 | <0.001 | +0.078 / +0.074 | +0.076 / +0.091 | +0.058 (2.91) | +0.050 / +0.042 / 17% | +0.058 (1.61) | +0.035 (2.35) | +0.040 (2.02) |
| `sym_lots_today_before` | +0.042 (5.31) | <0.001 | <0.001 | +0.039 / +0.035 | +0.038 / +0.046 | +0.014 (1.44) | +0.010 / +0.007 / 28% | +0.005 (0.52) | +0.033 (4.45) | +0.009 (0.99) |
| `spread_bps` | −0.055 (−5.01) | <0.001 | <0.001 | −0.059 / −0.063 | −0.045 / −0.066 | −0.044 (−3.83) | −0.048 / −0.052 / n/a | −0.018 (−0.54) | −0.092 (−8.62) | −0.055 (−4.90) |
| `rvol_so_far` | +0.036 (3.81) | 0.010 | 0.002 | +0.033 / +0.031 | +0.050 / +0.021 | +0.005 (0.39) | +0.001 / −0.004 / 83% | +0.019 (1.43) | +0.037 (3.95) | +0.006 (0.44) |
| `range_so_far_atr` | −0.026 (−2.71) | 0.19 | 0.030 | −0.029 / −0.032 | −0.019 / −0.034 | −0.017 (−1.05) | −0.022 / −0.028 / n/a | −0.056 (−2.18) | −0.019 (−2.18) | −0.011 (−0.73) |
| `ret5d_prior` | −0.027 (−2.15) | 0.65 | 0.099 | −0.032 / −0.037 | −0.051 / +0.000 | −0.025 (−1.61) | −0.030 / −0.036 / n/a | −0.049 (−1.51) | −0.021 (−1.84) | −0.027 (−1.81) |
| `log_price_dec` | −0.015 (−2.02) | 0.81 | 0.12 | −0.017 / −0.020 | −0.008 / −0.023 | −0.016 (−1.94) | −0.021 / −0.024 / n/a | +0.031 (1.33) | −0.039 (−5.32) | −0.024 (−2.81) |
| `range_pos` | +0.015 (1.51) | 1.0 | 0.31 | +0.012 / +0.009 | +0.012 / +0.019 | +0.021 (1.52) | +0.016 / +0.011 / 25% | −0.011 (−0.31) | +0.020 (2.11) | +0.022 (1.63) |
| `tgt_r_dec` (22,057 lots) | +0.003 (0.41) | 1.0 | 0.89 | +0.001 / −0.002 | −0.003 / +0.010 | +0.027 (1.83) | +0.020 / +0.016 / 28% | +0.027 (0.81) | +0.001 (0.11) | +0.027 (1.87) |
| `stop_cost_r` (15,453 lots) | −0.002 (−0.14) | 1.0 | 1.0 | −0.008 / −0.013 | −0.003 / −0.001 | +0.024 (1.39) | +0.018 / +0.012 / 27% | +0.067 (3.32; 369 lots) | +0.031 (2.24) | +0.034 (2.01) |
| `sym_closed_r` (4,952 lots) | +0.003 (0.10) | 1.0 | 1.0 | −0.007 / −0.015 | +0.025 / −0.028 | −0.023 (−0.54) | −0.034 / −0.046 / n/a | +0.011 (0.28) | −0.010 (−0.39) | −0.024 (−0.58) |
| `book_recent_r` (26,573 lots) | −0.008 (−0.52) | 1.0 | 0.84 | −0.013 / −0.018 | −0.016 / +0.002 | −0.009 (−0.46) | −0.015 / −0.021 / n/a | −0.053 (−2.17) | −0.006 (−0.45) | −0.008 (−0.45) |

Not shown (|t| < 1.5 on every read): `stop_atr_dec`, `mins_from_open` (ρ° −0.002; raw ρ −0.020, the entry-order
effect), `side` (constant inside almost every cell), `gap_pct`, `gap_atr`, `from_open_atr`, `dist_vwap_atr_dec`,
`or_pos`, `day_lots_before` and `setup_lots_today_before` (both are the entry order inside a cell: ρ° = 0 by
construction, raw ρ −0.023, t −1.72).

- **Holm ≤ 0.05: 8 of 26** (the two SPY columns, `log_adv`, `atr_pct_prior`, `stop_pct_dec`,
  `sym_lots_today_before`, `spread_bps`, `rvol_so_far`); BH adds `range_so_far_atr`. On the whole window (57
  sessions) the same eight pass Holm except `spread_bps` (Holm 0.097), and `range_so_far_atr` passes (0.034).
- **Replication on the early block:** the sign of ρ° agrees between the 21 early sessions and the 36 OOS sessions for
  18 of 24 columns with a non-zero value (sign test p 0.023); rank correlation of the 26 values +0.60.
- **In R:** only three columns move the top-quarter gap with |t| ≥ 2.9: `atr_pct_prior` +0.067R, `stop_pct_dec`
  +0.058R, `spread_bps` −0.044R. Every one of them alone is larger than either fitted primary (W1 −0.007R, W2 +0.007R).
- **Costs or more?** Before costs the stop / ATR ranks halve (ρ° +0.083 → +0.035; +0.089 → +0.041) and the gaps keep
  about two thirds (+0.040R, t 2.0; +0.049R, t 2.5). `spread_bps` is stronger before costs (−0.092, t −8.6): the
  spread is paid in the paper fill itself. So this is friction per R (a wide stop in a volatile, liquid, tight-spread
  name loses less of each R to costs and to the spread), partly LR8 arithmetic and partly in the fills. It is not a
  read of direction.
- **Names already in play:** a symbol that other lots have already traded that session ranks higher
  (`sym_lots_today_before` +0.042, t 5.3; +0.033 before costs), as does high relative volume (+0.036). The R gap is
  small (+0.014R, t 1.4). What that symbol's closed lots made earlier in the day says nothing (`sym_closed_r` +0.003,
  t 0.10, 21% of lots have a value): it is participation, not profit carry-over.
- Rank order inside a cell is unchanged by W2's within-setup z-scores, so single columns cannot explain W1 vs W2.

## 5. A second fault in the within-cell metric: lots of one session share one tape (post-hoc)

Addendum A1 took entry order out because the −2R latch makes early lots look better. The single-column table shows
the same kind of problem for any column that follows the session's own path.

| read (Live, OOS, order-neutral, inside cells) | value (day t) |
|---|---|
| `spy_vs_0950` (side-signed SPY move since 09:50 at entry) with R | −0.075 (−8.25) |
| `spy_vs_0950` with the lot's own later SPY move, entry to exit (uses the future) | **−0.479 (−20.7)** |
| the lot's own later SPY move with R (uses the future) | +0.102 (4.81) |
| `spy_vs_0950` with R, given the lot's own later SPY move | **−0.0005 (−0.04)** |

Slope of clipped R on each column's percentile rank (R per lot across the whole range; session-clustered t):

| column | inside cells | between a setup's sessions | share of the column's variance inside cells |
|---|---|---|---|
| `spy_vs_0950` | −1.08 (−6.4) | **+0.80 (+4.1)** | 7% |
| `spy_vs_open` | −1.18 (−6.1) | +0.48 (+2.6) | 6% |
| `book_recent_r` | −0.43 (−3.5) | +0.43 (+3.5) | 16% |
| `mins_from_open` | −0.19 (−2.6) | +0.42 (+2.5) | 23% |
| `day_lots_before` | −0.23 (−3.1) | +0.09 (+0.9) | 20% |
| `dist_vwap_atr_dec` | −0.01 (−0.1) | +1.13 (+4.4) | 27% |
| `from_open_atr` | −0.04 (−0.5) | +0.88 (+5.6) | 31% |
| `stop_pct_dec` | +0.13 (+3.0) | +0.61 (+4.3) | 44% |
| `atr_pct_prior` | +0.13 (+3.3) | +0.53 (+4.1) | 50% |
| `log_adv` | +0.06 (+3.2) | +0.49 (+1.7) | 77% |
| `spread_bps` | −0.08 (−3.0) | +0.08 (+0.3) | 82% |

- Two lots of one setup on one day see the same SPY path. The one entered when SPY had already moved further its
  way has, by subtraction, less of that move left (median hold 86 minutes). Inside a cell that reads as "with the
  tape = worse", t −8, and it disappears completely once the lot's own later SPY move is held fixed. It is not
  knowable at entry and is not a reason to fade the tape. Between sessions the sign is the opposite.
- Every column that tracks the session's path flips sign the same way (SPY, recent book R, clock, lot count). The
  "between" sign is a setup's better days against its worse days, which the cell metric cannot see (section 2) and
  which is day-type territory (rule 26 ask-first): shown to explain the metric, not as a proposal.
- **Effect on the registered scores.** The fitted models lean with the tape inside cells (rank correlation of the
  score with `spy_vs_0950`: W1 +0.073, t 4.5; W2 +0.075, t 6.0; W4 +0.054, t 3.2; W3 −0.004), so the cell metric
  marks them down:

| score | ρ° as registered | ρ° given `spy_vs_0950` too | ρ° given the lot's later SPY move (uses the future) |
|---|---|---|---|
| W1 | +0.029 (2.19) | +0.037 (2.79) | +0.032 (2.61) |
| W2 | +0.034 (3.06) | +0.040 (3.73) | +0.039 (3.82) |
| W3 | +0.049 (5.17) | +0.046 (4.81) | +0.039 (4.64) |
| W4 | +0.017 (1.33) | +0.023 (1.76) | +0.021 (1.66) |

  The correction is small (+0.006..+0.008 for the fits) and changes no leg: the verdict's failing parts are raw ρ and
  the gap in R, and W1 / W2 stay below W3. It does mean W1's "state columns hurt" (W1 − W3 −0.024, t −1.75) is
  partly this.
- The −0.075 on the SPY columns is therefore **not** one of the "8 real columns": 6 remain (four friction columns,
  two in-play columns).

## 6. What the optimistic lens found, and what it did not

Found (all post-hoc, all need a frozen forward read before they mean anything):
- Lots inside a setup are rankable, a little, by slow friction columns known long before entry: `atr_pct_prior`,
  `stop_pct_dec`, `log_adv`, `spread_bps`. They replicate in sign on the 21 early sessions, hold in both ARENA
  halves, on both sides, with twins collapsed, and about half survives before costs. In R: +0.03..+0.07R per lot
  between a cell's top quarter and the rest, against +1.06R for a perfect ranker.
- The gradient-boosted fit on 24 columns did worse than its own 8-column subset and worse than three single columns.
  Cause candidates seen here: a target that keeps the setup × day level (27% of the variance) the cell metric
  cannot credit; tape-path columns scored against the shared-tape fault; 16 state columns with no within-cell signal.

Not found:
- No rank skill from where the stock is in its day (`dist_vwap_atr_dec`, `from_open_atr`, `range_pos`, `or_pos`,
  gap columns): the pre-registered "room left" mechanism has no support inside cells. "Tape" has no support
  either once the shared path is removed. "Crowding" (`sym_lots_today_before`) has the opposite sign to the one
  the mechanism named.
- No setup, family, side or lot-count tier where W1 or W2 reaches R.
- No carry-over from a symbol's earlier closed lots or from the book's last 30 minutes.

## 7. Ideas for new lane-M rows (why-new on each; all report-only)

1. **(proposed row, number for the orchestrator to assign; KM-19..23 are free today) KM-19 — friction rank inside setups, frozen and read once forward.** A no-fit score fixed today: the mean of
   four within-cell ranks (`atr_pct_prior` +, `stop_pct_dec` +, `log_adv` +, `spread_bps` −), plus W3 frozen as
   fitted, read once on sessions from 2026-12-28 with ρ°, G°, net and gross R. *Why new:* v3 registered geometry
   only as a control that cannot earn a verdict; it is the only score that ranked (ρ +0.043, t 4.5; +0.030R,
   t 2.5), it was never a primary and never read forward. It also says whether the effect is LR8 arithmetic
   (cost in R falls as the stop widens) or shows in gross R as well. Never a filter (STOP2).
2. **KM-20 — shared-tape-safe within-setup metric (tool).** Add a path-neutral ρ (partial on the session's tape
   columns, or compare a lot only with setup-mates entered within N minutes) to the v3 scorer and re-read v0-v3
   with it. *Why new:* A1 fixed entry order only. This is a second, opposite-signed fault (SPY column −0.075, t −8.3
   inside cells, +0.80R, t 4.1 between sessions, zero given the lot's later SPY move); no KNOWLEDGE line has it, and
   it touches every model that carries `spy_vs_*`, the clock or a running count.
3. **KM-21 — cell-demeaned pairwise ranker, small and monotone.** One configuration: target = R minus the (setup,
   session) cell mean inside the training window (or a pairwise loss inside cells), 6-8 columns, no tape-path
   column, monotone signs fixed in advance from the early block. *Why new:* addendum A2 noted v3's target was
   demeaned by setup only and declined to add a cell-demeaned one; W1 then lost to its own subset (−0.024, t −1.75;
   −0.052, t −2.30 from ARENA) and ranked worst where it was most spread. No run has trained on the quantity the
   metric scores.
4. **KM-22 — names in play, across setups (with lane H).** Does a symbol-day carry a common component across
   different setups (leave-one-setup-out, entry-time facts only: lots so far, relative volume at 09:50)? *Why new:*
   `sym_lots_today_before` (+0.042, t 5.3) and `rvol_so_far` (+0.036, t 3.8) are the only state columns with
   within-setup rank signal, while the symbol's earlier closed R carries nothing; 64% of the variance is between
   symbols inside a cell. No row covers cross-setup symbol-day structure (KM-18 counts independent lots; it does
   not ask what they share). A positive result is a Move Hunt precursor, not a lot filter.
5. **KM-23 — what is the setup × day component made of? (measurement only; ask-first topic adjacent.)** Split the
   27% setup × day share into common tape (the lots' own later SPY move), sector, and setup-specific parts.
   *Why new:* no run has sized it, and it bounds every within-setup or lot-level model from above. **Flag:** acting
   on it would be a day-type switch (rule 26 ask-first; the prior results sit under that guardrail), so the row is a
   decomposition for the knowledge base only and proposes nothing.

## 8. Limits

- 36 sessions, one market stretch; ARENA changes the lot mix at session 20 of 36.
- 494 numbers were looked at. Only the single-column table is corrected (Holm / BH over 26). Time-of-day, family,
  setup and score-spread rows are uncorrected slices.
- The early-block sign check uses sessions that were training rows for the fitted scores, but no single-column
  number here used them before.
- Paper fills. Cells of 5+ lots only: rare-trigger setups are outside every table.
- The oracle, the variance table, the "between" slopes and every "later SPY move" line use the future and are
  labelled so.
