Educational only — not financial advice

# KQ-12 table — review names, raw and market-adjusted (WK-01, built 2027-01-02)

Report only: fixed columns, no gate, no threshold tuned, nothing applied. 1 configuration (the corrected 12-27
`mcf/analytics/madj.py` settings, unchanged); nothing else tried.

**Source.** Every figure is **Live** (journal run 1, closed lots, all 10 accounts incl. the Graveyard, identical signals
counted once), R after costs on the LR8 basis, whole record 2026-10-06..2026-12-31 (61 sessions,
49,368 lots; state-branch heads 2027-01-01 21:23 UTC). Market-adjusted R = R − side × beta × SPY move over
the lot's own holding window × entry / |entry − stop| (beta per symbol from prior sessions only, shrunk to the
ETF-leverage prior); coverage 100% of lots (80 lots in the whole panel exit after their
session's SPY bars end). It is a measurement, not a hedge or a rule. Locked block not read.
Parity: Testing A–H since 12-02 −266.1R / 6,670 lots, week 12-28 −208.7R (= REVIEW.md, GW8).

**Rules in effect inside the window:** LR8 costs (11-12), Epoch 1 (11-19), BRAKE-BURST (11-23), AV50 / ETF-STOP50
(11-30), ARENA-U2 (12-02: −2R per-setup stop, −20R halt, 0.15R cost filter, 1R = 0.125%), HALT-SCALE (12-03), Friday
reviews 12-04 / 12-11 / 12-18, ROT-B8 / ACCEL-K12 / GY-MOVE-1228 (12-28), GEN-EXTRA (12-29 / 12-30), EXT-SL-1229 (12-30).
No review since 12-18.

**Columns.** Avg = R per lot; w/o best / w/o top 2 = avg with the best 1 / 2 sessions left out; best share = best
session ÷ total (n/a when total ≤ 0); Day t = t of the per-session mean; Shrunk = n/(n+150)·avg + 150/(n+150)·(−0.10)
(C3-BAR2); Last 10 = total R of the last 10 traded sessions; Needed / have = sessions needed to tell the record's own
per-day mean from zero (80% power, two-sided 5%, `sessions_needed`) / traded sessions it has. Lists from
`../wk01/footrace.json` (regenerated through 12-31, identical to the nightly file); WATCH = the other names in GW8's
rule check (heavy red-day drag or forward-book contributors) — none of them is due under any rule.

## Raw R (Live, LR8)

| Setup | List | Acct | Lots / days | Total R | Avg | W/o best | W/o top 2 | Best share | Day t | Shrunk | Last 10 | Needed / have |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RW7-gapdn-bounce-early-short-FD | FOOTRACE-EXIT | F | 1,568 / 55 | −121.6 | −0.078 | −0.107 | −0.132 | n/a | −2.51 | −0.080 | −91.3 | 69 / 55 |
| ST7-rsi50dn-long-pm-t1s1-FD-WB1 | FOOTRACE-EXIT | G | 31 / 17 | −16.9 | −0.545 | −0.641 | −0.702 | n/a | −1.94 | −0.176 | −7.9 | 36 / 17 |
| GEN-261125-09-NewLOD-Gaplem2-FromOpenlem2-M… | FOOTRACE-EXIT | Gen | 33 / 8 | −15.4 | −0.466 | −0.491 | −0.508 | n/a | −2.76 | −0.166 | −15.4 | 9 / 8 |
| CWT14-failbrk-orl-p10-long-WB5 | FOOTRACE-EXIT | D | 532 / 28 | −2.9 | −0.006 | −0.023 | −0.047 | n/a | −1.71 | −0.026 | +6.9 | 75 / 28 |
| L3-gap-slope-rsi5hi-FD-WB5 | RETIRE-R3 | GY | 302 / 20 | −172.7 | −0.572 | −0.640 | −0.683 | n/a | −1.67 | −0.415 | −4.7 | 57 / 20 |
| L3-gap-slope-lowdist-FD-WB4 | RETIRE-R3 | GY | 232 / 20 | −131.7 | −0.568 | −0.590 | −0.602 | n/a | −1.77 | −0.384 | −3.5 | 51 / 20 |
| L3-gap-slope-fromopen-FD-RQa-1230 | RETIRE-R3 | GY | 221 / 20 | −123.5 | −0.559 | −0.610 | −0.657 | n/a | −2.49 | −0.373 | −10.1 | 26 / 20 |
| GEN-261029-03-MACDhlem0p12-Ret5mlem0p062-Ga… | RETIRE-R3+GY-LIFE | GY | 368 / 20 | −107.2 | −0.291 | −0.298 | −0.299 | n/a | −3.04 | −0.236 | −53.0 | 18 / 20 |
| RW7-gapdn-bounce-early-short-FD-WB3 | RETIRE-R3 | GY | 334 / 24 | −39.2 | −0.117 | −0.160 | −0.190 | n/a | −1.32 | −0.112 | −8.9 | 109 / 24 |
| RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 | RETIRE-R3 | GY | 211 / 31 | −33.3 | −0.158 | −0.176 | −0.198 | n/a | −2.80 | −0.134 | −21.1 | 32 / 31 |
| ULT-05-withgap-cont-short | RETIRE-R3 | GY | 321 / 22 | −30.1 | −0.094 | −0.138 | −0.141 | n/a | −2.40 | −0.096 | −5.4 | 30 / 22 |
| GEN-261022-05-MACDhge0p079-UpWickge0p71-ORH… | WATCH | C | 33 / 3 | −20.0 | −0.606 | −0.610 | −0.856 | n/a | −3.85 | −0.191 | −20.0 | 2 / 3 |
| GEN-261227-01-MACDhge0p078-Slope6lem0p018-O… | WATCH | A | 21 / 3 | −17.1 | −0.814 | −0.785 | −0.671 | n/a | −6.75 | −0.188 | −17.1 | 1 / 3 |
| ST7-rsi50dn-long-pm-t1s1-FD | WATCH | GY | 94 / 38 | −15.5 | −0.165 | −0.216 | −0.275 | n/a | −1.36 | −0.125 | −5.4 | 162 / 38 |
| NM-HL-T75-pm-long | WATCH | GY | 107 / 30 | −14.7 | −0.137 | −0.174 | −0.218 | n/a | −0.77 | −0.115 | −10.1 | 393 / 30 |
| GEN-261220-02-BBpctle0p092-SMA20slopege0p29… | WATCH | D | 14 / 2 | −14.3 | −1.021 | −1.002 | n/a | n/a | n/a | −0.179 | −14.3 | 1 / 2 |
| GEN-261027-03-NewLOD-DayPosle0p19-SMA20dlem… | WATCH | E | 19 / 3 | −11.9 | −0.625 | −0.721 | −0.680 | n/a | −4.47 | −0.159 | −11.9 | 2 / 3 |
| GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-B… | WATCH | E | 175 / 8 | −0.7 | −0.004 | −0.059 | −0.085 | n/a | −0.24 | −0.048 | −0.7 | > 1,000 / 8 |
| GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX… | WATCH | C | 68 / 7 | +1.1 | +0.016 | −0.070 | −0.112 | 451% | +0.64 | −0.064 | +1.1 | 133 / 7 |
| GEN-261021-01-BearDiv-RVolDayle0p47-BarsSin… | WATCH | E | 54 / 15 | +11.3 | +0.210 | +0.151 | +0.073 | 41% | −0.21 | −0.018 | +1.5 | > 1,000 / 15 |
| L3-gap-slope-fromopen-FD | WATCH | H | 647 / 50 | +11.9 | +0.018 | −0.035 | −0.098 | 264% | −1.85 | −0.004 | −18.0 | 115 / 50 |
| GEN-261027-10-FlowShiftlem1p2-MACDhge0p079-… | WATCH | D | 313 / 14 | +12.9 | +0.041 | −0.208 | −0.250 | 447% | −0.03 | −0.005 | +45.3 | > 1,000 / 14 |
| GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenA… | WATCH | F | 64 / 18 | +22.8 | +0.357 | +0.164 | +0.066 | 60% | −0.20 | +0.037 | +14.5 | > 1,000 / 18 |
| GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvw… | WATCH | A | 286 / 14 | +66.4 | +0.232 | +0.070 | +0.013 | 73% | +1.73 | +0.118 | +71.2 | 37 / 14 |
| GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7l… | WATCH | A | 462 / 17 | +67.5 | +0.146 | −0.070 | −0.100 | 140% | +0.12 | +0.086 | +62.9 | > 1,000 / 17 |

## Market-adjusted R (Live, LR8, SPY move taken out)

| Setup | List | Acct | Lots / days | Total R | Avg | W/o best | W/o top 2 | Best share | Day t | Shrunk | Last 10 | Needed / have |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RW7-gapdn-bounce-early-short-FD | FOOTRACE-EXIT | F | 1,568 / 55 | −227.5 | −0.145 | −0.149 | −0.153 | n/a | −4.95 | −0.141 | −35.6 | 18 / 55 |
| ST7-rsi50dn-long-pm-t1s1-FD-WB1 | FOOTRACE-EXIT | G | 31 / 17 | −9.6 | −0.308 | −0.354 | −0.428 | n/a | −1.95 | −0.136 | −5.8 | 36 / 17 |
| GEN-261125-09-NewLOD-Gaplem2-FromOpenlem2-M… | FOOTRACE-EXIT | Gen | 33 / 8 | −10.8 | −0.326 | −0.340 | −0.344 | n/a | −2.97 | −0.141 | −10.8 | 8 / 8 |
| CWT14-failbrk-orl-p10-long-WB5 | FOOTRACE-EXIT | D | 532 / 28 | −19.0 | −0.036 | −0.050 | −0.068 | n/a | −1.61 | −0.050 | +1.6 | 85 / 28 |
| L3-gap-slope-rsi5hi-FD-WB5 | RETIRE-R3 | GY | 302 / 20 | −96.3 | −0.319 | −0.342 | −0.360 | n/a | −2.46 | −0.246 | −6.2 | 27 / 20 |
| L3-gap-slope-lowdist-FD-WB4 | RETIRE-R3 | GY | 232 / 20 | −76.2 | −0.328 | −0.345 | −0.359 | n/a | −1.52 | −0.239 | −2.4 | 68 / 20 |
| L3-gap-slope-fromopen-FD-RQa-1230 | RETIRE-R3 | GY | 221 / 20 | −67.5 | −0.305 | −0.338 | −0.358 | n/a | −1.82 | −0.222 | +0.1 | 48 / 20 |
| GEN-261029-03-MACDhlem0p12-Ret5mlem0p062-Ga… | RETIRE-R3+GY-LIFE | GY | 368 / 20 | −79.9 | −0.217 | −0.238 | −0.244 | n/a | −2.82 | −0.183 | −47.4 | 20 / 20 |
| RW7-gapdn-bounce-early-short-FD-WB3 | RETIRE-R3 | GY | 334 / 24 | −55.0 | −0.165 | −0.176 | −0.184 | n/a | −1.72 | −0.145 | −5.0 | 64 / 24 |
| RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 | RETIRE-R3 | GY | 211 / 31 | −30.0 | −0.142 | −0.165 | −0.178 | n/a | −3.25 | −0.125 | −11.3 | 24 / 31 |
| ULT-05-withgap-cont-short | RETIRE-R3 | GY | 321 / 22 | −28.7 | −0.089 | −0.103 | −0.106 | n/a | −2.93 | −0.093 | −6.3 | 21 / 22 |
| GEN-261022-05-MACDhge0p079-UpWickge0p71-ORH… | WATCH | C | 33 / 3 | −14.2 | −0.430 | −0.416 | −0.503 | n/a | −7.02 | −0.160 | −14.2 | 1 / 3 |
| GEN-261227-01-MACDhge0p078-Slope6lem0p018-O… | WATCH | A | 21 / 3 | −6.4 | −0.304 | −0.932 | −1.028 | n/a | −1.86 | −0.125 | −6.4 | 7 / 3 |
| ST7-rsi50dn-long-pm-t1s1-FD | WATCH | GY | 94 / 38 | −3.5 | −0.037 | −0.089 | −0.140 | n/a | −1.32 | −0.076 | −6.2 | 173 / 38 |
| NM-HL-T75-pm-long | WATCH | GY | 107 / 30 | −10.4 | −0.097 | −0.136 | −0.159 | n/a | −0.89 | −0.099 | −7.2 | 295 / 30 |
| GEN-261220-02-BBpctle0p092-SMA20slopege0p29… | WATCH | D | 14 / 2 | −8.4 | −0.598 | −0.468 | n/a | n/a | n/a | −0.143 | −8.4 | 2 / 2 |
| GEN-261027-03-NewLOD-DayPosle0p19-SMA20dlem… | WATCH | E | 19 / 3 | −7.5 | −0.396 | −0.436 | −0.802 | n/a | −2.66 | −0.133 | −7.5 | 4 / 3 |
| GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-B… | WATCH | E | 175 / 8 | +8.0 | +0.046 | +0.002 | −0.039 | 97% | +0.06 | −0.022 | +8.0 | > 1,000 / 8 |
| GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX… | WATCH | C | 68 / 7 | −4.0 | −0.058 | −0.148 | −0.166 | n/a | +0.42 | −0.087 | −4.0 | 313 / 7 |
| GEN-261021-01-BearDiv-RVolDayle0p47-BarsSin… | WATCH | E | 54 / 15 | +20.7 | +0.384 | +0.307 | +0.196 | 41% | +0.63 | +0.028 | +6.6 | 301 / 15 |
| L3-gap-slope-fromopen-FD | WATCH | H | 647 / 50 | −15.2 | −0.024 | −0.058 | −0.087 | n/a | −2.00 | −0.038 | −9.6 | 99 / 50 |
| GEN-261027-10-FlowShiftlem1p2-MACDhge0p079-… | WATCH | D | 313 / 14 | −26.3 | −0.084 | −0.111 | −0.124 | n/a | +0.15 | −0.089 | −4.3 | > 1,000 / 14 |
| GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenA… | WATCH | F | 64 / 18 | +19.1 | +0.298 | +0.149 | +0.049 | 56% | −0.25 | +0.019 | +11.1 | > 1,000 / 18 |
| GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvw… | WATCH | A | 286 / 14 | −64.0 | −0.224 | −0.298 | −0.347 | n/a | −0.07 | −0.181 | −37.9 | > 1,000 / 14 |
| GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7l… | WATCH | A | 462 / 17 | −82.4 | −0.178 | −0.196 | −0.209 | n/a | −2.58 | −0.159 | −54.5 | 21 / 17 |

## What the adjusted column changes (read, not a rule)

- Of the 11 names on a review list, **11 of 11 stay negative** on market-adjusted avg R and 11 of 11 without their best day. No listed exit is a market artefact.
- RW7-gapdn-bounce-early-short-FD gets **worse** with the market taken out: avg −0.078 → −0.145, day t −2.51 → −4.95: its green days were down-tape days.
- Sign changes raw → adjusted (6, all on the WATCH list, none due): GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-B… −0.004 → +0.046; GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX… +0.016 → −0.058; L3-gap-slope-fromopen-FD +0.018 → −0.024; GEN-261027-10-FlowShiftlem1p2-MACDhge0p079-… +0.041 → −0.084; GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvw… +0.232 → −0.224; GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7l… +0.146 → −0.178.
  On this measure the positive raw records of the short generator names lean on the tape; it is a reading over 7–17 days, not a verdict, and they keep getting reps under the existing rules.
- WATCH rows with 2–3 traded days have no usable t or sessions-needed figure (below reps; no verdict, rule 26).

## RW7-gapdn-bounce-early-short-FD (Testing F) per session since ARENA

| Session | Lots | Raw R | Market-adjusted R | SPY over its holds (avg %) | Note |
|---|---|---|---|---|---|
| 12-02 | 33 | −17.3 | −13.3 | +0.15 |  |
| 12-03 | 16 | −15.6 | −9.0 | +0.42 |  |
| 12-04 | 12 | −5.2 | −6.6 | −0.12 |  |
| 12-07 | 18 | +2.4 | −0.8 | −0.22 |  |
| 12-08 | 5 | −0.3 | −1.2 | −0.17 |  |
| 12-09 | 58 | +30.6 | −3.3 | −0.50 |  |
| 12-10 | 16 | +4.1 | −4.6 | −0.71 |  |
| 12-11 | 3 | −3.6 | −1.9 | +0.50 | owner tap 'Keep it' (provisional), condition: needs green 12-14 and 12-15 |
| 12-14 | 38 | +18.3 | −0.5 | −0.52 | condition day 1: green |
| 12-15 | 24 | +11.3 | +2.2 | −0.37 | condition day 2: green → 2 of 3, keep 5 more |
| 12-16 | 10 | −4.5 | +2.7 | +0.69 | 5-session window starts (bar: 3 of 5 green) |
| 12-17 | 20 | −7.9 | +3.6 | +0.55 |  |
| 12-18 | 3 | −3.5 | −2.2 | +0.33 |  |
| 12-21 | 6 | −3.6 | −3.3 | +0.05 |  |
| 12-22 | 35 | −13.1 | −4.8 | +0.21 | window ends: 0 of 5 green |
| 12-23 | 14 | −8.8 | −1.5 | +0.46 |  |
| 12-24 | 1 | −0.3 | −0.4 | −0.08 |  |
| 12-28 | 16 | −2.3 | +3.1 | +0.24 |  |
| 12-29 | 63 | −11.4 | −9.1 | +0.02 |  |
| 12-30 | 21 | −0.7 | −1.7 | −0.06 |  |
| 12-31 | 62 | −39.6 | −19.3 | +0.21 | 6 sessions after the window: 0 green |

- Condition days 12-14 / 12-15: raw +29.6R, market-adjusted +1.7R (SPY fell during its holds on both days).
- 12-16..12-22 (the 5 more sessions): raw −32.7R, 0 of 5 green; adjusted −4.0R.
- 12-23..12-31 (6 sessions): raw −63.1R, 0 green; adjusted −28.8R.
- All 11 sessions after the condition was met: raw **−95.8R**, market-adjusted −32.9R on 251 lots
  (REVIEW.md / GW8 show −95.7R and −32.6R: sums of rounded days, same lots).

Files: `kq12.py` (builder), `render.py`, `out/table.csv`, `out/rw7_sessions.csv`, `out/parity.json`.
