Educational only — not financial advice

# RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing C (livelab)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 72, 'avg': -0.127, 'wo': -0.182, 'worst': -3.95, 'total': -9.1}; FIT (sessions 2026-11-17..2026-11-24, 6 traded) {'n': 37, 'avg': 0.013, 'wo': -0.077, 'worst': -3.95, 'total': 0.5}; CHECK {'n': 35, 'avg': -0.275, 'wo': -0.326, 'worst': -3.66, 'total': -9.6}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [19, -0.007, -0.124], spy_exit [33, -0.392, -12.936], stop [7, -1.136, -7.954], target [13, 0.913, 11.865]; hour: 10 [26, -0.472, -12.263], 11 [16, -0.245, -3.918], 12 [21, 0.205, 4.309], 13 [4, 0.508, 2.033], 14 [4, 0.118, 0.471], 15 [1, 0.218, 0.218]; spy_day: down [22, 0.218, 4.806], flat [19, -0.202, -3.843], up [31, -0.326, -10.113]; dow: Fri [7, 0.209, 1.462], Mon [6, 0.018, 0.11], Thu [9, 0.231, 2.082], Tue [31, -0.153, -4.743], Wed [19, -0.424, -8.062]; nth_entry_symday: 1st [72, -0.127, -9.15]

**FIT** — exit_reason: flatten [9, 0.114, 1.025], spy_exit [16, -0.484, -7.744], stop [2, -1.15, -2.3], target [10, 0.949, 9.494]; hour: 10 [7, -0.453, -3.172], 11 [11, -0.411, -4.526], 12 [12, 0.445, 5.342], 13 [4, 0.508, 2.033], 14 [3, 0.266, 0.798]; spy_day: down [22, 0.218, 4.806], flat [15, -0.289, -4.332]; dow: Fri [5, 0.472, 2.36], Mon [2, -0.189, -0.379], Thu [6, 0.416, 2.499], Tue [19, -0.057, -1.081], Wed [5, -0.585, -2.925]; nth_entry_symday: 1st [37, 0.013, 0.474]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-18 | CLX | short | 10:35 | 108.0 | 108.98 | 106.85 | 12:21 | 109.11 | stop | -1.19 | 0.19 | -1.05 | 106.0 | fit |
| worst | 2026-11-25 | HUM | short | 10:56 | 401.12 | 406.89 | 395.01 | 11:11 | 407.64 | stop | -1.17 | -0.01 | -1.05 | 15.0 | check |
| worst | 2026-12-01 | HLT | short | 10:45 | 370.54 | 372.79 | 368.94 | 11:06 | 372.95 | stop | -1.16 | -0.11 | -1.03 | 21.0 | check |
| worst | 2026-12-01 | KVYO | short | 10:55 | 24.63 | 24.91 | 24.25 | 12:17 | 24.93 | stop | -1.14 | 0.97 | -1.02 | 82.0 | check |
| worst | 2026-11-20 | RYTM | short | 12:01 | 113.19 | 115.61 | 111.59 | 14:30 | 115.81 | stop | -1.11 | None | None | 149.0 | fit |
| best | 2026-11-19 | BLDR | short | 12:30 | 56.8 | 57.6 | 55.78 | 14:23 | 55.78 | target | 1.26 | 1.31 | -0.31 | 113.0 | fit |
| best | 2026-11-20 | SUNB | short | 13:37 | 74.24 | 74.92 | 73.44 | 14:26 | 73.44 | target | 1.15 | 1.34 | -0.15 | 49.0 | fit |
| best | 2026-11-17 | BUD | short | 12:25 | 84.05 | 84.55 | 83.49 | 15:55 | 83.49 | target | 1.1 | 1.21 | -0.04 | 210.0 | fit |
| best | 2026-11-20 | SNOW | short | 12:31 | 257.49 | 261.43 | 253.29 | 15:23 | 253.29 | target | 1.06 | 1.06 | -0.64 | 172.0 | fit |
| best | 2026-11-19 | NUGT | short | 11:30 | 98.21 | 101.16 | 95.1 | 12:06 | 95.07 | target | 1.05 | 1.1 | -0.27 | 35.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 4 of 20 FIT losers (worst 20) were +0.5R first, 1 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 11:00 (11 trades, -4.53R) -> window parts.
- Market state: FIT by SPY day down [22, 0.218, 4.806], flat [15, -0.289, -4.332] -> SPY / QQQ gate parts.
- Exits: flatten [9, 0.114, 1.025], spy_exit [16, -0.484, -7.744], stop [2, -1.15, -2.3], target [10, 0.949, 9.494].
- Refire / stacking: 1st [37, 0.013, 0.474].

## FIT screen (replay of the FIT sessions, 6 sessions; 29 configurations)

Parent FIT replay: n 46, avg +0.124, w/o best -0.011, worst day -4.810.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-win-late90 | window starts 90 min later (1200) | 26 | +0.405 | +0.242 | -0.250 | yes |
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 26 | +0.262 | +0.171 | -1.680 | yes |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 40 | +0.226 | +0.091 | -2.950 | yes |
| G-win-late | window starts 30 min later (1100) | 34 | +0.211 | +0.042 | -1.760 | yes |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 41 | +0.173 | +0.030 | -4.810 | yes |
| E-geom-holdtr | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 46 | +0.178 | +0.025 | -4.810 | yes |
| E-geom-t1s05 | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 29 | +0.217 | -0.015 | -4.640 |  |
| G-atr-hi | daily ATR >= 2% of price (skip the slow names) | 45 | +0.152 | +0.020 | -3.660 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 50 | +0.141 | +0.024 | -4.400 |  |
| G-px20 | price >= $20 | 45 | +0.135 | -0.001 | -4.810 |  |
(top 10 of 27 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `RW3-gapdn-rsi5pop-flowsell-short-FD-WB4-WB1` | window starts 90 min later (1200) | 35 / -0.309 / -0.355 / -5.090 | 8 / -0.096 / -0.247 / -0.840 | 3035 / -0.039 / -0.047 / -17.910 | 1474 / -0.028 / -0.041 / -13.450 | 1.6767 (1.76), 0.1897 (1.32) | **FAIL (check: FAIL (only 8 trades: no evidence); 2y: PASS)** |
| `RW3-gapdn-rsi5pop-flowsell-short-FD-WB4-WB2` | entry on the trade side of VWAP (short below VWAP; long above) | 35 / -0.309 / -0.355 / -5.090 | 7 / -0.131 / -0.316 / -1.990 | 3035 / -0.039 / -0.047 / -17.910 | 1570 / -0.058 / -0.071 / -16.840 | 1.6517 (2.11), 0.0675 (0.58) | **FAIL (check: FAIL (only 7 trades: no evidence); 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
