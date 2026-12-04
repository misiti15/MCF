Educational only — not financial advice

# CWT12-flag-s1-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing C (livelab)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint CWT12-flag-s1-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 39, 'avg': -0.019, 'wo': -0.103, 'worst': -3.24, 'total': -0.7}; FIT (sessions 2026-10-13..2026-11-06, 11 traded) {'n': 20, 'avg': -0.213, 'wo': -0.303, 'worst': -3.24, 'total': -4.3}; CHECK {'n': 19, 'avg': 0.186, 'wo': 0.066, 'worst': -1.24, 'total': 3.5}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [5, -0.382, -1.911], stop [9, -1.169, -10.518], target [25, 0.468, 11.705]; hour: 10 [11, -0.161, -1.77], 11 [6, -0.406, -2.437], 12 [8, 0.063, 0.503], 13 [2, -0.057, -0.114], 14 [12, 0.258, 3.093]; spy_day: down [16, 0.276, 4.41], flat [9, -0.259, -2.333], up [14, -0.2, -2.801]; dow: Fri [10, 0.34, 3.4], Mon [5, -0.219, -1.093], Thu [10, -0.312, -3.117], Tue [6, -0.113, -0.68], Wed [8, 0.096, 0.766]; nth_entry_symday: 1st [39, -0.019, -0.724]

**FIT** — exit_reason: flatten [3, -0.31, -0.931], stop [6, -1.202, -7.212], target [11, 0.354, 3.89]; hour: 10 [9, 0.049, 0.444], 11 [4, -0.828, -3.313], 12 [2, -0.484, -0.969], 13 [2, -0.057, -0.114], 14 [3, -0.1, -0.301]; spy_day: down [5, 0.263, 1.314], flat [7, -0.265, -1.853], up [8, -0.464, -3.714]; dow: Fri [3, 0.091, 0.273], Mon [1, 0.279, 0.279], Thu [9, -0.404, -3.635], Tue [3, -0.053, -0.159], Wed [4, -0.253, -1.012]; nth_entry_symday: 1st [20, -0.213, -4.253]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-10-29 | SPHQ | long | 11:36 | 84.88 | 84.72 | 85.04 | 12:33 | 84.69 | stop | -1.43 | None | None | 57.0 | fit |
| worst | 2026-10-15 | CPB | long | 10:36 | 20.47 | 20.32 | 20.54 | 10:41 | 20.31 | stop | -1.26 | 0.24 | -1.13 | 4.0 | fit |
| worst | 2026-11-23 | CP | long | 10:35 | 91.23 | 90.74 | 91.45 | 11:40 | 90.69 | stop | -1.2 | 0.45 | -1.2 | 65.0 | check |
| worst | 2026-10-21 | BB | long | 12:40 | 9.5 | 9.36 | 9.55 | 15:00 | 9.35 | stop | -1.19 | 0.1 | -1.07 | 139.0 | fit |
| worst | 2026-10-15 | UPS | long | 11:04 | 98.3 | 97.78 | 98.38 | 11:49 | 97.76 | stop | -1.14 | 0.12 | -1.02 | 45.0 | fit |
| best | 2026-11-20 | QID | long | 14:17 | 73.59 | 72.86 | 74.21 | 14:25 | 74.2 | target | 0.83 | 0.88 | -0.05 | 9.0 | check |
| best | 2026-11-04 | ADSK | long | 10:25 | 267.95 | 266.08 | 269.42 | 10:39 | 269.45 | target | 0.77 | 0.9 | -0.26 | 14.0 | fit |
| best | 2026-11-20 | SQQQ | long | 14:17 | 55.69 | 54.89 | 56.32 | 14:26 | 56.33 | target | 0.77 | 1.0 | -0.18 | 9.0 | check |
| best | 2026-11-20 | SPXU | long | 14:17 | 44.87 | 44.43 | 45.21 | 14:25 | 45.21 | target | 0.76 | 0.99 | -0.18 | 8.0 | check |
| best | 2026-11-10 | CLX | long | 12:25 | 108.53 | 107.76 | 109.09 | 12:51 | 109.15 | target | 0.72 | 1.59 | -0.3 | 26.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 8 FIT losers (worst 8) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 11:00 (4 trades, -3.31R) -> window parts.
- Market state: FIT by SPY day down [5, 0.263, 1.314], flat [7, -0.265, -1.853], up [8, -0.464, -3.714] -> SPY / QQQ gate parts.
- Exits: flatten [3, -0.31, -0.931], stop [6, -1.202, -7.212], target [11, 0.354, 3.89].
- Refire / stacking: 1st [20, -0.213, -4.253].

## FIT screen (replay of the FIT sessions, 19 sessions; 30 configurations)

Parent FIT replay: n 78, avg +0.014, w/o best -0.023, worst day -2.790.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 31 | +0.107 | +0.020 | -2.790 | yes |
| G-gapdir-against | gap against the trade (short: gap up; long: gap down) | 35 | +0.089 | +0.026 | -1.650 | yes |
| G-notfri | no Friday entries | 64 | +0.057 | +0.015 | -1.960 | yes |
| E-geom-holdtr | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 69 | +0.067 | -0.013 | -3.450 | yes |
| G-win-early90 | window ends 90 min earlier (1330) | 59 | +0.050 | +0.002 | -2.790 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 78 | +0.034 | -0.002 | -2.790 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 69 | +0.031 | -0.002 | -2.480 |  |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 86 | +0.022 | +0.001 | -2.330 |  |
| E-ts60 | time stop: out at entry + 60 min | 78 | +0.027 | -0.010 | -2.790 |  |
| E-geom-t1s1 | exit geometry t05s1 -> t1s1 (1R target / 1R stop) | 76 | +0.033 | -0.017 | -2.530 |  |
(top 10 of 28 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `CWT12-flag-s1-long-WB1` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 21 / -0.172 / -0.331 / -1.430 | 13 / -0.071 / -0.323 / -1.430 | 1016 / -0.057 / -0.066 / -6.300 | 344 / -0.062 / -0.077 / -5.610 | 0.2077 (1.45), 0.1169 (1.78) | **PASS** |
| `CWT12-flag-s1-long-WB2` | gap against the trade (short: gap up; long: gap down) | 21 / -0.172 / -0.331 / -1.430 | 10 / -0.333 / -0.423 / -1.320 | 1016 / -0.057 / -0.066 / -6.300 | 495 / -0.053 / -0.067 / -4.500 | 0.0225 (0.12), 0.102 (1.66) | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |

Educational only — not financial advice
