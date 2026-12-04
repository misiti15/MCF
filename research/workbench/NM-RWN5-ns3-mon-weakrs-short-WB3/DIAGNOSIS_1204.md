Educational only — not financial advice

# NM-RWN5-ns3-mon-weakrs-short-WB3 — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing G (testing)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint NM-RWN5-ns3-mon-weakrs-short-WB3 --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 33, 'avg': 0.31, 'wo': -1.035, 'worst': -1.04, 'total': 10.2}; FIT (sessions 2026-11-23..2026-11-23, 1 traded) {'n': 32, 'avg': 0.352, 'wo': None, 'worst': 11.26, 'total': 11.3}; CHECK {'n': 1, 'avg': -1.035, 'wo': None, 'worst': -1.04, 'total': -1.0}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [11, 0.444, 4.88], stop [9, -1.049, -9.443], target [13, 1.137, 14.786]; hour: 10 [30, 0.332, 9.962], 11 [3, 0.087, 0.262]; spy_day: flat [33, 0.31, 10.223]; dow: Mon [33, 0.31, 10.223]; nth_entry_symday: 1st [33, 0.31, 10.223]

**FIT** — exit_reason: flatten [11, 0.444, 4.88], stop [8, -1.051, -8.407], target [13, 1.137, 14.786]; hour: 10 [30, 0.332, 9.962], 11 [2, 0.649, 1.297]; spy_day: flat [32, 0.352, 11.259]; dow: Mon [32, 0.352, 11.259]; nth_entry_symday: 1st [32, 0.352, 11.259]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-23 | STX | short | 10:16 | 534.29 | 545.95 | 521.55 | 10:31 | 546.66 | stop | -1.09 | 0.01 | -1.09 | 15.0 | fit |
| worst | 2026-11-23 | HBM | short | 10:26 | 17.66 | 17.96 | 17.3 | 13:23 | 17.96 | stop | -1.08 | 0.4 | -1.0 | 177.0 | fit |
| worst | 2026-11-23 | TECK | short | 10:26 | 51.72 | 52.39 | 50.97 | 11:06 | 52.4 | stop | -1.06 | 0.13 | -1.03 | 39.0 | fit |
| worst | 2026-11-23 | U | short | 10:06 | 46.74 | 47.7 | 46.08 | 14:17 | 47.73 | stop | -1.05 | 0.19 | -1.03 | 251.0 | fit |
| worst | 2026-11-23 | RDDT | short | 10:06 | 89.65 | 91.21 | 88.07 | 10:36 | 91.23 | stop | -1.04 | 0.27 | -1.02 | 31.0 | fit |
| best | 2026-11-23 | SNDK | short | 10:21 | 94.97 | 97.32 | 90.7 | 11:40 | 90.68 | target | 1.81 | 1.84 | -0.28 | 79.0 | fit |
| best | 2026-11-23 | RIOT | short | 10:21 | 18.14 | 18.48 | 17.63 | 10:46 | 17.63 | target | 1.51 | 1.57 | -0.11 | 25.0 | fit |
| best | 2026-11-23 | AAOI | short | 10:30 | 40.73 | 42.09 | 38.76 | 11:37 | 38.73 | target | 1.45 | 1.57 | -0.14 | 67.0 | fit |
| best | 2026-11-23 | NBIS | short | 10:21 | 103.42 | 107.02 | 98.23 | 13:11 | 98.23 | target | 1.44 | 1.47 | -0.61 | 171.0 | fit |
| best | 2026-11-23 | COHR | short | 10:30 | 225.01 | 230.57 | 217.79 | 11:28 | 217.8 | target | 1.29 | 1.32 | -0.12 | 58.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 1 of 8 FIT losers (worst 8) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 11:00 (2 trades, +1.30R) -> window parts.
- Market state: FIT by SPY day flat [32, 0.352, 11.259] -> SPY / QQQ gate parts.
- Exits: flatten [11, 0.444, 4.88], stop [8, -1.051, -8.407], target [13, 1.137, 14.786].
- Refire / stacking: 1st [32, 0.352, 11.259].

## FIT screen (replay of the FIT sessions, 1 sessions; 29 configurations)

Parent FIT replay: n 30, avg +0.343, w/o best –, worst day +10.300.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 10 | +0.526 | – | +5.260 |  |
| G-win-late | window starts 30 min later (1035) | 12 | +0.459 | – | +5.500 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 42 | +0.386 | – | +16.220 | yes |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 34 | +0.351 | – | +11.930 |  |
| E-geom-holdtr | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 29 | +0.348 | – | +10.090 |  |
| G-gapdir-against | gap against the trade (short: gap up; long: gap down) | 30 | +0.343 | – | +10.300 |  |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 30 | +0.343 | – | +10.300 |  |
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 30 | +0.343 | – | +10.300 |  |
| G-notfri | no Friday entries | 30 | +0.343 | – | +10.300 |  |
| G-atr-hi | daily ATR >= 2% of price (skip the slow names) | 30 | +0.343 | – | +10.300 |  |
(top 10 of 27 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `NM-RWN5-ns3-mon-weakrs-short-WB3-WB1` | window starts 30 min later (1035) | 1 / -1.030 / – / -1.030 | 1 / -1.030 / – / -1.030 | 123 / +0.302 / +0.222 / -3.140 | 71 / +0.391 / +0.337 / -1.140 | 0.0 (None), -0.2297 (-0.6) | **FAIL (check: FAIL (only 1 trades: no evidence); 2y: PASS)** |
| `NM-RWN5-ns3-mon-weakrs-short-WB3-WB2` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 1 / -1.030 / – / -1.030 | 1 / -0.514 / – / -0.510 | 123 / +0.302 / +0.222 / -3.140 | 131 / +0.261 / +0.187 / -3.310 | 0.5151 (None), -0.0723 (-0.38) | **FAIL (check: FAIL (only 1 trades: no evidence); 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
