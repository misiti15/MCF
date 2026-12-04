Educational only — not financial advice

# NS1-rsidip-rsi5pop-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing G (testing)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint NS1-rsidip-rsi5pop-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 43, 'avg': -0.008, 'wo': -0.075, 'worst': -3.15, 'total': -0.4}; FIT (sessions 2026-10-09..2026-11-06, 9 traded) {'n': 19, 'avg': -0.022, 'wo': -0.154, 'worst': -1.14, 'total': -0.4}; CHECK {'n': 24, 'avg': 0.002, 'wo': -0.128, 'worst': -3.15, 'total': 0.1}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [3, -0.385, -1.155], stop [10, -1.056, -10.557], target [32, 0.384, 12.289]; hour: 10 [23, -0.118, -2.715], 11 [22, 0.15, 3.292]; spy_day: down [6, -0.442, -2.655], flat [16, -0.139, -2.225], up [23, 0.237, 5.457]; dow: Fri [12, 0.143, 1.721], Mon [8, 0.086, 0.688], Thu [3, -0.111, -0.333], Tue [14, -0.159, -2.227], Wed [8, 0.091, 0.729]; nth_entry_symday: 1st [42, -0.018, -0.766], 2nd [3, 0.448, 1.343]

**FIT** — exit_reason: stop [5, -1.063, -5.316], target [16, 0.365, 5.837]; hour: 10 [10, 0.021, 0.213], 11 [11, 0.028, 0.308]; spy_day: down [2, -1.095, -2.191], flat [5, 0.034, 0.172], up [14, 0.181, 2.54]; dow: Fri [11, 0.123, 1.349], Thu [3, -0.111, -0.333], Tue [4, 0.316, 1.262], Wed [3, -0.586, -1.757]; nth_entry_symday: 1st [18, -0.046, -0.822], 2nd [3, 0.448, 1.343]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-24 | UPRO | long | 10:06 | 117.82 | 116.34 | 119.85 | 10:25 | 116.19 | stop | -1.14 | 0.4 | -1.13 | 19.0 | check |
| worst | 2026-10-16 | OC | long | 11:10 | 115.9 | 114.88 | 116.45 | 11:41 | 114.8 | stop | -1.14 | 0.35 | -1.05 | 30.0 | fit |
| worst | 2026-11-16 | BROS | long | 11:30 | 37.02 | 36.43 | 37.35 | 12:18 | 36.4 | stop | -1.08 | 0.03 | -1.01 | 48.0 | check |
| worst | 2026-11-24 | SPXL | long | 10:06 | 225.41 | 222.73 | 229.44 | 10:24 | 222.7 | stop | -1.05 | 0.45 | -1.01 | 18.0 | check |
| worst | 2026-11-04 | TZA | long | 10:35 | 45.41 | 44.92 | 45.67 | 10:41 | 44.92 | stop | -1.05 | 0.18 | -1.11 | 6.0 | fit |
| best | 2026-12-02 | TEM | long | 11:22 | 62.82 | 61.51 | 63.69 | 15:12 | 63.68 | target | 0.65 | 0.69 | -0.24 | 230.0 | check |
| best | 2026-12-02 | AAOI | long | 11:00 | 41.97 | 40.65 | 42.83 | 15:27 | 42.87 | target | 0.64 | 0.71 | -0.54 | 267.0 | check |
| best | 2026-10-09 | XBI | long | 11:20 | 152.28 | 151.22 | 152.87 | 11:36 | 152.88 | target | 0.55 | 0.69 | -0.07 | 15.0 | fit |
| best | 2026-10-09 | GILD | long | 11:20 | 149.16 | 148.32 | 149.61 | 11:32 | 149.61 | target | 0.51 | 0.6 | -0.13 | 12.0 | fit |
| best | 2026-10-09 | XBI | long | 11:21 | 152.32 | 151.22 | 152.87 | 11:36 | 152.89 | target | 0.48 | 0.62 | -0.09 | 15.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 1 of 5 FIT losers (worst 5) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 10:00 (10 trades, +0.21R) -> window parts.
- Market state: FIT by SPY day down [2, -1.095, -2.191], flat [5, 0.034, 0.172], up [14, 0.181, 2.54] -> SPY / QQQ gate parts.
- Exits: stop [5, -1.063, -5.316], target [16, 0.365, 5.837].
- Refire / stacking: 1st [18, -0.046, -0.822], 2nd [3, 0.448, 1.343].

## FIT screen (replay of the FIT sessions, 21 sessions; 28 configurations)

Parent FIT replay: n 34, avg -0.055, w/o best -0.125, worst day -2.720.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 9 | +0.184 | +0.037 | -1.680 |  |
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 27 | +0.035 | -0.020 | -2.720 | yes |
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 17 | +0.043 | -0.050 | -2.720 | yes |
| G-notmon | no Monday entries | 31 | +0.028 | -0.038 | -2.290 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 34 | +0.015 | -0.046 | -1.560 | yes |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 26 | +0.022 | -0.061 | -2.720 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 35 | +0.016 | -0.061 | -2.210 | yes |
| G-range-lo | day range so far <= 1.2 daily ATR | 20 | +0.014 | -0.067 | -1.110 | yes |
| E-ts60 | time stop: out at entry + 60 min | 34 | -0.014 | -0.079 | -2.180 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 34 | -0.030 | -0.096 | -3.170 | yes |
(top 10 of 26 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `NS1-rsidip-rsi5pop-long-WB1` | entry on the trade side of VWAP (short below VWAP; long above) | 39 / +0.055 / -0.057 / -4.380 | 36 / +0.018 / -0.116 / -4.380 | 378 / +0.026 / +0.007 / -2.630 | 313 / +0.051 / +0.030 / -2.310 | -0.1226 (-1.91), 0.0348 (1.01) | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |
| `NS1-rsidip-rsi5pop-long-WB2` | daily ATR <= 4% of price (skip the wildest names) | 39 / +0.055 / -0.057 / -4.380 | 7 / +0.060 / -0.010 / -0.790 | 378 / +0.026 / +0.007 / -2.630 | 94 / -0.088 / -0.119 / -2.200 | -0.1421 (-0.29), -0.0971 (-1.35) | **FAIL (check: FAIL (only 7 trades: no evidence); 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
