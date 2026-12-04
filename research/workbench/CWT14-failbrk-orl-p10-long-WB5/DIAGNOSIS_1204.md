Educational only — not financial advice

# CWT14-failbrk-orl-p10-long-WB5 — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing D (testingd)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint CWT14-failbrk-orl-p10-long-WB5 --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 256, 'avg': 0.094, 'wo': 0.084, 'worst': -2.21, 'total': 24.1}; FIT (sessions 2026-11-17..2026-11-25, 6 traded) {'n': 121, 'avg': 0.066, 'wo': -0.011, 'worst': -2.21, 'total': 8.0}; CHECK {'n': 135, 'avg': 0.119, 'wo': 0.107, 'worst': -0.52, 'total': 16.1}. Proven (avg R > 0 and w/o best day > 0): **yes** -> exit / frequency parts only.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [39, -0.343, -13.369], stop [16, -1.061, -16.978], target [201, 0.271, 54.436]; hour: 10 [174, 0.111, 19.324], 11 [69, 0.127, 8.775], 12 [13, -0.308, -4.01]; spy_day: down [76, 0.104, 7.914], flat [77, 0.054, 4.168], up [103, 0.117, 12.007]; dow: Fri [28, 0.123, 3.444], Mon [76, 0.068, 5.168], Thu [25, 0.193, 4.837], Tue [27, -0.086, -2.315], Wed [100, 0.13, 12.955]; nth_entry_symday: 1st [256, 0.094, 24.089]

**FIT** — exit_reason: flatten [16, -0.473, -7.566], stop [10, -1.052, -10.524], target [95, 0.274, 26.058]; hour: 10 [74, 0.037, 2.735], 11 [35, 0.233, 8.162], 12 [12, -0.244, -2.929]; spy_day: down [76, 0.104, 7.914], flat [24, -0.134, -3.21], up [21, 0.155, 3.265]; dow: Fri [1, 0.197, 0.197], Mon [23, -0.096, -2.21], Tue [5, -0.359, -1.794], Wed [92, 0.128, 11.776]; nth_entry_symday: 1st [121, 0.066, 7.969]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-12-01 | LII | long | 11:16 | 345.36 | 339.95 | 346.83 | 11:26 | 339.17 | stop | -1.18 | 0.13 | -1.03 | 10.0 | check |
| worst | 2026-11-17 | VEEV | long | 10:06 | 296.74 | 292.0 | 297.12 | 11:19 | 291.67 | stop | -1.1 | 0.13 | -1.05 | 73.0 | fit |
| worst | 2026-12-01 | CNM | long | 12:00 | 43.62 | 42.95 | 43.98 | 15:51 | 42.92 | stop | -1.08 | 0.18 | -1.01 | 231.0 | check |
| worst | 2026-11-30 | FISV | long | 10:20 | 60.01 | 59.0 | 60.31 | 12:15 | 58.96 | stop | -1.07 | 0.02 | -1.04 | 114.0 | check |
| worst | 2026-11-23 | ZS | long | 10:26 | 229.79 | 223.34 | 230.79 | 10:49 | 223.01 | stop | -1.07 | 0.02 | -1.07 | 23.0 | fit |
| best | 2026-12-03 | SMCI | long | 10:41 | 25.79 | 25.03 | 26.34 | 10:57 | 26.35 | target | 0.71 | 0.77 | -0.54 | 17.0 | check |
| best | 2026-11-18 | PAYX | long | 10:21 | 113.14 | 111.91 | 113.9 | 11:47 | 113.9 | target | 0.61 | 0.66 | -0.11 | 86.0 | fit |
| best | 2026-11-18 | UPRO | long | 11:26 | 124.57 | 121.73 | 126.28 | 12:23 | 126.3 | target | 0.6 | 0.6 | -0.28 | 57.0 | fit |
| best | 2026-11-18 | SSO | long | 11:26 | 62.54 | 61.6 | 63.07 | 12:23 | 63.08 | target | 0.56 | 0.63 | -0.29 | 57.0 | fit |
| best | 2026-11-18 | SPXL | long | 11:26 | 238.54 | 232.97 | 241.65 | 12:23 | 241.66 | target | 0.55 | 0.59 | -0.3 | 57.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 26 FIT losers (worst 26) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 12:00 (12 trades, -2.93R) -> window parts.
- Market state: FIT by SPY day down [76, 0.104, 7.914], flat [24, -0.134, -3.21], up [21, 0.155, 3.265] -> SPY / QQQ gate parts.
- Exits: flatten [16, -0.473, -7.566], stop [10, -1.052, -10.524], target [95, 0.274, 26.058].
- Refire / stacking: 1st [121, 0.066, 7.969].

## FIT screen (replay of the FIT sessions, 7 sessions; 6 configurations)

Parent FIT replay: n 165, avg +0.101, w/o best +0.058, worst day -3.730.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 178 | +0.109 | +0.057 | -3.410 |  |
| E-trail | add a 1R trail once +1R (trail_r 1, trail_after_r 1) | 165 | +0.101 | +0.058 | -3.730 |  |
| E-ts60 | time stop: out at entry + 60 min | 165 | +0.021 | +0.001 | -3.080 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 153 | -0.049 | -0.066 | -4.970 |  |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 140 | -0.063 | -0.081 | -4.720 |  |
(top 10 of 5 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

No copy: no part met the FIT pick rule (FIT n, +0.02R avg and w/o-best-day not worse).

Educational only — not financial advice
