Educational only — not financial advice

# GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing F (testingf)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 80, 'avg': -0.094, 'wo': -0.422, 'worst': -10.07, 'total': -7.5}; FIT (sessions 2026-10-27..2026-11-06, 6 traded) {'n': 54, 'avg': 0.178, 'wo': -0.202, 'worst': -10.07, 'total': 9.6}; CHECK {'n': 26, 'avg': -0.659, 'wo': -0.768, 'worst': -6.21, 'total': -17.1}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [17, -0.138, -2.351], stop [31, -1.142, -35.406], target [32, 0.945, 30.228]; hour: 10 [54, -0.181, -9.799], 11 [26, 0.087, 2.27]; spy_day: down [26, 0.587, 15.267], flat [22, -0.626, -13.774], up [32, -0.282, -9.022]; dow: Fri [9, 0.048, 0.436], Mon [27, 0.525, 14.165], Thu [21, -0.775, -16.282], Tue [8, -0.463, -3.706], Wed [15, -0.143, -2.142]; nth_entry_symday: 1st [80, -0.094, -7.529]

**FIT** — exit_reason: flatten [10, -0.194, -1.94], stop [14, -1.167, -16.332], target [30, 0.929, 27.874]; hour: 10 [36, -0.02, -0.706], 11 [18, 0.573, 10.308]; spy_day: down [26, 0.587, 15.267], flat [16, -0.587, -9.398], up [12, 0.311, 3.734]; dow: Fri [3, 0.953, 2.859], Mon [26, 0.587, 15.267], Thu [14, -0.719, -10.067], Tue [2, 0.335, 0.669], Wed [9, 0.097, 0.875]; nth_entry_symday: 1st [54, 0.178, 9.602]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-27 | THRM | short | 10:56 | 30.87 | 31.02 | 30.38 | 11:48 | 31.06 | stop | -1.42 | None | None | 52.0 | check |
| worst | 2026-10-29 | WLTH | short | 10:57 | 10.45 | 10.56 | 10.31 | 11:31 | 10.58 | stop | -1.37 | None | None | 34.0 | fit |
| worst | 2026-10-29 | ONON | short | 10:51 | 32.44 | 32.57 | 31.99 | 11:02 | 32.59 | stop | -1.31 | 0.45 | -1.21 | 11.0 | fit |
| worst | 2026-11-02 | VYLR | short | 10:57 | 72.39 | 73.13 | 71.65 | 13:43 | 73.29 | stop | -1.27 | None | None | 166.0 | fit |
| worst | 2026-10-29 | RUM | short | 10:57 | 5.64 | 5.71 | 5.53 | 11:10 | 5.71 | stop | -1.27 | None | None | 14.0 | fit |
| best | 2026-11-06 | BBWI | short | 10:51 | 21.73 | 21.87 | 21.38 | 12:53 | 21.38 | target | 2.49 | 2.74 | -0.87 | 122.0 | fit |
| best | 2026-11-02 | GDS | short | 11:01 | 22.49 | 22.82 | 22.02 | 14:06 | 22.02 | target | 1.41 | None | None | 185.0 | fit |
| best | 2026-11-02 | ERX | short | 11:01 | 123.22 | 124.25 | 121.75 | 11:24 | 121.71 | target | 1.41 | None | None | 23.0 | fit |
| best | 2026-11-24 | VSNT | short | 10:51 | 35.34 | 35.62 | 34.98 | 15:37 | 34.98 | target | 1.27 | None | None | 286.0 | check |
| best | 2026-11-02 | ASST | short | 11:00 | 21.79 | 22.37 | 21.12 | 14:02 | 21.12 | target | 1.15 | 1.25 | -0.17 | 181.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 4 of 13 FIT losers (worst 13) were +0.5R first, 1 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 10:00 (36 trades, -0.71R) -> window parts.
- Market state: FIT by SPY day down [26, 0.587, 15.267], flat [16, -0.587, -9.398], up [12, 0.311, 3.734] -> SPY / QQQ gate parts.
- Exits: flatten [10, -0.194, -1.94], stop [14, -1.167, -16.332], target [30, 0.929, 27.874].
- Refire / stacking: 1st [54, 0.178, 9.602].

## FIT screen (replay of the FIT sessions, 9 sessions; 36 configurations)

Parent FIT replay: n 70, avg +0.065, w/o best -0.229, worst day -4.260.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 14 | +0.661 | +0.475 | +0.960 |  |
| G-gapdir-against | gap against the trade (short: gap up; long: gap down) | 36 | +0.357 | -0.185 | -3.280 | yes |
| E-geom-t05s1 | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 70 | +0.108 | -0.011 | -1.220 | yes |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 70 | +0.132 | -0.120 | -2.500 | yes |
| E-geom-holdtr | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 70 | +0.226 | -0.284 | -7.090 |  |
| G-notfri | no Friday entries | 64 | +0.120 | -0.182 | -4.260 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 75 | +0.112 | -0.198 | -7.030 | yes |
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 48 | +0.182 | -0.271 | -3.120 |  |
| G-breadth_open-0.05 | tighten breadth_open > 0.5 -> 0.55 (0.05) | 60 | +0.120 | -0.218 | -4.260 | yes |
| G-flow_shift-10% | tighten flow_shift <= -0.96 -> -1.056 (10%) | 51 | +0.092 | -0.194 | -2.390 | yes |
(top 10 of 34 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short-WB1` | gap against the trade (short: gap up; long: gap down) | 41 / -0.473 / -0.489 / -5.570 | 23 / -0.192 / -0.282 / -2.320 | 2209 / +0.033 / -0.004 / -26.560 | 1089 / +0.024 / -0.004 / -26.560 | 1.8707 (2.36), -0.2042 (-0.49) | **PASS** |
| `GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short-WB2` | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 41 / -0.473 / -0.489 / -5.570 | 41 / -0.418 / -0.440 / -5.570 | 2209 / +0.033 / -0.004 / -26.560 | 2215 / +0.009 / -0.010 / -20.140 | 0.2797 (0.9), -0.231 (-0.66) | **FAIL (check: PASS; 2y: FAIL avgR)** |

Educational only — not financial advice
