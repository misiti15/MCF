Educational only — not financial advice

# KH-03 ANALYST B — trade forms and execution realism (DEVELOPMENT block only)

**In plain words.**
1. Trading the stocks after a sharp bitcoin minute loses money once costs are in: on the 18 stocks, 15-minute hold, buying after up-shocks makes +0.023R before costs and **−0.046R after** (LR8-strict); shorting after down-shocks (easy-to-borrow names) makes −0.004R before and **−0.073R after**; the hedged pair makes +0.018R before and **−0.078R after**.
2. The reason is size, not speed: two minutes after the shock the stocks have already made about 91% of "their" move (86% at the shock bar's close). What is left is about 2 bp of hedged drift (day t 0.9) against a round trip that costs 13 bp (6 bp on the plain LR8 basis). Costs are 7-11 times the expected move.
3. Waiting does not change it: entry one minute earlier (+3.2 bp, t 1.5), the registered entry (+1.8 bp, t 0.9) and three minutes later (+1.8 bp, t 0.9) are all the same small number. It is not a latency edge, there is simply very little there.
4. Shorts are the weak side everywhere; miners are the worst group because their round trip costs 17 bp (0.086R). Stops matter little (5% of trades stop out in 15 minutes, 1.4% of those gap).
5. One thing worth keeping, exploratory only: **after UP-shocks the exchange / broker group (COIN, HOOD, CRCL, GLXY, FIGR, BLSH) keeps rising for 30 minutes**: +0.060R before costs (day t 3.5), **+0.019R after LR8-strict (day t 2.1)**, +0.042R after LR8, best day 24% of the total, ordinary minutes give about 0. It was found by cutting (48 group x side x hold x form rows), so it is not a finalist; it needs its own pre-registration.

Source of every number: bar study on **2-year history bars** (DEV, 285 scored sessions 2025-03-31..2026-05-21; events on
254), builder tables. Not Live trades. Costed numbers: engine "KH-03 bar-return event study with costs" (builder
columns; no simulator written here). Costs: **LR8** (`mcf.costs` formulas, the KH-02 one-price function) and
**LR8-strict** = 2 x (1 cent + 1 bp) + 1.4 bp; the gate uses LR8-strict. 1R = 0.25 x ATR14 (median 194 bp of price).
Files opened: `rows_dev`, `shocks_dev`, and for one exploratory check `placebo_dev`. No holdout file, no un-suffixed
file, no other analyst's file. Nothing committed.
Rule changes inside the window: none apply (a bar study, no live rule is involved).
Code `analyst_b/analyst_b.py` (sha256 `ffea04ac0ed2…`), `analyst_b/analyst_b_extra.py` (`524fd740d1ef…`); tables
`analyst_b/*.csv`; full prints `analyst_b/main_output.txt`, `analyst_b/extra_output.txt`.

Statistics: n = trades (follower-rows), sessions = sessions with a trade, avg = per trade, day t = t of the
per-session mean, "w/o best" / "w/o top 2" = per-trade average without the 1 / 2 sessions with the largest total,
best-day share = best session's total / the total (shown only when the total is positive). Event-level bp rows
(section 4) use the PREREG form: per-session mean of event values, then the mean over sessions.

## 0. Failures and limits first

- **All three registered trade forms lose after costs on DEV, at every hold** (5 / 15 / 30 minutes), on both cost
  bases, with and without the best day. Holdout condition 5 (tradable) would fail if the holdout looks like DEV.
- **P0's own drift is small on DEV:** +1.8 bp at 15 minutes, day t 0.91 (my recount at the event level; Analyst A's
  number is the reference). Cells 1 and 3 by the same recount: +2.5 bp (t 1.77) and +2.2 bp (t 0.77). None is near
  the DEV bar of 2.52. I did not score the other 21 gated cells as bp cells (A's job).
- **T1-short on the leveraged funds cannot be scored as registered:** none of the 4 funds is easy-to-borrow
  (0 eligible rows). Shown on all names beside, labelled.
- **Easy-to-borrow is a December 2026 snapshot**, not dated; SBET and BLSH are the only stocks without it
  (435 of 5,927 P0 down-shock rows). The short numbers barely move with or without them.
- **Packs carry no quotes.** "Spread" here is the LR8 / LR8-strict cost model, not a measured spread.
- **Per-trade average and day t can disagree in sign** on a few rows (busy sessions weigh more per trade); both are
  shown. Example: T2 short before costs, +0.004R per trade, day t −0.43.
- **The one positive (section 6) is post-hoc**: best of 48 rows; its after-cost result is negative in the second
  half of DEV per trade (−0.007R, day t +1.1) and positive in the first (+0.060R).
- 163 of 753 P0 events (22%) fall in 09:50-10:19 and 40 (5%) in 14:56-15:25.

## 1. Costs before any outcome (P0 follower-rows, DEV)

| group | rows | names | median price | 1R (bp of price) | LR8-strict bp / R | LR8 bp / R | pair (T2) strict R / LR8 R |
|---|---|---|---|---|---|---|---|
| EX | 3,499 | 6 | $75.9 | 177 | 6.0 / 0.036 | 2.4 / 0.015 | 0.060 / 0.026 |
| MIN | 6,138 | 9 | $15.4 | 203 | 16.4 / 0.080 | 7.7 / 0.038 | 0.111 / 0.050 |
| TRE | 1,785 | 3 | $48.4 | 197 | 7.5 / 0.036 | 3.1 / 0.017 | 0.086 / 0.037 |
| LEV | 3,011 | 4 | $50.7 | 278 | 7.3 / 0.028 | 3.0 / 0.012 | 0.083 / 0.036 |
| **STK (18)** | 11,422 | 18 | $22.1 | 194 | 12.5 / 0.055 (mean 13.1 / 0.066) | 5.7 / 0.025 (mean 6.1 / 0.031) | 0.085 / 0.038 |

Medians unless said. Per name: `analyst_b/00_costs_by_name.csv` (cheapest COIN, MSTR, MSTU about 4 bp; dearest
CLSK 21.7 bp = 0.104R, SBET, BTDR, MARA, WULF, RIOT 17-19 bp).

## 2. The registered trade forms (P0: IBIT 1-minute shock of 3 sigma, 18 stocks, entry at the t + 2 open)

15 minutes is P0's hold. The 5- and 30-minute rows are the same forms at the other registered horizons.

| form | hold | n / sessions | before costs R (day t) | after LR8 R (day t) | **after LR8-strict R (day t)** | strict w/o best / w/o top 2 | best-day share (before costs) |
|---|---|---|---|---|---|---|---|
| **T1-long** (up shocks) | 15 | 5,495 / 189 | +0.023 (1.23) | −0.010 (−0.27) | **−0.046 (−1.93)** | −0.053 / −0.058 | 31% |
| **T1-short**, easy-to-borrow | 15 | 5,492 / 199 | −0.004 (−0.92) | −0.036 (−2.64) | **−0.073 (−4.54)** | −0.081 / −0.085 | total < 0 |
| T1-short, all names (beside) | 15 | 5,927 / 199 | −0.002 (−0.85) | −0.034 (−2.60) | −0.071 (−4.55) | −0.079 / −0.083 | total < 0 |
| **T2 pair**, both sides | 15 | 11,422 / 254 | +0.018 (1.04) | −0.025 (−2.63) | **−0.078 (−7.06)** | −0.080 / −0.082 | 12% |
| T2 pair, long follower | 15 | 5,495 / 189 | +0.033 (2.19) | −0.010 (−0.39) | −0.063 (−3.52) | −0.067 / −0.071 | 14% |
| T2 pair, short follower | 15 | 5,927 / 199 | +0.004 (−0.43) | −0.039 (−3.37) | −0.092 (−6.92) | −0.096 / −0.101 | 111% |
| T1-long | 5 | 5,495 / 189 | +0.012 (1.10) | −0.019 (−1.04) | −0.054 (−3.47) | −0.059 / −0.062 | 36% |
| T1-short, easy-to-borrow | 5 | 5,493 / 199 | +0.013 (0.14) | −0.018 (−2.36) | −0.053 (−5.15) | −0.059 / −0.061 | 46% |
| T2 pair, both | 5 | 11,423 / 254 | +0.013 (1.17) | −0.030 (−4.05) | −0.083 (−10.30) | −0.085 / −0.086 | 15% |
| T1-long | 30 | 5,495 / 189 | +0.035 (1.96) | +0.001 (0.72) | −0.037 (−0.65) | −0.042 / −0.047 | 15% |
| T1-short, easy-to-borrow | 30 | 5,493 / 199 | +0.005 (−1.18) | −0.029 (−2.48) | −0.068 (−3.89) | −0.077 / −0.086 | 181% |
| T2 pair, both | 30 | 11,423 / 254 | +0.030 (0.76) | −0.013 (−1.80) | −0.066 (−4.89) | −0.070 / −0.074 | 14% |
| T2 pair, long follower | 30 | 5,495 / 189 | +0.049 (2.79) | +0.006 (0.95) | −0.047 (−1.29) | −0.051 / −0.055 | 8% |

Win rates after LR8-strict are 39-46%. Full table: `01_registered_trade_forms.csv`.
Only two rows are above zero on the plain LR8 basis (T1-long and T2-long at 30 minutes, +0.001R and +0.006R, both
≤ 0 without the top 2 days). Nothing is above zero on LR8-strict.

## 3. By equity group, long and short apart (15-minute hold; other holds in `02_by_group_side.csv`)

| group | side | n / sessions | T1 before costs (day t) | T1 after LR8 | **T1 after strict (day t)** | strict w/o best / top 2 | T2 before costs (day t) | T2 after strict (day t) |
|---|---|---|---|---|---|---|---|---|
| EX | long | 1,688 / 189 | +0.034 (2.11) | +0.017 | **−0.005 (0.41)** | −0.014 / −0.019 | +0.040 (2.48) | −0.021 (−0.45) |
| EX | short, easy-to-borrow | 1,634 / 199 | −0.005 (−1.10) | −0.021 | −0.043 (−2.89) | −0.051 / −0.057 | −0.004 (−0.85)* | −0.064 (−4.29)* |
| MIN | long | 2,960 / 189 | +0.024 (1.10) | −0.019 | −0.067 (−2.57) | −0.073 / −0.078 | +0.033 (1.89) | −0.083 (−3.97) |
| MIN | short (all easy-to-borrow) | 3,178 / 199 | −0.011 (−1.00) | −0.054 | −0.101 (−5.31) | −0.109 / −0.114 | −0.002 (−0.64) | −0.118 (−7.11) |
| TRE | long | 847 / 189 | −0.003 (−0.28) | −0.027 | −0.056 (−2.04) | −0.062 / −0.069 | +0.017 (0.52) | −0.077 (−4.42) |
| TRE | short, easy-to-borrow | 680 / 199 | +0.025 (0.36) | +0.007 | −0.013 (−1.02) | −0.022 / −0.028 | +0.037 (1.67)* | −0.056 (−3.58)* |
| LEV | long | 1,468 / 189 | −0.004 (−0.17) | −0.020 | −0.041 (−1.74) | −0.048 / −0.055 | +0.007 (0.36) | −0.083 (−5.71) |
| LEV | short, ALL names (none is easy-to-borrow) | 1,543 / 199 | +0.001 (0.09) | −0.014 | −0.035 (−1.34) | −0.043 / −0.049 | +0.012 (0.62) | −0.077 (−5.22) |

\* T2 short rows are on all names of the group (1,811 EX, 938 TRE).
Reading: the miners, the group the mechanism expected to lag most, are the worst after costs; before costs they
are no better than the exchange group. The leveraged funds show nothing before costs.

**Cost tiers (row D17, 15 minutes, `03_cost_tiers_D17.csv`).**

| tier | n / sessions | hedged drift bp, row level (day t) | T1-long strict (day t) | T1-short easy-to-borrow strict (day t) | T2 both strict (day t) |
|---|---|---|---|---|---|
| low (≤ 10 bp) | 4,970 / 254 | +1.2 (1.31) | −0.016 (−0.27) | −0.030 (−2.16) | −0.045 (−3.49) |
| high (> 10 bp) | 6,452 / 254 | +1.9 (0.69) | −0.069 (−2.77) | −0.106 (−5.58) | −0.103 (−8.32) |

Both tiers are negative after costs; the low tier is simply less negative.

## 4. Is the move bigger than its round-trip cost? (`04_cost_vs_move.csv`)

Row-level means (per-session mean, then mean over sessions), bp, in the shock direction, from the t + 2 open.

| hold | set, side | raw carry bp (day t) | hedged drift bp (day t) | IBIT's own continuation bp | LR8-strict bp | LR8 bp | strict cost ÷ raw carry | pair cost ÷ hedged drift |
|---|---|---|---|---|---|---|---|---|
| 15 | **STK both (P0)** | +1.1 (0.36) | +1.8 (0.91) | −1.4 | 13.1 | 6.1 | **11.5x** | 10.4x |
| 15 | STK long | +5.1 (1.14) | +4.3 (1.54) | −2.2 | 13.2 | 6.1 | 2.6x | 4.4x |
| 15 | STK short | −0.4 (−0.11) | −0.7 (−0.27) | +0.5 | 13.0 | 6.1 | move < 0 | move < 0 |
| 5 | STK both | +1.9 (0.87) | +2.5 (1.77) | −0.3 | 13.1 | 6.1 | 7.1x | 7.6x |
| 30 | STK both | +0.6 (0.14) | +2.2 (0.77) | −2.5 | 13.1 | 6.1 | 20.5x | 8.7x |
| 15 | EX long | +7.6 (1.85) | +6.5 (2.21) | −2.2 | 7.0 | 3.0 | 0.92x | 1.7x |
| 30 | **EX long** | **+18.0 (2.98)** | **+12.8 (3.26)** | −2.5 | 7.0 | 3.0 | **0.39x** | 0.86x |
| 15 | MIN both | +0.3 (0.08) | +0.9 (0.35) | −1.4 | 17.4 | 8.2 | 64x | 27x |
| 30 | MIN long | +9.0 (1.27) | +4.1 (0.84) | −2.6 | 17.5 | 8.3 | 1.9x | 5.8x |
| 15 | TRE short | +7.2 (1.48) | +6.5 (1.98) | +0.5 | 10.5 | 4.9 | 1.4x | 2.8x |
| 15 | LEV both | +1.4 (0.26) | +3.7 (1.13) | −1.4 | 9.5 | 4.4 | 6.7x | 6.4x |

- The typical 15-minute move of one of these stocks is large (median absolute 55 bp), so the cost is only 24% of a
  typical swing; but the EXPECTED move in the shock direction is 1-2 bp. The cost is 7-11 times the edge.
- Bitcoin itself does not continue after these shocks: IBIT gives back 1.4 bp over 15 minutes and 2.5 bp over 30
  (day t −0.8 / −1.1). So there is no raw "bitcoin keeps going" carry to ride either.
- Only the exchange group after up-shocks has an expected move above its cost (section 6).

## 5. Execution realism

**Entry timing (rows D8 / D9; event-level hedged drift, 753 events on 254 sessions; `05_delay_event_level.csv`).**

| entry | 5 min: bp (day t) | **15 min: bp (day t)** | 15 min w/o best / top 2 | best-day share | 30 min: bp (day t) | T1-long 15 strict | T1-short ETB 15 strict | T2 both 15 strict |
|---|---|---|---|---|---|---|---|---|
| t + 1 open (D8, not takeable) | +2.4 (1.63) | **+3.2 (1.50)** | +2.7 / +2.4 | 17% | +3.9 (1.36) | −0.038 | −0.067 | −0.071 |
| **t + 2 open (registered)** | +2.5 (1.77) | **+1.8 (0.91)** | +1.4 / +1.0 | 26% | +2.2 (0.77) | −0.046 | −0.073 | −0.078 |
| t + 5 open (D9) | +2.2 (1.81) | **+1.8 (0.86)** | +1.4 / +1.0 | 24% | +0.4 (0.14) | −0.042 | −0.066 | −0.073 |

- One more minute of delay costs about 1.4 bp of the 15-minute drift (3.2 → 1.8); three more cost nothing further.
  Mechanism point (f) "gone one bar later" is not what happens: the drift is small at every entry.
- What the stocks do around the entry (`05_path_around_entry.csv`, signed bp): reference to the shock bar's close
  +33.4; that close to the t + 1 open +0.4 (day t 4.4); t + 1 open to t + 2 open +0.8 (t 0.8); t + 2 open to t + 5
  open +1.9 (t 1.0). IBIT over the same legs: +29.6, then +0.1 and +0.9. Treasury names move most in the minute
  after the shock (+3.0 bp, t 2.5, then +4.0 bp to t + 5, t 2.0); miners do not (−0.3 bp).

**Speed of repricing (row D15; share of the beta-implied move made, pooled; `06_speed_D15.csv`).**

| set | implied move at the shock bar's close (bp) | at the close of bar t | at the entry (t + 2 open) | + 5 min | + 15 min | + 30 min |
|---|---|---|---|---|---|---|
| STK | 37.1 | 86% | 91% | 97% | 96% | 98% |
| STK, up shocks | 38.3 | 87% | 95% | 104% | 105% | 102% |
| STK, down shocks | 36.0 | 85% | 88% | 92% | 88% | 95% |
| EX | 29.5 | 87% | 94% | 99% | 98% | 108% |
| MIN | 39.9 | 86% | 90% | 95% | 92% | 94% |
| TRE | 42.3 | 84% | 93% | 103% | 105% | 97% |
| LEV | 71.6 | 91% | 93% | 96% | 97% | 95% |
| 1x funds (control) | 28.8 | 99% | 102% | 101% | 102% | 101% |

Median per-event shares agree (STK 83% / 89% / 96% / 99% / 98%). The stocks are about 14% short of their beta
move at the shock bar's close and about 9% short at the entry: on a 37 bp implied move that is 3 bp left, which
matches the +1.8 to +2.5 bp drift. The miners never reach 100% (their 5-minute beta overstates what they do in
shock minutes); the down side stays under 100%. The 1x funds are at 99-102% throughout: no bar-timing artefact.

**Stops on 1-minute bars (`07_stop_fills.csv`).**

| set | hold | stopped | stopped long / short | gap-through share of stops | mean gap (R) | worst fill (R) | stop in the entry bar | median minutes to stop |
|---|---|---|---|---|---|---|---|---|
| STK | 5 | 0.8% | 0.7% / 0.9% | 1.1% | 0.015 | −1.015 | 3.3% | 3 |
| STK | 15 | 5.0% | 5.1% / 4.9% | 1.4% | 0.017 | −1.037 | 0.5% | 10 |
| STK | 30 | 11.7% | 10.6% / 12.8% | 1.6% | 0.015 | −1.041 | 0.2% | 16 |
| LEV | 15 | 3.8% | 4.0% / 3.5% | 5.3% | 0.025 | −1.052 | 0% | 11 |

- 1R is about 194 bp of price (0.25 x ATR14), wide against a 15-minute swing of about 55 bp, so the stop rarely
  acts. Gaps through the stop are rare and small. Stop realism is not what decides this study.
- Exploratory, T1 with no stop at all (15 minutes): long −0.042R after LR8-strict (day t −1.71), short
  easy-to-borrow −0.064R (−3.93). The stop is not the cause of the loss.

**Borrow (`08_borrow.csv`).** 16 of 18 stocks carry the easy-to-borrow flag; SBET (258 down-shock rows) and BLSH
(177) do not; none of the 4 leveraged funds does (1,543 rows). Borrow fees and locates are not modelled.

**Clock (exploratory, `09_clock_exploratory.csv`; 15 minutes).** Event-level hedged drift: 09:50-10:19 −2.3 bp
(163 events, day t −0.46); 10:20-11:29 +3.4 (209, t 1.01); 11:30-13:29 +2.3 (214, t 0.79); 13:30-14:55 +3.7
(127, t 0.98); 14:56-15:25 +4.7 (40, t 0.67). No bucket is positive after costs in any trade form (best: T1-long
13:30-14:55, −0.012R strict on 850 trades / 49 sessions, day t −0.30).

## 6. What can be salvaged (exploratory, post-hoc, counted, NOT finalists)

**Exchange / broker group after UP-shocks, 30-minute hold** (COIN, HOOD, CRCL, GLXY, FIGR, BLSH; IBIT 1-minute
shock of 3 sigma, entry t + 2 open). `12_ex_long30_exploratory.csv`.

| row | n / sessions | avg (day t) | w/o best / w/o top 2 | best-day share |
|---|---|---|---|---|
| raw carry, bp | 1,688 / 189 | +10.3 per trade; +18.0 session-mean (2.98) | +9.0 / +8.1 | 13% |
| hedged drift, bp | 1,688 / 189 | +6.7 per trade; +12.8 session-mean (3.26) | +6.0 / +5.4 | 10% |
| T1-long before costs, R | 1,688 / 189 | +0.060 (3.45) | +0.055 / +0.051 | 8% |
| T1-long after LR8, R | 1,688 / 189 | +0.042 (2.86) | +0.037 / +0.033 | 12% |
| **T1-long after LR8-strict, R** | 1,688 / 189 | **+0.019 (2.12)** | +0.015 / +0.011 | 24% |
| T2 long pair after LR8-strict, R | 1,688 / 189 | +0.014 (1.89) | +0.010 / +0.006 | 31% |
| entry t + 1: T1 strict | 1,688 / 189 | +0.029 (1.94) | +0.023 / +0.018 | 21% |
| entry t + 5: T1 strict | 1,688 / 189 | +0.014 (1.34) | +0.008 / +0.003 | 44% |
| first half of DEV (to 2025-10-23): T1 strict | 664 / 92 | +0.060 (1.88) | +0.052 / +0.044 | 16% |
| second half (from 2025-10-24): T1 strict | 1,024 / 97 | −0.007 (1.12) | −0.015 / −0.022 | total < 0 |
| second half: hedged drift bp | 1,024 / 97 | +6.9 (2.57) | +5.9 / +5.0 | 17% |
| without April 2025: T1 strict | 1,622 / 177 | +0.019 (2.01) | +0.014 / +0.010 | 26% |
| low-cost tier only: T1 strict | 1,438 / 189 | +0.027 (2.29) | +0.021 / +0.017 | 21% |
| ordinary (placebo) up-minutes, same names: T1 before costs | 3,440 / 236 | +0.008 (0.28) | +0.002 / −0.002 | 78% |
| ordinary up-minutes: hedged drift bp | 3,440 / 236 | +1.2 (1.08) | +0.6 / +0.0 | 50% |
| always-long at ordinary minutes (plain upward drift), bp | 7,019 / 268 | +0.3 (0.39) | −0.4 / −1.1 | — |
| the other side: EX after DOWN-shocks, T1 before costs | 1,812 / 199 | +0.020 (−0.82) | +0.008 / +0.001 | 61% |

- Per name, T1 after LR8-strict at 30 minutes: FIGR +0.065 (day t 2.33, 205 trades), CRCL +0.024 (0.22), COIN
  +0.023 (1.50), HOOD +0.019 (1.85), GLXY +0.003 (0.96), BLSH −0.020 (0.32). Five of six positive; not one name.
- Mechanism in plain words: after a sharp bitcoin jump the companies whose revenue is crypto trading volume
  (exchanges, brokers, the stablecoin issuer) keep being bought for half an hour, more than bitcoin and the
  market explain; the same does not happen after drops, at ordinary minutes or in the 1x funds. A volume /
  activity re-rating that takes longer than the price pass-through. Not the "slow miners" mechanism of the PREREG.
- Honest limits: best of 48 group x side x hold x form rows, so the fair bar is day t ≥ sqrt(2 ln 48) = 2.78. The
  before-cost and hedged rows clear it (3.45, 3.26); the after-LR8-strict row does not (2.12). Margin after
  strict costs is thin (+0.019R), fades with a later entry and is ≤ 0 per trade in the second half of DEV.
  Long-only in a DEV window where these names rose; the placebo row says plain drift is not it (+0.3 bp).
- Next step if wanted: a separate pre-registration ("up-shock, exchange group, 30 minutes, long only") scored once
  on dates this run's holdout does not burn, or as a registered descriptive row in this run's holdout pass,
  labelled exploratory. Ask first: it would add to the family count (75).

**Other things seen.**
- Treasury names after DOWN-shocks, 15 minutes: hedged +6.5 bp (day t 1.98), T1-short easy-to-borrow −0.013R
  after strict (MSTR, BMNR). Not above costs.
- Bigger shocks (4 sigma), shorts, 30 minutes: T1-short easy-to-borrow +0.023R after strict, 2,187 trades / 102
  sessions, but day t −0.25, w/o top 2 −0.008, best day 72%. A few days; not a lead.
- Trade forms in the other registered event definitions (K = 4, 5-minute shock, MIN, LEV, ether set;
  `10_other_cells_exploratory.csv`, 15 minutes after LR8-strict): T1-long −0.030 to −0.067R, T1-short −0.010 to
  −0.101R, T2 −0.052 to −0.110R. The ether set: T1-long −0.048R (day t −3.44), T1-short easy-to-borrow −0.022R.
  Nothing positive with a positive day t.

## 7. Configurations counted

- **Registered rows scored here: 8** — T1-long, T1-short, T2 (the 3 trade forms), D8, D9, D15, D17, and the cost
  column of D16 (the last three shared with Analyst A; not new configurations).
- **Exploratory, post-hoc: 23** — trade forms at the 5- and 30-minute holds (2); group x side cuts (4 groups; 48
  rows with hold and form); entry delay x group (1); T1 without a stop (1); clock buckets (1); trade forms in 7
  other event definitions / sets (7); per-name table (1); the EX-long-30 follow-up: delays, halves, without April
  2025, per name, cost tier, placebo (6). None can be a finalist.
- The 24 gated bp cells were not scored here except P0's three horizons as a by-product of D8 / D9.

## 8. Verdict for this lens, and nominations

- **Registered cells that clear the DEV bar (from my tables): none.** P0 by my recount: +1.8 bp, day t 0.91
  (bar 2.52). No registered trade form is positive after LR8-strict.
- **Finalists I would nominate: none.** P0 goes to the holdout by rule; on DEV it reads "repriced within two
  minutes; about 2 bp left; costs 13 bp".
- **Worth a card for a later pre-registration (not a finalist):** exchange / broker group, up-shocks, 30 minutes,
  long only (section 6).
