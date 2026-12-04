Educational only — not financial advice

# ULT-05-withgap-cont-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing H (primary)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint ULT-05-withgap-cont-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 568, 'avg': -0.019, 'wo': -0.041, 'worst': -20.51, 'total': -10.5}; FIT (sessions 2026-11-20..2026-11-27, 5 traded) {'n': 467, 'avg': -0.025, 'wo': -0.056, 'worst': -20.51, 'total': -11.7}; CHECK {'n': 101, 'avg': 0.012, 'wo': -0.08, 'worst': -3.03, 'total': 1.2}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [31, 0.073, 2.278], stop [3, -1.032, -3.097], timestop [534, -0.018, -9.716]; hour: 10 [202, 0.041, 8.38], 11 [139, -0.079, -10.944], 12 [142, -0.031, -4.42], 13 [77, -0.035, -2.708], 14 [8, -0.105, -0.843]; spy_day: down [5, 0.582, 2.912], flat [358, -0.062, -22.076], up [205, 0.042, 8.629]; dow: Fri [124, 0.086, 10.682], Mon [347, -0.068, -23.54], Thu [29, 0.239, 6.925], Tue [45, -0.029, -1.301], Wed [23, -0.143, -3.3]; nth_entry_symday: 1st [464, -0.011, -5.222], 2nd [104, -0.051, -5.312]

**FIT** — exit_reason: flatten [31, 0.073, 2.278], stop [3, -1.032, -3.097], timestop [433, -0.025, -10.878]; hour: 10 [155, 0.043, 6.622], 11 [120, -0.093, -11.189], 12 [129, -0.031, -4.002], 13 [57, -0.043, -2.44], 14 [6, -0.115, -0.688]; spy_day: down [5, 0.582, 2.912], flat [321, -0.059, -19.044], up [141, 0.031, 4.435]; dow: Fri [124, 0.086, 10.682], Mon [310, -0.066, -20.508], Tue [11, 0.133, 1.464], Wed [22, -0.152, -3.335]; nth_entry_symday: 1st [380, -0.02, -7.495], 2nd [87, -0.048, -4.201]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-25 | ZSL | long | 11:42 | 61.4 | 59.69 | None | 12:06 | 59.64 | stop | -1.05 | 0.33 | -1.03 | 25.0 | fit |
| worst | 2026-11-25 | SRTY | long | 11:46 | 30.72 | 29.89 | None | 12:06 | 29.88 | stop | -1.04 | None | None | 19.0 | fit |
| worst | 2026-11-25 | TZA | long | 11:37 | 54.77 | 53.01 | None | 12:06 | 53.02 | stop | -1.01 | 0.14 | -1.06 | 29.0 | fit |
| worst | 2026-11-30 | MRNA | long | 10:51 | 239.88 | 231.63 | None | 11:35 | 233.45 | timestop | -0.79 | 0.06 | -0.79 | 44.0 | check |
| worst | 2026-11-25 | VIXY | long | 11:26 | 25.45 | 24.29 | None | 12:10 | 24.66 | timestop | -0.69 | None | None | 44.0 | fit |
| best | 2026-11-20 | TECS | long | 10:16 | 92.2 | 87.32 | None | 11:03 | 97.13 | timestop | 1.01 | None | None | 46.0 | fit |
| best | 2026-12-03 | BITI | long | 12:30 | 52.23 | 51.07 | None | 13:15 | 53.27 | timestop | 0.89 | None | None | 45.0 | check |
| best | 2026-12-03 | FFIV | long | 10:20 | 378.97 | 371.07 | None | 11:05 | 385.48 | timestop | 0.81 | 1.04 | -0.21 | 45.0 | check |
| best | 2026-11-20 | DUST | long | 10:15 | 55.56 | 53.42 | None | 11:03 | 57.31 | timestop | 0.81 | None | None | 47.0 | fit |
| best | 2026-11-20 | AMDD | long | 10:15 | 26.3 | 24.98 | None | 11:02 | 27.35 | timestop | 0.79 | None | None | 47.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 42 FIT losers (worst 42) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 11:00 (120 trades, -11.19R) -> window parts.
- Market state: FIT by SPY day down [5, 0.582, 2.912], flat [321, -0.059, -19.044], up [141, 0.031, 4.435] -> SPY / QQQ gate parts.
- Exits: flatten [31, 0.073, 2.278], stop [3, -1.032, -3.097], timestop [433, -0.025, -10.878].
- Refire / stacking: 1st [380, -0.02, -7.495], 2nd [87, -0.048, -4.201].

## FIT screen (replay of the FIT sessions, 5 sessions; 26 configurations)

Parent FIT replay: n 548, avg +0.043, w/o best +0.011, worst day -1.210.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-ext-fo | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 19 | +0.082 | +0.145 | +0.360 |  |
| E-refire-off | refire off (first qualifying bar per symbol-day) | 369 | +0.055 | +0.029 | -0.180 |  |
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 467 | +0.047 | +0.023 | -0.910 |  |
| E-ts-long | time stop 45 -> 67 min | 468 | +0.063 | +0.005 | -3.600 |  |
| E-ts-short | time stop 45 -> 30 min | 590 | +0.045 | +0.021 | -1.500 |  |
| G-win-late90 | window starts 90 min later (1145) | 235 | +0.042 | +0.023 | -0.300 |  |
| G-notmon | no Monday entries | 204 | +0.092 | -0.032 | -1.210 |  |
| G-win-early90 | window ends 90 min earlier (1230) | 427 | +0.046 | +0.013 | -1.210 |  |
| G-adv2x | liquidity floor (min_adv) -> 50M | 544 | +0.044 | +0.012 | -1.210 |  |
| G-px20 | price >= $20 | 542 | +0.044 | +0.012 | -1.260 |  |
(top 10 of 25 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

No copy: no part met the FIT pick rule (FIT n, +0.02R avg and w/o-best-day not worse).

Educational only — not financial advice
