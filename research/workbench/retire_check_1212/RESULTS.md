Educational only — not financial advice

# RETIRE-CHECK 1212 — are the owner's four retire picks right? (scored after PREREG.md, commit 0f777d7189)

**Short answer: yes, retire all four.** No upgraded copy earns a place: 3 new single-gate copies tried (46 FIT configurations), 1 meets the
Workbench rule, **0 clear the T3/T2 deploy bar**; MF4 copies are blocked by C3-WB; orb20_a already has its upgraded copy running (orb20_a-WB3).
**Caveat that matters:** none of the four meets RETIRE-R3 today (all under 150 live trades; MF4 is 149) and none meets the GY-LIFE archive rule
(all under 100 Graveyard trades), so retiring now is the owner's own decision (rule 20), not a rule firing. Nothing deployed, no config change, no PR.

Live record = journals run 1 (live), every account, LR8 R after costs (mcf.costs.cost_r_lr8), identical signals once, sessions to Fri 2026-12-11.
Stats via mcf.report.footrace.setup_stats; day t / w/o top 2 days = mcf/analytics/robust.py. Active sessions = sessions the setup was enabled
(setups/<date>.json on the state branches); traded sessions = sessions with >= 1 live trade (RETIRE-R3 counts these). Best-day share is "n/a" when
total R < 0. **Rule changes inside the window (research/ledger.jsonl):** Primary-era sizing before 10-20 (orb20_a 10-06..10-09, MF4 10-08..10-19
in Primary), 11-20 footrace / stop rounding, **12-02 ARENA U2** (1R = 0.125% of equity, -2R per-setup latch on closed R, 400 slots), 12-03 halt
scale — hence the before / from 12-02 split. Backtests are labelled by engine (ENG1-A); no new simulator was written.

## Summary

| Setup | Live trades / traded sessions / active sessions | Total R | Avg R | W/o best day | Day t | W/o top 2 days | Last 10 traded sessions | Parent backtests (LIVE-L costs on T3/T2) | Copies | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| ST4-emadn-long-am-t1s05-FD — EMA Cross-Down Dip Buy (all day) | 91 / 30 / 44 | -22.7R | -0.250 | -0.366 | -1.20 | -0.437 | -14.0R | E1 2Y **+0.135** (762, w/o best +0.087); T3 -0.094; T2 -0.033 | WB4 no-Monday: FAIL CHECK (prior WB1-WB3: all FAIL) | **RETIRE** |
| orb20_a — 20-Minute Opening Range Breakout | 59 / 30 / 47 | -10.0R | -0.170 | -0.273 | -1.55 | -0.355 | -7.8R | production-engine 2Y -0.031 (2,710, w/o best -0.034); T3/T2 not run | none new; orb20_a-WB3 already live (7 tr, -2.6R) | **RETIRE** (keep WB3 running) |
| MF4-h40-open-flowsell — Early Sellers, Strong Heat | 149 / 25 / 46 | -9.5R | -0.064 | -0.131 | -1.64 | -0.149 | -10.9R | E1 2Y -0.060 (1,991); T3 -0.123; T2 -0.235 | blocked by C3-WB | **RETIRE** |
| CWT13-vwapstretch-z075-long — Stretched Below VWAP Bounce (far) | 98 / 21 / 44 | -39.9R | -0.407 | -0.469 | -0.28 | -0.520 | -34.2R | E1 2Y -0.030 (1,502); T3 -0.143; T2 -0.202 (t -4.8) | WB1 FAIL; WB2 rule PASS but T2 -0.239 (deploy bar FAIL) | **RETIRE** |

## Per setup

### 1. ST4-emadn-long-am-t1s05-FD — EMA Cross-Down Dip Buy (all day) — Graveyard since session 11-27
- **Whole record:** 91 trades, 30 traded / 44 active sessions, -22.7R, avg -0.250, w/o best day -0.366 (best day 11-06 +6.2R), day t -1.20, w/o top 2 -0.437.
- **Before 12-02:** 73 tr / 24 sessions, -9.6R, avg -0.132, w/o best -0.259. **From 12-02:** 18 tr / 6 sessions, -13.1R, avg -0.729, w/o best -0.894.
- **By account period:** On Deck (`testing`) 10-12..11-03: 15 tr, -9.0R (avg -0.601). Graveyard 11-04..11-12 and 11-27..12-11: 43 tr, -7.4R (avg -0.173,
  w/o best -0.438; 14 traded / 18 active sessions). Testing B (`explore1`) 11-13..11-25: 33 tr, -6.3R (avg -0.191).

| Date | Trades | R | Cum |
|---|---|---|---|
| 11-23 | 3 | -0.47 | -0.47 |
| 11-24 | 2 | -0.04 | -0.51 |
| 11-27 | 1 | +0.85 | +0.34 |
| 12-01 | 1 | -1.25 | -0.91 |
| 12-02 | 2 | -0.27 | -1.18 |
| 12-03 | 1 | +2.07 | +0.89 |
| 12-04 | 6 | -6.40 | -5.51 |
| 12-07 | 4 | -2.55 | -8.06 |
| 12-09 | 2 | -2.57 | -10.63 |
| 12-11 | 3 | -3.41 | -14.04 |
| **Last 10** | **25** | **-14.04** | |

- **Rules.** RETIRE-R3: traded sessions 30 >= 20 PASS; trades 91 >= 150 **FAIL**; w/o best -0.366 <= -0.10 PASS; last 10 -14.0R <= 0 PASS -> **not met**.
  FOOTRACE-EXIT (arena rule; it is already in the Graveyard): 44 active days PASS, 91 trades PASS, not rare (3.6 signals/day) PASS, avg <= 0 PASS,
  w/o best <= 0 PASS, day t -1.20 <= -1.5 **FAIL**. GY archive: (1) 43 Graveyard trades >= 100 **FAIL**, 14 traded / 18 active Graveyard sessions >= 10 PASS;
  (2) GY avg -0.173 <= -0.05 PASS, GY w/o best -0.438 <= 0 PASS; (3) 91 whole trades >= 150 **FAIL**, w/o best -0.366 <= -0.05 PASS; (4) last 10 PASS;
  (5) no pending test PASS (this round scored) -> **not met**. Compass exemption: no (3.0 trades/session, 0 days >= +10R).
- **Diagnosis (where it loses):** SPY-down days 47 tr -22.8R (avg -0.485) vs flat +2.5R / up -2.4R; SPY flat at 10:00 (±0.3%) 48 tr -24.2R; entries 12:xx
  (16 tr -12.3R) and 14:xx (28 tr -12.4R), 10:xx +4.3R; stocks -20.8R (69) vs ETFs -2.0R (22); gap <= -2% 23 tr -12.3R; ATR 2-4% 5 tr -5.7R; stops
  44 tr -52.0R vs targets +18.0R and flattens +11.3R; 18 of 55 losers were +0.5R first. Worst 3 days (12-04, 11-20, 10-14) = 29% of losses; w/o worst day -0.192.
  Long-only. Mechanism read: a dip-buy in stocks already down 3% from the open keeps buying into down tapes.
- **Parent backtests:** E1 CHECK replay (sessions 11-17..12-11) 57 / -0.116 / w/o best -0.198 / worst day -14.5. E1 2-year 2024-10-01..2026-10-08: 762 /
  **+0.135** / w/o best **+0.087** / worst day -6.5 (best day 37% of +102.6R). Round-5 bench T3 2021-22: 373 / -0.094 / w/o best -0.132 / day t -1.10
  (LR8 -0.036). T2 2023-24/09: 148 / -0.033 / -0.069 / t -0.29 (LR8 +0.041).
- **Workbench:** copies allowed (91 < 100 live trades). Already tried: WB1 SPY-against, WB2 stretched-from-open (WB-TOP30-1204), WB3 window end 14:30
  (wb_night_1204): all FAIL. New: **WB4 no Monday entries** — CHECK 51 / -0.218 / -0.336 vs parent -0.116 / -0.198 -> **FAIL** (avg R, w/o best);
  2Y 607 / +0.136 / +0.109 PASS; T3 293 / -0.064 / -0.111 (LR8 -0.002), T2 126 / +0.008 / -0.033 (LR8 +0.081) -> deploy bar FAIL. 4 copies tried, 0 pass.
- **Verdict: RETIRE (agree).** Live it loses steadily and faster since 12-02 (-0.73R per trade), it loses after realistic costs on both clean
  windows, and four tuned copies all failed. **Caveat:** the 2024-26 E1 backtest is positive (+0.135, +0.087 w/o best day) — the live record and that
  backtest disagree; under SRCV1 live wins. Not a rule retirement (91 < 150 trades).

### 2. orb20_a — 20-Minute Opening Range Breakout — moved to the Graveyard by the 12-11 Friday review (FOOTRACE-EXIT), from session 12-14
- **Whole record:** 59 trades, 30 traded / 47 active sessions, -10.0R, avg -0.170, w/o best day -0.273, day t -1.55, w/o top 2 -0.355. Both sides
  (long 35 tr -2.8R, short 24 tr -7.3R).
- **Before 12-02:** 53 tr / 25 sessions, -5.4R, avg -0.101, w/o best -0.209. **From 12-02:** 6 tr / 5 sessions, -4.7R, avg -0.777.
- **By account period:** Primary (old Testing H role) 10-06..10-09: 9 tr, -1.6R. On Deck / Testing G (`testing`) 10-12..12-11: 50 tr, -8.4R (avg -0.168,
  day t -1.72). Graveyard: none yet (starts 12-14).

| Date | Trades | R | Cum |
|---|---|---|---|
| 11-17 | 1 | -1.26 | -1.26 |
| 11-18 | 3 | -0.70 | -1.95 |
| 11-23 | 2 | -1.13 | -3.08 |
| 11-27 | 2 | -0.24 | -3.33 |
| 12-01 | 2 | +0.18 | -3.15 |
| 12-03 | 1 | +0.81 | -2.34 |
| 12-08 | 1 | -1.08 | -3.42 |
| 12-09 | 1 | -1.02 | -4.44 |
| 12-10 | 1 | -1.06 | -5.50 |
| 12-11 | 2 | -2.31 | -7.81 |
| **Last 10** | **16** | **-7.81** | |

- **Rules.** RETIRE-R3: 30 traded sessions PASS; 59 trades >= 150 **FAIL**; w/o best -0.273 PASS; last 10 -7.8R PASS -> **not met**. FOOTRACE-EXIT: **met**
  (47 active days, 59 trades, 3.7 signals/day, avg -0.170, w/o best -0.273, day t -1.55 <= -1.5) — that is why it went to the Graveyard. GY archive:
  (1) 0 Graveyard trades / sessions FAIL; (2) n/a FAIL; (3) 59 whole trades FAIL, w/o best -0.273 PASS; (4) last 10 PASS -> **not met**. Compass: no.
- **Diagnosis:** first-bar breakouts 09:50-09:59 41 tr -13.0R (avg -0.316) vs 10:xx +2.8R; shorts -7.3R; SPY up days -5.5R and flat -4.3R; gap +0.5..+2%
  5 tr -4.8R and gap >= +2% 24 tr -6.1R; ATR 4-7% 16 tr -6.3R; stops 24 tr -27.2R. Worst 3 days = 27% of losses; w/o worst day -0.122.
- **Parent backtests:** production-engine replay (mcf.backtest.engine + simulate(), parity 2,919/2,919; research/workbench/orb20_a/RESULTS.md, 11-16):
  2-year 2024-10..2026-10-05: 2,710 / -0.031 / w/o best -0.034 / worst day -8.7; replay of live sessions 10-06..11-10: 209 / +0.072 / -0.019.
  **T3 / T2 not run:** built-in strategy, the E1 / round-5 engines score lab modules only and no new one-off simulator is written (ENG1-A).
- **Workbench:** copies allowed (59 < 100) but **no new copy**: its upgraded copy **orb20_a-WB3** (top 10 by rvol + price >= $20; 2Y +0.015 / w/o best
  +0.011, passed 11-16) has run live in Testing C since 11-17: 7 trades / 4 traded of 18 active sessions, -2.6R (avg -0.367) — too few to judge
  (no verdict before 15 active days AND 30 trades), and the Workbench hold (WB2) says current tunes get time to breathe.
- **Verdict: RETIRE the parent (agree); keep orb20_a-WB3 running as the upgraded copy.** The parent is negative live and on its 2-year backtest; the
  copy is the better-built version and has not had its reps yet. **Caveat:** retiring now skips its Graveyard stint (0 Graveyard trades); WB3's first
  7 live trades are also red, so the copy is not a sure thing either.

### 3. MF4-h40-open-flowsell — Early Sellers, Strong Heat — Graveyard since session 12-07
- **Whole record:** 149 trades, 25 traded / 46 active sessions, -9.5R, avg -0.064, w/o best day -0.131, day t -1.64, w/o top 2 -0.149. Short only.
- **Before 12-02:** 105 tr / 18 sessions, -5.8R, avg -0.055, w/o best -0.157. **From 12-02:** 44 tr / 7 sessions, -3.8R, avg -0.086, w/o best -0.133.
- **By account period:** Primary 10-08..10-19 (24 active days to 11-10; replaced by its -FD twin from 10-20): 21 tr, +0.5R. On Deck 10-09: 1 tr, -0.2R.
  Testing A (`testing2`) 11-11..12-04: 93 tr, -8.2R (avg -0.089, day t -2.27). Graveyard 12-07..12-11: 34 tr, -1.5R (avg -0.045, w/o best -0.104).

| Date | Trades | R | Cum |
|---|---|---|---|
| 11-25 | 13 | -5.27 | -5.27 |
| 11-27 | 2 | -0.72 | -5.99 |
| 12-01 | 1 | -1.10 | -7.09 |
| 12-02 | 5 | -2.80 | -9.89 |
| 12-04 | 5 | +0.58 | -9.31 |
| 12-07 | 9 | -0.43 | -9.75 |
| 12-08 | 3 | -0.52 | -10.27 |
| 12-09 | 10 | +0.07 | -10.20 |
| 12-10 | 3 | +1.68 | -8.52 |
| 12-11 | 9 | -2.33 | -10.86 |
| **Last 10** | **60** | **-10.86** | |

- **Rules.** RETIRE-R3: 25 traded sessions PASS; 149 trades >= 150 **FAIL by one trade**; w/o best -0.131 PASS; last 10 -10.9R PASS -> not met today
  (it meets every other condition; one more trade with the record unchanged would list it at the next Friday review). FOOTRACE-EXIT: **met** (moved
  12-04). GY archive: (1) 34 Graveyard trades FAIL, 5 Graveyard sessions FAIL; (2) GY avg -0.045 > -0.05 **FAIL**, GY w/o best -0.104 PASS;
  (3) 149 FAIL, -0.131 PASS; (4) PASS -> not met (the 12-12 GY review called it "archive-ready" on its negative parent backtests). Compass: no.
- **Diagnosis (reused + extended):** wins on SPY-down days (69 tr +7.1R), loses on up days (49 tr -12.9R) and flat (-3.7R) — a hindsight day type; at the
  10:00 decision point the SPY > +0.3% bucket was positive (53 tr +6.8R) and flat -14.1R, so no real-time gate is obvious. Stocks -11.0R, ETFs +1.5R.
  Stops 40 tr -44.7R vs targets 96 tr +39.4R. Worst 3 days = 23% of losses.
- **Parent backtests (gy_review_1212, E1, scored 12-12):** CHECK 92 / -0.130 / -0.166; 2-year 1,991 / -0.060 / -0.066; T3 629 / -0.123 / -0.135 / t -3.4
  (LR8 -0.046); T2 540 / -0.235 / -0.247 / t -5.0 (LR8 -0.159). Its -FD sibling was retired 11-23.
- **Workbench: copies blocked by C3-WB (owner rule 11-18): losing parent with 149 live trades; owner can override.** Diagnosis only.
- **Verdict: RETIRE (agree).** Negative live, negative on every backtest, and its twin is already retired. **Caveat:** only -0.064R per trade live,
  and its last 5 Graveyard sessions were roughly flat (-1.5R on 34 trades).

### 4. CWT13-vwapstretch-z075-long — Stretched Below VWAP Bounce (far) — Graveyard since session 11-27
- **Whole record:** 98 trades, 21 traded / 44 active sessions, -39.9R, avg -0.407, w/o best day -0.469, day t -0.28, w/o top 2 -0.520.
- **Before 12-02:** 83 tr / 15 sessions, -39.5R, avg -0.476. **From 12-02:** 15 tr / 6 sessions, -0.4R, avg -0.026, w/o best -0.412.
- **By account period:** Testing A (`testing2`) 10-13..11-04: 17 tr, **+6.5R** (avg +0.384, day t +2.15). Testing B (`explore1`) 11-05..11-25: 65 tr,
  -45.0R (avg -0.692; 11-20 alone 25 tr -27.6R, 11-05 23 tr -12.2R — both before the 12-02 -2R latch). Graveyard 11-27..12-11: 16 tr, -1.4R (avg -0.090,
  w/o best -0.470; 7 traded / 11 active sessions).

| Date | Trades | R | Cum |
|---|---|---|---|
| 11-19 | 9 | -3.39 | -3.39 |
| 11-20 | 25 | -27.61 | -31.00 |
| 11-25 | 5 | -1.78 | -32.78 |
| 12-01 | 1 | -1.05 | -33.83 |
| 12-02 | 2 | +1.91 | -31.92 |
| 12-04 | 3 | -1.24 | -33.16 |
| 12-07 | 1 | +0.04 | -33.12 |
| 12-09 | 5 | +3.73 | -29.39 |
| 12-10 | 3 | -3.52 | -32.91 |
| 12-11 | 1 | -1.32 | -34.22 |
| **Last 10** | **55** | **-34.22** | |

- **Rules.** RETIRE-R3: 21 traded sessions PASS; 98 trades >= 150 **FAIL**; w/o best -0.469 PASS; last 10 -34.2R PASS -> **not met**. FOOTRACE-EXIT: day t
  -0.28 > -1.5 **FAIL** (all else pass; it entered the Graveyard 11-25 under GYH V1). GY archive: (1) 16 GY trades FAIL, 7 traded GY sessions FAIL;
  (2) GY avg -0.090 PASS, GY w/o best -0.470 PASS; (3) 98 FAIL, -0.469 PASS; (4) PASS -> **not met**. Compass: no (4.7 trades/session, 0 days >= +10R).
- **Diagnosis:** a falling-knife long — SPY-down days 73 tr -45.9R (avg -0.629) vs flat +3.6R / up +2.4R; 3 worst days (11-20 SPY -3.2%, 11-05 -4.2%,
  12-10 -2.0%) = 65% of all losses; w/o worst day -0.168 (still negative). Entries 13:xx-14:xx 55 tr -36.0R; stocks -33.9R vs ETFs -6.1R; ATR < 2% names
  20 tr -17.5R; stops 53 tr -61.2R vs targets +26.0R.
- **Parent backtests:** E1 CHECK replay (11-19..12-11) 46 / -0.415 / -0.547 / worst day -11.8. E1 2-year: 1,502 / -0.030 / -0.036 / worst day -12.6.
  T3 929 / -0.143 / -0.158 / day t -2.70 (LR8 -0.061). T2 854 / -0.202 / -0.215 / day t -4.84 (LR8 -0.120). Negative everywhere.
- **Workbench:** copies allowed (98 < 100 — two trades under the C3-WB bar). **WB1 window ends 13:30:** CHECK 18 / -0.472 FAIL; 2Y 1,012 / -0.053 FAIL.
  **WB2 skip when SPY is down >= 0.3% from the open:** CHECK 12 / -0.318 / -0.436 vs parent -0.415 (paired t +1.14) PASS; 2Y 905 / -0.027 / -0.036 PASS ->
  **meets the Workbench rule, but is still negative on both** and T3 379 / +0.008 / w/o best -0.020 (LR8 +0.094), **T2 454 / -0.239** / -0.254 / t -5.0
  -> deploy bar **FAIL**. ("Meets parent" alone is never a pass, rule 26.)
- **Verdict: RETIRE (agree).** It loses in every test we have (2Y, both clean windows, live), and the best fix only makes it lose a bit less.
  **Caveat:** 65% of its live losses came from 3 crash days before the -2R latch existed; since 12-02 it is only -0.4R on 15 trades. The
  backtests (T2 t -4.8) say that is luck, not a turn.

## Configurations and copies
- **FIT-screen configurations: 46** (ST4 22 incl. the first pass before the already-tested exclusion, CWT13 24) + parent legs (CHECK, 2Y, T3, T2 for ST4
  and CWT13; MF4 parent legs reused from gy_review_1212; orb20_a reused from 11-16).
- **Copies scored: 3** (ST4-WB4, CWT13-WB1, CWT13-WB2). Workbench-rule passes: 1 (CWT13-WB2). Passing the T3/T2 deploy bar: **0**. Copies blocked by C3-WB: MF4.
  Family read (Remedies rule): window cut 1 (0 pass), market-state SPY gate 1 (rule pass, bar fail), calendar gate 1 (0 pass).
- **Engine notes:** E1 lab universe 1,226 symbols vs ~5,000 live, so CHECK replays differ from live (ST4 57 E1 vs 50 live CHECK trades; CWT13 46 vs 55).
  Engine disk 12-04..12-11 rebuilt from the bars-2026-12 session packs (1,219 of 1,226 symbols). Locked block never read.

Files: PREREG.md (pushed before scoring), prereg.json, screen.json, split.json, results.json (CHECK / 2Y), t_cards_T3.json / t_cards_T2.json (LIVE-L +
LR8), stats.json (live record, periods, last 10, rule checks), diag.json (component tables), code/. Educational only — not financial advice
