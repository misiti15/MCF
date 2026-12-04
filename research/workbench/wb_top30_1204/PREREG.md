Educational only — not financial advice

# WB-TOP30-1204 — pre-registration (written 2026-12-04 before any CHECK or 2-year scoring)

Owner 2026-12-04: every setup that entered the leaderboard top 30 in the last two weeks goes through the full
Workbench process. 52 parents (46 live in Testing A-H / Gen, 6 in the Graveyard). Rules: research/workbench/RULES.md
(C3-WB reform), MECHANIC.md; previously barred parents (C3-WB rule 1 EXIT100, rule 6 CWT12/CWT14) are run too, per
the owner's instruction, and every copy must still pass the same rule.

## Method (fixed before scoring)
- **Split (C3-WB rule 3).** Per parent: live traded sessions to 2026-12-03 (journals run_id 1, identical signals once);
  FIT = first ceil(D/2) traded sessions, CHECK = every session after the last fit session (through the last session on disk).
- **Engine.** Lab frames (research/history2y build, extended 2026-11-05..12-03 from GET-only Alpaca SIP 1-minute bars with
  the same build: parity on 11-03/11-04 exact except adv20 float rounding), each parent's LIVE module + live YAML block
  (live trunk config), raw qualifying bars -> first-hit / refire chain -> 1-minute exit walk (stop first, target traded
  through by 1c, holdtr trail, time stop, SPY exit, flat 15:55; vectorised walk = solo_1130 walk_ext on 532/532 test
  trades) -> LR8-basis costs + short borrow (bench10 add_r) -> testing book as live since 12-02 (100 lots per setup,
  <= 3 per symbol, stop-cost filter 0.15R, -2R per-setup daily latch, shorts ETB >= 90%, price >= $5).
- **Fit screen.** Every single part of a fixed menu (code/parts.py) on the replay of the FIT sessions only.
  Proven parents (live avg R > 0 and avg R w/o best day > 0): exit / frequency parts only (geom switch among the live
  geometries, r_atr_frac x1.25 / x0.8, trail_r 0.75, time stops, SPY exit, refire). Others: those plus gate parts
  (window -30/-90 min, SPY/QQQ state, gap side, stretch from the open, VWAP side, weekday, price, liquidity, ATR band,
  range so far, each module condition tightened 10% / 20%). Only parts the live LabStrategy / runner take from YAML or
  a module mask (deployable as config).
- **Pick rule.** A part qualifies when FIT n >= max(8, 40% of the parent's FIT n), FIT avg R >= parent + 0.02 and FIT avg R
  w/o best day >= parent's. Ranked by (avg gain + w/o-best gain); top 2 from different part groups = copies 1-2; their
  2-part combination = copy 3 when it beats both singles on FIT. No automatic -FD copies.
- **Scoring legs (after this file is pushed).** CHECK sessions replay and the 2-year backtest 2024-10-01..2026-10-08
  (before the live era), locked block 2024-11-01..2025-02-28 never read. PASS = copy avg R meets or exceeds the parent's
  (within 0.01R or >= 95%) on BOTH legs, and not worse on avg R w/o best day or worst day by more than 0.02R / 10%; fewer
  than 10 check trades = no evidence = FAIL.

**Configurations tried in the fit screen: 1384** (single parts + tested combinations, parents included) over 52 parents. **Copies pre-registered: 116** on 49 parents.

## Copies

| Parent (account) | proven | fit sessions | parent FIT n / avg / w/o best | copy | parts | FIT n / avg / w/o best |
|---|---|---|---|---|---|---|
| `GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short` (gen) | yes | 13 | 7 / 0.2748 / -0.1805 | none | no part met the pick rule on FIT | - |
| `GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short` (testingf) | yes | 7 | 55 / 0.2162 / -0.0049 | `WB4` | exit geometry holdtr -> hold (1R stop, no target) | 52 / 0.478 / 0.0766 |
| 〃 | | |  | `WB5` | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 63 / 0.2547 / 0.0371 |
| 〃 | | |  | `WB6` | exit geometry holdtr -> hold (1R stop, no target) + refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 58 / 0.5654 / 0.1886 |
| `GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short` (gen) | no | 14 | 12 / 1.6899 / -0.3369 | `WB1` | tighten qqq_fo < -0.6 -> -0.7 (0.10) | 9 / 2.6154 / 1.9127 |
| 〃 | | |  | `WB2` | window ends 30 min earlier (1130) | 9 / 2.6133 / 0.4181 |
| 〃 | | |  | `WB3` | tighten qqq_fo < -0.6 -> -0.7 (0.10) + window ends 30 min earlier (1130) | 8 / 3.0745 / 1.9127 |
| `GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long` (testing) | no | 19 | 99 / -0.137 / -0.2668 | `WB1` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 91 / -0.0644 / -0.0987 |
| 〃 | | |  | `WB2` | SPY exit: out when SPY moves 0.3% against the lot | 92 / -0.0598 / -0.1539 |
| 〃 | | |  | `WB3` | no-progress exit: out at entry + 30 min unless it has reached +0.5R + SPY exit: out when SPY moves 0.3% against the lot | 91 / -0.0294 / -0.0641 |
| `GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short` (gen) | no | 9 | 117 / -0.4554 / -0.5658 | `WB1` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 117 / -0.1727 / -0.2596 |
| 〃 | | |  | `WB2` | tighten bb_pctb12 >= 0.81 -> 0.891 (10%) | 70 / -0.0949 / -0.5246 |
| 〃 | | |  | `WB3` | no-progress exit: out at entry + 30 min unless it has reached +0.5R + tighten bb_pctb12 >= 0.81 -> 0.891 (10%) | 70 / 0.2305 / -0.0848 |
| `L3-gap-slope-fromopen-FD` (primary) | no | 19 | 281 / 0.0662 / 0.0161 | `WB5` | day range so far <= 1.2 daily ATR | 135 / 0.2312 / 0.1868 |
| 〃 | | |  | `WB6` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 246 / 0.0938 / 0.042 |
| 〃 | | |  | `WB7` | day range so far <= 1.2 daily ATR + SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 125 / 0.2682 / 0.241 |
| `GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long` (gen) | yes | 13 | 258 / 0.6068 / 0.1621 | `WB1` | exit geometry holdtr -> hold (1R stop, no target) | 208 / 0.7479 / 0.2172 |
| 〃 | | |  | `WB2` | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 245 / 0.7269 / 0.1886 |
| `CWT09-gapdn-vwaploss-g10-short` (testing) | yes | 22 | 63 / 0.1072 / 0.0234 | `WB5` | SPY exit: out when SPY moves 0.3% against the lot | 63 / 0.1728 / 0.0967 |
| 〃 | | |  | `WB6` | add a 1R trail once +1R (trail_r 1, trail_after_r 1) | 63 / 0.1399 / 0.0385 |
| 〃 | | |  | `WB7` | SPY exit: out when SPY moves 0.3% against the lot + add a 1R trail once +1R (trail_r 1, trail_after_r 1) | 63 / 0.2169 / 0.1283 |
| `NM-RWN3-ns3-spyup-early-short` (explore1) | yes | 15 | 35 / -0.0209 / -0.3327 | `WB1` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 35 / 0.22 / 0.1679 |
| 〃 | | |  | `WB2` | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 35 / 0.0591 / -0.0589 |
| `NM-RWR4-ns2-up3-qqqup-slopedn-short` (testinge) | yes | 20 | 48 / 0.1949 / -0.2386 | `WB1` | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 48 / 0.4289 / -0.0353 |
| 〃 | | |  | `WB2` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 50 / 0.2881 / -0.0293 |
| 〃 | | |  | `WB3` | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) + R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 50 / 0.4496 / 0.2411 |
| `RW3-gapdn-rsi5pop-flowsell-short-FD` (primary) | no | 20 | 217 / 0.1742 / 0.1356 | `WB5` | window ends 90 min earlier (1330) | 182 / 0.2435 / 0.211 |
| 〃 | | |  | `WB6` | liquidity floor (min_adv) -> 190M | 127 / 0.255 / 0.1806 |
| 〃 | | |  | `WB7` | window ends 90 min earlier (1330) + liquidity floor (min_adv) -> 190M | 110 / 0.3098 / 0.2336 |
| `GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short` (testing2) | yes | 10 | 153 / -0.1385 / -0.1408 | `WB1` | time stop: out at entry + 60 min | 183 / 0.0255 / -0.033 |
| 〃 | | |  | `WB2` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 153 / -0.0376 / -0.039 |
| 〃 | | |  | `WB3` | time stop: out at entry + 60 min + R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 186 / 0.0455 / -0.045 |
| `NM-RWN5-ns3-mon-weakrs-short-WB3` (testing) | no | 1 | 30 / 0.3432 / None | `WB1` | window starts 30 min later (1035) | 12 / 0.4587 / None |
| 〃 | | |  | `WB2` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 42 / 0.3862 / None |
| `NM-RWN4-ns2-spyup05-notfri-short` (testingd) | no | 14 | 58 / 0.1933 / -0.5559 | `WB1` | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 58 / 0.4545 / -0.3339 |
| 〃 | | |  | `WB2` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 63 / 0.358 / -0.2861 |
| 〃 | | |  | `WB3` | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) + stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 61 / 0.7944 / -0.1988 |
| `GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long` (gen) | no | 19 | 31 / -0.1232 / -0.1734 | `WB1` | entry on the far side of VWAP (short above VWAP; long below) | 24 / 0.1279 / -0.0347 |
| 〃 | | |  | `WB2` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 54 / -0.0352 / -0.0431 |
| `GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short` (testing) | yes | 13 | 232 / 0.0123 / -0.1214 | `WB1` | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 242 / 0.0749 / -0.0268 |
| `GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long` (primary) | no | 6 | 20 / 0.1183 / -0.2064 | `WB1` | daily ATR <= 4% of price (skip the wildest names) | 27 / 0.3775 / 1.5589 |
| 〃 | | |  | `WB2` | day range so far <= 1.2 daily ATR | 15 / 0.5458 / 0.2276 |
| `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD` (primary) | no | 20 | 180 / 0.193 / 0.134 | `WB5` | QQQ from open on the trade's side | 105 / 0.3424 / 0.2802 |
| 〃 | | |  | `WB6` | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 103 / 0.3232 / 0.2521 |
| `GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long` (gen) | no | 1 | 21 / -0.2417 / None | `WB1` | daily ATR <= 4% of price (skip the wildest names) | 28 / 0.4283 / None |
| 〃 | | |  | `WB2` | gap against the trade (short: gap up; long: gap down) | 29 / 0.2699 / None |
| 〃 | | |  | `WB3` | daily ATR <= 4% of price (skip the wildest names) + gap against the trade (short: gap up; long: gap down) | 25 / 0.5184 / None |
| `CWT14-failbrk-orl-p10-long-WB5` (testingd) | yes | 7 | 165 / 0.1006 / 0.0575 | none | no part met the pick rule on FIT | - |
| `NM-MF3-qqqdn-gapdn-FD` (testing2) | no | 18 | 104 / 0.0455 / -0.0993 | `WB1` | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 58 / 0.2346 / 0.0648 |
| 〃 | | |  | `WB2` | window ends 90 min earlier (1330) | 81 / 0.1175 / -0.0227 |
| `GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRoplt0p5-t1s1-short` (testingf) | no | 19 | 113 / -0.0029 / -0.1014 | `WB1` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 57 / 0.1573 / -0.0172 |
| 〃 | | |  | `WB2` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 58 / 0.1074 / 0.0269 |
| `GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short` (primary) | yes | 12 | 66 / 0.0503 / 0.028 | `WB1` | exit geometry t05s1 -> t05s05 (0.5R target / 0.5R stop) | 45 / 0.1394 / 0.154 |
| `GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long` (testinge) | yes | 14 | 21 / 0.1633 / 0.0001 | `WB1` | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 19 / 0.2865 / 0.1695 |
| `GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-BRvwgt0p7-holdtr-short` (testinge) | yes | 11 | 27 / 0.0382 / -0.0026 | `WB5` | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 29 / 0.1832 / 0.3646 |
| 〃 | | |  | `WB6` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 31 / 0.1268 / 0.2663 |
| `GEN-261028-04-ORBfailUp-RSI14le22-Gaplem1p2-LATE-BRvwgt0p5-holdtr-long` (testing2) | no | 13 | 28 / -0.3922 / -0.4293 | `WB1` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 31 / -0.1315 / -0.2151 |
| 〃 | | |  | `WB2` | tighten rsi <= 22 -> 17.6 (20%) | 27 / -0.1596 / -0.2816 |
| 〃 | | |  | `WB3` | no-progress exit: out at entry + 30 min unless it has reached +0.5R + tighten rsi <= 22 -> 17.6 (20%) | 27 / 0.0387 / -0.063 |
| `ST3-rsi5up-short-pm-t1s1-FD` (primary) | no | 17 | 38 / -0.1758 / -0.2582 | `WB1` | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 38 / 0.0334 / -0.0394 |
| 〃 | | |  | `WB2` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 38 / -0.0502 / -0.1003 |
| `GEN-261125-10-ORBfailUp-VWAPatrge0p25-PM-QQQgt0p3-holdtr-long` (gen) | no | 2 | 8 / 0.0555 / -0.0358 | `WB1` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 8 / 0.1281 / 0.0383 |
| 〃 | | |  | `WB2` | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 8 / 0.089 / 0.0052 |
| 〃 | | |  | `WB3` | no-progress exit: out at entry + 30 min unless it has reached +0.5R + R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 8 / 0.2171 / 0.0392 |
| `GEN-261027-04-VWAPatrge0-Gaplem2-FromOpenlem2-PM-SPYdn-t1s1-short` (livelab) | no | 12 | 66 / -0.3069 / -0.33 | `WB1` | tighten vwap_atr > 0 -> 0.1 (10%) | 30 / -0.0955 / -0.1716 |
| 〃 | | |  | `WB2` | time stop: out at entry + 60 min | 67 / -0.1382 / -0.1773 |
| 〃 | | |  | `WB3` | tighten vwap_atr > 0 -> 0.1 (10%) + time stop: out at entry + 60 min | 27 / -0.0583 / -0.1405 |
| `ULT-05-withgap-cont-short` (testinge) | no | 6 | 153 / -0.0832 / -0.203 | `WB1` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 78 / 0.123 / -0.0189 |
| 〃 | | |  | `WB2` | time stop 45 -> 30 min | 112 / 0.0838 / -0.0474 |
| 〃 | | |  | `WB3` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) + time stop 45 -> 30 min | 78 / 0.1345 / -0.0157 |
| `NM-ETF-late-dip-di-long` (primary) | no | 19 | 25 / 0.2835 / 0.2443 | `WB5` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 14 / 0.4283 / 0.404 |
| 〃 | | |  | `WB6` | liquidity floor (min_adv) -> 190M | 18 / 0.3472 / 0.3191 |
| `GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long` (testinge) | no | 17 | 86 / 0.1046 / 0.0683 | `WB6` | exit geometry t05s1 -> t1s1 (1R target / 1R stop) | 84 / 0.2061 / 0.1802 |
| 〃 | | |  | `WB7` | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 41 / 0.1933 / 0.1518 |
| 〃 | | |  | `WB8` | exit geometry t05s1 -> t1s1 (1R target / 1R stop) + not stretched from the open (|from open| < 0.5 ATR on the entry side) | 41 / 0.3131 / 0.2649 |
| `GEN-261026-08-RSIslopege19-Ret5mge0p063-DayRngVsPrevge1p2-OPEN-SPYup-holdtr-short` (testing) | no | 11 | 34 / -0.2446 / -0.4114 | `WB1` | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 29 / 0.0764 / -0.0762 |
| 〃 | | |  | `WB2` | day range so far <= 1.2 daily ATR | 24 / -0.0748 / -0.2239 |
| `RW3-gapdn-rsi5pop-flowsell-short-FD-WB4` (livelab) | no | 6 | 46 / 0.1239 / -0.0107 | `WB1` | window starts 90 min later (1200) | 26 / 0.4045 / 0.2423 |
| 〃 | | |  | `WB2` | entry on the trade side of VWAP (short below VWAP; long above) | 26 / 0.2619 / 0.171 |
| `ST5-pdbrkup-short-mid-t05s1-FD` (livelab) | no | 22 | 15 / -0.2941 / -0.408 | `WB1` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 15 / -0.1472 / -0.2189 |
| 〃 | | |  | `WB2` | refire off (first qualifying bar per symbol-day) | 13 / -0.2386 / -0.3632 |
| 〃 | | |  | `WB3` | no-progress exit: out at entry + 30 min unless it has reached +0.5R + refire off (first qualifying bar per symbol-day) | 13 / -0.1455 / -0.1963 |
| `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4` (testingd) | no | 4 | 23 / 0.3022 / 0.1152 | `WB1` | entry on the trade side of VWAP (short below VWAP; long above) | 13 / 0.5731 / 0.4706 |
| 〃 | | |  | `WB2` | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 14 / 0.5384 / 0.3163 |
| `ULT-05-withgap-cont-long` (primary) | no | 5 | 548 / 0.0432 / 0.0114 | none | no part met the pick rule on FIT | - |
| `GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short` (testingf) | no | 9 | 70 / 0.065 / -0.2292 | `WB1` | gap against the trade (short: gap up; long: gap down) | 36 / 0.3571 / -0.1853 |
| 〃 | | |  | `WB2` | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 70 / 0.1082 / -0.0112 |
| `L3-gap-slope-rsi5hi-FD-WB4` (explore1) | no | 6 | 47 / 0.0635 / -0.5244 | `WB1` | window ends 30 min earlier (1430) | 46 / 0.0874 / -0.4778 |
| `CWT05-flush-m05-v5-long` (primary) | no | 24 | 55 / 0.0824 / 0.0508 | `WB1` | gap against the trade (short: gap up; long: gap down) | 28 / 0.2596 / 0.2222 |
| 〃 | | |  | `WB2` | QQQ from open on the trade's side | 30 / 0.1678 / 0.1191 |
| `RW7-gapdn-bounce-early-short-FD` (testingf) | no | 19 | 716 / 0.0498 / 0.0221 | `WB4` | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 376 / 0.2549 / 0.1342 |
| 〃 | | |  | `WB5` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 365 / 0.1346 / 0.1071 |
| `CWT09-gapdn-bounce-g10-lowerhalf-short` (testing2) | no | 15 | 22 / 0.4414 / 0.0021 | `WB1` | QQQ from open on the trade's side | 16 / 1.0627 / 0.6662 |
| 〃 | | |  | `WB2` | no Monday entries | 17 / 0.9342 / 0.5173 |
| `ST6-volspikeup-short-mid-t1s1-FD` (livelab) | no | 23 | 46 / -0.1111 / -0.1864 | `WB1` | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 22 / -0.0207 / -0.1748 |
| 〃 | | |  | `WB2` | window starts 30 min later (1020) | 44 / -0.0693 / -0.1419 |
| 〃 | | |  | `WB3` | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) + window starts 30 min later (1020) | 20 / 0.0804 / -0.0524 |
| `NS1-rsidip-rsi5pop-long` (testing) | no | 21 | 34 / -0.0546 / -0.1252 | `WB1` | entry on the trade side of VWAP (short below VWAP; long above) | 27 / 0.0351 / -0.0201 |
| 〃 | | |  | `WB2` | daily ATR <= 4% of price (skip the wildest names) | 17 / 0.0429 / -0.0501 |
| `CWT12-flag-s1-long` (livelab) | no | 19 | 78 / 0.0144 / -0.0233 | `WB1` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 31 / 0.1066 / 0.0201 |
| 〃 | | |  | `WB2` | gap against the trade (short: gap up; long: gap down) | 35 / 0.0891 / 0.0262 |
| `RW7-gapdn-bounce-early-short-FD-WB3` (testinge) | no | 6 | 138 / -0.1318 / -0.3362 | `WB1` | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 72 / 0.2282 / -0.0224 |
| 〃 | | |  | `WB2` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 175 / 0.0596 / -0.0634 |
| `L3-gap-slope-lowdist-FD` (graveyard) | no | 18 | 90 / 0.1752 / 0.1363 | `WB5` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 48 / 0.2749 / 0.221 |
| 〃 | | |  | `WB6` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 64 / 0.2585 / 0.215 |
| 〃 | | |  | `WB7` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) + SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 43 / 0.3189 / 0.3456 |
| `L3-gap-slope-rsi5hi-FD` (graveyard) | no | 18 | 207 / -0.1159 / -0.1438 | `WB6` | exit geometry t05s1 -> t05s05 (0.5R target / 0.5R stop) | 98 / 0.2732 / -0.0858 |
| 〃 | | |  | `WB7` | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 153 / 0.0778 / -0.0367 |
| 〃 | | |  | `WB8` | exit geometry t05s1 -> t05s05 (0.5R target / 0.5R stop) + R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 128 / 0.2837 / 0.0701 |
| `GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LUNCH-QQQltm0p6-hold-short` (graveyard) | no | 13 | 96 / 0.3964 / 0.0328 | `WB1` | entry on the far side of VWAP (short above VWAP; long below) | 61 / 0.6592 / 0.4225 |
| 〃 | | |  | `WB2` | no Friday entries | 63 / 0.6381 / 0.1406 |
| `GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long` (graveyard) | no | 13 | 37 / 0.2852 / -0.5681 | `WB1` | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 37 / 0.6669 / -0.5681 |
| 〃 | | |  | `WB2` | window starts 30 min later (1430) | 27 / 0.3857 / -0.3627 |
| 〃 | | |  | `WB3` | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) + window starts 30 min later (1430) | 27 / 0.8689 / -0.3627 |
| `GEN-261028-07-Z12ge1p6-Eff6le0p034-MID-SPYltm0p25-hold-short` (graveyard) | no | 13 | 13 / 0.15 / -0.1667 | `WB1` | no Friday entries | 8 / 0.7301 / 0.343 |
| 〃 | | |  | `WB2` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 14 / 0.3149 / 0.0675 |
| 〃 | | |  | `WB3` | no Friday entries + R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 9 / 0.9116 / 0.5841 |
| `GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long` (graveyard) | no | 18 | 111 / 0.1627 / 0.0341 | `WB1` | tighten breadth_open < 0.5 -> 0.4 (0.10) | 68 / 0.2973 / 0.108 |
| 〃 | | |  | `WB2` | day range so far <= 1.2 daily ATR | 72 / 0.272 / 0.1046 |

Files: each copy's module + config stub under research/workbench/<parent>/ (modules/<id>.py, <id>.yaml), lineage in
variants.jsonl (both parts recorded). Screen detail: screen.json; copies: prereg.json; code: code/.

Educational only — not financial advice
