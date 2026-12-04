Educational only — not financial advice

# ULT-05-withgap-cont-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing E (testinge)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint ULT-05-withgap-cont-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 137, 'avg': -0.129, 'wo': -0.253, 'worst': -21.39, 'total': -17.7}; FIT (sessions 2026-11-20..2026-11-30, 4 traded) {'n': 111, 'avg': -0.125, 'wo': -0.285, 'worst': -21.39, 'total': -13.9}; CHECK {'n': 26, 'avg': -0.146, 'wo': -0.13, 'worst': -2.12, 'total': -3.8}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: stop [4, -1.055, -4.22], timestop [133, -0.101, -13.451]; hour: 10 [43, 0.152, 6.516], 11 [57, -0.38, -21.649], 12 [24, -0.106, -2.552], 13 [10, -0.025, -0.248], 14 [3, 0.087, 0.262]; spy_day: down [24, 0.456, 10.94], flat [41, -0.083, -3.421], up [72, -0.35, -25.189]; dow: Fri [24, 0.456, 10.94], Mon [2, 0.006, 0.012], Thu [2, -0.572, -1.145], Tue [40, -0.099, -3.969], Wed [69, -0.341, -23.508]; nth_entry_symday: 1st [129, -0.132, -17.038], 2nd [8, -0.079, -0.633]

**FIT** — exit_reason: stop [4, -1.055, -4.22], timestop [107, -0.09, -9.655]; hour: 10 [30, 0.291, 8.728], 11 [50, -0.418, -20.906], 12 [18, -0.095, -1.71], 13 [10, -0.025, -0.248], 14 [3, 0.087, 0.262]; spy_day: down [24, 0.456, 10.94], flat [41, -0.083, -3.421], up [46, -0.465, -21.393]; dow: Fri [24, 0.456, 10.94], Mon [2, 0.006, 0.012], Tue [39, -0.088, -3.433], Wed [46, -0.465, -21.393]; nth_entry_symday: 1st [106, -0.129, -13.687], 2nd [5, -0.038, -0.188]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-25 | CDNS | short | 11:45 | 280.95 | 288.52 | None | 12:15 | 289.0 | stop | -1.08 | 0.02 | -1.04 | 29.0 | fit |
| worst | 2026-11-25 | RSPT | short | 11:36 | 53.5 | 54.7 | None | 12:18 | 54.73 | stop | -1.05 | None | None | 41.0 | fit |
| worst | 2026-11-25 | FAS | short | 11:45 | 153.57 | 157.86 | None | 12:15 | 157.99 | stop | -1.05 | None | None | 29.0 | fit |
| worst | 2026-11-25 | SHOP | short | 11:36 | 125.71 | 129.67 | None | 12:06 | 129.74 | stop | -1.03 | 0.09 | -1.08 | 29.0 | fit |
| worst | 2026-11-25 | AIA | short | 11:35 | 106.08 | 109.04 | None | 12:22 | 108.6 | timestop | -0.86 | None | None | 47.0 | fit |
| best | 2026-11-20 | TSM | short | 10:16 | 337.04 | 348.65 | None | 11:03 | 326.28 | timestop | 0.92 | 0.95 | -0.06 | 46.0 | fit |
| best | 2026-11-20 | MU | short | 10:16 | 642.66 | 675.16 | None | 11:03 | 612.94 | timestop | 0.91 | 0.97 | -0.04 | 47.0 | fit |
| best | 2026-11-20 | TQQQ | short | 10:16 | 46.78 | 49.43 | None | 11:03 | 44.48 | timestop | 0.86 | 0.9 | -0.07 | 46.0 | fit |
| best | 2026-11-20 | DRAM | short | 10:15 | 36.31 | 37.99 | None | 11:03 | 34.96 | timestop | 0.79 | 0.86 | -0.03 | 47.0 | fit |
| best | 2026-11-20 | ALAB | short | 10:15 | 197.2 | 209.3 | None | 11:02 | 188.38 | timestop | 0.73 | 0.88 | -0.05 | 47.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 49 FIT losers (worst 49) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 11:00 (50 trades, -20.91R) -> window parts.
- Market state: FIT by SPY day down [24, 0.456, 10.94], flat [41, -0.083, -3.421], up [46, -0.465, -21.393] -> SPY / QQQ gate parts.
- Exits: stop [4, -1.055, -4.22], timestop [107, -0.09, -9.655].
- Refire / stacking: 1st [106, -0.129, -13.687], 2nd [5, -0.038, -0.188].

## FIT screen (replay of the FIT sessions, 6 sessions; 27 configurations)

Parent FIT replay: n 153, avg -0.083, w/o best -0.203, worst day -22.080.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 1 | +0.953 | – | +0.950 |  |
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 78 | +0.123 | -0.019 | -1.140 | yes |
| E-ts-short | time stop 45 -> 30 min | 112 | +0.084 | -0.047 | -2.340 | yes |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 106 | +0.059 | -0.070 | -2.820 | yes |
| E-ts-long | time stop 45 -> 67 min | 131 | -0.040 | -0.206 | -17.860 |  |
| G-px20 | price >= $20 | 150 | -0.075 | -0.196 | -20.630 |  |
| E-trail | add a 1R trail once +1R (trail_r 1, trail_after_r 1) | 153 | -0.083 | -0.203 | -22.080 |  |
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 153 | -0.083 | -0.203 | -22.080 |  |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 153 | -0.083 | -0.203 | -22.080 |  |
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 153 | -0.083 | -0.203 | -22.080 |  |
(top 10 of 25 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `ULT-05-withgap-cont-short-WB1` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 35 / -0.107 / -0.100 / -2.140 | 33 / -0.078 / -0.079 / -1.380 | 3492 / -0.056 / -0.064 / -49.770 | 1106 / -0.030 / -0.037 / -17.320 | 0.3956 (1.79), 0.5076 (2.12) | **PASS** |
| `ULT-05-withgap-cont-short-WB2` | time stop 45 -> 30 min | 35 / -0.107 / -0.100 / -2.140 | 38 / -0.031 / -0.027 / -0.570 | 3492 / -0.056 / -0.064 / -49.770 | 3425 / -0.048 / -0.054 / -24.800 | 0.8642 (1.65), 0.0973 (0.66) | **PASS** |
| `ULT-05-withgap-cont-short-WB3` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) + time stop 45 -> 30 min | 35 / -0.107 / -0.100 / -2.140 | 33 / -0.014 / -0.071 / -0.250 | 3492 / -0.056 / -0.064 / -49.770 | 1070 / -0.024 / -0.031 / -5.920 | 1.0979 (2.11), 0.5322 (2.18) | **PASS** |

Educational only — not financial advice
