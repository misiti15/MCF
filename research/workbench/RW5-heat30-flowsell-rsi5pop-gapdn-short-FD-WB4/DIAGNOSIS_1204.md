Educational only — not financial advice

# RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing D (testingd)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 39, 'avg': -0.024, 'wo': -0.119, 'worst': -2.49, 'total': -0.9}; FIT (sessions 2026-11-17..2026-11-20, 4 traded) {'n': 19, 'avg': 0.31, 'wo': 0.177, 'worst': -1.18, 'total': 5.9}; CHECK {'n': 20, 'avg': -0.342, 'wo': -0.382, 'worst': -2.49, 'total': -6.8}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [17, -0.085, -1.453], spy_exit [6, -0.373, -2.236], stop [5, -1.151, -5.753], target [11, 0.773, 8.499]; hour: 10 [2, -1.166, -2.332], 11 [10, -0.142, -1.421], 12 [22, 0.089, 1.964], 13 [5, 0.169, 0.846]; spy_day: down [19, 0.31, 5.889], flat [10, -0.362, -3.616], up [10, -0.322, -3.217]; dow: Fri [6, 0.47, 2.817], Mon [3, -0.791, -2.372], Thu [5, 0.203, 1.016], Tue [17, -0.029, -0.496], Wed [8, -0.239, -1.909]; nth_entry_symday: 1st [39, -0.024, -0.943]

**FIT** — exit_reason: flatten [6, -0.02, -0.117], spy_exit [4, -0.261, -1.044], target [9, 0.783, 7.05]; hour: 11 [3, 0.483, 1.448], 12 [11, 0.327, 3.596], 13 [5, 0.169, 0.846]; spy_day: down [19, 0.31, 5.889]; dow: Fri [6, 0.47, 2.817], Thu [5, 0.203, 1.016], Tue [4, 0.81, 3.239], Wed [4, -0.296, -1.183]; nth_entry_symday: 1st [19, 0.31, 5.889]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-12-01 | BWA | short | 10:50 | 51.04 | 51.51 | 50.63 | 12:38 | 51.59 | stop | -1.23 | 0.01 | -1.11 | 108.0 | check |
| worst | 2026-11-30 | VRSK | short | 11:26 | 201.96 | 203.71 | 200.53 | 13:07 | 203.92 | stop | -1.18 | 0.07 | -1.01 | 101.0 | check |
| worst | 2026-12-01 | UNP | short | 11:01 | 301.5 | 303.24 | 300.04 | 12:02 | 303.35 | stop | -1.15 | 0.12 | -1.05 | 61.0 | check |
| worst | 2026-12-01 | OMC | short | 10:51 | 90.69 | 91.27 | 90.09 | 15:05 | 91.28 | stop | -1.1 | 0.41 | -1.0 | 254.0 | check |
| worst | 2026-11-24 | MKSI | short | 12:26 | 187.75 | 191.87 | 183.41 | 15:52 | 192.14 | stop | -1.09 | 0.0 | -1.12 | 206.0 | check |
| best | 2026-11-20 | AGI | short | 13:25 | 25.18 | 25.54 | 24.84 | 15:30 | 24.85 | target | 0.92 | 1.08 | -0.56 | 125.0 | fit |
| best | 2026-11-17 | RNR | short | 12:21 | 354.5 | 356.86 | 352.3 | 15:01 | 352.3 | target | 0.91 | 1.03 | -0.21 | 160.0 | fit |
| best | 2026-11-17 | XHB | short | 12:21 | 100.64 | 101.54 | 99.91 | 13:59 | 99.91 | target | 0.8 | 0.86 | -0.06 | 98.0 | fit |
| best | 2026-11-20 | BE | short | 12:00 | 147.63 | 153.72 | 142.76 | 14:31 | 142.7 | target | 0.8 | 0.87 | -0.25 | 151.0 | fit |
| best | 2026-11-17 | DE | short | 12:15 | 652.83 | 658.53 | 648.23 | 14:32 | 648.19 | target | 0.79 | 0.9 | -0.27 | 137.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 1 of 6 FIT losers (worst 6) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 13:00 (5 trades, +0.85R) -> window parts.
- Market state: FIT by SPY day down [19, 0.31, 5.889] -> SPY / QQQ gate parts.
- Exits: flatten [6, -0.02, -0.117], spy_exit [4, -0.261, -1.044], target [9, 0.783, 7.05].
- Refire / stacking: 1st [19, 0.31, 5.889].

## FIT screen (replay of the FIT sessions, 4 sessions; 29 configurations)

Parent FIT replay: n 23, avg +0.302, w/o best +0.115, worst day -2.390.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 13 | +0.573 | +0.471 | -0.480 | yes |
| E-geom-t1s05 | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 14 | +0.538 | +0.316 | -1.620 | yes |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 19 | +0.419 | +0.293 | -0.430 | yes |
| G-atr-hi | daily ATR >= 2% of price (skip the slow names) | 21 | +0.383 | +0.209 | -1.310 | yes |
| E-geom-holdtr | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 23 | +0.400 | +0.186 | -2.490 | yes |
| G-win-late | window starts 30 min later (1045) | 22 | +0.353 | +0.177 | -1.580 | yes |
| G-win-late90 | window starts 90 min later (1145) | 16 | +0.322 | +0.181 | -0.480 |  |
| G-win-early | window ends 30 min earlier (1430) | 23 | +0.302 | +0.115 | -2.390 |  |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 23 | +0.302 | +0.115 | -2.390 |  |
| G-qqq-with | QQQ from open on the trade's side | 23 | +0.302 | +0.115 | -2.390 |  |
(top 10 of 27 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4-WB1` | entry on the trade side of VWAP (short below VWAP; long above) | 25 / -0.493 / -0.482 / -3.670 | 8 / -0.536 / -0.465 / -1.980 | 2283 / -0.012 / -0.021 / -16.300 | 993 / -0.032 / -0.045 / -13.850 | 1.6057 (3.02), -0.0161 (-0.12) | **FAIL (check: FAIL (only 8 trades: no evidence); 2y: FAIL avgR w/o-best)** |
| `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4-WB2` | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 25 / -0.493 / -0.482 / -3.670 | 11 / -0.874 / -0.855 / -2.460 | 2283 / -0.012 / -0.021 / -16.300 | 1199 / -0.030 / -0.044 / -12.120 | 0.5394 (1.24), -0.0292 (-0.19) | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
