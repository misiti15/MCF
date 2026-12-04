Educational only — not financial advice

# CWT09-gapdn-bounce-g10-lowerhalf-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing A (testing2)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint CWT09-gapdn-bounce-g10-lowerhalf-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 29, 'avg': -0.178, 'wo': -0.365, 'worst': -3.09, 'total': -5.2}; FIT (sessions 2026-10-12..2026-10-30, 6 traded) {'n': 17, 'avg': 0.004, 'wo': -0.3, 'worst': -2.61, 'total': 0.1}; CHECK {'n': 12, 'avg': -0.436, 'wo': -0.634, 'worst': -3.09, 'total': -5.2}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [16, 0.561, 8.978], stop [13, -1.088, -14.141]; hour: 10 [18, -0.243, -4.37], 11 [11, -0.072, -0.793]; spy_day: down [8, 0.712, 5.694], flat [6, 0.022, 0.13], up [15, -0.732, -10.987]; dow: Fri [4, 0.992, 3.97], Mon [11, -0.118, -1.302], Thu [9, -0.388, -3.496], Tue [2, -0.625, -1.249], Wed [3, -1.029, -3.086]; nth_entry_symday: 1st [29, -0.178, -5.163]

**FIT** — exit_reason: flatten [11, 0.621, 6.833], stop [6, -1.128, -6.767]; hour: 10 [11, 0.273, 3.004], 11 [6, -0.49, -2.938]; spy_day: down [4, 0.992, 3.97], flat [5, -0.058, -0.291], up [8, -0.452, -3.613]; dow: Fri [4, 0.992, 3.97], Mon [8, -0.292, -2.337], Thu [3, -0.106, -0.317], Tue [2, -0.625, -1.249]; nth_entry_symday: 1st [17, 0.004, 0.066]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-10-26 | EWZ | short | 10:41 | 32.83 | 32.92 | None | 10:44 | 32.94 | stop | -1.48 | 0.44 | -1.64 | 3.0 | fit |
| worst | 2026-11-12 | USD | short | 10:30 | 57.25 | 58.1 | None | 10:51 | 58.2 | stop | -1.15 | None | None | 21.0 | check |
| worst | 2026-10-13 | CIFR | short | 10:31 | 10.94 | 11.32 | None | 12:17 | 11.33 | stop | -1.08 | 0.03 | -1.13 | 106.0 | fit |
| worst | 2026-10-26 | ITUB | short | 11:21 | 7.52 | 7.79 | None | 15:27 | 7.79 | stop | -1.08 | 0.22 | -1.0 | 246.0 | fit |
| worst | 2026-10-26 | ILF | short | 10:56 | 32.76 | 33.22 | None | 11:34 | 33.23 | stop | -1.07 | None | None | 39.0 | fit |
| best | 2026-10-26 | ARCO | short | 10:41 | 7.36 | 7.45 | None | 15:55 | 7.08 | flatten | 2.99 | None | None | 315.0 | fit |
| best | 2026-10-30 | TECL | short | 10:46 | 178.56 | 182.0 | None | 15:55 | 172.96 | flatten | 1.62 | 3.97 | -0.39 | 309.0 | fit |
| best | 2026-10-30 | DELL | short | 10:30 | 431.5 | 441.08 | None | 15:55 | 422.19 | flatten | 0.96 | 1.91 | -0.53 | 325.0 | fit |
| best | 2026-11-16 | SOXL | short | 11:01 | 50.72 | 52.65 | None | 15:55 | 48.92 | flatten | 0.92 | 1.22 | -0.82 | 295.0 | check |
| best | 2026-10-30 | SOXL | short | 10:46 | 80.38 | 84.19 | None | 15:55 | 76.84 | flatten | 0.92 | 2.66 | -0.26 | 309.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 5 FIT losers (worst 5) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 11:00 (6 trades, -2.94R) -> window parts.
- Market state: FIT by SPY day down [4, 0.992, 3.97], flat [5, -0.058, -0.291], up [8, -0.452, -3.613] -> SPY / QQQ gate parts.
- Exits: flatten [11, 0.621, 6.833], stop [6, -1.128, -6.767].
- Refire / stacking: 1st [17, 0.004, 0.066].

## FIT screen (replay of the FIT sessions, 15 sessions; 26 configurations)

Parent FIT replay: n 22, avg +0.441, w/o best +0.002, worst day -6.170.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-qqq-with | QQQ from open on the trade's side | 16 | +1.063 | +0.666 | +0.290 | yes |
| G-notmon | no Monday entries | 17 | +0.934 | +0.517 | -1.120 | yes |
| G-px20 | price >= $20 | 18 | +0.828 | +0.402 | -2.100 | yes |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 13 | +0.714 | -0.048 | -1.100 |  |
| G-atr-hi | daily ATR >= 2% of price (skip the slow names) | 21 | +0.517 | +0.074 | -6.170 | yes |
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 16 | +0.547 | +0.040 | -4.730 | yes |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 22 | +0.450 | +0.014 | -5.100 |  |
| G-win-early | window ends 30 min earlier (1430) | 22 | +0.441 | +0.002 | -6.170 |  |
| G-win-early90 | window ends 90 min earlier (1330) | 22 | +0.441 | +0.002 | -6.170 |  |
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 22 | +0.441 | +0.002 | -6.170 |  |
(top 10 of 24 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `CWT09-gapdn-bounce-g10-lowerhalf-short-WB1` | QQQ from open on the trade's side | 44 / -0.230 / -0.448 / -5.400 | 24 / +0.106 / -0.112 / -2.060 | 532 / +0.016 / -0.072 / -5.560 | 304 / -0.064 / -0.090 / -5.930 | 0.9744 (1.81), -0.1198 (-0.64) | **FAIL (check: PASS; 2y: FAIL avgR)** |
| `CWT09-gapdn-bounce-g10-lowerhalf-short-WB2` | no Monday entries | 44 / -0.230 / -0.448 / -5.400 | 41 / -0.227 / -0.468 / -5.400 | 532 / +0.016 / -0.072 / -5.560 | 474 / +0.077 / -0.022 / -5.560 | 0.0608 (0.4), 0.1192 (3.94) | **PASS** |

Educational only — not financial advice
