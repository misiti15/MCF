Educational only — not financial advice

# ST5-pdbrkup-short-mid-t05s1-FD — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing C (livelab)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint ST5-pdbrkup-short-mid-t05s1-FD --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 49, 'avg': -0.119, 'wo': -0.19, 'worst': -11.85, 'total': -5.8}; FIT (sessions 2026-10-13..2026-11-11, 5 traded) {'n': 6, 'avg': 0.543, 'wo': -0.006, 'worst': -1.02, 'total': 3.3}; CHECK {'n': 43, 'avg': -0.212, 'wo': -0.456, 'worst': -11.85, 'total': -9.1}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [18, -0.366, -6.587], stop [11, -1.058, -11.64], target [20, 0.619, 12.388]; hour: 9 [3, -0.906, -2.718], 10 [27, -0.307, -8.286], 11 [8, 0.331, 2.646], 12 [6, 0.476, 2.855], 13 [1, -0.227, -0.227], 14 [4, -0.027, -0.108]; spy_day: down [7, 0.099, 0.694], flat [20, 0.286, 5.723], up [22, -0.557, -12.256]; dow: Fri [21, -0.535, -11.235], Mon [18, 0.128, 2.304], Thu [4, 0.378, 1.513], Tue [4, 0.617, 2.47], Wed [2, -0.446, -0.892]; nth_entry_symday: 1st [34, -0.187, -6.365], 2nd [11, 0.076, 0.841], 3rd+ [4, -0.079, -0.314]

**FIT** — exit_reason: flatten [1, -0.135, -0.135], stop [1, -1.021, -1.021], target [4, 1.104, 4.415]; hour: 10 [4, 0.694, 2.775], 14 [2, 0.242, 0.484]; spy_day: down [2, 0.121, 0.242], flat [2, 1.709, 3.418], up [2, -0.201, -0.402]; dow: Fri [1, 0.619, 0.619], Thu [2, 0.121, 0.242], Tue [1, 3.289, 3.289], Wed [2, -0.446, -0.892]; nth_entry_symday: 1st [6, 0.543, 3.259]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-23 | IR | short | 10:05 | 81.71 | 82.34 | 81.31 | 10:30 | 82.46 | stop | -1.26 | 0.1 | -1.35 | 24.0 | check |
| worst | 2026-11-27 | CRCL | short | 09:55 | 48.68 | 49.65 | 47.95 | 11:12 | 49.69 | stop | -1.07 | 0.59 | -1.06 | 76.0 | check |
| worst | 2026-11-23 | RIOT | short | 10:01 | 17.57 | 18.11 | 17.47 | 10:20 | 18.12 | stop | -1.07 | 0.17 | -1.06 | 19.0 | check |
| worst | 2026-11-27 | HOOD | short | 10:15 | 66.61 | 67.89 | 66.04 | 11:25 | 67.92 | stop | -1.05 | 0.23 | -1.02 | 70.0 | check |
| worst | 2026-11-27 | MTZ | short | 10:40 | 154.83 | 158.21 | 153.43 | 11:45 | 158.29 | stop | -1.05 | 0.13 | -1.0 | 64.0 | check |
| best | 2026-10-13 | VFC | short | 10:12 | 16.14 | 16.19 | 15.98 | 10:25 | 15.98 | target | 3.29 | 3.78 | -0.84 | 13.0 | fit |
| best | 2026-11-19 | TQQQ | short | 11:41 | 53.72 | 54.74 | 52.84 | 11:50 | 52.8 | target | 0.85 | 1.17 | -0.11 | 9.0 | check |
| best | 2026-11-23 | MSTR | short | 10:26 | 88.53 | 90.41 | 87.23 | 10:46 | 87.23 | target | 0.69 | 0.73 | -0.36 | 21.0 | check |
| best | 2026-11-23 | CORZ | short | 10:30 | 13.04 | 13.36 | 12.82 | 10:51 | 12.82 | target | 0.67 | 0.73 | -0.2 | 20.0 | check |
| best | 2026-11-06 | GLXY | short | 14:50 | 13.93 | 14.35 | 13.67 | 15:54 | 13.66 | target | 0.62 | 0.71 | -0.3 | 64.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 1 of 2 FIT losers (worst 2) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 14:00 (2 trades, +0.48R) -> window parts.
- Market state: FIT by SPY day down [2, 0.121, 0.242], flat [2, 1.709, 3.418], up [2, -0.201, -0.402] -> SPY / QQQ gate parts.
- Exits: flatten [1, -0.135, -0.135], stop [1, -1.021, -1.021], target [4, 1.104, 4.415].
- Refire / stacking: 1st [6, 0.543, 3.259].

## FIT screen (replay of the FIT sessions, 22 sessions; 31 configurations)

Parent FIT replay: n 15, avg -0.294, w/o best -0.408, worst day -3.080.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 4 | +0.256 | +0.183 | -0.360 |  |
| G-win-late90 | window starts 90 min later (1120) | 5 | -0.023 | -0.147 | -1.140 |  |
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 2 | +0.054 | -0.363 | -0.360 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 15 | -0.147 | -0.219 | -2.130 | yes |
| E-refire-off | refire off (first qualifying bar per symbol-day) | 13 | -0.239 | -0.363 | -3.080 | yes |
| G-adv2x | liquidity floor (min_adv) -> 190M | 9 | -0.288 | -0.382 | -3.080 |  |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 15 | -0.294 | -0.408 | -3.080 |  |
| G-gapdir-against | gap against the trade (short: gap up; long: gap down) | 15 | -0.294 | -0.408 | -3.080 |  |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 15 | -0.294 | -0.408 | -3.080 |  |
| G-notmon | no Monday entries | 15 | -0.294 | -0.408 | -3.080 |  |
(top 10 of 29 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `ST5-pdbrkup-short-mid-t05s1-FD-WB1` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 71 / -0.380 / -0.636 / -31.430 | 56 / -0.306 / -0.341 / -14.640 | 444 / -0.069 / -0.096 / -9.990 | 431 / -0.067 / -0.081 / -7.490 | 1.64 (0.51), 0.0117 (0.12) | **PASS** |
| `ST5-pdbrkup-short-mid-t05s1-FD-WB2` | refire off (first qualifying bar per symbol-day) | 71 / -0.380 / -0.636 / -31.430 | 48 / -0.485 / -0.573 / -24.140 | 444 / -0.069 / -0.096 / -9.990 | 262 / -0.080 / -0.103 / -6.290 | 0.6227 (0.42), 0.0741 (0.84) | **FAIL (check: FAIL avgR; 2y: FAIL avgR)** |
| `ST5-pdbrkup-short-mid-t05s1-FD-WB3` | no-progress exit: out at entry + 30 min unless it has reached +0.5R + refire off (first qualifying bar per symbol-day) | 71 / -0.380 / -0.636 / -31.430 | 45 / -0.325 / -0.370 / -11.950 | 444 / -0.069 / -0.096 / -9.990 | 260 / -0.068 / -0.084 / -6.420 | 2.0625 (0.57), 0.1005 (0.82) | **PASS** |

Educational only — not financial advice
