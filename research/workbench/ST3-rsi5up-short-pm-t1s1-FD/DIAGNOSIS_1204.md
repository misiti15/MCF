Educational only — not financial advice

# ST3-rsi5up-short-pm-t1s1-FD — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing H (primary)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint ST3-rsi5up-short-pm-t1s1-FD --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 37, 'avg': 0.05, 'wo': -0.019, 'worst': -2.13, 'total': 1.8}; FIT (sessions 2026-10-22..2026-11-13, 7 traded) {'n': 15, 'avg': -0.032, 'wo': -0.101, 'worst': -2.13, 'total': -0.5}; CHECK {'n': 22, 'avg': 0.105, 'wo': -0.002, 'worst': -0.48, 'total': 2.3}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [28, -0.081, -2.259], stop [2, -1.075, -2.15], target [7, 0.892, 6.246]; hour: 9 [1, 0.719, 0.719], 10 [2, -0.499, -0.997], 11 [8, 0.277, 2.214], 12 [7, 0.056, 0.392], 13 [4, 0.023, 0.094], 14 [11, 0.029, 0.314], 15 [4, -0.225, -0.899]; spy_day: down [16, -0.022, -0.346], flat [12, 0.07, 0.835], up [9, 0.15, 1.348]; dow: Fri [14, -0.179, -2.502], Mon [11, 0.174, 1.913], Thu [4, 0.602, 2.407], Tue [1, -0.475, -0.475], Wed [7, 0.071, 0.494]; nth_entry_symday: 1st [37, 0.05, 1.837]

**FIT** — exit_reason: flatten [11, -0.016, -0.178], stop [2, -1.075, -2.15], target [2, 0.923, 1.846]; hour: 10 [1, -1.078, -1.078], 11 [1, 0.938, 0.938], 12 [3, 0.139, 0.417], 13 [1, 0.201, 0.201], 14 [6, -0.051, -0.304], 15 [3, -0.219, -0.656]; spy_day: down [10, -0.07, -0.696], flat [1, -1.078, -1.078], up [4, 0.323, 1.292]; dow: Fri [9, -0.284, -2.558], Thu [3, 0.791, 2.372], Wed [3, -0.099, -0.296]; nth_entry_symday: 1st [15, -0.032, -0.482]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-10-28 | RIOT | short | 10:35 | 13.27 | 13.61 | 12.98 | 13:53 | 13.61 | stop | -1.08 | 0.24 | -1.09 | 198.0 | fit |
| worst | 2026-11-13 | S | short | 12:41 | 21.9 | 22.29 | 21.55 | 15:14 | 22.29 | stop | -1.07 | 0.15 | -1.06 | 153.0 | fit |
| worst | 2026-11-23 | HBM | short | 11:50 | 17.67 | 17.99 | 17.33 | 15:55 | 17.9 | flatten | -0.76 | 0.05 | -0.97 | 245.0 | check |
| worst | 2026-11-27 | MP | short | 12:26 | 35.26 | 35.91 | 34.61 | 12:55 | 35.67 | flatten | -0.65 | 0.2 | -0.72 | 29.0 | check |
| worst | 2026-11-23 | IR | short | 11:52 | 82.47 | 83.19 | 81.83 | 15:55 | 82.81 | flatten | -0.5 | 0.53 | -0.95 | 244.0 | check |
| best | 2026-11-23 | AMD | short | 11:00 | 458.4 | 471.45 | 445.15 | 15:10 | 445.1 | target | 1.01 | 1.03 | -0.32 | 250.0 | check |
| best | 2026-11-23 | TPL | short | 14:06 | 262.77 | 267.38 | 258.34 | 15:19 | 258.34 | target | 0.95 | 1.02 | -0.18 | 73.0 | check |
| best | 2026-11-12 | DKNG | short | 11:40 | 19.22 | 19.59 | 18.87 | 15:28 | 18.84 | target | 0.94 | 1.35 | -0.37 | 227.0 | fit |
| best | 2026-11-05 | AMZN | short | 12:50 | 260.97 | 263.4 | 258.74 | 13:40 | 258.73 | target | 0.91 | 0.95 | -0.15 | 51.0 | fit |
| best | 2026-11-27 | GLXY | short | 12:15 | 11.89 | 12.3 | 11.52 | 12:53 | 11.51 | target | 0.9 | 1.5 | -0.12 | 38.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 7 FIT losers (worst 7) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 10:00 (1 trades, -1.08R) -> window parts.
- Market state: FIT by SPY day down [10, -0.07, -0.696], flat [1, -1.078, -1.078], up [4, 0.323, 1.292] -> SPY / QQQ gate parts.
- Exits: flatten [11, -0.016, -0.178], stop [2, -1.075, -2.15], target [2, 0.923, 1.846].
- Refire / stacking: 1st [15, -0.032, -0.482].

## FIT screen (replay of the FIT sessions, 17 sessions; 31 configurations)

Parent FIT replay: n 38, avg -0.176, w/o best -0.258, worst day -2.290.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-geom-t05s1 | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 38 | +0.033 | -0.039 | -1.900 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 38 | -0.050 | -0.100 | -1.150 | yes |
| G-adv2x | liquidity floor (min_adv) -> 190M | 24 | -0.080 | -0.176 | -3.250 | yes |
| E-ts60 | time stop: out at entry + 60 min | 38 | -0.112 | -0.159 | -1.190 | yes |
| G-win-late90 | window starts 90 min later (1120) | 33 | -0.099 | -0.180 | -2.190 | yes |
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 21 | -0.089 | -0.230 | -1.550 | yes |
| G-win-early | window ends 30 min earlier (1430) | 28 | -0.121 | -0.226 | -2.290 | yes |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 38 | -0.141 | -0.217 | -2.290 | yes |
| G-win-early90 | window ends 90 min earlier (1330) | 25 | -0.118 | -0.246 | -2.290 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 34 | -0.154 | -0.214 | -1.390 | yes |
(top 10 of 29 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `ST3-rsi5up-short-pm-t1s1-FD-WB1` | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 38 / +0.042 / -0.006 / -3.390 | 38 / +0.064 / -0.001 / -2.960 | 453 / -0.014 / -0.024 / -5.830 | 466 / -0.055 / -0.063 / -3.710 | 0.1196 (0.57), -0.0949 (-1.87) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |
| `ST3-rsi5up-short-pm-t1s1-FD-WB2` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 38 / +0.042 / -0.006 / -3.390 | 38 / -0.080 / -0.108 / -2.420 | 453 / -0.014 / -0.024 / -5.830 | 456 / -0.037 / -0.045 / -3.190 | -0.6621 (-1.31), -0.0517 (-0.82) | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
