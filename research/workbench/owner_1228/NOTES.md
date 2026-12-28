Educational only — not financial advice

# OWNER-1228 — Workbench run on three testing setups + the Graveyard's bottom three (2026-12-28)

Owner request (2026-12-28 13:40 ET): run Panic Flush Reversal (deep, 3x volume), RSI Collapse Dip Buy (all day) and its WB1 copy through
the Workbench for possible improvements, then consider moving them to the Graveyard; and retire the worst three Graveyard setups with
25+ sessions "unless you think there is viability there". **Research only: nothing was changed, moved, archived or retired.**

Sources are labelled on every number: **Live** = journals of every account (run kind paper), closed lots to 2026-12-24 (12-28 was in
progress and is excluded), LR8 R after costs (`mcf.costs.cost_r_lr8`), identical signals once. **Session replay** and **2-year backtest**
= engine E1 (the Workbench lab-frame engine of the weekly Graveyard reviews, unchanged; no new simulator).

## The short version
| Setup | Live record | Workbench | Graveyard move |
|---|---|---|---|
| Panic Flush Reversal (deep, 3x volume) `CWT05-flush-m075-v3-long` | 36 trades, -8.2R, -0.23R per trade | One gate makes it lose less on paper; it still loses in every test. **Nothing worth a copy.** | **Yes.** Every test is negative, including its 2-year backtest. |
| RSI Collapse Dip Buy (all day) `ST7-rsi50dn-long-pm-t1s1-FD` | 91 trades, -12.1R, -0.13R per trade | **None.** The check sample is too small to pass anything; one lead noted (stronger buy pressure). | **Your call, I lean yes.** Not an automatic exit yet (day t -0.96), but it is -16R over its last 18 traded sessions. |
| RSI Collapse Dip Buy — WB1 (skip when SPY up) `...-WB1` | 29 trades, -14.7R, -0.51R per trade | **None.** Same reason. | **Wait one trade or override.** It has 29 trades; the arena's verdict floor is 30. |

Two things need your decision before any move (details in "Flags" at the end): (1) ST7's cousin ST7Q already sits in the Graveyard in the
same twin group, so moving ST7 and WB1 there puts up to three twins in one account; (2) none of the Graveyard's worst three meets the
RETIRE-R3 rule (all have under 150 trades), so retiring them is an override of that rule.

## Part 1 — Live records (all accounts, LR8 R after costs, to 2026-12-24)
| Setup | Trades | Traded sessions (active days) | Total R | Avg R | Avg R w/o best day | Best-day share | Day t | Avg R w/o top 2 days | Last 10 sessions |
|---|---|---|---|---|---|---|---|---|---|
| `CWT05-flush-m075-v3-long` | 36 | 22 (49+) | -8.2R | -0.228 | -0.280 | n/a (total negative; best day +1.0R on 11-10) | -0.87 | -0.318 | -4.1R |
| `ST7-rsi50dn-long-pm-t1s1-FD` | 91 | 36 (49+) | -12.1R | -0.133 | -0.184 | n/a (best day +3.9R on 10-12) | -0.96 | -0.242 | -4.2R |
| `ST7-rsi50dn-long-pm-t1s1-FD-WB1` | 29 | 15 (23+) | -14.7R | -0.506 | -0.605 | n/a (best day +1.1R on 12-15) | -1.35 | -0.670 | -7.7R |

Active days are from docs/live/arena_reps.json, last written 12-18, so the true counts are a few higher. No record is carried by one big
day: all three are negative with and without their best day.

**Where each one traded.** CWT05: Testing A 10-12..11-04 (14 trades, -1.6R), Testing C from 11-05 (22 trades, -6.6R). ST7: Testing 1 /
On Deck 10-12..10-21 and 11-23..11-30 (24 trades, +5.3R), Primary 10-28..11-20 (43 trades, -7.1R), Testing A from 12-02 (24 trades,
-10.2R). WB1: Testing C 11-17..12-01 (11 trades, -7.6R), Testing G from 12-02 (18 trades, -7.0R).

**Rule changes inside these windows (research/ledger.jsonl), so results are not mixed up with rule changes:** 10-20 twin rule and -2R
per-setup limit in Testing; 10-23 per-setup stop switched off in Testing 1 / 2 (ST-A); 10-27 lab setups on the 5-minute clock (GX1);
10-28 Primary size about $4k and per-setup cap 30; 10-29 Primary -2R latch; 11-12 LR1 / LR3 / LR5 / LR7 and generic cap 30 in Testing B-F;
11-17 testing half-size lots (TSZ1); 11-23 burst brake; **12-02 ARENA U2** (every testing account on one rulebook: 1R = 0.125% of equity,
400 slots, -2R per-setup latch, cost filter 0.15R, SHOCK-V) and TOP30 priority; 12-03 latch counts closed + open R. 12-24 was a half day.
Moves: CWT05 Testing A -> Testing C 11-05; ST7 Testing 1 -> Primary 10-28, Primary -> On Deck 11-23, On Deck -> Testing A 12-02; WB1
added in Testing C 11-17, -> Testing G 12-02. ST7 before / after ARENA U2: 67 trades -1.8R (-0.03) / 24 trades -10.2R (-0.43).

**Family context (Live, all negative).** CWT05 siblings: m05-v3 123 trades -21.9R (sent to the Graveyard 11-23), m05-v5 42 trades -0.8R,
m075-v5 13 trades -4.0R. ST7 cousins: ST7Q 42 trades -11.2R and ULT-13 99 trades -11.4R (both in the Graveyard). Since WB1 went live
(11-17) the parent made -17.8R on 43 trades and WB1 -14.7R on 29: the SPY gate skipped 16 parent trades worth -3.8R, so it saved a
little in total, but the trades it kept were worse per trade (-0.51 vs -0.41).

## Part 1 — Workbench (pre-registered in PREREG.md, commit d426ca2a63, before any scoring)
**Rules applied.** All three are losing parents with fewer than 100 live trades, so C3-WB allows **one gate or threshold step per copy**
(not two changes, no exit changes). Fit half chooses, later half checks. **Configurations tried: 86 in the fit screen** (CWT05 24, ST7 30,
WB1 32, each including the parent) **-> 6 copies, each scored once.** The Mechanic's 11-16 round had already tried 47 configurations on
ST7. Locked block 2024-11-01..2025-02-28 never read.

**One honest limit.** It was market hours, so only stored bars were used. They end 12-03. The Session replay therefore checks 11-11..12-03
(CWT05) and 11-19..12-03 (ST7, WB1); sessions 12-04..12-24 were not replayed. For the ST7 family that leaves 4-9 check trades per copy,
below the 10-trade minimum: "no evidence", which cannot be a pass.

| Parent | Copy (one change) | CHECK parent (Session replay) | CHECK copy | 2Y parent (2-year backtest) | 2Y copy | Verdict |
|---|---|---|---|---|---|---|
| `CWT05-...` | WB1: skip when SPY is down 0.3%+ from its open | 19 / -0.149 / -0.268 / -2.3 | 14 / -0.047 / -0.192 / -2.3 | 874 / -0.122 / -0.129 / -24.2 | 692 / -0.135 / -0.143 / -30.5 | FAIL (2-year worse on avg R and worst day) |
| `CWT05-...` | WB2: only when SPY is at or above its open | 19 / -0.149 / -0.268 / -2.3 | 14 / -0.047 / -0.192 / -2.3 | 874 / -0.122 / -0.129 / -24.2 | 526 / -0.071 / -0.081 / -12.0 | **Meets the Workbench rule, still negative on both** |
| `ST7-...-FD` | WB2: 19-bar buy pressure > 0.2 (was > 0) | 18 / -0.031 / -0.159 / -5.8 | 5 / +0.174 / -0.031 / -1.1 | 844 / +0.052 / +0.041 / -21.6 | 304 / +0.123 / +0.106 / -6.4 | No evidence on CHECK (5 trades); 2-year better |
| `ST7-...-FD` | WB3: RSI(14) <= 27 (was <= 30) | 18 / -0.031 / -0.159 / -5.8 | 9 / +0.168 / +0.067 / -0.6 | 844 / +0.052 / +0.041 / -21.6 | 451 / +0.020 / +0.002 / -16.2 | FAIL (9 check trades; 2-year worse) |
| `ST7-...-WB1` | WB1-WB1: buy pressure > 0.2 | 12 / -0.202 / -0.442 / -5.8 | 4 / -0.028 / -0.369 / -1.1 | 565 / +0.126 / +0.110 / -8.5 | 207 / +0.191 / +0.168 / -2.1 | No evidence on CHECK (4 trades); 2-year better |
| `ST7-...-WB1` | WB1-WB2: RSI(14) <= 27 | 12 / -0.202 / -0.442 / -5.8 | 5 / +0.154 / -0.050 / -0.6 | 565 / +0.126 / +0.110 / -8.5 | 306 / +0.116 / +0.092 / -3.3 | No evidence on CHECK (5 trades); 2-year about equal |

Columns: trades / avg R after costs / avg R w/o best day / worst day R. Day-paired difference copy minus parent (R per session, t):
CWT05-WB2 CHECK +0.27 (t 1.0), 2Y +0.23 (t 1.9); ST7-WB2 2Y -0.02 (t -0.2); WB1-WB1 2Y -0.16 (t -1.4) — the buy-pressure gate earns more
per trade but less in total, because it drops about 60% of the trades.

### Verdict per setup
- **Panic Flush Reversal `CWT05-flush-m075-v3-long`: IMPROVEMENT FOUND by the letter of the rule, not a usable one.** "Only when SPY is at
  or above its open" loses less than the parent in both tests (CHECK -0.047 vs -0.149; 2-year -0.071 vs -0.122, worst day -12R vs -24R).
  But it is still negative after costs in both, so it cannot clear the deploy bar ("meets parent" alone is never a pass, rule 26). The
  labelled **Live cross-check** agrees there is nothing there: on the parent's own 36 Live trades the same gate keeps 17 trades at
  -0.230R per trade against the parent's -0.228R (later half 11-11..12-17: 7 trades -0.234 vs 13 trades -0.275). The parent's 2-year
  backtest is negative on 874 trades with a day t of -2.9 (2025 -0.148, 2026 -0.098), matching the -0.154R (t -4.0) "verdict retire" it
  carried when it was admitted as an owner-directed forward test. The mechanism (buy the first up-bar after a volume flush) is not
  paying before costs are covered.
- **RSI Collapse Dip Buy `ST7-rsi50dn-long-pm-t1s1-FD`: NONE.** Neither copy can pass: too few check trades, and the RSI <= 27 step is worse
  on the 2-year. The one lead is **buy pressure > 0.2**: 2-year +0.123 vs +0.052 per trade and a worst day of -6R instead of -22R, the
  same direction on the fit half (+0.318 vs +0.136) and on the 5 check trades. It is a lead, not a result: the 11-16 round's
  "buy pressure > 0.10" failed its replay, and the gain is per trade, not in total R.
- **WB1 copy `ST7-...-WB1`: NONE.** Same picture on top of the SPY gate (2-year +0.191 vs +0.126 with buy pressure > 0.2; 4 check trades).
- **Why the backtest and the live record disagree on ST7.** E1's 2-year backtest is positive for both (ST7 +0.052, day t 0.8; WB1 +0.126,
  day t 1.7; 2026 better than 2025), and the replay of the first live half was positive too. The Live record turned on 11-19 (-8.7R that
  day in Primary) and has not recovered: ST7 +4.0R on its first 50 trades, -16.1R on the 41 since. Live wins when the two disagree.
  E1 is also kinder than live on the same sessions (CWT05 fit half: E1 60 trades +0.10 vs Live 23 trades -0.20), because it trades the
  whole 1,226-symbol lab universe with no quote / spread blocks; parent and copy share that, so the comparison is fair, but the level is
  flattering.

### Graveyard move — which exit conditions each one meets (FOOTRACE-EXIT: all five needed)
| Setup | >= 15 active days | >= 30 trades | Avg R <= 0 | Avg R w/o best day <= 0 | Day t <= -1.5 | Automatic exit? |
|---|---|---|---|---|---|---|
| `CWT05-flush-m075-v3-long` | yes (49+) | yes (36) | yes (-0.228) | yes (-0.280) | **no (-0.87)** | no, 4 of 5 |
| `ST7-rsi50dn-long-pm-t1s1-FD` | yes (49+) | yes (91) | yes (-0.133) | yes (-0.184) | **no (-0.96)** | no, 4 of 5 |
| `ST7-rsi50dn-long-pm-t1s1-FD-WB1` | yes (23+) | **no (29)** | yes (-0.506) | yes (-0.605) | **no (-1.35)** | no, 3 of 5 |

None is rare or day-gated (CWT05 about 1.4 signals per active day, ST7 2.8, WB1 2.0), so the rare-setup shield does not apply.

**My recommendation.**
- **CWT05: move it.** It misses only the day-t condition, and that is a small-sample effect (36 trades): the 2-year backtest gives the
  same answer with 874 trades and a day t of -2.9. No tune helps. Its sibling m05-v3 went to the Graveyard on 11-23.
- **ST7: your call; I lean yes.** It is not an automatic exit and its 2-year backtest is mildly positive, so this is a judgement on the
  live trend: negative in Primary (-7.1R) and in Testing A (-10.2R), last 10 sessions -4.2R, every cousin negative. In the Graveyard it
  keeps trading and keeps its record, so nothing is lost if it turns. It is at 91 live trades: from 100 the Workbench is closed to it.
- **WB1: wait for trade 30, or override.** It is the worst of the three per trade and the SPY gate has not earned its keep live, but it is
  one trade under the arena's 30-trade verdict floor (early-kill verdicts are on the guardrail list). It will normally get there within
  a session or two.

## Part 2 — Graveyard bottom three (enabled setups with 25+ traded sessions of Live record)
79 setups are enabled in the Graveyard (config/account_graveyard.yaml, trunk 3105099644); 10 have 25 or more traded sessions on their
whole Live record (all accounts, identical signals once). None has 25 sessions inside the Graveyard alone, so the whole record is the
only way to read "25+ sessions". Ranked by total R after costs, worst first:

| # | Setup | Sessions | Trades | Total R | Avg R | Avg R w/o best day | Best-day share | Day t | Avg R w/o top 2 | Last 10 sessions | In the Graveyard alone |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **Early Sellers Above VWAP** `MF1-945-flowsell-vwapup` | 34 | 112 | **-49.2R** | -0.439 | -0.554 | n/a | -0.46 | -0.612 | -40.9R | 69 trades, -37.8R |
| 2 | **EMA Cross-Down Dip Buy (all day)** `ST4-emadn-long-am-t1s05-FD` | 35 | 106 | **-32.8R** | -0.309 | -0.414 | n/a | -1.86 | -0.476 | -22.9R | 58 trades, -17.5R |
| 3 | **Index Last-Half-Hour Momentum** `intraday_momentum` | 43 | 89 | **-24.5R** | -0.276 | -0.297 | n/a | -2.02 | -0.312 | +0.4R | 15 trades, -0.2R |
| 4 | `RW3-gapdn-rsi5pop-flowsell-short-FD-WB4` | 27 | 178 | -20.8R | -0.117 | -0.138 | n/a | -2.29 | -0.162 | -11.4R | 43 trades, -6.6R |
| 5 | `NM-HL-T75-pm-long` | 30 | 107 | -14.7R | -0.137 | -0.174 | n/a | -0.77 | -0.218 | -10.1R | 1 trade, -1.2R |
| 6 | `orb20_a` | 37 | 68 | -10.8R | -0.159 | -0.247 | n/a | -1.33 | -0.315 | -5.2R | 9 trades, -0.8R |
| 7 | `GEN-261027-07-RSI14le35-FromOpenge2-AM-BRvwlt0p5-t1s1-short` | 27 | 137 | -7.1R | -0.052 | -0.231 | n/a | -0.26 | -0.291 | +18.0R | 65 trades, +16.4R |
| 8 | `GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long` | 28 | 494 | -4.5R | -0.009 | -0.186 | n/a | -0.50 | -0.236 | +15.5R | 333 trades, +16.9R |
| 9 | `NS5-sma50-flush-oversold-long` | 29 | 86 | -3.5R | -0.041 | -0.109 | n/a | +0.20 | -0.143 | +4.0R | 16 trades, +8.0R |
| 10 | `RW6G1-ns2-up3-vwap2sd-short-FD` | 36 | 153 | +1.1R | +0.007 | -0.075 | 982% | +0.33 | -0.121 | +7.6R | 123 trades, +6.8R |

### The worst three, one by one
| Setup | RETIRE-R3 (>= 20 sessions / >= 150 trades / w/o best day <= -0.10 / last 10 <= 0) | Compass exemption | Viability |
|---|---|---|---|
| `MF1-945-flowsell-vwapup` | yes / **no (112)** / yes (-0.554) / yes (-40.9R) -> **not met** | no (3.3 trades per session, one +10R day) | **None I can defend.** |
| `ST4-emadn-long-am-t1s05-FD` | yes / **no (106)** / yes (-0.414) / yes (-22.9R) -> **not met** | no (3.0 per session, no +10R day) | **On paper only.** |
| `intraday_momentum` | yes / **no (89)** / yes (-0.297) / **no (+0.4R)** -> **not met** | no (2.1 per session, no +10R day) | **None, but harmless.** |

- **Early Sellers Above VWAP (MF1): retire, no viability.** It lost in Primary (25 trades, -6.9R), in Testing (-6.7R) and hardest in the
  Graveyard (69 trades, -37.8R); the last six sessions alone are -50R. Its good spell (+10.1R on 12-07, +5.7R on 11-24) is two days, not
  a cluster. Already on the Workbench (GY-REVIEW 1205): the 2-year backtest was flat (+0.023, w/o best day +0.005 on 616 trades), the
  clean windows were clearly negative (T3 -0.348, T2 -0.209) and the one copy that met the rule (no Friday entries) failed the same bar.
  The only thread: entries in the 09:50s lose far less than the 10:00s (42 trades -2.1R vs 70 trades -47.0R), but that slice is still
  negative, so it is not a tune worth a seat.
- **EMA Cross-Down Dip Buy (ST4): the one with a paper case — I would archive rather than retire.** Live is plainly bad: negative in all
  three accounts it ran in (-9.0R, -6.3R, -17.5R), 34% green sessions, 8 of its last 10 sessions red. But its 2-year backtest is the
  best of the three by a distance (E1, WB-TOP30-1204: 762 trades, +0.135, w/o best day +0.087), and both gates tried on it passed the
  2-year and failed only on the later live sessions. That is a real backtest-versus-live disagreement, and live wins it. Retirement is
  terminal; an archive takes it out of play just the same and leaves it re-testable.
- **Index Last-Half-Hour Momentum (intraday_momentum): no edge visible, costs you almost nothing.** The -24.5R was made in Testing
  (55 trades, -22.8R, four index ETFs a day). In the Graveyard it has taken one IWM trade a day and is flat (15 trades, -0.2R), which is
  where the positive last-10 (+0.4R) comes from: ten trades of noise, not a streak. Win rate 27%, day t -2.0 over 43 sessions; costs are
  about a quarter of the loss (-18.8R before costs). It is a built-in strategy, so the Workbench engine cannot tune it. Fine to retire.

## Flags for the owner (nothing here was acted on)
1. **RETIRE-R3 is not met by any of the worst three** — each has fewer than 150 trades, and intraday_momentum's last 10 sessions are
   slightly positive. Retiring them is an override of that rule (owner 2026-11-20). The setup on this list that does meet it is #4,
   RW3-gapdn-rsi5pop-flowsell-short-FD-WB4, already proposed for the Friday review.
2. **The Graveyard review procedure (owner GY-REVIEW 2026-12-04) would hold two of them:** it archives only when the parent's 2-year
   backtest is also negative (ST4's is +0.135, MF1's +0.023), and it never archives a setup with fewer than 20 Graveyard trades
   (intraday_momentum has 15).
3. **Twins.** ST7, WB1 and ST7Q (already in the Graveyard) share twin group ST7-T1: only one of them may hold a symbol, and the first in
   line takes the shared signals. Moving ST7 and WB1 into the Graveyard together means one of them trades only the other's leftovers. A
   choice is needed: move one, or decide the order.
4. **WB1 is one trade short** of the 30-trade verdict floor (guardrail: early-kill verdicts).
5. **Timing.** Setup moves, archives and retirements are after-hours changes, and retirements belong to the Friday-after-close review.
6. **Still owed if you want the ST7 lead finished:** extend the engine's bars to 12-24 after the close (the Saturday Graveyard review does
   this anyway) and re-score the buy-pressure copy on a full check half. ST7 must still be under 100 live trades for a copy to be allowed.
7. **Not run here:** the clean-window deploy bar (T3 / T2) and the paired shadow A/B; neither applies, because no copy reached them.

## Files
PREREG.md (+ .sha256, pushed before scoring), prereg.json, screen.json (all 86 fit configurations), split.json, blocks_live.json,
results.json (both legs, every copy), spy_xcheck.json (CWT05 Live cross-check; two single-symbol SPY requests, the only market-data calls
made), gy_rank.json (all 78 Graveyard setups with trades), code/.

Educational only — not financial advice
