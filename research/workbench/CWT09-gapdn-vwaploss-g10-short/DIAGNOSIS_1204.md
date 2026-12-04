Educational only — not financial advice

# CWT09-gapdn-vwaploss-g10-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing G (testing)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint CWT09-gapdn-vwaploss-g10-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 35, 'avg': 0.212, 'wo': 0.02, 'worst': -3.1, 'total': 7.4}; FIT (sessions 2026-10-13..2026-11-11, 9 traded) {'n': 16, 'avg': 0.313, 'wo': 0.224, 'worst': -1.37, 'total': 5.0}; CHECK {'n': 19, 'avg': 0.127, 'wo': -0.34, 'worst': -3.1, 'total': 2.4}. Proven (avg R > 0 and w/o best day > 0): **yes** -> exit / frequency parts only.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [28, 0.527, 14.758], stop [7, -1.049, -7.341]; hour: 10 [25, -0.073, -1.832], 11 [4, 0.851, 3.404], 12 [5, 1.16, 5.798], 13 [1, 0.048, 0.048]; spy_day: down [14, 0.274, 3.836], flat [7, -0.243, -1.701], up [14, 0.377, 5.283]; dow: Fri [7, 0.221, 1.547], Mon [6, 0.055, 0.332], Thu [11, 0.791, 8.698], Tue [3, -0.814, -2.441], Wed [8, -0.09, -0.719]; nth_entry_symday: 1st [35, 0.212, 7.417]

**FIT** — exit_reason: flatten [14, 0.51, 7.138], stop [2, -1.066, -2.132]; hour: 10 [13, 0.366, 4.764], 11 [2, 0.097, 0.194], 13 [1, 0.048, 0.048]; spy_day: down [7, 0.532, 3.727], flat [5, -0.031, -0.153], up [4, 0.358, 1.432]; dow: Fri [6, 0.249, 1.495], Mon [1, 1.243, 1.243], Thu [4, 0.438, 1.751], Tue [2, -0.684, -1.368], Wed [3, 0.628, 1.885]; nth_entry_symday: 1st [16, 0.313, 5.006]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-10-13 | CIFR | short | 10:31 | 10.94 | 11.32 | None | 12:17 | 11.33 | stop | -1.08 | 0.03 | -1.13 | 106.0 | fit |
| worst | 2026-11-24 | SHOE | short | 10:47 | 11.08 | 11.65 | None | 12:27 | 11.67 | stop | -1.07 | None | None | 100.0 | check |
| worst | 2026-11-06 | SOXS | short | 11:37 | 70.25 | 73.07 | None | 12:36 | 73.17 | stop | -1.05 | 0.12 | -1.21 | 60.0 | fit |
| worst | 2026-12-03 | DXCM | short | 10:30 | 71.29 | 73.93 | None | 11:24 | 74.0 | stop | -1.04 | 0.09 | -1.02 | 54.0 | check |
| worst | 2026-11-25 | USD | short | 10:32 | 35.01 | 36.66 | None | 12:18 | 36.7 | stop | -1.04 | None | None | 106.0 | check |
| best | 2026-12-03 | ASST | short | 11:35 | 12.94 | 13.32 | None | 15:55 | 11.75 | flatten | 3.1 | 3.37 | -0.29 | 260.0 | check |
| best | 2026-12-03 | GBTC | short | 12:30 | 41.15 | 41.52 | None | 15:56 | 40.4 | flatten | 2.0 | 4.92 | -0.05 | 205.0 | check |
| best | 2026-10-26 | ARCO | short | 11:00 | 7.29 | 7.45 | None | 15:55 | 7.08 | flatten | 1.24 | None | None | 295.0 | fit |
| best | 2026-12-03 | MSTR | short | 12:26 | 72.47 | 73.86 | None | 15:55 | 71.03 | flatten | 1.02 | 2.27 | -0.22 | 210.0 | check |
| best | 2026-11-18 | HY | short | 12:10 | 18.51 | 21.2 | None | 15:55 | 15.75 | flatten | 1.02 | None | None | 225.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 2 FIT losers (worst 2) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 13:00 (1 trades, +0.05R) -> window parts.
- Market state: FIT by SPY day down [7, 0.532, 3.727], flat [5, -0.031, -0.153], up [4, 0.358, 1.432] -> SPY / QQQ gate parts.
- Exits: flatten [14, 0.51, 7.138], stop [2, -1.066, -2.132].
- Refire / stacking: 1st [16, 0.313, 5.006].

## FIT screen (replay of the FIT sessions, 22 sessions; 7 configurations)

Parent FIT replay: n 63, avg +0.107, w/o best +0.023, worst day -4.870.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 63 | +0.173 | +0.097 | -1.720 | yes |
| E-trail | add a 1R trail once +1R (trail_r 1, trail_after_r 1) | 63 | +0.140 | +0.038 | -4.870 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 63 | +0.116 | +0.053 | -1.890 |  |
| E-ts60 | time stop: out at entry + 60 min | 63 | +0.114 | +0.045 | -3.160 |  |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 124 | +0.014 | -0.057 | -8.430 |  |
(top 10 of 5 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `CWT09-gapdn-vwaploss-g10-short-WB5` | SPY exit: out when SPY moves 0.3% against the lot | 22 / +0.219 / -0.095 / -2.050 | 22 / +0.139 / -0.185 / -1.360 | 580 / +0.037 / -0.038 / -8.210 | 579 / -0.049 / -0.057 / -5.150 | -0.2497 (-0.71), -0.2091 (-0.98) | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR)** |
| `CWT09-gapdn-vwaploss-g10-short-WB6` | add a 1R trail once +1R (trail_r 1, trail_after_r 1) | 22 / +0.219 / -0.095 / -2.050 | 22 / +0.234 / -0.060 / -2.050 | 580 / +0.037 / -0.038 / -8.210 | 580 / +0.003 / -0.052 / -8.210 | 0.0479 (0.48), -0.0828 (-1.46) | **FAIL (check: PASS; 2y: FAIL avgR)** |
| `CWT09-gapdn-vwaploss-g10-short-WB7` | SPY exit: out when SPY moves 0.3% against the lot + add a 1R trail once +1R (trail_r 1, trail_after_r 1) | 22 / +0.219 / -0.095 / -2.050 | 22 / +0.155 / -0.149 / -0.760 | 580 / +0.037 / -0.038 / -8.210 | 579 / -0.061 / -0.069 / -5.150 | -0.2018 (-0.58), -0.2379 (-1.11) | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
