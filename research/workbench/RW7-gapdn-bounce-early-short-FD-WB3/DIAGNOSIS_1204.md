Educational only — not financial advice

# RW7-gapdn-bounce-early-short-FD-WB3 — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing E (testinge)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint RW7-gapdn-bounce-early-short-FD-WB3 --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 194, 'avg': -0.176, 'wo': -0.257, 'worst': -21.33, 'total': -34.2}; FIT (sessions 2026-11-17..2026-11-24, 5 traded) {'n': 151, 'avg': -0.09, 'wo': -0.187, 'worst': -21.33, 'total': -13.6}; CHECK {'n': 43, 'avg': -0.48, 'wo': -0.527, 'worst': -18.18, 'total': -20.6}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [77, -0.016, -1.259], stop [68, -1.105, -75.169], target [49, 0.862, 42.231]; hour: 10 [39, -0.162, -6.328], 11 [79, -0.353, -27.897], 12 [71, -0.031, -2.176], 13 [5, 0.441, 2.204]; spy_day: down [101, 0.077, 7.756], flat [56, -0.422, -23.611], up [37, -0.496, -18.342]; dow: Fri [19, 0.634, 12.047], Mon [6, -0.38, -2.282], Thu [23, -0.034, -0.783], Tue [97, -0.242, -23.499], Wed [49, -0.402, -19.68]; nth_entry_symday: 1st [194, -0.176, -34.196]

**FIT** — exit_reason: flatten [56, 0.02, 1.119], stop [49, -1.121, -54.949], target [46, 0.875, 40.257]; hour: 10 [29, -0.066, -1.915], 11 [48, -0.281, -13.488], 12 [69, -0.005, -0.374], 13 [5, 0.441, 2.204]; spy_day: down [101, 0.077, 7.756], flat [50, -0.427, -21.33]; dow: Fri [16, 0.725, 11.608], Thu [23, -0.034, -0.783], Tue [95, -0.241, -22.903], Wed [17, -0.088, -1.495]; nth_entry_symday: 1st [151, -0.09, -13.573]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-17 | CVLT | short | 12:45 | 137.99 | 140.29 | 136.07 | 13:21 | 140.87 | stop | -1.29 | None | None | 36.0 | fit |
| worst | 2026-11-19 | PSA | short | 12:25 | 326.33 | 328.3 | 324.8 | 13:35 | 328.66 | stop | -1.27 | 0.23 | -1.02 | 70.0 | fit |
| worst | 2026-11-19 | UNF | short | 11:37 | 227.95 | 230.35 | 226.03 | 13:31 | 230.86 | stop | -1.26 | 0.22 | -1.09 | 114.0 | fit |
| worst | 2026-11-17 | MS | short | 12:06 | 183.09 | 183.72 | 180.84 | 15:32 | 183.79 | stop | -1.26 | 0.92 | -1.01 | 206.0 | fit |
| worst | 2026-11-18 | SCCO | short | 11:06 | 145.9 | 146.84 | 142.51 | 12:25 | 147.0 | stop | -1.26 | 2.59 | -1.18 | 79.0 | fit |
| best | 2026-11-18 | VHT | short | 12:01 | 337.14 | 338.42 | 335.0 | 14:07 | 334.99 | target | 1.64 | None | None | 126.0 | fit |
| best | 2026-11-24 | TXN | short | 12:57 | 264.88 | 268.39 | 259.42 | 15:37 | 259.26 | target | 1.54 | 1.72 | -0.24 | 161.0 | fit |
| best | 2026-11-20 | ZS | short | 10:56 | 199.41 | 202.25 | 195.95 | 12:01 | 195.91 | target | 1.21 | 1.46 | -0.6 | 64.0 | fit |
| best | 2026-11-18 | ASST | short | 10:55 | 18.04 | 18.56 | 17.42 | 11:37 | 17.42 | target | 1.2 | 1.29 | -0.42 | 42.0 | fit |
| best | 2026-11-20 | DT | short | 10:55 | 44.8 | 45.42 | 44.07 | 12:02 | 44.04 | target | 1.18 | 1.3 | -0.14 | 66.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 8 of 55 FIT losers (worst 55) were +0.5R first, 2 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 11:00 (48 trades, -13.49R) -> window parts.
- Market state: FIT by SPY day down [101, 0.077, 7.756], flat [50, -0.427, -21.33] -> SPY / QQQ gate parts.
- Exits: flatten [56, 0.02, 1.119], stop [49, -1.121, -54.949], target [46, 0.875, 40.257].
- Refire / stacking: 1st [151, -0.09, -13.573].

## FIT screen (replay of the FIT sessions, 6 sessions; 30 configurations)

Parent FIT replay: n 138, avg -0.132, w/o best -0.336, worst day -27.000.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-geom-t1s05 | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 72 | +0.228 | -0.022 | -6.790 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 175 | +0.060 | -0.063 | -18.790 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 112 | -0.005 | -0.109 | -6.670 | yes |
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 40 | +0.002 | -0.262 | -7.650 |  |
| E-ts60 | time stop: out at entry + 60 min | 105 | -0.097 | -0.223 | -5.370 | yes |
| G-win-early90 | window ends 90 min earlier (1130) | 49 | -0.053 | -0.302 | -9.450 |  |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 115 | -0.068 | -0.307 | -16.620 | yes |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 113 | -0.123 | -0.277 | -9.390 |  |
| G-win-late90 | window starts 90 min later (1120) | 112 | -0.126 | -0.276 | -17.900 |  |
| E-geom-t05s1 | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 156 | -0.159 | -0.277 | -21.070 |  |
(top 10 of 28 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `RW7-gapdn-bounce-early-short-FD-WB3-WB1` | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 23 / -0.471 / -0.751 / -6.590 | 14 / -0.893 / -1.089 / -4.370 | 4135 / -0.001 / -0.011 / -43.080 | 2262 / +0.025 / +0.003 / -30.120 | -0.3348 (-0.38), 0.1764 (0.54) | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |
| `RW7-gapdn-bounce-early-short-FD-WB3-WB2` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 23 / -0.471 / -0.751 / -6.590 | 32 / -0.320 / -0.491 / -6.740 | 4135 / -0.001 / -0.011 / -43.080 | 4238 / -0.003 / -0.012 / -43.300 | 0.1158 (0.63), -0.0251 (-0.21) | **PASS** |

Educational only — not financial advice
