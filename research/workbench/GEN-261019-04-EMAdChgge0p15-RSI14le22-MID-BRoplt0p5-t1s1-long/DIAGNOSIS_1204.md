Educational only — not financial advice

# GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Graveyard (graveyard)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 266, 'avg': -0.288, 'wo': -0.448, 'worst': -99.06, 'total': -76.6}; FIT (sessions 2026-10-21..2026-11-13, 8 traded) {'n': 92, 'avg': 0.116, 'wo': -0.015, 'worst': -9.74, 'total': 10.6}; CHECK {'n': 174, 'avg': -0.501, 'wo': -0.808, 'worst': -99.06, 'total': -87.2}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [44, -0.0, -0.005], stop [141, -1.1, -155.127], target [81, 0.97, 78.54]; hour: 11 [231, -0.309, -71.299], 12 [35, -0.151, -5.294]; spy_day: down [195, -0.549, -107.019], flat [37, 0.054, 1.984], up [34, 0.837, 28.442]; dow: Fri [131, -0.751, -98.344], Mon [20, -0.435, -8.701], Thu [42, -0.158, -6.641], Tue [28, 0.267, 7.489], Wed [45, 0.658, 29.603]; nth_entry_symday: 1st [265, -0.285, -75.458], 2nd [1, -1.135, -1.135]

**FIT** — exit_reason: flatten [20, 0.37, 7.398], stop [32, -1.11, -35.531], target [40, 0.969, 38.76]; hour: 11 [64, 0.188, 12.006], 12 [28, -0.049, -1.379]; spy_day: down [57, 0.098, 5.558], flat [31, 0.184, 5.697], up [4, -0.157, -0.628]; dow: Fri [31, 0.023, 0.718], Thu [31, 0.093, 2.897], Tue [22, 0.331, 7.291], Wed [8, -0.035, -0.278]; nth_entry_symday: 1st [92, 0.116, 10.627]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-05 | BLDR | long | 11:01 | 66.45 | 65.94 | 67.57 | 11:11 | 65.68 | stop | -1.57 | 0.1 | -1.37 | 10.0 | fit |
| worst | 2026-11-20 | SVM | long | 11:02 | 6.6 | 6.52 | 6.81 | 14:26 | 6.51 | stop | -1.37 | None | None | 203.0 | check |
| worst | 2026-10-23 | WEN | long | 11:11 | 6.26 | 6.19 | 6.31 | 12:37 | 6.19 | stop | -1.32 | None | None | 86.0 | fit |
| worst | 2026-10-28 | EYE | long | 11:31 | 15.48 | 15.34 | 15.71 | 11:38 | 15.32 | stop | -1.27 | None | None | 7.0 | fit |
| worst | 2026-11-20 | FETH | long | 11:26 | 16.29 | 16.09 | 16.57 | 13:47 | 16.06 | stop | -1.25 | None | None | 141.0 | check |
| best | 2026-11-05 | UMC | long | 11:04 | 13.41 | 13.27 | 13.71 | 11:18 | 13.71 | target | 2.17 | 2.37 | -0.48 | 15.0 | fit |
| best | 2026-10-28 | SLS | long | 11:12 | 9.86 | 9.71 | 10.17 | 12:33 | 10.17 | target | 2.08 | None | None | 81.0 | fit |
| best | 2026-11-05 | KORU | long | 11:02 | 7.45 | 7.19 | 7.91 | 11:24 | 7.91 | target | 1.81 | 1.88 | -0.61 | 22.0 | fit |
| best | 2026-11-05 | GDS | long | 11:11 | 20.83 | 20.57 | 21.26 | 11:22 | 21.28 | target | 1.65 | None | None | 11.0 | fit |
| best | 2026-11-10 | UPST | long | 11:26 | 19.84 | 19.57 | 20.25 | 15:50 | 20.28 | target | 1.5 | 1.97 | -0.47 | 263.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 3 of 20 FIT losers (worst 20) were +0.5R first, 1 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 12:00 (28 trades, -1.38R) -> window parts.
- Market state: FIT by SPY day down [57, 0.098, 5.558], flat [31, 0.184, 5.697], up [4, -0.157, -0.628] -> SPY / QQQ gate parts.
- Exits: flatten [20, 0.37, 7.398], stop [32, -1.11, -35.531], target [40, 0.969, 38.76].
- Refire / stacking: 1st [92, 0.116, 10.627].

## FIT screen (replay of the FIT sessions, 18 sessions; 34 configurations)

Parent FIT replay: n 111, avg +0.163, w/o best +0.034, worst day -5.210.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-breadth_open-0.10 | tighten breadth_open < 0.5 -> 0.4 (0.10) | 68 | +0.297 | +0.108 | -5.210 | yes |
| G-range-lo | day range so far <= 1.2 daily ATR | 72 | +0.272 | +0.105 | -5.210 | yes |
| E-geom-holdtr | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 111 | +0.227 | +0.031 | -5.210 |  |
| G-breadth_open-0.05 | tighten breadth_open < 0.5 -> 0.45 (0.05) | 93 | +0.202 | +0.053 | -5.210 | yes |
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 92 | +0.203 | +0.051 | -5.210 | yes |
| G-win-early | window ends 30 min earlier (1230) | 106 | +0.189 | +0.059 | -5.210 | yes |
| G-emaDiff_chg3-10% | tighten emaDiff_chg3 >= 0.15 -> 0.165 (10%) | 102 | +0.173 | +0.053 | -5.210 |  |
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 111 | +0.163 | +0.034 | -5.210 |  |
| G-notmon | no Monday entries | 111 | +0.163 | +0.034 | -5.210 |  |
| G-adv2x | liquidity floor (min_adv) -> 50M | 111 | +0.163 | +0.034 | -5.210 |  |
(top 10 of 32 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long-WB1` | tighten breadth_open < 0.5 -> 0.4 (0.10) | 108 / -0.775 / -0.841 / -74.840 | 102 / -0.774 / -0.844 / -72.130 | 1652 / +0.041 / -0.014 / -25.530 | 1196 / +0.056 / -0.020 / -24.420 | 0.6018 (1.37), -0.0027 (-0.01) | **PASS** |
| `GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long-WB2` | day range so far <= 1.2 daily ATR | 108 / -0.775 / -0.841 / -74.840 | 102 / -0.751 / -0.823 / -73.750 | 1652 / +0.041 / -0.014 / -25.530 | 869 / +0.043 / +0.010 / -18.290 | 0.8839 (1.99), -0.13 (-0.42) | **PASS** |

Educational only — not financial advice
