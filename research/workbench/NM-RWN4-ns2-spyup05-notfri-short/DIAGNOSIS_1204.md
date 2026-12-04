Educational only — not financial advice

# NM-RWN4-ns2-spyup05-notfri-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing D (testingd)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint NM-RWN4-ns2-spyup05-notfri-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 55, 'avg': 0.161, 'wo': -0.025, 'worst': -0.53, 'total': 8.9}; FIT (sessions 2026-10-26..2026-11-12, 2 traded) {'n': 40, 'avg': 0.223, 'wo': -0.066, 'worst': -0.53, 'total': 8.9}; CHECK {'n': 15, 'avg': -0.003, 'wo': None, 'worst': -0.05, 'total': -0.0}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [5, -0.062, -0.31], stop [6, -1.058, -6.35], target [44, 0.353, 15.529]; hour: 9 [1, 0.3, 0.3], 10 [10, -0.084, -0.836], 11 [44, 0.214, 9.405]; spy_day: up [55, 0.161, 8.869]; dow: Mon [8, -0.066, -0.531], Thu [47, 0.2, 9.4]; nth_entry_symday: 1st [55, 0.161, 8.869]

**FIT** — exit_reason: flatten [1, 0.274, 0.274], stop [4, -1.042, -4.167], target [35, 0.366, 12.813]; hour: 9 [1, 0.3, 0.3], 10 [10, -0.084, -0.836], 11 [29, 0.326, 9.455]; spy_day: up [40, 0.223, 8.919]; dow: Mon [8, -0.066, -0.531], Thu [32, 0.295, 9.45]; nth_entry_symday: 1st [40, 0.223, 8.919]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-12-03 | SE | short | 11:06 | 69.69 | 70.44 | 69.29 | 11:56 | 70.5 | stop | -1.13 | 0.22 | -1.01 | 50.0 | check |
| worst | 2026-10-26 | RIOT | short | 11:01 | 12.68 | 12.93 | 12.47 | 11:18 | 12.93 | stop | -1.09 | 0.28 | -1.0 | 17.0 | fit |
| worst | 2026-12-03 | STX | short | 11:01 | 587.87 | 598.62 | 580.86 | 12:50 | 598.88 | stop | -1.05 | 0.15 | -1.0 | 109.0 | check |
| worst | 2026-10-26 | IREN | short | 10:51 | 25.22 | 25.98 | 24.99 | 11:01 | 25.99 | stop | -1.05 | 0.07 | -1.03 | 11.0 | fit |
| worst | 2026-10-26 | NBIS | short | 10:51 | 158.92 | 163.17 | 157.01 | 11:08 | 163.2 | stop | -1.03 | 0.1 | -1.0 | 17.0 | fit |
| best | 2026-10-26 | APLD | short | 11:00 | 18.45 | 18.83 | 18.15 | 14:54 | 18.15 | target | 0.77 | 0.79 | -0.57 | 234.0 | fit |
| best | 2026-10-26 | CIFR | short | 11:01 | 8.06 | 8.3 | 7.9 | 12:35 | 7.9 | target | 0.66 | 0.71 | -0.73 | 95.0 | fit |
| best | 2026-12-03 | FIGR | short | 11:05 | 26.98 | 27.46 | 26.68 | 11:18 | 26.68 | target | 0.61 | 0.8 | -0.22 | 13.0 | check |
| best | 2026-12-03 | NVDA | short | 11:06 | 151.96 | 155.37 | 150.05 | 11:13 | 150.06 | target | 0.55 | 0.57 | -0.06 | 8.0 | check |
| best | 2026-12-03 | ORCL | short | 11:06 | 107.92 | 109.66 | 106.96 | 11:17 | 106.93 | target | 0.54 | 0.59 | -0.19 | 11.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 4 FIT losers (worst 4) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 10:00 (10 trades, -0.84R) -> window parts.
- Market state: FIT by SPY day up [40, 0.223, 8.919] -> SPY / QQQ gate parts.
- Exits: flatten [1, 0.274, 0.274], stop [4, -1.042, -4.167], target [35, 0.366, 12.813].
- Refire / stacking: 1st [40, 0.223, 8.919].

## FIT screen (replay of the FIT sessions, 14 sessions; 29 configurations)

Parent FIT replay: n 58, avg +0.193, w/o best -0.556, worst day -2.770.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-geom-holdtr | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 58 | +0.455 | -0.334 | -2.110 | yes |
| G-ext-fo | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 63 | +0.358 | -0.286 | -1.040 | yes |
| E-geom-t1s1 | exit geometry t05s1 -> t1s1 (1R target / 1R stop) | 58 | +0.423 | -0.389 | -2.270 | yes |
| G-notmon | no Monday entries | 54 | +0.259 | -0.282 | -0.560 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 101 | +0.345 | -0.400 | -2.250 | yes |
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 8 | +0.454 | – | +3.630 |  |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 58 | -0.071 | -0.063 | -2.770 |  |
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 57 | +0.215 | -0.458 | -2.770 | yes |
| G-win-late | window starts 30 min later (1020) | 57 | +0.188 | -0.458 | -2.770 |  |
| G-win-early | window ends 30 min earlier (1100) | 58 | +0.193 | -0.556 | -2.770 |  |
(top 10 of 27 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `NM-RWN4-ns2-spyup05-notfri-short-WB1` | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 17 / +0.102 / – / +1.740 | 17 / -0.083 / – / -1.420 | 401 / +0.117 / +0.044 / -7.560 | 428 / -0.062 / -0.134 / -38.910 | -3.1528 (None), -1.7059 (-1.71) | **FAIL (check: FAIL avgR worst-day; 2y: FAIL avgR w/o-best worst-day)** |
| `NM-RWN4-ns2-spyup05-notfri-short-WB2` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 17 / +0.102 / – / +1.740 | 8 / +0.364 / – / +2.910 | 401 / +0.117 / +0.044 / -7.560 | 234 / +0.066 / -0.091 / -4.960 | 1.1727 (None), -0.7302 (-1.33) | **FAIL (check: FAIL (only 8 trades: no evidence); 2y: FAIL avgR w/o-best)** |
| `NM-RWN4-ns2-spyup05-notfri-short-WB3` | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) + stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 17 / +0.102 / – / +1.740 | 8 / +0.056 / – / +0.450 | 401 / +0.117 / +0.044 / -7.560 | 267 / -0.195 / -0.357 / -38.910 | -1.2895 (None), -2.3018 (-2.13) | **FAIL (check: FAIL (only 8 trades: no evidence); 2y: FAIL avgR w/o-best worst-day)** |

Educational only — not financial advice
