Educational only — not financial advice

# CWT05-flush-m05-v5-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing H (primary)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint CWT05-flush-m05-v5-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 31, 'avg': -0.016, 'wo': -0.072, 'worst': -1.51, 'total': -0.5}; FIT (sessions 2026-10-13..2026-11-13, 10 traded) {'n': 18, 'avg': 0.039, 'wo': -0.055, 'worst': -1.51, 'total': 0.7}; CHECK {'n': 13, 'avg': -0.093, 'wo': -0.192, 'worst': -1.17, 'total': -1.2}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [1, -0.055, -0.055], stop [10, -1.175, -11.753], target [20, 0.565, 11.301]; hour: 10 [6, -0.194, -1.164], 11 [2, 0.353, 0.706], 12 [8, -0.069, -0.549], 13 [6, 0.159, 0.953], 14 [5, -0.169, -0.843], 15 [4, 0.097, 0.389]; spy_day: down [9, -0.311, -2.802], flat [10, -0.129, -1.293], up [12, 0.299, 3.587]; dow: Fri [4, 0.245, 0.98], Mon [5, 0.173, 0.865], Thu [8, 0.045, 0.363], Tue [10, -0.237, -2.375], Wed [4, -0.085, -0.341]; nth_entry_symday: 1st [31, -0.016, -0.508]

**FIT** — exit_reason: flatten [1, -0.055, -0.055], stop [5, -1.212, -6.059], target [12, 0.568, 6.811]; hour: 10 [6, -0.194, -1.164], 12 [5, 0.093, 0.465], 13 [3, 0.46, 1.381], 14 [1, -1.508, -1.508], 15 [3, 0.507, 1.522]; spy_day: down [4, -0.217, -0.869], flat [8, -0.075, -0.603], up [6, 0.361, 2.168]; dow: Fri [3, 0.709, 2.127], Mon [3, 0.507, 1.522], Thu [5, -0.055, -0.273], Tue [6, -0.271, -1.626], Wed [1, -1.054, -1.054]; nth_entry_symday: 1st [18, 0.039, 0.696]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-03 | PCAR | long | 14:51 | 102.39 | 101.67 | 102.71 | 15:13 | 101.36 | stop | -1.51 | 0.31 | -1.37 | 22.0 | fit |
| worst | 2026-10-13 | ARES | long | 10:20 | 115.29 | 114.54 | 115.88 | 11:46 | 114.43 | stop | -1.22 | 0.95 | -1.04 | 86.0 | fit |
| worst | 2026-11-05 | TTE | long | 12:17 | 90.19 | 89.74 | 90.46 | 13:30 | 89.7 | stop | -1.2 | 0.14 | -1.05 | 74.0 | fit |
| worst | 2026-11-24 | ADM | long | 14:40 | 66.22 | 65.6 | 66.28 | 14:47 | 65.53 | stop | -1.17 | 0.03 | -1.36 | 7.0 | check |
| worst | 2026-11-20 | IWV | long | 14:41 | 395.91 | 393.93 | 396.85 | 15:24 | 393.85 | stop | -1.15 | None | None | 43.0 | check |
| best | 2026-12-02 | CELH | long | 14:50 | 31.81 | 31.64 | 32.31 | 14:53 | 32.31 | target | 2.96 | 3.19 | -1.14 | 3.0 | check |
| best | 2026-11-10 | MSFT | long | 12:55 | 529.51 | 526.24 | 532.45 | 13:31 | 532.5 | target | 0.88 | 1.09 | -0.05 | 35.0 | fit |
| best | 2026-10-13 | XLF | long | 10:17 | 54.88 | 54.75 | 54.99 | 10:25 | 55.0 | target | 0.8 | 1.08 | -0.24 | 8.0 | fit |
| best | 2026-11-06 | ORCL | long | 13:00 | 113.73 | 111.94 | 115.08 | 13:46 | 115.15 | target | 0.74 | 0.84 | -0.7 | 46.0 | fit |
| best | 2026-11-13 | MTUM | long | 10:31 | 67.35 | 66.81 | 67.75 | 13:57 | 67.75 | target | 0.72 | 0.75 | -0.78 | 206.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 2 of 7 FIT losers (worst 7) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 14:00 (1 trades, -1.51R) -> window parts.
- Market state: FIT by SPY day down [4, -0.217, -0.869], flat [8, -0.075, -0.603], up [6, 0.361, 2.168] -> SPY / QQQ gate parts.
- Exits: flatten [1, -0.055, -0.055], stop [5, -1.212, -6.059], target [12, 0.568, 6.811].
- Refire / stacking: 1st [18, 0.039, 0.696].

## FIT screen (replay of the FIT sessions, 24 sessions; 30 configurations)

Parent FIT replay: n 55, avg +0.082, w/o best +0.051, worst day -1.270.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-gapdir-against | gap against the trade (short: gap up; long: gap down) | 28 | +0.260 | +0.222 | -1.060 | yes |
| G-qqq-with | QQQ from open on the trade's side | 30 | +0.168 | +0.119 | -1.090 | yes |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 34 | +0.152 | +0.107 | -1.090 | yes |
| G-adv2x | liquidity floor (min_adv) -> 190M | 32 | +0.139 | +0.116 | -1.110 | yes |
| E-geom-t1s1 | exit geometry t05s1 -> t1s1 (1R target / 1R stop) | 53 | +0.148 | +0.098 | -2.140 | yes |
| G-ext-fo | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 43 | +0.117 | +0.089 | -1.270 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 55 | +0.116 | +0.088 | -1.690 | yes |
| E-geom-t05s05 | exit geometry t05s1 -> t05s05 (0.5R target / 0.5R stop) | 37 | +0.133 | +0.059 | -2.210 | yes |
| G-notmon | no Monday entries | 48 | +0.089 | +0.053 | -1.270 |  |
| G-win-late | window starts 30 min later (1020) | 55 | +0.083 | +0.051 | -1.270 |  |
(top 10 of 28 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `CWT05-flush-m05-v5-long-WB1` | gap against the trade (short: gap up; long: gap down) | 22 / +0.073 / +0.009 / -2.250 | 12 / +0.167 / +0.102 / -1.130 | 817 / -0.070 / -0.079 / -12.890 | 403 / -0.101 / -0.110 / -11.640 | 0.0436 (0.21), 0.0538 (0.77) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |
| `CWT05-flush-m05-v5-long-WB2` | QQQ from open on the trade's side | 22 / +0.073 / +0.009 / -2.250 | 11 / +0.087 / -0.001 / -2.250 | 817 / -0.070 / -0.079 / -12.890 | 463 / -0.073 / -0.090 / -13.240 | -0.0717 (-0.33), 0.0775 (1.1) | **PASS** |

Educational only — not financial advice
