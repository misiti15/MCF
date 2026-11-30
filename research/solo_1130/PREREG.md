# SOLO-1130 pre-registration: can one setup carry an account on its own? (written 2026-11-30 ~13:30 ET, before any scoring)

*Educational only — not financial advice.* Research only: no config, setup, account, assignment or ledger change, no
orders, Alpaca GET only (none planned: all bars are already cached), no secrets.

## Question (owner, 2026-11-30, condensed)
"Some setups, operating independently without any other setups, are sustainable long-term by themselves and beat a lot
of the market indexes ... if only 1 or 2 setups exist in a primary account that trade frequently enough and don't
compete with each other, that sounds like a recipe for profitability." VPRIMARY-1130 (PR #278) looked at 19 live
sessions only. This study runs each candidate as a SOLO book over the 2-year+ minute history.

## Candidates (frozen from live data up to 2026-11-27; `candidates.py`, `candidates.csv`)
- Leaderboard rule: closed live trades (run 1) of every non-Graveyard account (Primary, Testing 1/2, D/E/F, Explore 1,
  Live Lab, Gen), LR8 R after costs, identical signals once (`mcf.report.footrace.live_trades`), date <= 2026-11-27;
  score = avg R x n / (n + 20) (`scorecard.SHRINK_N`). **TOP25** = the 25 best scores with >= 20 trades (GEN included).
- **UPCOMING** = any other setup with >= 10 trades whose live total R without its best day is > 0.
- 24,099 live trades, 246 setups, 177 with >= 20 trades. 25 + 4 = **29 candidates**:

| # | Group | Setup | Live accounts | n | days | total R | avg R | R w/o best day | best-day share | score |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | TOP25 | `GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short` | gen | 32 | 10 | +23.9 | +0.746 | +8.6 | 0.641 | +0.459 |
| 2 | TOP25 | `GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistlem0p38-PM-BRoplt0p35-holdtr-short` | explore1/gen | 223 | 7 | +99.3 | +0.445 | -21.8 | 1.22 | +0.409 |
| 3 | TOP25 | `GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long` | gen/testing2 | 139 | 11 | +63.9 | +0.460 | -27.0 | 1.422 | +0.402 |
| 4 | TOP25 | `GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short` | gen/testing2 | 238 | 8 | +98.9 | +0.416 | +4.5 | 0.954 | +0.383 |
| 5 | TOP25 | `GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long` | gen | 259 | 12 | +76.0 | +0.293 | +3.4 | 0.956 | +0.272 |
| 6 | TOP25 | `NM-RWN5-ns3-mon-weakrs-short-WB3` | testinge | 32 | 1 | +11.3 | +0.352 | +0.0 | 1.0 | +0.217 |
| 7 | TOP25 | `GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short` | gen/testingd | 27 | 7 | +8.5 | +0.313 | +2.5 | 0.7 | +0.180 |
| 8 | TOP25 | `NM-RWN4-ns2-spyup05-notfri-short` | testing2/testingf | 40 | 2 | +8.9 | +0.223 | -0.5 | 1.059 | +0.149 |
| 9 | TOP25 | `NM-RWN3-ns3-spyup-early-short` | explore1/testing2 | 24 | 8 | +6.3 | +0.262 | +0.5 | 0.927 | +0.143 |
| 10 | TOP25 | `GEN-261027-10-FlowShiftlem1p2-MACDhge0p079-SMA20dge0p59-LUNCH-BRopgt0p65-holdtr-long` | gen/testingd | 176 | 6 | +25.8 | +0.146 | -31.9 | 2.238 | +0.132 |
| 11 | TOP25 | `NM-RWN5-ns3-mon-weakrs-short` | testing2/testingd | 52 | 4 | +9.3 | +0.179 | +4.2 | 0.545 | +0.129 |
| 12 | TOP25 | `GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long` | gen/testinge | 42 | 10 | +7.8 | +0.185 | +3.0 | 0.619 | +0.125 |
| 13 | TOP25 | `GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short` | gen/testingd | 295 | 12 | +32.6 | +0.111 | +10.7 | 0.673 | +0.104 |
| 14 | TOP25 | `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4` | testingd | 26 | 5 | +4.6 | +0.179 | +1.4 | 0.697 | +0.101 |
| 15 | TOP25 | `NM-RWR4-ns2-up3-qqqup-slopedn-short` | explore1/testing2/testinge | 37 | 7 | +5.0 | +0.134 | -0.2 | 1.037 | +0.087 |
| 16 | TOP25 | `RW3-gapdn-rsi5pop-flowsell-short-FD` | primary/testing | 239 | 33 | +21.9 | +0.092 | -1.6 | 1.072 | +0.085 |
| 17 | TOP25 | `GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short` | gen | 95 | 8 | +9.1 | +0.095 | -14.6 | 2.614 | +0.079 |
| 18 | TOP25 | `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD` | primary/testing | 236 | 33 | +18.4 | +0.078 | -0.3 | 1.019 | +0.072 |
| 19 | TOP25 | `L3-gap-slope-fromopen-FD` | primary/testing | 460 | 30 | +33.4 | +0.073 | +1.9 | 0.944 | +0.070 |
| 20 | TOP25 | `CWT14-failbrk-orl-p10-long-WB5` | testingd | 148 | 7 | +11.2 | +0.076 | +2.7 | 0.759 | +0.067 |
| 21 | TOP25 | `GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-BRvwgt0p7-holdtr-short` | gen/testinge | 55 | 2 | +4.7 | +0.085 | +1.6 | 0.655 | +0.063 |
| 22 | TOP25 | `GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short` | gen | 158 | 8 | +11.0 | +0.070 | -3.7 | 1.334 | +0.062 |
| 23 | TOP25 | `GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRoplt0p5-t1s1-short` | gen/testingf | 142 | 16 | +9.4 | +0.066 | -1.0 | 1.108 | +0.058 |
| 24 | TOP25 | `GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short` | gen/livelab | 70 | 7 | +4.9 | +0.070 | +0.4 | 0.915 | +0.054 |
| 25 | TOP25 | `GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long` | gen/testinge/testingf | 26 | 9 | +2.1 | +0.081 | +0.5 | 0.75 | +0.046 |
| 26 | UPCOMING | `NM-RWR3-ns3-qqqup-early-short` | livelab/testing2 | 15 | 7 | +3.5 | +0.233 | +0.2 | 0.954 | +0.100 |
| 27 | UPCOMING | `GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long` | gen | 13 | 3 | +2.6 | +0.202 | +1.4 | 0.463 | +0.079 |
| 28 | UPCOMING | `ULT-HV1-etf-late-pop-fade-short-X` | testing2 | 10 | 2 | +1.7 | +0.167 | +0.8 | 0.508 | +0.056 |
| 29 | UPCOMING | `GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long` | gen | 25 | 3 | +1.4 | +0.057 | +0.1 | 0.899 | +0.031 |

Note before scoring: 28 of 29 carry the `1 day` tag (best day >= 50% of total R) in live; every live record is <= 33 sessions.

## Engine (existing engines only; rule 31)
- **Signals + exits:** `research/ultimate_1119/top10/bench10.py` unchanged except its SETUPS list (as squeeze_1125/gen.py
  did): module mask on the history2y lab frames (T1) or frames rebuilt from data/cache_fresh (T2/EARLY), the setup's
  exact live YAML block (module, window, min_adv on point-in-time ADV20, prefilter, refire/cooldown, context columns),
  entry = decision-bar close, 1-minute exit walk (stop first, target only when traded through by $0.01, flat 15:55).
  Home block = the enabled non-Graveyard block in config/*.yaml.
- Geometries bench10 lacks are added in the wrapper exactly as `mcf/strategies/setups.py` / runner.manage define them:
  `hold` (stop 1R, no target, flat 15:55), `holdtr` (stop 1R, no target, trail 1R once best >= +1R; best from 1-minute
  highs/lows, the new stop applies from the next minute). Live exit extras in the block: `spy_exit_pct` (RW5-WB4: close
  when SPY moves 0.4% against since entry, 1-minute closes) and `time_stop_min` 45 (ULT-HV1, time_stop_min_r 99 = always).
- **Costs:** LIVE-L (bench10 `add_r`: LR8 research basis, time-of-day entry multiplier, +2c on stops, x3 extended tier,
  1.2 bp borrow on shorts).
- **Book (Primary size, one account):** VP-book `research/vprimary_1130/vpbook.py` `run()` unchanged: <= 77 open lots
  (slots = buying power at $4,156 per lot), <= 30 per setup, <= 3 per symbol same side, netting (opposite side held ->
  skip), burst brake 30 / 10 min, -2R per-setup latch on closed R, -20R account halt on closed + open 1-minute marks.
  Before the book: price >= $5, shorts easy-to-borrow (>= 90% of snapshots, the bench10 rule), no Testing cost filter.
- **Dollars:** Primary size = min($250 / risk per share, $4,156 / price) shares; book % = $ P/L / $100,000.

## Splits (locked block 2024-11-01..2025-02-28 is never read: lib refuses it, pyarrow filters + asserts on every load)
| Split | Dates | Universe | Note |
|---|---|---|---|
| FIT | 2024-10 + 2025-03..2025-09 | 1,226 lab names | in-sample for the GEN screens (train <= 2025-12) and the NM/RW/L3 lineages |
| CHECK | 2025-10..2026-11-04 | 1,226 lab names | in-sample for GEN (valid = 2026-01+) and for the lineages' searches |
| T2 | 2023-01-03..2024-09-13 | 469 cache_fresh names | **the only fully out-of-sample block** for every candidate |
| EARLY | 2022-11-01..2022-12-30 | 469 cache_fresh names | short (about 41 sessions); descriptive only |
T2/EARLY context: spy_fo / qqq_fo from cache_fresh/ctx.parquet; `breadth` (share above session VWAP) and `breadth_open`
(share above the day's open) are rebuilt from the 469 names' 1-minute bars (lab definition, smaller universe; labelled).

## Report per setup and split
R/week, trades/week, green-week rate, green rolling-3-traded-session rate, worst week, max drawdown (daily closed
curve), avg R w/o best day and best-day share (`1 day` tag >= 50%), R w/o best week, day-clustered t, book % per week
vs SPY buy-and-hold over the same weeks (Friday-to-Friday close; "beats the index?" = book % > SPY % over the split).
Setups that cannot be replayed are listed with the reason.

## Bar for "viable solo" (fixed now)
All of: (1) R/week > 0 after costs on CHECK **and** T2; (2) green weeks >= 55% on CHECK **and** T2; (3) total R
without its best week > 0 on CHECK **and** T2; (4) multiple testing over N = 29 candidates: day-clustered t on
CHECK + T2 combined >= max(1.5, sqrt(2 ln 29)) = **2.60**. Also reported (not binding): one-sided weekly block-bootstrap
p (2,000 draws) with Holm adjustment over the 29. FIT is reported, not gated (it is in-sample for most candidates).

## Pairs / triples (fixed now)
The 4 best solos by min(CHECK R/week, T2 R/week) (whatever they show), all 6 pairs and 4 triples, each as one account
(VP-book, shared slots, netting, one -20R halt) and as separate accounts (sum of solo books, R and R per $100k).
Measured: same-symbol-day and opposite-side conflicts, daily R correlation, combined R/week and green weeks.

## Configurations counted
29 solo books + 10 combinations x 2 structures = **49**. Cumulative about 9,936 -> **about 9,985**.

## Known biases (self-check, before scoring)
- Lookahead / selection: the list is chosen on live luck (19-33 sessions); GEN setups were themselves picked from 3,000+
  specs on the FIT/CHECK history, so FIT/CHECK flatter them. T2 decides.
- Survivorship: today's 1,226 / 469 names applied to the past.
- Engine vs live: the engine replays signals with frame features; live fills, partial context and benching differ. A
  parity check compares engine vs live trades/session and avg R on the overlap dates (2026-10-13..11-04).

## ADDENDUM (POST-HOC, added 2026-11-30 after scoring; not part of the frozen design)
The owner / coordinator raised a data-quality point after the solo books were scored. Live leaderboard records are
dominated by pile-up days: in 11-17..11-27, setup-days with more than 20 lots are 15% of setup-days but 69% of lots and
86% of R. Two extra views were therefore added and are labelled **post-hoc** everywhere (`posthoc_pileup.py`):
- A pile-up setup-day has lots > 3x that setup's median lots per traded day, or > 20 lots.
- (1) The live candidate ranking is redone per setup-day (mean daily R x days / (days + 20)) and with pile-up days
  excluded. The report says which candidates lead only because of pile-up days.
- (2) The solo bench books report R/week with and without pile-up days.
The candidate list, the bar and the verdict are not changed by this addendum. It adds 0 configurations, because it
re-reads existing books.
