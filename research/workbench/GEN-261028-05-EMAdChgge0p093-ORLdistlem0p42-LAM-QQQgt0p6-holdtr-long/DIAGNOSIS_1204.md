Educational only — not financial advice

# GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing H (primary)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 34, 'avg': 0.206, 'wo': -0.095, 'worst': -5.42, 'total': 7.0}; FIT (sessions 2026-11-04..2026-11-11, 3 traded) {'n': 17, 'avg': 0.376, 'wo': -0.34, 'worst': -2.34, 'total': 6.4}; CHECK {'n': 17, 'avg': 0.035, 'wo': -0.201, 'worst': -5.42, 'total': 0.6}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [13, 0.974, 12.663], stop [21, -0.27, -5.668]; hour: 10 [13, -0.043, -0.558], 11 [16, 0.452, 7.228], 12 [5, 0.065, 0.325]; spy_day: up [34, 0.206, 6.995]; dow: Mon [3, -0.782, -2.345], Thu [13, -0.185, -2.409], Tue [4, 0.752, 3.007], Wed [14, 0.624, 8.742]; nth_entry_symday: 1st [34, 0.206, 6.995]

**FIT** — exit_reason: flatten [7, 0.66, 4.62], stop [10, 0.178, 1.777]; hour: 10 [8, -0.381, -3.049], 11 [7, 1.18, 8.262], 12 [2, 0.592, 1.184]; spy_day: up [17, 0.376, 6.398]; dow: Mon [3, -0.782, -2.345], Wed [14, 0.624, 8.742]; nth_entry_symday: 1st [17, 0.376, 6.398]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-04 | COF | long | 10:40 | 202.34 | 201.08 | None | 10:52 | 200.67 | stop | -1.41 | 0.48 | -1.41 | 11.0 | fit |
| worst | 2026-11-09 | AVS | long | 10:55 | 8.82 | 8.71 | None | 15:17 | 8.71 | stop | -1.2 | 0.73 | -1.0 | 262.0 | fit |
| worst | 2026-11-04 | SUNB | long | 10:46 | 78.93 | 78.45 | None | 11:08 | 78.42 | stop | -1.15 | 1.4 | -1.25 | 22.0 | fit |
| worst | 2026-11-09 | MUZ | long | 10:51 | 11.25 | 11.0 | None | 11:02 | 10.98 | stop | -1.14 | None | None | 11.0 | fit |
| worst | 2026-12-01 | PCVX | long | 10:46 | 50.12 | 49.34 | None | 11:09 | 49.26 | stop | -1.14 | 0.83 | -1.11 | 23.0 | check |
| best | 2026-11-11 | CLX | long | 11:03 | 102.68 | 101.51 | None | 15:45 | 108.4 | stop | 4.83 | 6.07 | -0.16 | 282.0 | fit |
| best | 2026-11-04 | NRIX | long | 10:31 | 15.11 | 14.71 | None | 14:25 | 16.28 | stop | 2.87 | None | None | 234.0 | fit |
| best | 2026-12-03 | RNR | long | 10:56 | 321.29 | 319.4 | None | 15:56 | 326.43 | flatten | 2.68 | 3.18 | -0.25 | 300.0 | check |
| best | 2026-11-11 | BIRK | long | 11:01 | 35.68 | 35.26 | None | 15:56 | 36.59 | flatten | 2.11 | None | None | 295.0 | fit |
| best | 2026-12-03 | ACGL | long | 10:50 | 103.19 | 102.56 | None | 15:56 | 104.29 | flatten | 1.71 | 1.97 | -0.4 | 306.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 3 of 5 FIT losers (worst 5) were +0.5R first, 1 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 10:00 (8 trades, -3.05R) -> window parts.
- Market state: FIT by SPY day up [17, 0.376, 6.398] -> SPY / QQQ gate parts.
- Exits: flatten [7, 0.66, 4.62], stop [10, 0.178, 1.777].
- Refire / stacking: 1st [17, 0.376, 6.398].

## FIT screen (replay of the FIT sessions, 6 sessions; 35 configurations)

Parent FIT replay: n 20, avg +0.118, w/o best -0.206, worst day -6.500.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 27 | +0.378 | +1.559 | +0.310 | yes |
| G-range-lo | day range so far <= 1.2 daily ATR | 15 | +0.546 | +0.228 | -0.770 | yes |
| G-gapdir-against | gap against the trade (short: gap up; long: gap down) | 15 | +0.283 | -0.070 | -5.440 | yes |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 20 | +0.202 | -0.087 | -4.830 | yes |
| G-win-late | window starts 30 min later (1100) | 44 | +0.096 | +0.016 | +0.250 |  |
| G-px20 | price >= $20 | 19 | +0.183 | -0.136 | -5.390 | yes |
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 38 | +0.136 | -0.204 | -1.130 |  |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 20 | +0.118 | -0.206 | -6.500 |  |
| G-qqq-with | QQQ from open on the trade's side | 20 | +0.118 | -0.206 | -6.500 |  |
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 20 | +0.118 | -0.206 | -6.500 |  |
(top 10 of 33 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long-WB1` | daily ATR <= 4% of price (skip the wildest names) | 19 / +0.642 / +0.120 / -2.600 | 16 / +0.840 / +0.416 / -1.530 | 754 / +0.113 / +0.056 / -16.250 | 494 / +0.032 / -0.007 / -15.210 | 0.4096 (0.62), -0.6594 (-1.79) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |
| `GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long-WB2` | day range so far <= 1.2 daily ATR | 19 / +0.642 / +0.120 / -2.600 | 8 / +0.454 / +0.080 / -2.600 | 754 / +0.113 / +0.056 / -16.250 | 243 / +0.185 / +0.119 / -6.620 | -2.8577 (-1.12), -0.3827 (-0.98) | **FAIL (check: FAIL (only 8 trades: no evidence); 2y: PASS)** |

Educational only — not financial advice
