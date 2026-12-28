Educational only — not financial advice

# KH-02 Mid-session news — ANALYST C (tradability and cost), DEVELOPMENT data only

**In plain words.**
1. Traded as PREREG's one trade form (follow the move after the headline, 1R stop, out after 60 minutes), the news events LOSE after costs: **−0.076R a trade** (1,842 trades, 93 sessions, day t −4.60). Before costs they make +0.017R, which is noise (day t +0.82).
2. The no-news controls with the same move do the same: −0.081R after costs, +0.010R before. Event minus control = +0.006R (day t +0.08). The headline adds nothing tradable.
3. The cost (about 6.5 bp = 0.084R, 0.093R with the stop surcharge) is **3 to 5 times the whole gross edge** (2.1 bp, 0.017R). No class, side, batch, month, price or size cut with a real sample is positive after costs.
4. There is no early carry to miss: for the first 30 minutes the events drift slightly AGAINST the move (−1.3 to −2.3 bp), exactly like the controls. Entering 5 minutes later changes nothing (−0.076R again).
5. Costs are NOT higher on news names than on equal-move no-news names at the decision minute (1-minute range 7.2 vs 6.9 bp, ratio 1.00). The reason is the stamp: 94% of the move was already made before the headline was stamped.

Source labels: every number is a **bar study on 2-year history bars** (DEV 2026-05-13..09-30, 93 scored sessions), not Live trades. Costed numbers use the engine **"KH-02 bar-return event study with costs"** (trade form T1 columns from `code/build_events.py`; this analyst wrote no simulator, only aggregation). Files read: `events_dev.parquet`, `controls_dev.parquet`, `catalogue_dev.parquet` only. No holdout or combined file was opened. Rule-change context: none applies (no Live rule touches a bar study).

Costs used (per row, at the decision price): **LR8** = entry 1 bp + exit max($0.01, 1 bp) + SEC / TAF / CAT fees: mean 3.08 bp (median 2.23) = 0.040R. **LR8-strict** = 2 × ($0.01 + 1 bp) + 1.4 bp: mean 6.52 bp (median 5.16) = 0.084R (median 0.070R) = 0.021 ATR. T1 charges LR8-strict on every trade plus max($0.02, 4 bp) on stopped trades: mean 0.093R (median 0.076R). 1R = 0.25 × ATR14 = 78 bp of price at the median.

Table columns: n = trades, sessions, avg per trade, avg without the best session, without the top 2 sessions, best session's share of the total (n/a when the total is not positive), day-clustered t (t of the per-session mean, `mcf.analytics.robust.day_t`).

## 1. Failures and problems first

- **PREREG pass condition 3 fails on DEV** (event's own raw carry minus LR8-strict > 0 and T1 avg R after costs > 0): raw carry minus LR8-strict = −4.45 bp (day t −3.04); T1 = −0.076R (day t −4.60). It also fails on plain LR8 (−1.02 bp; −0.022R, day t −1.54).
- **No excess to trade either:** market-adjusted excess at 60 minutes = −0.0003 ATR per-session mean (day t −0.08); +0.0003 trade-weighted with a best-day share of 425%.
- **1- and 2-minute entry delays were NOT computed.** They need 1-minute bars, and this analyst was limited to the three dev tables. What is given instead: the 0-5 minute segment (bounds any 1-2 minute delay), the same events entered at the +5 / +15 / +30 minute price, and PREREG's D16 rebuild at +5 minutes.
- **Live cross-check skipped.** Live lots in the mcf-data journals start 2026-10-06; the development window ends 2026-09-30, so every Live lot is in the holdout period. No journal was opened.
- **The spread measure is a proxy**, the median 1-minute (high − low) / close over the 10 minutes before the decision. It is a range, not a quote; it over-states the spread on names that are moving. No quote data was used.
- **Capture base rate not computed here** (it needs `pool_dev.parquet`, outside this analyst's allowed files). Only the recall count and the hindsight R are given.
- A first version of the spread ratio used a log ratio with zero-range rows (2% of events) clipped to a tiny number and gave a false 0.65; fixed by leaving those rows out (ratio 1.00). Only the fixed number is reported.
- The fade row (section 8) is a sign flip of the builder's gross R minus cost, not a trade form: the stop of a fade trade was not modelled. Indicative only.
- In `analyst_c/analyst_c_tables.md` table 4c mixes units (row 1 in ATR, rows 2-3 in bp); the values below are labelled correctly.

## 2. Power (filled before any event mean was printed)

| quantity (h = 60, 93 sessions) | sd of per-session mean | MDE (80% power, one-sided 5%) | LR8-strict cost | visible? |
|---|---|---|---|---|
| excess adj carry, ATR units (placebo: control 1 vs other controls, 1,672 pairs) | 0.0401 | **0.0104 ATR** | 0.0210 ATR | yes (MDE = 0.5 × cost) |
| same in bp | 16.4 bp | 4.2 bp | 6.5 bp | yes |
| event-minus-control T1 R | 0.162R | 0.042R | 0.084R | yes |
| T1 own R (sd from control trades) | 0.123R | 0.032R | 0.084R | yes |

Placebo excess: +0.0008 ATR, day t +0.20 (inside ±1.5). The run is **not underpowered** for an effect the size of the cost: a carry worth trading would have been seen.

## 3. The trade form T1 on the primary set (PREREG; class ALL, |X| >= 0.10 ATR, non-earnings, matched)

| cell | n | sessions | avg R | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| EVENTS, T1 net (LR8-strict + stop surcharge), 60-minute exit | 1,842 | 93 | **−0.076** | −0.086 | −0.090 | n/a | **−4.60** |
| EVENTS, T1 gross (before cost) | 1,842 | 93 | +0.017 | +0.007 | +0.003 | 60% | +0.82 |
| matched CONTROLS, T1 net | 1,842 | 93 | −0.081 | −0.086 | −0.090 | n/a | −6.18 |
| matched CONTROLS, T1 gross | 1,842 | 93 | +0.010 | +0.004 | +0.001 | 57% | +0.86 |
| EVENT minus CONTROL, net R | 1,842 | 93 | +0.006 | +0.001 | −0.004 | 89% | +0.08 |

Stopped: 13.2% of event trades, 12.9% of control trades. Winners after cost: 45.3%. Total: −139.4R net, +32.0R gross. Green sessions: 30%.

Other time exits (exploratory; net R / gross R / day t of net): 5 min −0.101 / −0.017 / −14.95; 15 min −0.106 / −0.020 / −8.74; 30 min −0.108 / −0.019 / −8.44; close −0.106 / −0.001 / −4.02.

Same trades under other cost levels (re-costing only): LR8 without surcharge **−0.022R** (w/o best −0.033, w/o top 2 −0.037, day t −1.54); max(LR8-strict, 1-minute range proxy) −0.107R (day t −6.49). The trade form is negative at every cost level, including the cheapest.

## 4. Cost against the move

| | value |
|---|---|
| reaction already made, \|X\| in price terms | mean 65.7 bp, median 51.7 bp (0.18 ATR mean) |
| typical size of the next 60-minute move (either way) | mean 44.7 bp, median 32.3 bp |
| mean signed 60-minute carry in the trade direction, before cost | **+2.06 bp** (w/o best day +1.08, w/o top 2 +0.60, best-day share 48%, day t +1.01) |
| LR8 / LR8-strict | 3.08 / 6.52 bp |
| LR8-strict as a share of the gross carry (bp) | **316%** (LR8: 150%) |
| T1 cost as a share of T1 gross R | **536%** (0.093R against 0.017R) |
| LR8-strict as a share of the typical 60-minute move | 15% |
| break-even gross needed | 0.093R, about 7 bp; observed 0.017R, 2 bp |

By price (T1 net R, 60 minutes, exploratory):

| price | n | sessions | LR8 bp | strict bp | strict R | range proxy bp (median) | gross R | net R | w/o best | w/o top 2 | day t |
|---|---|---|---|---|---|---|---|---|---|---|---|
| < $10 | 20 | 19 | 15.1 | 30.3 | 0.257 | 16.1 | +0.096 | −0.187 | −0.243 | −0.284 | −1.11 |
| $10-20 | 88 | 57 | 8.2 | 16.9 | 0.176 | 11.8 | −0.014 | −0.205 | −0.224 | −0.240 | −3.03 |
| $20-50 | 305 | 90 | 4.3 | 9.4 | 0.124 | 7.3 | +0.084 | −0.050 | −0.067 | −0.082 | −1.10 |
| $50-100 | 440 | 92 | 2.6 | 6.2 | 0.089 | 6.2 | −0.014 | −0.112 | −0.129 | −0.136 | −1.99 |
| > $100 | 989 | 93 | 2.2 | 4.4 | 0.058 | 7.1 | +0.012 | −0.054 | −0.063 | −0.069 | −2.52 |

Even the cheapest names (LR8-strict <= 0.05R, n 475, 92 sessions) lose: −0.027R, w/o best −0.035, w/o top 2 −0.043, day t −1.59. Dollar-volume terciles: −0.084 / −0.063 / −0.080R (day t −2.6 / −2.7 / −3.4). Above $100 the range proxy (7.1 bp) is larger than LR8-strict (4.4 bp): the cost model may be too kind there, not too harsh.

## 5. Per class / side / batch / size (T1, 60-minute exit; exploratory cuts of the PREREG trade form)

| cut | n | sessions | gross R | **net R** | w/o best day | w/o top 2 days | best-day share (net) | day t (net) | event − control net R (day t) |
|---|---|---|---|---|---|---|---|---|---|
| ALL | 1,842 | 93 | +0.017 | −0.076 | −0.086 | −0.090 | n/a | −4.60 | +0.006 (+0.08) |
| HARD | 618 | 91 | +0.044 | −0.049 | −0.057 | −0.065 | n/a | −1.82 | +0.039 (+1.10) |
| ANALYST | 456 | 89 | −0.029 | −0.120 | −0.140 | −0.151 | n/a | −2.63 | −0.040 (−1.24) |
| OTHER | 768 | 92 | +0.023 | −0.071 | −0.082 | −0.088 | n/a | −3.15 | +0.006 (−0.09) |
| EARN | 94 | 58 | +0.036 | −0.050 | −0.068 | −0.087 | n/a | −0.89 | +0.100 (+1.10) |
| MNA | 78 | 53 | −0.004 | −0.119 | −0.146 | −0.168 | n/a | −1.56 | −0.017 (−0.68) |
| OFFER | 30 | 26 | −0.055 | −0.153 | −0.210 | −0.243 | n/a | −1.39 | +0.046 (+0.64) |
| FDA | 55 | 43 | +0.013 | −0.085 | −0.123 | −0.156 | n/a | −0.43 | −0.009 (−0.11) |
| LEGAL | 45 | 36 | +0.148 | +0.056 | +0.020 | −0.014 | 65% | +0.88 | +0.105 (+1.05) |
| DEAL | 316 | 87 | +0.059 | −0.030 | −0.042 | −0.052 | n/a | −0.61 | +0.034 (+0.99) |
| long (up move) | 882 | 93 | −0.034 | −0.126 | −0.133 | −0.140 | n/a | −5.27 | −0.013 (−0.56) |
| short (down move) | 960 | 93 | +0.065 | −0.030 | −0.052 | −0.062 | n/a | −1.52 | +0.023 (+0.66) |
| short, ETB names only | 956 | 93 | +0.064 | −0.030 | −0.053 | −0.062 | n/a | −1.55 | +0.022 (+0.65) |
| batch 10:00 | 83 | 63 | −0.085 | −0.188 | −0.228 | −0.253 | n/a | −1.51 | −0.026 (−0.27) |
| batch 10:30 | 63 | 47 | +0.071 | −0.036 | −0.067 | −0.092 | n/a | −0.23 | +0.097 (+1.33) |
| batch 11:00 | 449 | 92 | +0.023 | −0.058 | −0.068 | −0.077 | n/a | −1.64 | −0.024 (−0.05) |
| batch 11:30 | 61 | 45 | −0.013 | −0.124 | −0.149 | −0.177 | n/a | −1.13 | +0.017 (+0.48) |
| batch 12:00 | 42 | 35 | −0.072 | −0.170 | −0.200 | −0.226 | n/a | −1.90 | −0.178 (−1.68) |
| batch 12:30 | 21 | 18 | −0.040 | −0.222 | −0.274 | −0.309 | n/a | −2.31 | −0.194 (−1.49) |
| batch 13:00 | 27 | 23 | +0.082 | −0.045 | −0.081 | −0.112 | n/a | +0.00 | +0.043 (+0.84) |
| batch 14:00 | 1,096 | 92 | +0.024 | −0.068 | −0.083 | −0.090 | n/a | −3.36 | +0.025 (+0.77) |
| size 0.10-0.20 ATR | 1,344 | 93 | +0.003 | −0.087 | −0.092 | −0.096 | n/a | −4.51 | −0.008 (−0.76) |
| size >= 0.20 ATR | 498 | 90 | +0.055 | −0.044 | −0.071 | −0.081 | n/a | −1.42 | +0.042 (+0.52) |

Class set × side × batch (18 cells, exploratory): 17 are negative after costs. The one positive cell is **HARD / short / 11:00 batch: +0.153R** (n 92, 53 sessions, w/o best day +0.108, w/o top 2 +0.074, best-day share 32%, day t +1.36). One positive in 18 at t 1.36 is what chance gives; its twin at 14:00 (HARD / short, n 181) is −0.068R. Not a finding.

## 6. Is the cost higher exactly when news hits? (event against its own matched controls, decision minute, no outcome used)

| field | events | controls | paired result |
|---|---|---|---|
| 1-minute range proxy, bp (median) | 7.15 | 6.93 | ratio 1.00 (day t +0.43); difference +0.24 bp (day t +1.60) |
| LR8-strict cost, bp (mean) | 6.52 | 6.56 | difference −0.05 bp (day t −0.32) |
| LR8-strict cost, R (mean) | 0.084 | 0.083 | difference +0.0015R (day t +1.16) |
| turnover so far ÷ normal day (mean) | 0.442 | 0.385 | ratio 1.07 (day t +5.62) |
| price (median) | $113 | $150 | events are lower priced (not a matched field) |
| 20-day dollar volume (median) | $308M | $275M | ratio 1.05 (day t +2.73) |
| \|X\| (mean) | 0.183 | 0.180 | matched within the 0.8-1.25 band |

- **No.** By class the range ratio is 0.97 (HARD), 0.97 (ANALYST), 1.04 (OTHER); by batch 0.99 (11:00), 1.00 (14:00), 0.99 (others); none beyond day t 1.5.
- The one place it shows: events whose move is fresh (>= 50% of |X| in the last 10 minutes, n 473) have a range 7% wider than their controls (day t +3.05). Those are the only events where the headline plausibly is the move, and they cost more to trade; their T1 is −0.073R (w/o best −0.107, w/o top 2 −0.117, day t −1.81).
- News names trade about 7% more volume than equal-move controls (31% more in the small batches outside 11:00 / 14:00). More volume, same range: liquidity is not the obstacle. The missing edge is.

## 7. How fast does the carry accrue, and what does a later entry cost?

Decision-time facts (no outcome): 94% of |X| (median) was made BEFORE the stamp; only 25% of it (median) in the last 10 minutes; entry is 2 minutes after the stamp (median).

| after the decision | event raw bp | control raw bp | excess adj carry, ATR (per-session mean) | day t |
|---|---|---|---|---|
| 5 min | −1.35 | −1.33 | −0.0006 | −0.40 |
| 15 min | −1.46 | −0.87 | −0.0037 | −1.60 |
| 30 min | −2.32 | −1.89 | −0.0038 | −1.37 |
| 60 min | +2.06 | +1.40 | −0.0003 | −0.08 |
| close | +1.81 | +3.95 | −0.0066 | −0.86 |

There is nothing to be late for: the first 30 minutes run slightly against the move for events and controls alike. The small positive number at 60 minutes arrives between minute 30 and 60 and is shared by the controls.

| later entry | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| same events, in at +5 min price, out at +60: raw bp before cost | 1,842 | 93 | +3.41 bp | +2.05 | +1.63 | 41% | +1.46 |
| ... minus LR8-strict | 1,842 | 93 | −3.11 bp | −4.46 | −4.88 | n/a | −2.45 |
| in at +15, out at +60: before cost / after | 1,842 | 93 | +3.53 / −2.99 bp | +2.73 / −3.77 | +1.93 / −4.56 | 24% / n/a | +1.63 / −3.00 |
| in at +30, out at +60: before cost / after | 1,842 | 93 | +4.38 / −2.14 bp | +3.67 / −2.83 | +3.18 / −3.34 | 18% / n/a | +3.20 / −2.32 |
| D16 rebuild (decision +5 min, X re-measured, controls re-matched): T1 gross R | 1,939 | 93 | +0.015R | +0.005 | +0.000 | 65% | +0.35 |
| D16 rebuild: T1 net R | 1,939 | 93 | **−0.076R** | −0.086 | −0.091 | n/a | −4.58 |
| D16 rebuild: event minus control net R | 1,939 | 93 | +0.005R | −0.002 | −0.007 | 132% | +0.11 |
| D16 rebuild: excess adj carry, ATR | 1,939 | 93 | +0.0007 | −0.0010 | −0.0021 | 244% | +0.11 |

- **1 and 2 minutes later:** not computed (see section 1). The whole 0-5 minute segment is −1.35 bp (day t −1.35), so a 1-2 minute delay moves the gross result by about 1 bp at most, against a 6.5 bp cost. It cannot change the sign.
- The 75 events whose first tradable bar came 1-4 minutes after the decision minute: +0.008R (51 sessions, w/o best −0.034, w/o top 2 −0.071, best-day share 506%, day t −0.78). Thin names, not a delay test.
- The "minute 30 to 60" segment (+4.4 bp before cost, day t +3.20, best-day share 18%) is the one steady positive number in the file, but it is the 14:30-15:00 drift of every stock that moved (the controls have the same shape), it is −2.1 bp after LR8-strict, and it was found post-hoc.

## 8. Concentration

- **Best day:** 2026-09-16, +15.9R net on 33 trades; the best gross day is 60% of the +32.0R gross total. Without it gross is +0.007R, without the top 2 days +0.003R. Net totals are negative with or without it.
- **Worst days:** 07-29 −13.5R (39 trades), 09-14 −10.7R, 05-18 −9.9R, 06-11 −9.1R, 08-25 −8.7R. No single disaster day drives the loss: 70% of sessions are red.
- **Best symbols:** COIN +5.1R (4 trades), PNFP +4.0R (1), CRL +3.9R (2), OMC +3.8R (6), CFG +3.2R (3): top 5 = +20.0R of 727 symbols. Without them gross is +0.006R, net −0.087R. Worst: GSK −6.1R (16), UL −5.4R (12), ARM −5.2R (7), SAP −4.5R (9), NDAQ −3.8R (7), mostly foreign-listed names whose "first headline" is routine.
- **Months (net R / gross R / event − control net R):**

| month | n | sessions | net R | w/o best day | w/o top 2 days | day t | gross R | event − control |
|---|---|---|---|---|---|---|---|---|
| 2026-05 | 216 | 10 | −0.162 | −0.200 | −0.210 | −3.62 | −0.063 | −0.080 |
| 2026-06 | 414 | 21 | −0.028 | −0.043 | −0.058 | −0.82 | +0.063 | +0.037 |
| 2026-07 | 410 | 20 | −0.086 | −0.107 | −0.116 | −2.63 | +0.002 | +0.007 |
| 2026-08 | 376 | 21 | −0.095 | −0.109 | −0.122 | −2.37 | −0.008 | +0.005 |
| 2026-09 | 426 | 21 | −0.051 | −0.096 | −0.112 | −1.73 | +0.051 | +0.019 |

  Every month is negative after costs. Gross is positive in June and September only.
- **Earnings season** (sessions 07-14..08-14, fixed before looking): −0.125R (n 456, 23 sessions, w/o best −0.146, w/o top 2 −0.154, day t −3.80) against −0.059R outside (n 1,386, 70 sessions, w/o best −0.073, w/o top 2 −0.078, day t −3.23). Event minus control: −0.012R in season (day t −0.38), +0.012R outside (day t +0.25). Events per session are the same (19.8 in and out), so there is no clustering of events in the season; results are just worse there. Events on earnings symbol-sessions themselves (D15, not in the primary set): 10 trades on 9 sessions, −0.307R net, −0.219R gross: too few to read.

## 9. Short side and borrow

- 956 of the 960 short (down-move) trades are on ETB names, so the ETB cut equals the full cut: net −0.030R (w/o best −0.053, w/o top 2 −0.062, day t −1.55); gross +0.064R (w/o best +0.041, w/o top 2 +0.031, best-day share 37%, day t +1.59).
- The short side is the better half before costs (+0.065R against −0.034R long) but still below its 0.094R cost. Event minus control on shorts: +0.023R (day t +0.66): equal down-moves without news fall about as much.
- Caveats: the ETB flag is the December 2026 list applied to May-September sessions; no borrow fee, locate failure or short-sale restriction is charged; a stock down hard on news is where borrow tightens. The true short cost is at least what is shown.

## 10. Move Hunt capture, trade side only

- Of 4,650 catalogue moves (93 sessions × 50), **32 were headline-flagged** by the PREREG C1 rule (headline event before the extreme and at least half the move still to come): 0.34 of 50 per session, 0.7%. 12 of them had a direction-matched event of |X| >= 0.10; 7 had an event of that size pointing the wrong way; 13 were headline-only (|X| < 0.10).
- T1 on those names is hindsight (chosen by the outcome), shown only for scale: same side +2.07R (n 12, 11 sessions, w/o best +1.28, w/o top 2 +0.96, best-day share 43%, day t +2.45); wrong side −0.90R (n 7, 7 sessions, w/o best −1.03, w/o top 2 −1.14, day t −5.48). A mid-session headline is in front of well under 1 in 100 of the day's big moves, and when it is, the move already made points the wrong way a third of the time.

## 11. Salvage scan and fade lead (post-hoc, NOT counted toward a pass)

| cell (T1 net R, 60 minutes) | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| HARD short | 327 | 88 | −0.004 | −0.019 | −0.031 | n/a | +0.75 |
| HARD long | 291 | 85 | −0.099 | −0.110 | −0.120 | n/a | −3.50 |
| ANALYST short | 248 | 80 | −0.073 | −0.108 | −0.129 | n/a | −1.73 |
| ANALYST long | 208 | 65 | −0.176 | −0.197 | −0.204 | n/a | −2.91 |
| OTHER short / long | 385 / 383 | 90 / 87 | −0.023 / −0.118 | −0.055 / −0.128 | −0.068 / −0.135 | n/a | −1.11 / −2.27 |
| size >= 0.20 short | 277 | 81 | −0.001 | −0.046 | −0.066 | n/a | −0.86 |
| size >= 0.20 long | 221 | 80 | −0.098 | −0.119 | −0.136 | n/a | −2.34 |
| size >= 0.20 and fresh >= 50% | 115 | 56 | +0.111 | +0.006 | −0.025 | 95% | +0.90 |
| fresh >= 50% (PREREG D17 half) | 473 | 93 | −0.073 | −0.107 | −0.117 | n/a | −1.81 |
| fresh < 50% | 1,369 | 93 | −0.077 | −0.080 | −0.084 | n/a | −4.51 |
| price >= $20 and top dollar-volume tercile | 816 | 93 | −0.070 | −0.077 | −0.084 | n/a | −3.14 |
| fade (sign-flipped gross minus LR8-strict; stop not modelled) | 1,842 | 93 | −0.102 | −0.107 | −0.112 | n/a | −5.83 |

- **What is closest to alive:** hard-news DOWN moves (guidance, M&A, FDA, offering, legal, contract): break-even after costs (−0.004R, gross about +0.09R), against −0.099R for hard-news up moves. LEGAL (n 45) and DEAL (n 316) have the best gross (+0.148R, +0.059R). All below the bar, all post-hoc, and the short side carries the borrow caveat.
- **Following analyst lines is the worst trade here** (−0.120R, day t −2.63; long −0.176R), matching the NEWSMID failure.
- **No fade either:** fading loses −0.102R. The move after a stamped headline is too small in either direction to pay a round trip.

## 12. Verdict from this lens

On development data the costed trade form fails clearly and is adequately powered: T1 −0.076R after LR8-strict (day t −4.60), −0.022R on LR8, with the controls at −0.081R. The cost is 3-5 times the gross carry; it is not inflated by news (range and cost equal to the controls); the carry is not lost to entry lag (there is none in the first 30 minutes); the result is not a one-day or one-name artefact (30% green sessions, every month negative). The practical reading: with 30-minute batch stamps, 94% of the reaction is over before the headline is visible, so the "event" is an old move with a label on it. A faster headline source is the only version of this idea that could differ, and that is a data question, not a tune of this study.

## 13. Configurations tried and files

- **157 cells computed** (auto-counted in the script): **12 inside PREREG** (T1 on the primary set and its reference rows, the 60-minute and other-horizon excess rows, D16 in trade form, D15 in trade form, the C1 recall count) and **145 exploratory, not counted toward a pass** (28 class / side / batch / size / month cuts of T1 and the same 28 as event-minus-control, 18 class × side × batch cells, 10 raw-carry cost rows, 5 raw-excess rows, 8 price / dollar-volume buckets, 2 re-costings, 7 later-entry rows, 6 fresh / late-entry rows, 5 season rows, 3 short-side rows, 3 hindsight capture rows, 13 salvage cells, 2 fade rows, plus descriptive cost / liquidity / concentration / placebo tables). Gross-R versions of the same cells are not counted again. No finalist is proposed from this lens.
- Code: `code/analyst_c.py` (sha256 starts `d08fe6752713a875`). Run: `python3 code/analyst_c.py --data /home/user/kh02-scratch --out analyst_c`.
- Output: `analyst_c/analyst_c_tables.md` (every table), `analyst_c/analyst_c_results.json` (every number, including cost, liquidity, accrual and concentration blocks).
- Nothing committed. No Alpaca request made. No holdout, combined, pool, bar or journal file opened.
