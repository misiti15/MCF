Educational only — not financial advice

# KH-09 HOLDOUT — realised vs option-implied move on names the 09:50 who-moves list flags

Scored ONCE, 2026-12-31 about 17:21 ET, by the holdout scorer, from the frozen scripts (freeze commit `3e81dd7d`,
hashes in `results/HOLDOUT_FREEZE.txt`; every script hash re-checked just before the run; nothing edited, no second
run, no new cut). HOLDOUT = 141 sessions 2026-06-01..2026-12-23 (88 on 2-year history bars + 53 on Live session
bars). DEV = DEV-score, 175 sessions 2025-09-09..2026-05-21.

**Source of every number:** a bar study (2-year history bars + Live session bars + Alpaca option bars, OPRA
1-minute trade bars). Not Live trades, not a 2-year backtest, not Shadow, not Session replay. Option returns: engine
"KH-09 option-bar straddle event study with the options_1206 cost model" (2026-12-04 spread snapshot x 1.5 + $0.05 a
contract a side: the snapshot is an ASSUMPTION for every earlier session). MCF trades stock: lane C is a measurement,
never a setup. No stock trade line was registered, so there is no LR8 line. Decisions at 09:50, no entry before
09:51. Prior carried: options as an MCF overlay 0 of 206 cells (`research/options_1206/REPORT.md`).

## 1. In plain words (failures first)

1. **SIZE fails.** On the holdout, flagged names moved 0.87 x what their options charged (median 0.67; 34% beat the
   price). Matched unflagged names moved 0.79 x. The gap, A1 = +0.074, is a third of DEV's +0.236 and its t is 2.15
   (carry 1.84) against a bar of 2.50.
2. **Flagged names did not beat the price.** A4 = -0.142 (t -5.52) on the holdout; DEV was -0.005. A straddle buyer
   on flagged names starts 14% behind before any spread.
3. **The gap is gone without earnings names.** DA13: A1 = -0.011 (t -0.27) once names with an earnings flag are
   removed from both sides (270 of 1,059 flagged names carried a flag). DEV has no earnings calendar, so DEV's
   +0.236 was never checked for this. The gap also sits in expiries 3+ sessions away (+0.217, t 4.25) and is absent
   for same-day expiries (-0.022), where the time rule plays no part.
4. **The clean same-day line reversed.** A2 = -0.042 (t -0.47, 31 sessions); DEV was +0.168.
5. **TRADE fails.** Buying the straddle at 09:51+ and selling at the close lost 14.52% of premium after the cost
   model (287 trades, 115 sessions, t -4.24), 5.22% before any cost. Against matched unflagged straddles it was 5.01
   points WORSE (C5, t -1.25). Selling it lost too (-4.08%, worst day -217%).
6. **WHO is not measurable, and it is the one positive.** Only 81 holdout sessions have 5+ movers with a usable
   straddle (floor 100, failed on a count before any score). Description only: adding the implied move to the nine
   facts lifted recall of the 5-name list by +3.44 points (28.3% vs 24.9%, t 3.53, carry 3.96), larger than DEV's
   +1.65 (t 2.00), positive on both bar tiers, without funds and without earnings names. By the rule text it would
   still be a FAIL, because the DEV leg missed its bar.
7. **Coverage is the limit either way.** 46.4 catalogue movers a session; 10.9% of them (5.0 a session) have a valid
   09:50 straddle; the trade reaches 0.40 movers a session.

## 2. Verdicts (PREREG section 7, applied mechanically)

HOLDOUT t bar 2.50 on the day-clustered t AND the carry t (Bonferroni, one-sided 5% over the 8 gated cells; all 8
scored, no selection). DEV bar 2.72.

| part | verdict | deciding rule |
|---|---|---|
| **SIZE** (headline) | **FAIL** — "priced: the 09:50 straddle already charges for the list" | S1 fails: HOLDOUT A1 +0.074 clears the +0.05 floor, day t 2.15 / carry t 1.84 < 2.50 |
| **WHO** | **NOT MEASURABLE** (INFRA: 81 sessions with >= 5 movers in OPTV, floor 100). Mechanical read of the rules: FAIL on the DEV leg of W1 | verdict cell B2 ("list too large": median OPTV 114 DEV / 106 HOLDOUT < 200) |
| **TRADE** | **FAIL** | T3 fails: HOLDOUT C5 -5.01 points, t -1.25 / -1.97. T1, T2, T4 fail too (C1 -14.52%) |
| **Run** | SIZE FAIL / WHO not measurable / TRADE FAIL. No proposal. Lanes are not averaged | |

The 8 gated cells against the holdout bar:

| cell | DEV mean (day t / carry t) | HOLDOUT mean (day t / carry t) | clears 2.50 on both t | note |
|---|---|---|---|---|
| A1 | +0.236 (8.00 / 8.21) | +0.074 (2.15 / 1.84) | no | floor +0.05 met |
| A2 | +0.168 (2.71 / 3.45) | -0.042 (-0.47 / -0.49) | no | sign flipped |
| A3, points | +14.27 (8.02 / 8.16) | +4.80 (2.26 / 1.89) | no | |
| A4 | -0.005 (-0.20 / -0.25) | -0.142 (-5.52 / -5.46) | no | negative, abs t > 3.2 |
| B1, points | +3.95 (3.57 / 3.92) | +4.49 (2.76 / 4.37) | yes | labelled "list too large"; lane not measurable |
| B2, points | +1.65 (2.00 / 1.73) | +3.44 (3.53 / 3.96) | yes | lane not measurable; DEV leg under 2.72 |
| C1, % of premium | -6.73 (-2.75 / -2.99) | -14.52 (-4.24 / -4.70) | no | negative |
| C5, points | +0.53 (0.10 / 0.14) | -5.01 (-1.25 / -1.97) | no | negative |

### SIZE rules

| rule | result | numbers |
|---|---|---|
| S1 A1 >= +0.05, t >= 2.50; DEV > 0, t >= 2.72 | **FAIL** | HOLDOUT +0.074, t 2.15 / 1.84. DEV +0.236, t 8.00 / 8.21 |
| S2 > 0 w/o best day, w/o top 2; best-day share < 50% | holds | +0.064, +0.058, 14% |
| S3 > 0 on both bar tiers | holds | 2-year history bars +0.059 (t 1.48, 84 sessions); Live session bars +0.097 (t 1.55, 53 sessions) |
| S4 A4 > 0, t >= 2.50; DEV A4 > 0 | **FAIL** | HOLDOUT -0.142 (t -5.52); DEV -0.005 |
| S5 A2 > 0 and A3 > 0 on both blocks | **FAIL** | A2 HOLDOUT -0.042; A3 +4.80 points |
| S6 DA9 under half of A1; DA10 inside +-0.03 | holds | DA9 -0.004 (20 seeds, sd 0.046); DA10 +0.019 |
| S7 A1 > 0 under DA1, DA2, DA3, DA13 | **FAIL** | DA1 +0.121, DA2 +0.042, DA3 +0.033, **DA13 -0.011** |

FAIL wording with DA7 / DA8: the repricing did NOT happen that morning. Flagged names' implied volatility was lower
than the day before by 0.097 more than the controls' (DA8, t -5.43; DEV -0.091), and pricing with yesterday's
volatility gives no gap either (DA7 stale A1 -0.090, t -1.43, 85 sessions). M2 is not supported; the plain reading
is that the price was already there, and what gap there is belongs to names with earnings inside the expiry.
INFRA (SIZE) on the holdout: 137 sessions with >= 3 names (floor 100), 1,041 name-sessions (floor 600), 1.0% of
flagged valid names without a control, 31 sessions for A2: all pass.

### WHO rules (description only: lane not measurable)

| rule | mechanical read | numbers (verdict cell B2) |
|---|---|---|
| W1 HOLDOUT >= +2.0 points, t >= 2.50; DEV > 0, t >= 2.72 | HOLDOUT leg holds, **DEV leg fails** | HOLDOUT +3.44, t 3.53 / 3.96. DEV +1.65, t 2.00 / 1.73 |
| W2 > 0 w/o best day, w/o top 2; best-day share < 50% | holds | +3.12, +2.91, 10% |
| W3 > 0 on both bar tiers | holds | 2-year history bars +2.92 (t 2.35, 53 sessions); Live session bars +4.41 (t 2.85, 28 sessions) |
| W4 other gated cell (B1) > 0 on both blocks | holds | +3.95 DEV, +4.49 HOLDOUT |
| W5 DB9 > 0 and DB10 > 0 | holds | B2 without funds +4.15 (t 3.58); without earnings-today names +4.86 (t 3.40) |

Yesterday's implied move (DB3) gives 27% of the B2 lift on the holdout (+0.92, t 0.78) and 59% of B1: under the
two-thirds line, so not "known yesterday" at the 5-name list. Noise placebo DB7: -0.10 at K (range -0.73..+0.30),
MDE 0.62 points.

### TRADE rules

| rule | result | numbers |
|---|---|---|
| T1 C1 > 0 after the cost model, t >= 2.50; DEV C1 > 0 | **FAIL** | HOLDOUT -14.52% (t -4.24 / -4.70); DEV -6.73% |
| T2 C1 > 0 w/o best day, w/o top 2; best-day share < 50% | **FAIL** | -16.07%, -17.37%; share n/a (total < 0) |
| T3 C5 > 0, t >= 2.50; DEV C5 > 0; > 0 w/o best day | **FAIL** | HOLDOUT -5.01 points (t -1.25 / -1.97), w/o best -6.83; DEV +0.53, w/o best -1.01 |
| T4 C1 > 0 on both bar tiers | **FAIL** | 2-year history bars -13.01% (70 sessions); Live session bars -16.86% (45 sessions) |

C5 for T3 is the literal >= 3-names version (fixed in `results/HOLDOUT_FREEZE.txt` before the run). The post-hoc
C5-all reading is also negative (-3.14 points, t -0.85). INFRA (TRADE): 287 trades (floor 250), 115 sessions, 31 of
319 entries dropped for a missing print (9.7%), 21 of 287 exits by parity (7.3%), 36 of 287 trades without a control
(12.5%): all pass. Cost charged 9.30% of premium; tight line (comparison only) -8.38%; before costs -5.22% (t -1.43).

## 3. Lane A (SIZE): DEV vs HOLDOUT, every registered configuration

Value = X = realised / implied - 1, in units of the implied move (A3 in points; DA8 = ln volatility ratio; DA5 = largest
excursion / implied). Before option costs (lane A has no trade). MDE (from DA10): DEV 0.051, HOLDOUT 0.063.
"2y" = 2-year history bars tier, "live" = Live session bars tier. A4_A1set, the "today_same" rows and DA16_level
are level lines of their cell, not extra configurations.

| cell | block | n | sessions | mean | w/o best day | w/o top 2 | best-day share | day t | carry t | flagged / controls level |
|---|---|---|---|---|---|---|---|---|---|---|
| DA10 control against control: first control minus its other controls, X | DEV | 1748 | 173 | +0.016 | +0.012 | +0.008 | 27% | +0.80 | +0.74 | -0.229 / -0.246 |
|  | HOLDOUT | 1035 | 137 | +0.019 | +0.012 | +0.006 | 39% | +0.74 | +0.80 | -0.202 / -0.220 |
| A1 = P0-SIZE | DEV | 1751 | 173 | +0.236 | +0.229 | +0.223 | 3% | +8.00 | +8.21 | -0.004 / -0.240 |
|  | HOLDOUT | 1041 | 137 | +0.074 | +0.064 | +0.058 | 14% | +2.15 | +1.84 | -0.139 / -0.213 |
| A2 same-day X0 flagged - controls | DEV | 345 | 36 | +0.168 | +0.152 | +0.138 | 12% | +2.71 | +3.45 | +0.007 / -0.160 |
|  | HOLDOUT | 221 | 31 | -0.042 | -0.095 | -0.117 | n/a | -0.47 | -0.49 | -0.082 / -0.040 |
| A3 share beating the price, points | DEV | 1751 | 173 | +14.27 | +13.97 | +13.68 | 3% | +8.02 | +8.16 | +42.255 / +27.984 |
|  | HOLDOUT | 1041 | 137 | +4.80 | +4.10 | +3.70 | 15% | +2.26 | +1.89 | +33.459 / +28.660 |
| A4 level, all flagged valid | DEV | 1757 | 173 | -0.005 | -0.013 | -0.020 | n/a | -0.20 | -0.25 |  |
|  | HOLDOUT | 1052 | 137 | -0.142 | -0.149 | -0.156 | n/a | -5.52 | -5.46 |  |
| A4 on the A1 name set (same number, shown for the level) | DEV | 1751 | 173 | -0.004 | -0.012 | -0.020 | n/a | -0.16 | -0.19 |  |
|  | HOLDOUT | 1041 | 137 | -0.139 | -0.146 | -0.152 | n/a | -5.39 | -5.34 |  |
| DA1 A1 under R2 | DEV | 1751 | 173 | +0.330 | +0.320 | +0.312 | 4% | +7.86 | +8.02 | +0.408 / +0.078 |
|  | HOLDOUT | 1041 | 137 | +0.121 | +0.109 | +0.099 | 11% | +2.64 | +2.25 | +0.219 / +0.098 |
| DA2 A1 with VWAP legs | DEV | 1574 | 171 | +0.221 | +0.214 | +0.207 | 4% | +7.17 | +7.29 | -0.030 / -0.251 |
|  | HOLDOUT | 919 | 132 | +0.042 | +0.031 | +0.022 | 26% | +1.10 | +0.99 | -0.163 / -0.205 |
| DA3 A1 other matching | DEV | 1747 | 173 | +0.197 | +0.190 | +0.182 | 4% | +6.92 | +7.13 | -0.004 / -0.201 |
|  | HOLDOUT | 1050 | 137 | +0.033 | +0.025 | +0.019 | 26% | +1.06 | +0.99 | -0.142 / -0.175 |
| DA4 A1 uncapped | DEV | 1751 | 173 | +0.237 | +0.229 | +0.223 | 4% | +7.97 | +8.25 | -0.003 / -0.240 |
|  | HOLDOUT | 1041 | 137 | +0.073 | +0.062 | +0.056 | 15% | +2.09 | +1.80 | -0.138 / -0.211 |
| DA5 MX / IM | DEV | 1751 | 173 | +0.327 | +0.322 | +0.317 | 2% | +11.62 | +12.55 | +1.562 / +1.235 |
|  | HOLDOUT | 1041 | 137 | +0.152 | +0.140 | +0.132 | 8% | +4.17 | +3.90 | +1.418 / +1.266 |
| DA7 stale A4 | DEV | 931 | 149 | -0.057 | -0.073 | -0.080 | n/a | -1.66 | -1.59 |  |
|  | HOLDOUT | 462 | 87 | -0.200 | -0.214 | -0.225 | n/a | -5.49 | -4.97 |  |
| DA7_A4_today_same today's X, names with a stale value | DEV | 931 | 149 | +0.014 | +0.000 | -0.011 | 97% | +0.39 | +0.45 |  |
|  | HOLDOUT | 462 | 87 | -0.125 | -0.136 | -0.144 | n/a | -3.53 | -3.17 |  |
| DA7 stale A1 | DEV | 849 | 142 | +0.198 | +0.184 | +0.177 | 8% | +4.84 | +4.65 | -0.050 / -0.248 |
|  | HOLDOUT | 414 | 85 | -0.090 | -0.104 | -0.118 | n/a | -1.43 | -1.62 | -0.198 / -0.108 |
| DA7_A1_today_same today's A1, pairs with a stale value | DEV | 849 | 142 | +0.255 | +0.244 | +0.235 | 5% | +6.20 | +6.64 | +0.019 / -0.237 |
|  | HOLDOUT | 414 | 85 | -0.011 | -0.028 | -0.041 | n/a | -0.17 | -0.21 | -0.113 / -0.102 |
| DA8 repricing | DEV | 849 | 142 | -0.091 | -0.094 | -0.096 | n/a | -6.35 | -4.06 | -0.095 / -0.004 |
|  | HOLDOUT | 414 | 85 | -0.097 | -0.101 | -0.106 | n/a | -5.43 | -4.23 | -0.105 / -0.008 |
| DA11 rank 1-10 | DEV | 387 | 93 | +0.247 | +0.225 | +0.207 | 10% | +4.34 | +4.21 | -0.012 / -0.259 |
|  | HOLDOUT | 148 | 42 | +0.051 | +0.019 | -0.011 | 63% | +0.54 | +0.44 | -0.141 / -0.192 |
| DA11 rank 11-25 | DEV | 421 | 98 | +0.202 | +0.189 | +0.177 | 7% | +3.92 | +5.61 | -0.055 / -0.258 |
|  | HOLDOUT | 227 | 56 | +0.138 | +0.117 | +0.096 | 17% | +2.34 | +2.55 | -0.139 / -0.277 |
| DA11 rank 26-50 | DEV | 691 | 141 | +0.213 | +0.207 | +0.201 | 3% | +6.28 | +6.52 | -0.013 / -0.226 |
|  | HOLDOUT | 389 | 89 | +0.034 | +0.019 | +0.003 | 46% | +0.67 | +0.65 | -0.174 / -0.208 |
| DA12 D bucket 0 | DEV | 345 | 36 | +0.156 | +0.141 | +0.127 | 12% | +2.54 | +3.15 | -0.003 / -0.159 |
|  | HOLDOUT | 221 | 31 | -0.022 | -0.068 | -0.095 | n/a | -0.26 | -0.27 | -0.070 / -0.048 |
| DA12 D bucket 1-2 | DEV | 715 | 72 | +0.213 | +0.201 | +0.191 | 7% | +4.78 | +3.99 | -0.001 / -0.214 |
|  | HOLDOUT | 449 | 60 | +0.041 | +0.026 | +0.013 | 38% | +0.76 | +0.73 | -0.170 / -0.211 |
| DA12 D bucket 3+ | DEV | 683 | 65 | +0.307 | +0.290 | +0.274 | 7% | +6.07 | +5.14 | -0.011 / -0.317 |
|  | HOLDOUT | 349 | 47 | +0.217 | +0.191 | +0.178 | 14% | +4.25 | +4.30 | -0.123 / -0.340 |
| DA12 spread list A-C | DEV | 313 | 80 | +0.157 | +0.142 | +0.128 | 11% | +2.92 | +3.19 | -0.097 / -0.254 |
|  | HOLDOUT | 171 | 43 | +0.014 | -0.018 | -0.037 | 232% | +0.19 | +0.27 | -0.203 / -0.217 |
| DA12 spread list D | DEV | 1148 | 165 | +0.229 | +0.220 | +0.212 | 4% | +6.48 | +7.79 | -0.021 / -0.250 |
|  | HOLDOUT | 715 | 121 | +0.075 | +0.066 | +0.058 | 12% | +1.82 | +1.51 | -0.110 / -0.185 |
| DA12 spread list none | DEV | 50 | 14 | +0.243 | +0.182 | +0.125 | 31% | +1.76 | +2.15 | -0.014 / -0.258 |
| DA12_list_none | HOLDOUT | — | — | not available | | | | | | |
| DA14 no leveraged / inverse | DEV | 1724 | 173 | +0.232 | +0.225 | +0.219 | 3% | +7.73 | +8.03 | -0.004 / -0.236 |
|  | HOLDOUT | 1004 | 135 | +0.089 | +0.079 | +0.073 | 12% | +2.64 | +2.43 | -0.131 / -0.220 |
| DA14 common stocks only | DEV | 1494 | 173 | +0.237 | +0.231 | +0.224 | 3% | +7.80 | +8.05 | -0.002 / -0.239 |
|  | HOLDOUT | 938 | 133 | +0.101 | +0.091 | +0.084 | 11% | +3.00 | +3.02 | -0.137 / -0.238 |
| DA13_A1 | DEV | — | — | not available | | | | | | |
| DA13_A1 | HOLDOUT | 734 | 110 | -0.011 | -0.023 | -0.032 | n/a | -0.27 | -0.27 | -0.172 / -0.162 |
| DA13_A4 | DEV | — | — | not available | | | | | | |
| DA13_A4 | HOLDOUT | 750 | 111 | -0.175 | -0.184 | -0.192 | n/a | -5.90 | -6.21 |  |
| DA15_A1_2y | DEV | — | — | not available | | | | | | |
| DA15_A1_2y | HOLDOUT | 655 | 84 | +0.059 | +0.051 | +0.042 | 16% | +1.48 | +1.17 | -0.169 / -0.228 |
| DA15_A4_2y | DEV | — | — | not available | | | | | | |
| DA15_A4_2y | HOLDOUT | 659 | 84 | -0.171 | -0.180 | -0.187 | n/a | -5.89 | -6.76 |  |
| DA15_A1_live | DEV | — | — | not available | | | | | | |
| DA15_A1_live | HOLDOUT | 386 | 53 | +0.097 | +0.072 | +0.055 | 28% | +1.55 | +1.49 | -0.091 / -0.188 |
| DA15_A4_live | DEV | — | — | not available | | | | | | |
| DA15_A4_live | HOLDOUT | 393 | 53 | -0.096 | -0.114 | -0.131 | n/a | -2.01 | -1.93 |  |
| DA16 salvage window, sv_X flagged - salvage controls | DEV | 753 | 138 | +0.130 | +0.122 | +0.114 | 7% | +3.14 | +3.28 | -0.104 / -0.234 |
|  | HOLDOUT | 487 | 102 | +0.180 | +0.171 | +0.164 | 6% | +4.54 | +5.53 | -0.105 / -0.284 |
| DA16 salvage level | DEV | 754 | 138 | -0.104 | -0.114 | -0.123 | n/a | -3.00 | -3.00 |  |
|  | HOLDOUT | 487 | 102 | -0.105 | -0.121 | -0.131 | n/a | -2.76 | -3.44 |  |

DA9 shuffled-session placebo (20 seeds): DEV +0.019 (sd over seeds 0.021, 8% of A1); HOLDOUT -0.004 (sd 0.046,
range -0.062..+0.091).

DA6 levels (mean Q / median Q / share above the price), anchor SPY 0.73 median, 35% above:

| group | DEV n | DEV | HOLDOUT n | HOLDOUT |
|---|---|---|---|---|
| flagged | 1,761 | 1.00 / 0.82 / 42% | 1,059 | 0.87 / 0.67 / 34% |
| buffer (ranks 51-100) | 1,291 | 0.94 / 0.75 / 37% | 800 | 0.88 / 0.68 / 34% |
| unflagged | 17,040 | 0.83 / 0.65 / 32% | 12,777 | 0.82 / 0.66 / 31% |
| SPY | 101 | 0.94 / 0.81 / 40% | 75 | 1.07 / 0.76 / 41% |
| QQQ | 156 | 0.89 / 0.72 / 33% | 139 | 1.00 / 0.68 / 35% |

## 4. Lane B (WHO): DEV vs HOLDOUT, every registered configuration

Recall of the day's catalogue movers inside the optionable universe, points; "new" / "base" = recall of the two
rankers (for DB6: P(mover) above / below the frozen median 0.582). Recall only: no trade, no cost line. DEV weights
fitted on DEV-fit; HOLDOUT weights refitted on all 280 DEV sessions and frozen. Sessions with >= 5 movers in the
optionable universe: 131 of 175 DEV, 81 of 141 HOLDOUT (floor 100: INFRA fail). Median optionable universe 114 /
106 names; median K(s) 5.

| cell | block | n movers | sessions | new | base | mean diff, points | w/o best day | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 recall@50 F9o+IM - F9o | DEV | 1024 | 131 | 82.41 | 78.46 | +3.95 | +3.46 | +3.18 | 13% | +3.57 | +3.92 |
|  | HOLDOUT | 542 | 81 | 81.00 | 76.50 | +4.49 | +3.84 | +3.38 | 16% | +2.76 | +4.37 |
| B2 recall@K(s) F9o+IM - F9o | DEV | 1024 | 131 | 31.44 | 29.78 | +1.65 | +1.51 | +1.37 | 9% | +2.00 | +1.73 |
|  | HOLDOUT | 542 | 81 | 28.30 | 24.87 | +3.44 | +3.12 | +2.91 | 10% | +3.53 | +3.96 |
| DB1a im_atr alone - F9o @50 | DEV | 1024 | 131 | 79.87 | 78.46 | +1.41 | +0.95 | +0.57 | 33% | +0.89 | +0.95 |
|  | HOLDOUT | 542 | 81 | 80.91 | 76.50 | +4.40 | +3.74 | +3.16 | 16% | +2.14 | +2.74 |
| DB1a im_atr alone - F9o @K | DEV | 1024 | 131 | 21.10 | 29.78 | -8.69 | -9.14 | -9.43 | n/a | -5.17 | -4.46 |
|  | HOLDOUT | 542 | 81 | 24.47 | 24.87 | -0.40 | -1.15 | -1.71 | n/a | -0.20 | -0.27 |
| DB1b im_rel alone - F9o @50 | DEV | 1024 | 131 | 53.57 | 78.46 | -24.89 | -25.47 | -25.98 | n/a | -10.66 | -8.69 |
|  | HOLDOUT | 542 | 81 | 60.00 | 76.50 | -16.50 | -17.33 | -17.97 | n/a | -5.75 | -6.13 |
| DB1b im_rel alone - F9o @K | DEV | 1024 | 131 | 12.49 | 29.78 | -17.30 | -17.74 | -18.13 | n/a | -9.33 | -7.40 |
|  | HOLDOUT | 542 | 81 | 10.88 | 24.87 | -13.99 | -14.41 | -14.85 | n/a | -7.09 | -7.72 |
| DB3 F9o+STALE - F9o @50 | DEV | 1024 | 131 | 81.13 | 78.46 | +2.66 | +2.38 | +2.14 | 11% | +3.33 | +3.75 |
|  | HOLDOUT | 542 | 81 | 79.17 | 76.50 | +2.67 | +2.21 | +1.87 | 18% | +2.52 | +3.00 |
| DB3 F9o+STALE - F9o @K | DEV | 1024 | 131 | 28.20 | 29.78 | -1.58 | -1.75 | -1.92 | n/a | -1.49 | -1.36 |
|  | HOLDOUT | 542 | 81 | 25.79 | 24.87 | +0.92 | +0.58 | +0.33 | 38% | +0.78 | +0.89 |
| DB4 E950: F9+mark+IM - F9+mark @50 | DEV | 7946 | 175 | 28.25 | 28.00 | +0.26 | +0.22 | +0.18 | 15% | +1.52 | +1.39 |
|  | HOLDOUT | 6544 | 141 | 23.61 | 23.12 | +0.49 | +0.45 | +0.42 | 9% | +3.01 | +3.07 |
| DB4 side: F9+mark - F9 @50 (E950) | DEV | 7946 | 175 | 28.00 | 27.90 | +0.10 | +0.05 | +0.01 | 51% | +0.57 | +0.54 |
|  | HOLDOUT | 6544 | 141 | 23.12 | 23.72 | -0.60 | -0.65 | -0.68 | n/a | -3.10 | -3.36 |
| DB6 L50 n OPTV: P(y given im_atr >= median) - P(y given below) | DEV | 1637 | 157 | 39.73 | 15.80 | +26.90 | +26.44 | +25.96 | 2% | +9.69 | +9.70 |
|  | HOLDOUT | 943 | 119 | 43.35 | 12.01 | +37.53 | +37.00 | +36.46 | 2% | +10.58 | +10.46 |
| DB9 B1 without leveraged / inverse funds | DEV | 994 | 129 | 84.08 | 79.52 | +4.55 | +4.12 | +3.84 | 10% | +4.18 | +3.97 |
|  | HOLDOUT | 493 | 76 | 82.91 | 79.49 | +3.42 | +2.79 | +2.29 | 19% | +2.47 | +2.97 |
| DB9 B2 without leveraged / inverse funds | DEV | 994 | 129 | 31.92 | 29.93 | +1.99 | +1.85 | +1.71 | 8% | +2.59 | +2.56 |
|  | HOLDOUT | 493 | 76 | 30.20 | 26.05 | +4.15 | +3.67 | +3.27 | 13% | +3.58 | +3.82 |
| DB8 B1 tier 2y | DEV | — | — | holdout only | | | | | | | |
|  | HOLDOUT | 356 | 53 | 81.21 | 75.52 | +5.70 | +4.71 | +4.15 | 19% | +3.02 | +4.74 |
| DB8 B2 tier 2y | DEV | — | — | holdout only | | | | | | | |
|  | HOLDOUT | 356 | 53 | 27.53 | 24.61 | +2.92 | +2.43 | +2.08 | 18% | +2.35 | +2.83 |
| DB8 B1 tier live | DEV | — | — | holdout only | | | | | | | |
|  | HOLDOUT | 186 | 28 | 80.58 | 78.37 | +2.21 | +0.81 | -0.44 | 65% | +0.72 | +1.51 |
| DB8 B2 tier live | DEV | — | — | holdout only | | | | | | | |
|  | HOLDOUT | 186 | 28 | 29.77 | 25.36 | +4.41 | +3.84 | +3.34 | 16% | +2.85 | +2.83 |
| DB10 B1 without earn_today names | DEV | — | — | holdout only | | | | | | | |
|  | HOLDOUT | 408 | 63 | 79.33 | 73.21 | +6.12 | +5.30 | +4.84 | 15% | +3.22 | +4.36 |
| DB10 B2 without earn_today names | DEV | — | — | holdout only | | | | | | | |
|  | HOLDOUT | 408 | 63 | 24.02 | 19.16 | +4.86 | +4.29 | +3.90 | 13% | +3.40 | +4.57 |

DB7 noise placebo (20 seeds, also the MDE): DEV -0.11 at 50 / -0.09 at K, MDE 0.55 / 0.90 points; HOLDOUT +0.04 /
-0.10, MDE 0.61 / 0.62.

DB5 levels, recall % / precision %:

| ranker | DEV @50 | HOLDOUT @50 | DEV @K | HOLDOUT @K |
|---|---|---|---|---|
| nine facts (F9o) | 78.5 / 12.2 | 76.5 / 10.2 | 29.8 / 41.0 | 24.9 / 32.3 |
| nine facts + implied move | 82.4 / 12.8 | 81.0 / 10.9 | 31.4 / 43.8 | 28.3 / 36.8 |
| `im_atr` alone | 79.9 / 12.4 | 80.9 / 10.8 | 21.1 / 30.0 | 24.5 / 31.2 |
| `im_rel` alone | 53.6 / 8.4 | 60.0 / 7.9 | 12.5 / 17.8 | 10.9 / 14.2 |
| nine facts + yesterday's implied move | 81.1 / 12.6 | 79.2 / 10.6 | 28.2 / 38.6 | 25.8 / 33.7 |
| random (expected) | 43.2 / 6.7 | 47.0 / 6.2 | 4.7 / 6.7 | 4.8 / 6.2 |

Capture, 3 buckets (analyst B's split, labelled post-hoc; printed by the frozen script):

| bucket | DEV movers a session / share / flagged by L50 | HOLDOUT movers a session / share / flagged by L50 |
|---|---|---|
| all catalogue movers | 45.4 / 100% / 27.5% | 46.4 / 100% / 23.4% |
| no weekly options | 24.5 / 54.1% / 27.8% | 25.4 / 54.7% / 24.7% |
| weekly options, no valid 09:50 straddle | 14.3 / 31.5% / 20.0% | 16.0 / 34.4% / 17.9% |
| valid 09:50 straddle | 6.6 / 14.4% / 42.6% | 5.0 / 10.9% / 34.4% |

## 5. Lane C (TRADE): DEV vs HOLDOUT, every registered configuration

% of entry premium (differences in points), mean of per-session means, after the options_1206 cost model unless the
row says otherwise. Rows of kind "level" are the same cells on another cost line, the control side or one bar tier.
MDE (control straddles): DEV 6.5, HOLDOUT 6.9 points of premium. Best-day share is n/a where the total is negative.

| row | kind | block | n | sessions | mean | w/o best day | w/o top 2 | best-day share | day t | carry t | worst day | green days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 long straddle, L50 x lists A-C, 09:51+ -> close, after cost model | registered | DEV | 442 | 155 | -6.73 | -7.75 | -8.66 | n/a | -2.75 | -2.99 | -84 | 23% |
|  |  | HOLDOUT | 287 | 115 | -14.52 | -16.07 | -17.37 | n/a | -4.24 | -4.70 | -92 | 19% |
| C5 selection edge: C1 - matched unflagged controls (sessions with >= 3 names) | registered | DEV | 283 | 73 | +0.53 | -1.01 | -2.14 | 289% | +0.10 | +0.14 | -200 | 49% |
|  |  | HOLDOUT | 155 | 39 | -5.01 | -6.83 | -7.95 | n/a | -1.25 | -1.97 | -96 | 41% |
| C5-all the same, every session with >= 1 name (other reading of the 3-name rule) | post-hoc | DEV | 405 | 152 | +4.55 | +3.83 | +3.11 | 16% | +1.45 | +1.56 | -200 | 51% |
|  |  | HOLDOUT | 251 | 109 | -3.14 | -4.74 | -5.44 | n/a | -0.85 | -0.86 | -185 | 39% |
| C2 flagged, all names with a spread row (lists A-D) | registered | DEV | 1784 | 175 | -43.78 | -44.36 | -44.80 | n/a | -25.62 | -20.61 | -116 | 3% |
|  |  | HOLDOUT | 1156 | 141 | -44.04 | -44.83 | -45.15 | n/a | -23.45 | -20.44 | -106 | 1% |
| C3 exit 11:20-11:29 (L50 x A-C) | registered | DEV | 439 | 155 | -8.81 | -9.46 | -9.89 | n/a | -7.22 | -6.80 | -46 | 15% |
|  |  | HOLDOUT | 286 | 115 | -8.78 | -10.57 | -11.13 | n/a | -3.59 | -3.57 | -42 | 19% |
| C4 same-day expiry only (L50 x A-C) | registered | DEV | 114 | 38 | -6.63 | -10.35 | -13.88 | n/a | -0.81 | -0.92 | -84 | 42% |
|  |  | HOLDOUT | 89 | 44 | -21.26 | -25.53 | -29.28 | n/a | -2.20 | -2.49 | -93 | 30% |
| C6 mirror: SELL the C1 straddle, costs against the seller | registered | DEV | 442 | 155 | -11.58 | -12.10 | -12.57 | n/a | -4.42 | -5.02 | -174 | 32% |
|  |  | HOLDOUT | 287 | 115 | -4.08 | -4.89 | -5.68 | n/a | -1.04 | -1.15 | -217 | 50% |
| C7 C1 on the tight cost line (comparison only) | registered | DEV | 442 | 155 | -0.67 | -1.70 | -2.66 | n/a | -0.27 | -0.30 | -79 | 33% |
|  |  | HOLDOUT | 287 | 115 | -8.38 | -10.03 | -11.42 | n/a | -2.34 | -2.59 | -91 | 25% |
| C1 before costs | level | DEV | 442 | 155 | +2.43 | +1.39 | +0.41 | 43% | +0.96 | +1.07 | -76 | 43% |
|  |  | HOLDOUT | 287 | 115 | -5.22 | -6.93 | -8.36 | n/a | -1.43 | -1.58 | -90 | 28% |
| C1 cost charged, % of premium (cost model) | level | DEV | 442 | 155 | +9.15 | +9.08 | +9.01 | 1% | +38.49 | +35.93 | +2 | 100% |
|  |  | HOLDOUT | 287 | 115 | +9.30 | +9.14 | +9.00 | 3% | +26.28 | +29.50 | +1 | 100% |
| matched control straddles (unique), after cost model | level | DEV | 784 | 152 | -12.35 | -13.40 | -14.28 | n/a | -4.74 | -4.82 | -96 | 16% |
|  |  | HOLDOUT | 562 | 109 | -9.98 | -11.40 | -12.26 | n/a | -3.61 | -3.66 | -87 | 20% |
| matched control straddles, before costs | level | DEV | 784 | 152 | -2.86 | -3.98 | -4.89 | n/a | -1.06 | -1.09 | -89 | 37% |
|  |  | HOLDOUT | 562 | 109 | -1.30 | -2.81 | -3.74 | n/a | -0.45 | -0.44 | -85 | 34% |
| matched control straddles, tight | level | DEV | 784 | 152 | -6.08 | -7.18 | -8.08 | n/a | -2.28 | -2.34 | -92 | 26% |
|  |  | HOLDOUT | 562 | 109 | -4.25 | -5.73 | -6.64 | n/a | -1.49 | -1.49 | -85 | 27% |
| matched control straddles, SOLD, after cost model | level | DEV | 784 | 152 | -6.63 | -7.22 | -7.78 | n/a | -2.37 | -2.46 | -186 | 28% |
|  |  | HOLDOUT | 562 | 109 | -7.38 | -8.21 | -8.94 | n/a | -2.41 | -2.34 | -180 | 30% |
| all unflagged A-C straddles, after cost model | level | DEV | 7372 | 175 | -9.44 | -10.70 | -11.38 | n/a | -4.81 | -5.16 | -52 | 17% |
|  |  | HOLDOUT | 6431 | 141 | -8.57 | -9.47 | -10.03 | n/a | -4.58 | -4.17 | -48 | 20% |
| C5 flagged side (trades with a control) | level | DEV | 405 | 152 | -7.24 | -8.30 | -9.14 | n/a | -2.99 | -3.05 | -88 | 21% |
|  |  | HOLDOUT | 251 | 109 | -13.35 | -14.68 | -15.61 | n/a | -4.08 | -4.45 | -93 | 23% |
| C5 control side (mean of each trade's controls) | level | DEV | 405 | 152 | -11.79 | -13.19 | -14.10 | n/a | -4.12 | -4.27 | -96 | 16% |
|  |  | HOLDOUT | 251 | 109 | -10.21 | -11.52 | -12.32 | n/a | -3.79 | -3.95 | -87 | 21% |
| C5 before costs (>= 3 names) | level | DEV | 283 | 73 | -0.39 | -2.04 | -3.19 | n/a | -0.07 | -0.10 | -220 | 49% |
|  |  | HOLDOUT | 155 | 39 | -4.46 | -6.48 | -7.58 | n/a | -1.02 | -1.59 | -104 | 44% |
| C5-all before costs | level | DEV | 405 | 152 | +4.08 | +3.33 | +2.58 | 19% | +1.25 | +1.37 | -220 | 51% |
|  |  | HOLDOUT | 251 | 109 | -2.67 | -4.45 | -5.29 | n/a | -0.68 | -0.67 | -196 | 42% |
| C2 before costs | level | DEV | 1784 | 175 | -0.19 | -0.93 | -1.37 | n/a | -0.13 | -0.14 | -42 | 43% |
|  |  | HOLDOUT | 1156 | 141 | -2.46 | -3.24 | -3.60 | n/a | -1.72 | -1.59 | -58 | 37% |
| C2 tight | level | DEV | 1784 | 175 | -14.79 | -15.48 | -15.88 | n/a | -10.45 | -10.18 | -67 | 11% |
|  |  | HOLDOUT | 1156 | 141 | -16.40 | -17.18 | -17.50 | n/a | -11.38 | -10.26 | -74 | 13% |
| C3 before costs | level | DEV | 439 | 155 | +0.24 | -0.40 | -0.82 | 265% | +0.19 | +0.18 | -37 | 41% |
|  |  | HOLDOUT | 286 | 115 | +0.78 | -1.18 | -1.82 | 251% | +0.30 | +0.30 | -35 | 34% |
| C3 tight | level | DEV | 439 | 155 | -2.82 | -3.47 | -3.89 | n/a | -2.30 | -2.18 | -40 | 29% |
|  |  | HOLDOUT | 286 | 115 | -2.47 | -4.37 | -4.98 | n/a | -0.97 | -0.96 | -37 | 28% |
| matched control straddles, 11:30 exit, after cost model | level | DEV | 780 | 152 | -9.48 | -10.21 | -10.75 | n/a | -7.01 | -7.66 | -43 | 11% |
|  |  | HOLDOUT | 558 | 109 | -10.20 | -10.80 | -11.37 | n/a | -7.23 | -8.74 | -45 | 10% |
| C4 before costs | level | DEV | 114 | 38 | +2.23 | -1.80 | -5.34 | 179% | +0.26 | +0.30 | -76 | 47% |
|  |  | HOLDOUT | 89 | 44 | -11.95 | -16.65 | -20.73 | n/a | -1.16 | -1.30 | -90 | 30% |
| matched control straddles, same-day expiry, after cost model | level | DEV | 156 | 35 | -21.72 | -26.66 | -30.48 | n/a | -2.14 | -3.01 | -96 | 29% |
|  |  | HOLDOUT | 146 | 35 | -10.55 | -15.08 | -17.99 | n/a | -1.18 | -1.12 | -87 | 31% |
| C6 mirror on the tight line | level | DEV | 442 | 155 | -5.52 | -6.03 | -6.50 | n/a | -2.16 | -2.43 | -166 | 49% |
|  |  | HOLDOUT | 287 | 115 | +2.06 | +1.29 | +0.54 | 38% | +0.55 | +0.61 | -199 | 66% |
| C1 tier 2y | level | DEV | 442 | 155 | -6.73 | -7.75 | -8.66 | n/a | -2.75 | -2.99 | -84 | 23% |
|  |  | HOLDOUT | 184 | 70 | -13.01 | -15.09 | -16.55 | n/a | -3.40 | -3.90 | -72 | 19% |
| C5 tier 2y (>= 3 names) | level | DEV | 283 | 73 | +0.53 | -1.01 | -2.14 | 289% | +0.10 | +0.14 | -200 | 49% |
|  |  | HOLDOUT | 111 | 28 | -5.25 | -7.82 | -9.05 | n/a | -1.04 | -1.62 | -96 | 39% |
| C5-all tier 2y | level | DEV | 405 | 152 | +4.55 | +3.83 | +3.11 | 16% | +1.45 | +1.56 | -200 | 51% |
|  |  | HOLDOUT | 164 | 66 | +2.08 | -0.51 | -1.60 | 124% | +0.47 | +0.54 | -96 | 42% |
| C1 tier live | level | DEV | — | — | one tier on DEV | | | | | | | |
|  |  | HOLDOUT | 103 | 45 | -16.86 | -20.94 | -22.80 | n/a | -2.60 | -2.86 | -92 | 20% |
| C5 tier live (>= 3 names) | level | DEV | — | — | one tier on DEV | | | | | | | |
|  |  | HOLDOUT | 44 | 11 | -4.42 | -8.32 | -10.61 | n/a | -0.69 | -1.58 | -49 | 45% |
| C5-all tier live | level | DEV | — | — | one tier on DEV | | | | | | | |
|  |  | HOLDOUT | 87 | 43 | -11.15 | -12.80 | -14.35 | n/a | -1.78 | -1.85 | -185 | 33% |

K1 coverage funnel (counts, medians a session; catalogue movers a session in brackets):

| step | DEV-score (175 sessions) | HOLDOUT (141 sessions) |
|---|---|---|
| L50 | 50 (12.47) | 50 (10.87) |
| weekly-capable | 24 (5.66) | 23 (4.60) |
| valid 09:50 straddle | 9 (2.79) | 7 (1.74) |
| valid + lists A-C | 2 (0.54) | 2 (0.38) |
| C1 as traded | 2 (0.53); 442 trades | 2 (0.40); 287 trades |
| all catalogue movers in E950 | 45.4 a session | 46.4 a session |

C1 exits on the holdout: 266 by print, 21 by put-call parity, 0 by intrinsic. C6 worst name: META 2026-09-21,
-338% of premium (undefined risk; never proposed).

## 6. Rows that are large but NOT verdicts (leads for a new pre-registration only; abs t >= 3.2)

About 60 descriptive rows were printed on the holdout, so a t of 3.2 is expected by chance about once; none of
these is a finalist and none is proposed as a gate, filter, switch, hedge or sizing tilt.
- A4 -0.142 (t -5.52): on this block flagged names were over-priced. Not usable as a sale: unflagged names were
  just as over-priced (0.82 x), and selling the straddle lost 4.08% after costs with a -217% worst day.
- DA16 salvage window (first straddle 09:50-10:29): flagged - controls +0.180 (t 4.54 / 5.53, 102 sessions); DEV
  +0.130. Still below the price outright (level -0.105, t -2.76).
- DA5 largest excursion / implied: +0.152 (t 4.17 / 3.90); DEV +0.327. Flagged names travel further intraday
  (1.42 x implied against 1.27 x) and give it back by the close.
- DA12 expiries 3+ sessions away: +0.217 (t 4.25 / 4.30); DEV +0.307. Read with DA13: the earnings / time-rule
  artefact analyst A warned of.
- DA8 repricing -0.097 (t -5.43 / -4.23): same sign and size as DEV.
- DB6 inside the frozen list: P(mover) 43.4% for `im_atr` above the frozen median against 12.0% below (+37.5
  points, t 10.58, 119 sessions); DEV +26.9. Not controlled for list rank or the ATR unit.
- DB10 (no earnings-today names): B1 +6.12 (t 3.22 / 4.36), B2 +4.86 (t 3.40 / 4.57). DB9 B2 +4.15 (t 3.58 / 3.82).
- DB1b `im_rel` alone: -16.5 / -14.0 points (t -5.75 / -7.09): worse than the nine facts on both blocks.

## 7. What can be salvaged (untested; nothing here is a result)

- The implied move in ATR units as a who-moves fact: positive at both list sizes on both blocks, and stronger on the
  holdout. It needs a fresh pre-registration on new sessions with more coverage (81 sessions were too few), and it
  only reaches the 11-14% of movers that have a 09:50 straddle.
- Nothing in SIZE or TRADE: the price was there, and it was there on both bar tiers.

## 8. Configurations and multiple testing

- Registered: 40 (lane A 20, lane B 12, lane C 8); 8 gated. All 40 scored on the holdout, once. DEV scored 36
  (DA13, DA15, DB8, DB10 are holdout-only).
- Post-hoc, labelled, never finalists: 28 on DEV (A 5, B 11, C 12). On the holdout the frozen scripts printed
  three of them (C5-all, the DB4 side row, the capture table); lane A's `--posthoc` rows were not run. The scorer
  added no cut.
- Bars: DEV 2.72 = sqrt(2 ln 41); HOLDOUT 2.50 = Bonferroni one-sided 5% over 8 gated cells, on both t. Cleared on
  the holdout by B1 and B2 only, in a lane that failed its INFRA count; B2 did not clear the DEV bar.

## 9. Caveats

- The holdout was scored before by KH-02..KH-06 for other targets: unread for this target, not virgin.
- 2-year history bars are a survivor-biased tier; Live session bars (53 sessions from 2026-10-06) are shown apart
  in every tier row.
- Option bars are trade prints treated as mid; spreads are the 2026-12-04 snapshot applied back to 2026-06; lists
  A-C are a look-ahead choice of names.
- The earnings calendar covers the holdout only: DA13 / DB10 have no DEV counterpart.
- Deviation in file names only: PREREG names `code/freeze_holdout.py` + `FROZEN.md`; the freeze is
  `results/frozen_A.json`, `frozen_B.json`, `frozen_C.json` + `results/HOLDOUT_FREEZE.txt`.
- The two skeptics have not run yet; their numbers win where they disagree.
- Alpaca requests by the scorer: 0. MarcoFlow: 0. Locked block 2024-11-01..2025-02-28 not read (asserted in each script).

## 10. Files

- Raw output: `results/holdout_A.txt`, `results/holdout_B.txt`, `results/holdout_C.txt`.
- `holdout/lane_A_holdout.json` + `.csv`; `holdout/holdout_B.json`, `holdout_B_rows.csv`,
  `holdout_B_per_session.csv`; `holdout/C_holdout.json`, `C_holdout_rows.csv`, `C_holdout_funnel.csv`.
- Freeze: `results/HOLDOUT_FREEZE.txt` (sha256 of scripts, specs and holdout input files), commit `3e81dd7d`.
- DEV side: `results/lane_A_dev.*`, `results/holdout_B_devtest/`, `results/C_dev*`; `ANALYST_A.md`, `ANALYST_B.md`,
  `ANALYST_C.md`.
