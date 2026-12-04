Educational only — not financial advice

# L3-gap-slope-fromopen-FD — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing H (primary)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint L3-gap-slope-fromopen-FD --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 541, 'avg': 0.043, 'wo': -0.018, 'worst': -34.97, 'total': 23.3}; FIT (sessions 2026-10-13..2026-11-06, 17 traded) {'n': 257, 'avg': 0.145, 'wo': 0.032, 'worst': -13.7, 'total': 37.1}; CHECK {'n': 284, 'avg': -0.049, 'wo': -0.193, 'worst': -34.97, 'total': -13.9}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [185, 0.06, 11.032], stop [155, -1.139, -176.587], target [201, 0.939, 188.822]; hour: 9 [6, 0.189, 1.136], 10 [95, 0.152, 14.439], 11 [272, 0.1, 27.134], 12 [99, 0.052, 5.161], 13 [31, -0.492, -15.238], 14 [35, -0.233, -8.156], 15 [3, -0.403, -1.21]; spy_day: down [106, 0.074, 7.794], flat [112, 0.049, 5.456], up [323, 0.031, 10.017]; dow: Fri [27, 0.224, 6.04], Mon [104, 0.163, 16.984], Thu [135, 0.197, 26.58], Tue [142, 0.193, 27.351], Wed [133, -0.404, -53.688]; nth_entry_symday: 1st [232, 0.047, 10.969], 2nd [150, 0.028, 4.17], 3rd+ [159, 0.051, 8.127]

**FIT** — exit_reason: flatten [81, 0.109, 8.811], stop [67, -1.153, -77.278], target [109, 0.969, 105.611]; hour: 9 [3, -0.006, -0.018], 10 [40, 0.247, 9.864], 11 [147, 0.24, 35.217], 12 [37, 0.158, 5.853], 13 [8, -0.881, -7.049], 14 [22, -0.306, -6.723]; spy_day: down [36, -0.103, -3.7], flat [81, 0.119, 9.65], up [140, 0.223, 31.194]; dow: Fri [13, 0.417, 5.425], Mon [53, 0.153, 8.101], Thu [68, -0.029, -1.979], Tue [100, 0.29, 28.976], Wed [23, -0.147, -3.378]; nth_entry_symday: 1st [99, 0.043, 4.268], 2nd [69, 0.225, 15.491], 3rd+ [89, 0.195, 17.385]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-10-15 | RRGB | short | 10:32 | 8.75 | 8.84 | 8.66 | 10:38 | 8.89 | stop | -1.72 | None | None | 5.0 | fit |
| worst | 2026-10-26 | UGP | short | 12:35 | 6.47 | 6.52 | 6.4 | 13:07 | 6.52 | stop | -1.45 | None | None | 32.0 | fit |
| worst | 2026-10-22 | JBS | short | 11:35 | 12.21 | 12.33 | 12.12 | 13:58 | 12.35 | stop | -1.38 | None | None | 142.0 | fit |
| worst | 2026-12-01 | REF | short | 12:50 | 19.21 | 19.54 | 18.86 | 13:30 | 19.64 | stop | -1.36 | None | None | 40.0 | check |
| worst | 2026-10-22 | JBS | short | 11:45 | 12.22 | 12.33 | 12.12 | 13:58 | 12.34 | stop | -1.36 | None | None | 132.0 | fit |
| best | 2026-10-22 | SNAP | short | 11:40 | 6.55 | 6.6 | 6.43 | 12:51 | 6.43 | target | 2.22 | 2.39 | -0.73 | 70.0 | fit |
| best | 2026-12-02 | OUST | short | 09:51 | 33.82 | 34.38 | 32.76 | 11:21 | 32.74 | target | 1.88 | None | None | 90.0 | check |
| best | 2026-10-22 | SNAP | short | 11:50 | 6.57 | 6.63 | 6.46 | 12:22 | 6.46 | target | 1.71 | 1.89 | -0.3 | 31.0 | fit |
| best | 2026-10-26 | PBR | short | 14:35 | 22.68 | 22.8 | 22.47 | 15:02 | 22.47 | target | 1.69 | 2.35 | -0.65 | 26.0 | fit |
| best | 2026-10-20 | CRWV | short | 10:41 | 63.68 | 64.81 | 61.82 | 14:42 | 61.8 | target | 1.64 | 1.75 | -0.63 | 242.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 13 of 37 FIT losers (worst 37) were +0.5R first, 2 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 13:00 (8 trades, -7.05R) -> window parts.
- Market state: FIT by SPY day down [36, -0.103, -3.7], flat [81, 0.119, 9.65], up [140, 0.223, 31.194] -> SPY / QQQ gate parts.
- Exits: flatten [81, 0.109, 8.811], stop [67, -1.153, -77.278], target [109, 0.969, 105.611].
- Refire / stacking: 1st [99, 0.043, 4.268], 2nd [69, 0.225, 15.491], 3rd+ [89, 0.195, 17.385].

## FIT screen (replay of the FIT sessions, 19 sessions; 31 configurations)

Parent FIT replay: n 281, avg +0.066, w/o best +0.016, worst day -8.960.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-range-lo | day range so far <= 1.2 daily ATR | 135 | +0.231 | +0.187 | -6.510 | yes |
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 246 | +0.094 | +0.042 | -8.820 | yes |
| G-win-early90 | window ends 90 min earlier (1330) | 259 | +0.090 | +0.040 | -8.960 | yes |
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 280 | +0.085 | +0.039 | -8.960 |  |
| G-px20 | price >= $20 | 272 | +0.074 | +0.039 | -8.960 |  |
| G-atr-hi | daily ATR >= 2% of price (skip the slow names) | 274 | +0.075 | +0.026 | -8.960 |  |
| G-notfri | no Friday entries | 249 | +0.073 | +0.017 | -8.960 |  |
| G-win-early | window ends 30 min earlier (1430) | 272 | +0.069 | +0.018 | -8.960 |  |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 257 | +0.070 | +0.015 | -6.590 |  |
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 281 | +0.066 | +0.016 | -8.960 |  |
(top 10 of 29 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `L3-gap-slope-fromopen-FD-WB5` | day range so far <= 1.2 daily ATR | 192 / -0.204 / -0.229 / -25.990 | 149 / -0.123 / -0.239 / -22.540 | 4369 / -0.102 / -0.114 / -56.020 | 2810 / -0.106 / -0.119 / -66.250 | 1.6117 (1.9), 0.4603 (1.47) | **FAIL (check: PASS; 2y: FAIL worst-day)** |
| `L3-gap-slope-fromopen-FD-WB6` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 192 / -0.204 / -0.229 / -25.990 | 182 / -0.288 / -0.374 / -52.780 | 4369 / -0.102 / -0.114 / -56.020 | 3451 / -0.075 / -0.093 / -56.020 | -1.0154 (-0.44), 0.5765 (2.1) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: PASS)** |
| `L3-gap-slope-fromopen-FD-WB7` | day range so far <= 1.2 daily ATR + SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 192 / -0.204 / -0.229 / -25.990 | 154 / -0.324 / -0.460 / -52.540 | 4369 / -0.102 / -0.114 / -56.020 | 2486 / -0.093 / -0.115 / -66.250 | -0.8218 (-0.35), 0.663 (1.77) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: FAIL worst-day)** |

Educational only — not financial advice
