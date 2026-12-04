Educational only — not financial advice

# NM-ETF-late-dip-di-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing H (primary)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint NM-ETF-late-dip-di-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 56, 'avg': -0.062, 'wo': -0.129, 'worst': -12.57, 'total': -3.5}; FIT (sessions 2026-10-19..2026-11-12, 10 traded) {'n': 19, 'avg': 0.296, 'wo': 0.288, 'worst': -0.63, 'total': 5.6}; CHECK {'n': 37, 'avg': -0.246, 'wo': -0.39, 'worst': -12.57, 'total': -9.1}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [19, -0.051, -0.961], stop [13, -1.054, -13.703], target [24, 0.467, 11.203]; hour: 14 [52, -0.106, -5.489], 15 [4, 0.507, 2.029]; spy_day: down [34, -0.253, -8.617], flat [14, 0.295, 4.128], up [8, 0.129, 1.029]; dow: Fri [16, -0.738, -11.805], Mon [14, 0.323, 4.528], Thu [12, 0.175, 2.099], Tue [7, 0.235, 1.645], Wed [7, 0.01, 0.073]; nth_entry_symday: 1st [56, -0.062, -3.46]

**FIT** — exit_reason: flatten [5, -0.132, -0.661], target [14, 0.449, 6.292]; hour: 14 [16, 0.282, 4.505], 15 [3, 0.375, 1.125]; spy_day: down [8, 0.381, 3.049], flat [4, 0.448, 1.79], up [7, 0.113, 0.791]; dow: Fri [2, 0.165, 0.33], Mon [4, 0.512, 2.047], Thu [8, 0.345, 2.757], Tue [1, 0.502, 0.502], Wed [4, -0.001, -0.006]; nth_entry_symday: 1st [19, 0.296, 5.631]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-30 | LABD | long | 14:10 | 6.03 | 5.83 | 6.14 | 15:51 | 5.83 | stop | -1.13 | 0.2 | -1.02 | 101.0 | check |
| worst | 2026-11-20 | SILJ | long | 14:16 | 18.74 | 18.44 | 18.92 | 15:55 | 18.43 | stop | -1.11 | 0.13 | -1.08 | 100.0 | check |
| worst | 2026-11-20 | SMH | long | 14:11 | 410.42 | 404.15 | 414.45 | 14:32 | 403.82 | stop | -1.09 | 0.08 | -1.05 | 21.0 | check |
| worst | 2026-11-20 | UPRO | long | 14:11 | 109.72 | 107.95 | 110.86 | 14:26 | 107.9 | stop | -1.06 | 0.03 | -1.23 | 15.0 | check |
| worst | 2026-11-20 | SPXL | long | 14:11 | 209.84 | 206.6 | 212.14 | 14:25 | 206.52 | stop | -1.06 | 0.1 | -1.03 | 15.0 | check |
| best | 2026-11-23 | SOXS | long | 15:00 | 50.96 | 48.56 | 53.13 | 15:11 | 53.21 | target | 0.9 | 1.0 | -0.16 | 10.0 | check |
| best | 2026-10-19 | SOXS | long | 14:12 | 46.25 | 45.52 | 46.74 | 14:26 | 46.74 | target | 0.67 | 0.81 | -0.12 | 13.0 | fit |
| best | 2026-11-24 | TZA | long | 14:16 | 51.32 | 50.51 | 51.86 | 14:52 | 51.87 | target | 0.66 | 0.73 | -0.13 | 36.0 | check |
| best | 2026-10-22 | TZA | long | 14:23 | 48.39 | 47.92 | 48.67 | 14:40 | 48.67 | target | 0.58 | 0.62 | -0.08 | 17.0 | fit |
| best | 2026-11-23 | SPXU | long | 14:06 | 39.44 | 38.87 | 39.75 | 14:11 | 39.75 | target | 0.54 | 0.72 | -0.07 | 5.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 4 FIT losers (worst 4) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 15:00 (3 trades, +1.12R) -> window parts.
- Market state: FIT by SPY day down [8, 0.381, 3.049], flat [4, 0.448, 1.79], up [7, 0.113, 0.791] -> SPY / QQQ gate parts.
- Exits: flatten [5, -0.132, -0.661], target [14, 0.449, 6.292].
- Refire / stacking: 1st [19, 0.296, 5.631].

## FIT screen (replay of the FIT sessions, 19 sessions; 34 configurations)

Parent FIT replay: n 25, avg +0.283, w/o best +0.244, worst day -0.750.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 8 | +0.487 | +0.484 | +0.480 |  |
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 14 | +0.428 | +0.404 | +0.490 | yes |
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 2 | +0.475 | – | +0.950 |  |
| G-adv2x | liquidity floor (min_adv) -> 190M | 18 | +0.347 | +0.319 | -0.140 | yes |
| G-notfri | no Friday entries | 23 | +0.292 | +0.250 | -0.750 |  |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 25 | +0.288 | +0.249 | -0.750 |  |
| G-ret3-20% | tighten ret3 <= -0.797712 -> -0.9573 (20%) | 11 | +0.301 | +0.230 | -0.140 |  |
| G-px20 | price >= $20 | 25 | +0.283 | +0.244 | -0.750 |  |
| G-atr-hi | daily ATR >= 2% of price (skip the slow names) | 25 | +0.283 | +0.244 | -0.750 |  |
| G-di_diff7-10% | tighten di_diff7 >= 0 -> 0.1 (10%) | 25 | +0.283 | +0.244 | -0.750 |  |
(top 10 of 32 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `NM-ETF-late-dip-di-long-WB5` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 37 / -0.254 / -0.353 / -11.880 | 29 / -0.340 / -0.489 / -11.880 | 458 / +0.151 / +0.114 / -6.480 | 285 / +0.118 / +0.047 / -6.480 | -0.0405 (-1.75), -0.2315 (-3.22) | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |
| `NM-ETF-late-dip-di-long-WB6` | liquidity floor (min_adv) -> 190M | 37 / -0.254 / -0.353 / -11.880 | 29 / -0.224 / -0.350 / -9.300 | 458 / +0.151 / +0.114 / -6.480 | 344 / +0.145 / +0.113 / -5.460 | 0.2642 (1.12), -0.1262 (-2.02) | **PASS** |

Educational only — not financial advice
