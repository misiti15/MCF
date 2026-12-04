Educational only — not financial advice

# L3-gap-slope-rsi5hi-FD — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Graveyard (graveyard)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint L3-gap-slope-rsi5hi-FD --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 579, 'avg': -0.351, 'wo': -0.4, 'worst': -219.08, 'total': -203.3}; FIT (sessions 2026-10-13..2026-11-05, 16 traded) {'n': 90, 'avg': 0.043, 'wo': -0.053, 'worst': -3.62, 'total': 3.9}; CHECK {'n': 489, 'avg': -0.424, 'wo': -0.489, 'worst': -219.08, 'total': -207.2}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [147, -0.438, -64.446], stop [212, -1.103, -233.812], target [220, 0.432, 94.952]; hour: 9 [1, 0.261, 0.261], 10 [15, 0.093, 1.395], 11 [107, 0.048, 5.115], 12 [196, -0.553, -108.33], 13 [168, -0.569, -95.609], 14 [91, -0.073, -6.628], 15 [1, 0.492, 0.492]; spy_day: down [45, -0.103, -4.614], flat [100, 0.018, 1.76], up [434, -0.462, -200.451]; dow: Fri [19, 0.083, 1.572], Mon [35, 0.169, 5.899], Thu [95, 0.183, 17.376], Tue [90, -0.018, -1.619], Wed [340, -0.666, -226.533]; nth_entry_symday: 1st [416, -0.354, -147.458], 2nd [125, -0.379, -47.347], 3rd+ [38, -0.224, -8.5]

**FIT** — exit_reason: flatten [5, -0.22, -1.099], stop [24, -1.092, -26.219], target [61, 0.512, 31.225]; hour: 10 [9, 0.22, 1.984], 11 [40, 0.27, 10.808], 12 [24, 0.025, 0.595], 13 [6, -0.467, -2.805], 14 [10, -0.717, -7.166], 15 [1, 0.492, 0.492]; spy_day: down [14, -0.242, -3.385], flat [45, 0.021, 0.963], up [31, 0.204, 6.329]; dow: Fri [10, 0.144, 1.442], Mon [22, 0.307, 6.755], Thu [24, 0.046, 1.114], Tue [29, -0.087, -2.522], Wed [5, -0.576, -2.881]; nth_entry_symday: 1st [77, 0.065, 5.025], 2nd [10, 0.007, 0.071], 3rd+ [3, -0.396, -1.189]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-25 | RGLD | short | 12:36 | 235.32 | 236.95 | 232.69 | 12:55 | 237.6 | stop | -1.47 | 0.43 | -1.26 | 19.0 | check |
| worst | 2026-11-25 | PWB | short | 13:18 | 131.94 | 132.82 | 130.57 | 13:47 | 133.1 | stop | -1.39 | None | None | 29.0 | check |
| worst | 2026-11-25 | SPRX | short | 12:48 | 28.06 | 28.71 | 27.6 | 13:48 | 28.92 | stop | -1.37 | None | None | 60.0 | check |
| worst | 2026-11-25 | GLTR | short | 13:21 | 145.8 | 147.03 | 145.36 | 15:09 | 147.4 | stop | -1.36 | None | None | 108.0 | check |
| worst | 2026-10-13 | TTMI | short | 14:31 | 113.53 | 115.32 | 112.27 | 15:38 | 115.84 | stop | -1.32 | 0.58 | -1.33 | 67.0 | fit |
| best | 2026-10-20 | OKLO | short | 10:41 | 28.12 | 28.36 | 27.55 | 11:37 | 27.55 | target | 2.37 | 2.57 | -0.33 | 55.0 | fit |
| best | 2026-12-01 | REF | short | 13:41 | 19.87 | 20.09 | 19.58 | 14:12 | 19.55 | target | 1.3 | None | None | 31.0 | check |
| best | 2026-11-18 | NAIL | short | 12:20 | 32.31 | 33.02 | 31.64 | 14:23 | 31.64 | target | 0.93 | None | None | 123.0 | check |
| best | 2026-11-27 | VRTX | short | 11:47 | 532.39 | 535.53 | 529.62 | 12:37 | 529.28 | target | 0.86 | 1.1 | -0.98 | 49.0 | check |
| best | 2026-10-26 | EWZ | short | 11:36 | 33.93 | 34.11 | 33.77 | 11:58 | 33.77 | target | 0.84 | 1.73 | -0.32 | 22.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 2 of 18 FIT losers (worst 18) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 14:00 (10 trades, -7.17R) -> window parts.
- Market state: FIT by SPY day down [14, -0.242, -3.385], flat [45, 0.021, 0.963], up [31, 0.204, 6.329] -> SPY / QQQ gate parts.
- Exits: flatten [5, -0.22, -1.099], stop [24, -1.092, -26.219], target [61, 0.512, 31.225].
- Refire / stacking: 1st [77, 0.065, 5.025], 2nd [10, 0.007, 0.071], 3rd+ [3, -0.396, -1.189].

## FIT screen (replay of the FIT sessions, 18 sessions; 31 configurations)

Parent FIT replay: n 207, avg -0.116, w/o best -0.144, worst day -17.360.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 6 | +0.482 | – | +2.890 |  |
| E-geom-t05s05 | exit geometry t05s1 -> t05s05 (0.5R target / 0.5R stop) | 98 | +0.273 | -0.086 | -2.330 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 153 | +0.078 | -0.037 | -3.020 | yes |
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 37 | +0.033 | -0.015 | -2.220 |  |
| G-win-late90 | window starts 90 min later (1120) | 212 | -0.017 | -0.069 | -13.170 | yes |
| G-px20 | price >= $20 | 204 | +0.004 | -0.101 | -15.440 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 176 | -0.022 | -0.096 | -3.700 | yes |
| E-ts60 | time stop: out at entry + 60 min | 207 | -0.057 | -0.071 | -3.700 | yes |
| G-range-lo | day range so far <= 1.2 daily ATR | 142 | -0.039 | -0.091 | -17.580 | yes |
| E-refire-off | refire off (first qualifying bar per symbol-day) | 186 | -0.047 | -0.127 | -11.470 | yes |
(top 10 of 29 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `L3-gap-slope-rsi5hi-FD-WB6` | exit geometry t05s1 -> t05s05 (0.5R target / 0.5R stop) | 224 / +0.023 / -0.117 / -18.030 | 120 / +0.075 / -0.383 / -8.450 | 3626 / -0.033 / -0.054 / -59.340 | 1678 / -0.113 / -0.132 / -49.010 | 0.2756 (0.17), -0.2001 (-0.54) | **FAIL (check: FAIL w/o-best; 2y: FAIL avgR w/o-best)** |
| `L3-gap-slope-rsi5hi-FD-WB7` | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 224 / +0.023 / -0.117 / -18.030 | 171 / -0.049 / -0.247 / -11.280 | 3626 / -0.033 / -0.054 / -59.340 | 3172 / -0.041 / -0.065 / -48.960 | -0.968 (-0.83), -0.0267 (-0.19) | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |
| `L3-gap-slope-rsi5hi-FD-WB8` | exit geometry t05s1 -> t05s05 (0.5R target / 0.5R stop) + R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 224 / +0.023 / -0.117 / -18.030 | 108 / -0.051 / -0.348 / -9.850 | 3626 / -0.033 / -0.054 / -59.340 | 1551 / -0.126 / -0.144 / -41.020 | -0.7591 (-0.6), -0.2203 (-0.58) | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
