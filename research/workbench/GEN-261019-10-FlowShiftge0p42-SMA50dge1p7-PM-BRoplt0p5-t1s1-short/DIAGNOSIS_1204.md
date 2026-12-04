Educational only — not financial advice

# GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRoplt0p5-t1s1-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing F (testingf)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRoplt0p5-t1s1-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 163, 'avg': 0.037, 'wo': -0.029, 'worst': -9.02, 'total': 6.0}; FIT (sessions 2026-10-19..2026-11-12, 9 traded) {'n': 64, 'avg': 0.061, 'wo': -0.123, 'worst': -9.02, 'total': 3.9}; CHECK {'n': 99, 'avg': 0.021, 'wo': -0.027, 'worst': -4.18, 'total': 2.0}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [97, 0.065, 6.339], stop [30, -1.117, -33.496], target [36, 0.92, 33.113]; hour: 13 [110, 0.032, 3.467], 14 [52, 0.026, 1.374], 15 [1, 1.115, 1.115]; spy_day: down [73, 0.094, 6.871], flat [81, -0.068, -5.532], up [9, 0.513, 4.617]; dow: Fri [38, -0.141, -5.353], Mon [53, -0.055, -2.93], Thu [24, 0.525, 12.611], Tue [19, 0.326, 6.188], Wed [29, -0.157, -4.56]; nth_entry_symday: 1st [163, 0.037, 5.956]

**FIT** — exit_reason: flatten [28, 0.124, 3.465], stop [16, -1.097, -17.56], target [20, 0.901, 18.019]; hour: 13 [48, 0.081, 3.898], 14 [15, -0.073, -1.088], 15 [1, 1.115, 1.115]; spy_day: down [17, 0.249, 4.238], flat [38, -0.13, -4.93], up [9, 0.513, 4.617]; dow: Fri [9, -0.487, -4.385], Mon [7, -0.283, -1.983], Thu [20, 0.752, 15.04], Tue [8, 0.221, 1.764], Wed [20, -0.326, -6.511]; nth_entry_symday: 1st [64, 0.061, 3.925]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-30 | MRNA | short | 14:36 | 239.95 | 244.68 | 236.42 | 15:50 | 249.0 | stop | -1.94 | 0.29 | -2.04 | 74.0 | check |
| worst | 2026-10-28 | TXRH | short | 13:08 | 173.74 | 175.14 | 172.77 | 13:40 | 175.45 | stop | -1.29 | -0.09 | -1.09 | 32.0 | fit |
| worst | 2026-10-28 | ECHO | short | 13:06 | 90.32 | 91.62 | 89.54 | 13:13 | 91.88 | stop | -1.24 | 0.03 | -1.2 | 7.0 | fit |
| worst | 2026-11-20 | SDS | short | 14:26 | 65.46 | 65.82 | 64.74 | 14:31 | 65.84 | stop | -1.16 | 0.05 | -1.12 | 5.0 | check |
| worst | 2026-10-30 | SPXU | short | 14:26 | 36.52 | 36.72 | 36.25 | 14:52 | 36.73 | stop | -1.16 | 0.15 | -0.99 | 26.0 | fit |
| best | 2026-11-05 | SDS | short | 13:08 | 58.85 | 59.11 | 58.46 | 13:10 | 58.46 | target | 1.48 | 1.92 | 0.0 | 2.0 | fit |
| best | 2026-11-05 | GLW | short | 14:52 | 106.22 | 107.67 | 104.17 | 15:30 | 104.17 | target | 1.4 | 1.71 | -0.21 | 38.0 | fit |
| best | 2026-11-20 | TTWO | short | 14:37 | 212.42 | 215.24 | 208.48 | 14:51 | 208.37 | target | 1.39 | 2.0 | -0.92 | 14.0 | check |
| best | 2026-11-05 | JBL | short | 14:52 | 245.66 | 248.36 | 242.06 | 15:13 | 242.05 | target | 1.32 | 1.57 | -0.33 | 21.0 | fit |
| best | 2026-11-05 | KLAC | short | 14:52 | 136.9 | 138.69 | 134.59 | 15:08 | 134.56 | target | 1.28 | 1.49 | -0.34 | 16.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 6 of 24 FIT losers (worst 24) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 14:00 (15 trades, -1.09R) -> window parts.
- Market state: FIT by SPY day down [17, 0.249, 4.238], flat [38, -0.13, -4.93], up [9, 0.513, 4.617] -> SPY / QQQ gate parts.
- Exits: flatten [28, 0.124, 3.465], stop [16, -1.097, -17.56], target [20, 0.901, 18.019].
- Refire / stacking: 1st [64, 0.061, 3.925].

## FIT screen (replay of the FIT sessions, 19 sessions; 35 configurations)

Parent FIT replay: n 113, avg -0.003, w/o best -0.101, worst day -9.560.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 5 | +0.369 | – | +1.850 |  |
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 57 | +0.157 | -0.017 | -4.270 | yes |
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 21 | +0.114 | +0.024 | -1.230 |  |
| G-ext-fo | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 58 | +0.107 | +0.027 | -2.900 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 147 | +0.136 | -0.002 | -7.670 | yes |
| G-range-lo | day range so far <= 1.2 daily ATR | 73 | +0.050 | -0.059 | -7.990 | yes |
| G-notfri | no Friday entries | 99 | +0.042 | -0.065 | -9.560 | yes |
| E-geom-t05s1 | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 154 | +0.053 | -0.086 | -11.300 | yes |
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 43 | +0.068 | -0.121 | -3.460 |  |
| G-flow_shift-10% | tighten flow_shift >= 0.42 -> 0.462 (10%) | 108 | +0.010 | -0.075 | -6.770 |  |
(top 10 of 33 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRoplt0p5-t1s1-short-WB1` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 100 / -0.075 / -0.160 / -11.090 | 26 / +0.034 / – / +0.890 | 3484 / +0.005 / -0.025 / -72.490 | 1348 / -0.043 / -0.060 / -30.230 | 1.192 (0.61), -0.308 (-0.56) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |
| `GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRoplt0p5-t1s1-short-WB2` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 100 / -0.075 / -0.160 / -11.090 | 27 / -0.131 / -0.173 / -3.220 | 3484 / +0.005 / -0.025 / -72.490 | 1856 / -0.038 / -0.044 / -22.180 | 0.5596 (0.34), -0.358 (-0.72) | **FAIL (check: FAIL avgR; 2y: FAIL avgR)** |

Educational only — not financial advice
