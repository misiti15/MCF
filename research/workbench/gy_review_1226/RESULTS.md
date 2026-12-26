Educational only — not financial advice

# GY-REVIEW 1226 — Workbench results (scored after PREREG.md, commit 2997563118)

**How it was tested (engine labels, ENG1-A).** E1 = the WB-TOP30-1204 lab-frame engine, unchanged (each parent's live module + live Graveyard
YAML block, raw qualifying bars -> first-hit chain -> 1-minute exit walk -> LR8-basis costs + borrow -> the testing book as live since 12-02).
CHECK = E1 replay of the live sessions after the fit half through **2026-12-24** (engine disk extended 12-04..12-24 by a GET-only Alpaca SIP
fetch, see PREREG.md); 2Y = E1 2-year backtest 2024-10-01..2026-10-08, locked block never read. Clean windows (round-5 bench, read-only cache):
T3 = 2021-01-04..2022-12-30, T2 = 2023-01-03..2024-09-13, LIVE-L costs decide (LR8 alongside). Columns: n / avg R / avg R w/o best day / worst
day R (T3/T2: n / avg / w/o best day / day t). Rule-change context: CHECK sessions span 11-20 footrace / stop rounding, 12-02 ARENA U2 (-2R latch,
100 lots), 12-03 halt scale (research/ledger.jsonl); the replay applies the 12-02 book to parent and copy alike. 12-24 was a half day.

**Configurations tried: 76 (FIT screen) + 4 parent-only 2-year runs. Copies: 6. Workbench-rule passes: 3. Passing the T3/T2 deploy bar too: 0.
Nothing deployed; no PR.**

| Parent | role | copy | part changed (one gate step) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | T3 copy (LIVE-L) | T2 copy (LIVE-L) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| `GEN-261019-08-NewHOD-Slope6ge0p03-DayRngVsPrevge1p5-AM-SPYdn-hold-short` | promise | `WB1` | breadth on the trade's side (long: >= 0.5; short: <= 0.5) | 21 / -0.169 / -0.333 / -3.4 | 12 / -0.335 / -0.648 / -3.4 | 608 / +0.076 / +0.042 / -31.8 | 323 / +0.034 / -0.007 / -31.8 | – | – | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |
| `GEN-261019-08-NewHOD-Slope6ge0p03-DayRngVsPrevge1p5-AM-SPYdn-hold-short` | promise | `WB2` | tighten spy_fo < 0 -> -0.1 (0.10) | 21 / -0.169 / -0.333 / -3.4 | 15 / -0.257 / -0.498 / -2.3 | 608 / +0.076 / +0.042 / -31.8 | 409 / +0.061 / +0.009 / -14.2 | – | – | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |
| `ULT-13-st7-sharp-long` | archive | `WB1` | breadth on the trade's side (long: >= 0.5; short: <= 0.5) | 54 / -0.068 / -0.081 / -1.1 | 20 / -0.028 / -0.062 / -0.5 | 2189 / +0.008 / +0.003 / -22.6 | 972 / +0.011 / +0.008 / -4.1 | 269 / -0.105 / -0.113 / t -4.45 (LR8 -0.051) | 160 / -0.049 / -0.061 / t -1.84 (LR8 +0.012) | **PASS (Workbench rule) but FAILS the T3/T2 deploy bar** |
| `ULT-13-st7-sharp-long` | archive | `WB2` | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 54 / -0.068 / -0.081 / -1.1 | 20 / -0.052 / -0.088 / -0.3 | 2189 / +0.008 / +0.003 / -22.6 | 1112 / +0.015 / +0.006 / -4.2 | 265 / -0.070 / -0.077 / t -3.07 (LR8 -0.017) | 173 / -0.091 / -0.098 / t -3.91 (LR8 -0.032) | **PASS (Workbench rule) but FAILS the T3/T2 deploy bar** |
| `GEN-261022-04-RSI2le0-Eff6ge0p83-SMA20dge0p59-OPEN-BRvwlt0p5-t1s1-short` | archive | `WB1` | no Monday entries | 28 / +0.151 / +0.035 / -4.5 | 16 / -0.037 / -0.182 / -4.5 | 700 / +0.083 / -0.041 / -11.3 | 537 / +0.150 / -0.004 / -11.3 | – | – | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |
| `GEN-261022-04-RSI2le0-Eff6ge0p83-SMA20dge0p59-OPEN-BRvwlt0p5-t1s1-short` | archive | `WB2` | tighten sma20_dist_pct >= 0.59 -> 0.649 (10%) | 28 / +0.151 / +0.035 / -4.5 | 25 / +0.221 / +0.146 / -2.2 | 700 / +0.083 / -0.041 / -11.3 | 645 / +0.102 / -0.026 / -11.8 | 215 / +0.100 / -0.057 / t +0.62 (LR8 +0.169) | 120 / -0.262 / -0.291 / t -1.95 (LR8 -0.203) | **PASS (Workbench rule) but FAILS the T3/T2 deploy bar** |

## Parents on every leg (E1; T3/T2 LIVE-L, LR8 in brackets)

| Parent | role | live (all accounts, n / R) | CHECK (E1 replay) | 2Y (E1 backtest) | T3 | T2 |
|---|---|---|---|---|---|---|
| `GEN-261019-08-NewHOD-Slope6ge0p03-DayRngVsPrevge1p5-AM-SPYdn-hold-short` | promise | 41 / -4.5R | 21 / -0.169 / -0.333 / -3.4 | 608 / +0.076 / +0.042 / -31.8 | – | – |
| `ULT-13-st7-sharp-long` | archive | 99 / -11.4R | 54 / -0.068 / -0.081 / -1.1 | 2189 / +0.008 / +0.003 / -22.6 | 740 / -0.056 / -0.074 / t -2.03 (LR8 -0.001) | 374 / -0.083 / -0.088 / t -4.14 (LR8 -0.024) |
| `GEN-261022-04-RSI2le0-Eff6ge0p83-SMA20dge0p59-OPEN-BRvwlt0p5-t1s1-short` | archive | 74 / -34.3R | 28 / +0.151 / +0.035 / -4.5 | 700 / +0.083 / -0.041 / -11.3 | 247 / +0.098 / -0.052 / t +0.62 (LR8 +0.168) | 142 / -0.211 / -0.242 / t -1.80 (LR8 -0.150) |
| `ULT-05-withgap-cont-short` | archive-parent-only | 315 / -30.4R | 113 / -0.023 / -0.033 / -1.5 | 3492 / -0.056 / -0.064 / -49.8 | – | – |
| `L3-gap-slope-lowdist-FD-WB4` | archive-parent-only | 230 / -132.5R | 12 / -0.264 / -0.430 / -2.2 | 1342 / -0.036 / -0.068 / -22.8 | – | – |
| `GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LUNCH-QQQltm0p6-hold-short` | archive-parent-only | 187 / -33.4R | 98 / -0.408 / -0.530 / -22.6 | 852 / -0.013 / -0.119 / -61.5 | – | – |
| `GEN-261029-04-Ret15mge0p54-RVolDayle0p59-VWAPcrossesle1-LUNCH-SPYgt0p25-hold-long` | archive-parent-only | 102 / -41.1R | 89 / -0.344 / -0.388 / -12.4 | 1351 / +0.010 / -0.027 / -34.2 | – | – |

Engine vs live (coverage): E1 CHECK trades vs live CHECK trades — GEN-261019-08 21 vs 22, ULT-13 54 vs 47, GEN-261022-04 28 vs 32 (the E1 lab
universe is 1,226 symbols and its book is the testing book as of 12-02). Parent and copy always share the identical pipeline.

## Read
- **New Promise (copies allowed, 41 live trades): GEN-261019-08 Generated: Morning New-High Short (SPY down)** — Promise only through last 5
  sessions > +3R (9 Graveyard trades, 2 sessions, +3.2R; best day 12-22 +4.0R). Both gates (breadth <= 0.5; SPY < -0.1%) fail on CHECK and 2Y
  (avg R w/o best day). Parent 2Y +0.076 (w/o best day +0.042). Teardown: it makes its money on SPY-down days (12 trades +1.2R) and loses on
  SPY-up days (7 trades -5.2R) and in the 11:00 hour (5 trades -3.8R); exits are only stop (22, -26.5R) or the 15:55 flatten (19, +22.0R).
- **New archive candidates, small parents (diagnosis + 2 copies):**
  ULT-13-st7-sharp-long (RSI Collapse Buy, Down-Tape Guard, 99 live trades) — WB1 *breadth >= 0.5* and WB2 *SPY up from the open* both meet the
  Workbench rule (CHECK -0.028 / -0.052 vs -0.068; 2Y +0.011 / +0.015 vs +0.008) but are negative on T3 and T2 (-0.105 / -0.049 and -0.070 / -0.091).
  Parent 2Y +0.008 (w/o best day +0.003) is positive by a hair -> the step-3 archive condition is not met -> **HOLD** (parent T3 -0.056, T2 -0.083
  LIVE-L are negative). GEN-261022-04 Generated: Open First-Dip Short (extended) (74 live trades) — WB2 *sma20 distance >= 0.649%* meets the rule
  (CHECK +0.221 vs +0.151; 2Y +0.102 vs +0.083) but T3 w/o best day -0.057 and T2 -0.262: fails the deploy bar; WB1 *no Monday* fails CHECK.
  Parent 2Y +0.083 (w/o best day -0.041) -> **HOLD**. Teardown: losses sit on SPY-up / flat days (56 trades -32.9R), stop exits 41 trades -48.2R.
- **New archive candidates under C3-WB (diagnosis + parent 2Y only):** ULT-05-withgap-cont-short 2Y **-0.056** (w/o best -0.064, 3,492 trades),
  L3-gap-slope-lowdist-FD-WB4 2Y **-0.036** (w/o best -0.068), GEN-261027-08 2Y **-0.013** (w/o best -0.119): parent negative, no copy allowed
  -> **archive-ready (owner's yes)**. GEN-261029-04 2Y +0.010 (w/o best -0.027) -> **HOLD**. Teardown: ULT-05 loses on SPY-up days (84 trades -27.9R)
  and in the 11:00 hour (116 trades -23.0R); L3-lowdist-WB4 lost -127.7R on SPY-up days (216 of 230 trades; one -123.9R session); GEN-261027-08
  is fine on SPY-down days (132 trades +13.9R) and loses on flat / up days (55 trades -47.2R); GEN-261029-04 loses in the 11:00 hour (88 trades
  -47.9R) and wins after 12:00 (14 trades +6.8R).
- Families (Remedies rule): one gate step per copy (6 copies): breadth 2 (1 rule pass), SPY 2 (1 rule pass), module-threshold tightening 1 (rule
  pass), weekday 1. 3 rule passes, 0 deploy passes.

Teardown files: diag/<setup>.json (E1 helpers on the live record, all accounts: component tables, 5 worst / 5 best trades with MFE / MAE, per-day
table, best day vs losing days) for the 7 engine parents, and gy_teardown.json (Graveyard-period record only, every Promise / archive setup).
Educational only — not financial advice
