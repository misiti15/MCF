Educational only — not financial advice

# RW7-gapdn-bounce-early-short-FD — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing F (testingf)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint RW7-gapdn-bounce-early-short-FD --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 1143, 'avg': -0.073, 'wo': -0.114, 'worst': -52.42, 'total': -83.4}; FIT (sessions 2026-10-12..2026-11-05, 18 traded) {'n': 397, 'avg': 0.014, 'wo': -0.021, 'worst': -10.91, 'total': 5.6}; CHECK {'n': 746, 'avg': -0.119, 'wo': -0.187, 'worst': -52.42, 'total': -89.1}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [481, -0.019, -8.929], stop [331, -1.122, -371.233], target [331, 0.896, 296.727]; hour: 9 [8, 0.52, 4.161], 10 [208, -0.435, -90.43], 11 [331, -0.052, -17.081], 12 [292, 0.061, 17.857], 13 [189, 0.005, 0.99], 14 [109, 0.03, 3.284], 15 [6, -0.369, -2.216]; spy_day: down [509, 0.173, 88.227], flat [391, -0.237, -92.667], up [243, -0.325, -78.994]; dow: Fri [215, 0.176, 37.742], Mon [162, -0.006, -0.916], Thu [178, 0.066, 11.745], Tue [363, -0.167, -60.515], Wed [225, -0.318, -71.491]; nth_entry_symday: 1st [1143, -0.073, -83.435]

**FIT** — exit_reason: flatten [155, -0.075, -11.682], stop [99, -1.144, -113.23], target [143, 0.913, 130.531]; hour: 9 [3, -0.112, -0.336], 10 [42, -0.277, -11.642], 11 [123, 0.223, 27.446], 12 [98, 0.07, 6.852], 13 [67, -0.214, -14.353], 14 [59, 0.003, 0.17], 15 [5, -0.504, -2.519]; spy_day: down [169, 0.204, 34.557], flat [198, -0.136, -27.007], up [30, -0.064, -1.932]; dow: Fri [71, 0.224, 15.925], Mon [76, -0.192, -14.557], Thu [75, 0.071, 5.339], Tue [89, -0.093, -8.279], Wed [86, 0.084, 7.191]; nth_entry_symday: 1st [397, 0.014, 5.619]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-17 | RY | short | 12:07 | 196.72 | 197.09 | 195.27 | 12:16 | 197.2 | stop | -1.59 | 0.63 | -1.11 | 10.0 | check |
| worst | 2026-11-25 | ICVT | short | 12:06 | 97.37 | 97.86 | 96.84 | 12:55 | 98.07 | stop | -1.55 | None | None | 49.0 | check |
| worst | 2026-10-14 | TTD | short | 12:26 | 11.79 | 11.9 | 11.7 | 12:44 | 11.92 | stop | -1.42 | 0.0 | -1.41 | 17.0 | fit |
| worst | 2026-10-26 | PDBC | short | 11:20 | 20.18 | 20.23 | 20.1 | 11:44 | 20.23 | stop | -1.41 | 0.19 | -1.07 | 23.0 | fit |
| worst | 2026-10-28 | PFGC | short | 10:45 | 96.33 | 97.04 | 95.9 | 11:22 | 97.28 | stop | -1.4 | 0.07 | -1.23 | 37.0 | fit |
| best | 2026-11-05 | NVDA | short | 11:36 | 187.31 | 187.94 | 184.69 | 12:26 | 184.66 | target | 4.13 | 4.55 | -0.69 | 50.0 | fit |
| best | 2026-11-23 | SU | short | 09:56 | 64.34 | 64.64 | 63.55 | 10:16 | 63.54 | target | 2.63 | 2.9 | -0.1 | 20.0 | check |
| best | 2026-11-05 | APH | short | 11:35 | 73.93 | 74.52 | 72.53 | 12:00 | 72.52 | target | 2.37 | 2.56 | -0.3 | 25.0 | fit |
| best | 2026-11-16 | IGM | short | 11:22 | 145.06 | 145.87 | 143.25 | 13:35 | 143.25 | target | 2.21 | None | None | 133.0 | check |
| best | 2026-11-05 | SPCX | short | 11:35 | 126.33 | 127.58 | 123.71 | 12:04 | 123.67 | target | 2.09 | 2.44 | -0.09 | 28.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 6 of 56 FIT losers (worst 56) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 13:00 (67 trades, -14.35R) -> window parts.
- Market state: FIT by SPY day down [169, 0.204, 34.557], flat [198, -0.136, -27.007], up [30, -0.064, -1.932] -> SPY / QQQ gate parts.
- Exits: flatten [155, -0.075, -11.682], stop [99, -1.144, -113.23], target [143, 0.913, 130.531].
- Refire / stacking: 1st [397, 0.014, 5.619].

## FIT screen (replay of the FIT sessions, 19 sessions; 30 configurations)

Parent FIT replay: n 716, avg +0.050, w/o best +0.022, worst day -14.170.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-geom-t1s05 | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 376 | +0.255 | +0.134 | -8.830 | yes |
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 365 | +0.135 | +0.107 | -6.850 | yes |
| G-win-late90 | window starts 90 min later (1120) | 645 | +0.091 | +0.074 | -10.690 | yes |
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 256 | +0.093 | +0.069 | -6.800 |  |
| G-win-early90 | window ends 90 min earlier (1330) | 581 | +0.099 | +0.057 | -14.170 | yes |
| G-qqq-with | QQQ from open on the trade's side | 412 | +0.092 | +0.050 | -11.290 | yes |
| G-range-lo | day range so far <= 1.2 daily ATR | 518 | +0.076 | +0.050 | -10.970 | yes |
| G-notmon | no Monday entries | 607 | +0.070 | +0.039 | -14.170 |  |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 692 | +0.062 | +0.037 | -13.620 |  |
| E-geom-holdtr | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 466 | +0.066 | +0.034 | -11.280 |  |
(top 10 of 28 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `RW7-gapdn-bounce-early-short-FD-WB4` | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 704 / -0.233 / -0.346 / -51.070 | 334 / -0.257 / -0.466 / -31.670 | 14500 / -0.040 / -0.046 / -73.690 | 6830 / -0.036 / -0.051 / -47.670 | 4.1108 (1.38), 0.7728 (1.62) | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |
| `RW7-gapdn-bounce-early-short-FD-WB5` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 704 / -0.233 / -0.346 / -51.070 | 236 / -0.380 / -0.397 / -19.460 | 14500 / -0.040 / -0.046 / -73.690 | 7071 / -0.088 / -0.094 / -73.690 | 3.9079 (0.84), -0.0977 (-0.17) | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
