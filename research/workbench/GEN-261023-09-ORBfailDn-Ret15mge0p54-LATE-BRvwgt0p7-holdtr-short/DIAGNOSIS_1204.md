Educational only — not financial advice

# GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-BRvwgt0p7-holdtr-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing E (testinge)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-BRvwgt0p7-holdtr-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 82, 'avg': 0.149, 'wo': 0.069, 'worst': -0.69, 'total': 12.2}; FIT (sessions 2026-11-09..2026-11-23, 2 traded) {'n': 13, 'avg': 0.183, 'wo': -0.231, 'worst': -0.69, 'total': 2.4}; CHECK {'n': 69, 'avg': 0.143, 'wo': 0.036, 'worst': 1.62, 'total': 9.8}. Proven (avg R > 0 and w/o best day > 0): **yes** -> exit / frequency parts only.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [78, 0.207, 16.137], stop [4, -0.98, -3.921]; hour: 14 [80, 0.146, 11.683], 15 [2, 0.266, 0.532]; spy_day: flat [27, 0.279, 7.527], up [55, 0.085, 4.689]; dow: Mon [13, 0.183, 2.381], Tue [24, 0.342, 8.218], Wed [45, 0.036, 1.616]; nth_entry_symday: 1st [82, 0.149, 12.215]

**FIT** — exit_reason: flatten [10, 0.611, 6.107], stop [3, -1.242, -3.727]; hour: 14 [13, 0.183, 2.381]; spy_day: flat [3, -0.231, -0.692], up [10, 0.307, 3.073]; dow: Mon [13, 0.183, 2.381]; nth_entry_symday: 1st [13, 0.183, 2.381]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-09 | IAU | short | 14:42 | 77.72 | 77.91 | None | 15:22 | 77.92 | stop | -1.26 | 1.11 | -1.05 | 40.0 | fit |
| worst | 2026-11-09 | GLDM | short | 14:42 | 81.79 | 82.02 | None | 15:22 | 82.03 | stop | -1.24 | 0.88 | -1.01 | 41.0 | fit |
| worst | 2026-11-09 | GLD | short | 14:42 | 379.0 | 380.02 | None | 15:22 | 380.05 | stop | -1.22 | 0.97 | -1.05 | 40.0 | fit |
| worst | 2026-11-25 | NFLX | short | 14:16 | 59.15 | 59.66 | None | 15:56 | 59.55 | flatten | -0.82 | 0.26 | -0.83 | 99.0 | check |
| worst | 2026-11-23 | DG | short | 14:30 | 133.1 | 134.44 | None | 15:56 | 133.93 | flatten | -0.64 | 0.19 | -0.89 | 86.0 | fit |
| best | 2026-11-09 | LUV | short | 14:42 | 46.86 | 47.04 | None | 15:57 | 46.25 | flatten | 3.29 | 4.47 | -0.81 | 74.0 | fit |
| best | 2026-11-09 | KGC | short | 14:42 | 23.19 | 23.4 | None | 15:56 | 22.82 | flatten | 1.72 | 1.86 | -0.1 | 74.0 | fit |
| best | 2026-11-25 | BLDR | short | 14:15 | 62.08 | 62.88 | None | 15:55 | 60.99 | flatten | 1.34 | 1.67 | -0.28 | 100.0 | check |
| best | 2026-11-25 | JHX | short | 14:31 | 29.35 | 29.65 | None | 15:55 | 28.93 | flatten | 1.34 | 1.67 | -0.07 | 84.0 | check |
| best | 2026-11-24 | ON | short | 14:17 | 62.94 | 63.95 | None | 15:58 | 61.64 | flatten | 1.27 | 1.55 | -0.22 | 101.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 4 of 7 FIT losers (worst 7) were +0.5R first, 1 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 14:00 (13 trades, +2.38R) -> window parts.
- Market state: FIT by SPY day flat [3, -0.231, -0.692], up [10, 0.307, 3.073] -> SPY / QQQ gate parts.
- Exits: flatten [10, 0.611, 6.107], stop [3, -1.242, -3.727].
- Refire / stacking: 1st [13, 0.183, 2.381].

## FIT screen (replay of the FIT sessions, 11 sessions; 11 configurations)

Parent FIT replay: n 27, avg +0.038, w/o best -0.003, worst day -0.060.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 29 | +0.183 | +0.365 | +1.090 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 31 | +0.127 | +0.266 | +1.070 | yes |
| E-geom-hold | exit geometry holdtr -> hold (1R stop, no target) | 27 | +0.038 | -0.003 | -0.060 |  |
| E-trail-tight | trail 1R -> 0.75R behind the best once +1R (trail_r 0.75) | 27 | +0.038 | -0.003 | -0.060 |  |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 27 | +0.019 | -0.024 | -0.590 |  |
| E-geom-t1s1 | exit geometry holdtr -> t1s1 (1R target / 1R stop) | 27 | +0.016 | -0.027 | -0.650 |  |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 17 | -0.043 | -0.113 | -1.690 |  |
| E-ts60 | time stop: out at entry + 60 min | 26 | -0.098 | -0.126 | -2.890 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 27 | -0.288 | -0.337 | -8.090 |  |
(top 10 of 9 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-BRvwgt0p7-holdtr-short-WB5` | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 111 / +0.179 / +0.067 / +0.840 | 126 / +0.171 / +0.075 / +0.840 | 3607 / -0.010 / -0.049 / -99.240 | 3762 / -0.005 / -0.043 / -99.240 | 0.5409 (1.0), 0.1288 (0.9) | **PASS** |
| `GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-BRvwgt0p7-holdtr-short-WB6` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 111 / +0.179 / +0.067 / +0.840 | 113 / +0.161 / +0.063 / +0.670 | 3607 / -0.010 / -0.049 / -99.240 | 3954 / -0.009 / -0.042 / -96.840 | -0.5654 (-1.4), 0.0096 (0.02) | **FAIL (check: FAIL avgR worst-day; 2y: PASS)** |

Educational only — not financial advice
