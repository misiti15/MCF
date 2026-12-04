Educational only — not financial advice

# NM-MF3-qqqdn-gapdn-FD — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing A (testing2)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint NM-MF3-qqqdn-gapdn-FD --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 86, 'avg': 0.011, 'wo': -0.151, 'worst': -4.9, 'total': 0.9}; FIT (sessions 2026-10-22..2026-11-16, 8 traded) {'n': 44, 'avg': 0.112, 'wo': -0.241, 'worst': -4.9, 'total': 4.9}; CHECK {'n': 42, 'avg': -0.095, 'wo': -0.268, 'worst': -3.76, 'total': -4.0}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [38, -0.035, -1.333], stop [21, -1.091, -22.905], target [27, 0.932, 25.161]; hour: 10 [13, -0.599, -7.783], 11 [18, -0.052, -0.929], 12 [41, 0.383, 15.695], 13 [8, -0.272, -2.178], 14 [6, -0.647, -3.881]; spy_day: down [56, 0.278, 15.571], flat [25, -0.402, -10.045], up [5, -0.921, -4.603]; dow: Fri [13, 0.132, 1.716], Mon [11, 0.137, 1.511], Thu [27, 0.357, 9.645], Tue [22, -0.169, -3.711], Wed [13, -0.634, -8.239]; nth_entry_symday: 1st [86, 0.011, 0.923]

**FIT** — exit_reason: flatten [19, -0.093, -1.758], stop [9, -1.097, -9.876], target [16, 1.035, 16.568]; hour: 10 [4, -0.084, -0.335], 11 [11, 0.242, 2.66], 12 [19, 0.542, 10.298], 13 [4, -0.952, -3.808], 14 [6, -0.647, -3.881]; spy_day: down [32, 0.435, 13.924], flat [12, -0.749, -8.99]; dow: Fri [3, -0.707, -2.121], Mon [9, 0.282, 2.54], Thu [23, 0.46, 10.573], Tue [8, -0.613, -4.904], Wed [1, -1.155, -1.155]; nth_entry_symday: 1st [44, 0.112, 4.934]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-25 | VLTO | short | 10:57 | 119.88 | 120.56 | 119.34 | 12:09 | 120.66 | stop | -1.24 | 0.17 | -1.05 | 73.0 | check |
| worst | 2026-10-29 | WDAY | short | 11:56 | 193.48 | 194.96 | 191.55 | 12:25 | 195.13 | stop | -1.19 | 0.19 | -1.14 | 29.0 | fit |
| worst | 2026-10-28 | XLU | short | 11:02 | 42.75 | 42.92 | 42.61 | 11:10 | 42.92 | stop | -1.15 | 0.0 | -1.0 | 8.0 | fit |
| worst | 2026-10-29 | FUTU | short | 14:51 | 99.82 | 100.87 | 98.95 | 15:34 | 100.96 | stop | -1.14 | 0.02 | -1.07 | 44.0 | fit |
| worst | 2026-11-18 | WEC | short | 10:32 | 117.01 | 117.55 | 116.37 | 15:27 | 117.56 | stop | -1.13 | 0.96 | -1.01 | 295.0 | check |
| best | 2026-11-05 | ASX | short | 11:35 | 31.69 | 32.09 | 30.81 | 12:03 | 30.81 | target | 2.17 | 2.21 | -0.18 | 28.0 | fit |
| best | 2026-10-22 | NVMI | short | 11:57 | 311.59 | 314.77 | 307.73 | 15:02 | 307.53 | target | 1.2 | 1.45 | -0.28 | 185.0 | fit |
| best | 2026-10-22 | VWO | short | 12:18 | 56.91 | 57.06 | 56.73 | 12:50 | 56.73 | target | 1.16 | 1.26 | -0.14 | 31.0 | fit |
| best | 2026-10-22 | STM | short | 12:18 | 45.1 | 45.63 | 44.48 | 14:28 | 44.48 | target | 1.13 | 1.14 | -0.12 | 130.0 | fit |
| best | 2026-10-22 | SCHG | short | 12:18 | 35.13 | 35.25 | 34.99 | 12:44 | 34.99 | target | 1.13 | 1.24 | -0.3 | 26.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 2 of 17 FIT losers (worst 17) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 14:00 (6 trades, -3.88R) -> window parts.
- Market state: FIT by SPY day down [32, 0.435, 13.924], flat [12, -0.749, -8.99] -> SPY / QQQ gate parts.
- Exits: flatten [19, -0.093, -1.758], stop [9, -1.097, -9.876], target [16, 1.035, 16.568].
- Refire / stacking: 1st [44, 0.112, 4.934].

## FIT screen (replay of the FIT sessions, 18 sessions; 31 configurations)

Parent FIT replay: n 104, avg +0.045, w/o best -0.099, worst day -13.280.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-geom-t1s05 | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 58 | +0.235 | +0.065 | -4.690 | yes |
| G-win-early90 | window ends 90 min earlier (1330) | 81 | +0.117 | -0.023 | -7.570 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 92 | +0.126 | -0.074 | -9.110 | yes |
| G-notfri | no Friday entries | 91 | +0.093 | -0.057 | -13.280 | yes |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 93 | +0.087 | -0.062 | -12.790 | yes |
| E-ts60 | time stop: out at entry + 60 min | 100 | +0.055 | -0.059 | -5.900 |  |
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 52 | +0.036 | -0.047 | -7.300 |  |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 96 | +0.076 | -0.090 | -13.280 | yes |
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 60 | +0.103 | -0.128 | -7.650 |  |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 110 | +0.047 | -0.089 | -12.330 |  |
(top 10 of 29 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `NM-MF3-qqqdn-gapdn-FD-WB1` | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 56 / -0.050 / -0.293 / -5.410 | 31 / +0.043 / -0.439 / -4.390 | 1371 / +0.001 / -0.010 / -16.760 | 796 / -0.044 / -0.066 / -20.940 | 0.4617 (0.68), -0.1577 (-0.94) | **FAIL (check: FAIL w/o-best; 2y: FAIL avgR w/o-best worst-day)** |
| `NM-MF3-qqqdn-gapdn-FD-WB2` | window ends 90 min earlier (1330) | 56 / -0.050 / -0.293 / -5.410 | 56 / -0.050 / -0.293 / -5.410 | 1371 / +0.001 / -0.010 / -16.760 | 1068 / -0.009 / -0.016 / -16.760 | 0.0 (None), -0.0426 (-0.45) | **PASS** |

Educational only — not financial advice
