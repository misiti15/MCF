Educational only — not financial advice

# GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing F (testingf)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 37, 'avg': 0.31, 'wo': 0.185, 'worst': -2.12, 'total': 11.5}; FIT (sessions 2026-10-26..2026-11-03, 5 traded) {'n': 21, 'avg': 0.343, 'wo': 0.091, 'worst': -1.18, 'total': 7.2}; CHECK {'n': 16, 'avg': 0.267, 'wo': 0.074, 'worst': -2.12, 'total': 4.3}. Proven (avg R > 0 and w/o best day > 0): **yes** -> exit / frequency parts only.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [25, 0.62, 15.511], stop [12, -0.337, -4.047]; hour: 11 [9, 0.142, 1.282], 12 [19, 0.33, 6.262], 13 [8, 0.438, 3.505], 14 [1, 0.414, 0.414]; spy_day: down [7, 0.492, 3.445], flat [16, 0.254, 4.063], up [14, 0.283, 3.956]; dow: Mon [7, 0.145, 1.014], Thu [1, -1.18, -1.18], Tue [23, 0.223, 5.132], Wed [6, 1.083, 6.498]; nth_entry_symday: 1st [37, 0.31, 11.464]

**FIT** — exit_reason: flatten [15, 0.529, 7.933], stop [6, -0.123, -0.739]; hour: 11 [6, 0.758, 4.549], 12 [11, 0.339, 3.732], 13 [4, -0.272, -1.088]; spy_day: down [3, 0.021, 0.063], flat [14, 0.441, 6.18], up [4, 0.238, 0.95]; dow: Mon [7, 0.145, 1.014], Thu [1, -1.18, -1.18], Tue [13, 0.566, 7.36]; nth_entry_symday: 1st [21, 0.343, 7.193]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-12-01 | WELL | short | 12:52 | 240.54 | 242.0 | None | 15:20 | 242.17 | stop | -1.2 | 0.13 | -1.04 | 148.0 | check |
| worst | 2026-10-29 | CCEP | short | 11:55 | 109.76 | 110.35 | None | 12:49 | 110.4 | stop | -1.18 | 0.19 | -1.08 | 54.0 | fit |
| worst | 2026-11-03 | JD | short | 12:00 | 26.92 | 27.06 | None | 13:34 | 27.06 | stop | -1.17 | 0.04 | -1.0 | 94.0 | fit |
| worst | 2026-10-26 | FISV | short | 13:45 | 47.95 | 48.28 | None | 14:14 | 48.3 | stop | -1.15 | 0.12 | -1.16 | 29.0 | fit |
| worst | 2026-12-01 | AMT | short | 11:40 | 180.02 | 181.16 | None | 15:08 | 181.24 | stop | -1.15 | 0.01 | -1.01 | 208.0 | check |
| best | 2026-10-27 | PAYX | short | 11:51 | 111.95 | 112.69 | None | 15:55 | 109.31 | flatten | 3.56 | 3.86 | -0.1 | 244.0 | fit |
| best | 2026-10-26 | FICO | short | 12:20 | 715.85 | 724.33 | None | 12:36 | 687.64 | stop | 3.28 | 4.58 | -0.46 | 16.0 | fit |
| best | 2026-12-01 | ACGL | short | 12:25 | 106.55 | 107.12 | None | 15:56 | 105.35 | flatten | 2.06 | 2.36 | -0.47 | 211.0 | check |
| best | 2026-12-02 | GM | short | 13:51 | 83.29 | 83.98 | None | 15:55 | 81.98 | flatten | 1.88 | 2.29 | -0.29 | 124.0 | check |
| best | 2026-11-18 | HCA | short | 13:56 | 481.55 | 485.31 | None | 15:55 | 475.2 | flatten | 1.66 | 2.3 | -0.08 | 119.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 3 of 8 FIT losers (worst 8) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 13:00 (4 trades, -1.09R) -> window parts.
- Market state: FIT by SPY day down [3, 0.021, 0.063], flat [14, 0.441, 6.18], up [4, 0.238, 0.95] -> SPY / QQQ gate parts.
- Exits: flatten [15, 0.529, 7.933], stop [6, -0.123, -0.739].
- Refire / stacking: 1st [21, 0.343, 7.193].

## FIT screen (replay of the FIT sessions, 7 sessions; 11 configurations)

Parent FIT replay: n 55, avg +0.216, w/o best -0.005, worst day -3.830.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-geom-hold | exit geometry holdtr -> hold (1R stop, no target) | 52 | +0.478 | +0.077 | -2.820 | yes |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 63 | +0.255 | +0.037 | -6.040 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 60 | +0.257 | +0.018 | -6.360 | yes |
| E-geom-t1s1 | exit geometry holdtr -> t1s1 (1R target / 1R stop) | 55 | +0.240 | -0.017 | -5.080 |  |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 55 | +0.216 | -0.005 | -3.830 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 55 | +0.101 | +0.017 | -2.350 |  |
| E-trail-tight | trail 1R -> 0.75R behind the best once +1R (trail_r 0.75) | 55 | +0.158 | -0.047 | -3.330 |  |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 46 | +0.104 | -0.033 | -2.390 |  |
| E-ts60 | time stop: out at entry + 60 min | 55 | +0.080 | -0.078 | -3.940 |  |
(top 10 of 9 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short-WB4` | exit geometry holdtr -> hold (1R stop, no target) | 30 / -0.140 / -0.274 / -2.180 | 29 / -0.220 / -0.370 / -3.690 | 1005 / +0.016 / -0.006 / -8.420 | 953 / -0.023 / -0.069 / -12.770 | -0.272 (-0.9), -0.1671 (-1.04) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: FAIL avgR w/o-best worst-day)** |
| `GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short-WB5` | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 30 / -0.140 / -0.274 / -2.180 | 31 / -0.174 / -0.306 / -3.380 | 1005 / +0.016 / -0.006 / -8.420 | 1089 / +0.005 / -0.027 / -8.930 | -0.1509 (-1.0), -0.0446 (-0.57) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: FAIL avgR w/o-best)** |
| `GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short-WB6` | exit geometry holdtr -> hold (1R stop, no target) + refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 30 / -0.140 / -0.274 / -2.180 | 29 / -0.220 / -0.370 / -3.690 | 1005 / +0.016 / -0.006 / -8.420 | 1020 / -0.005 / -0.084 / -12.770 | -0.272 (-0.9), -0.0918 (-0.31) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: FAIL avgR w/o-best worst-day)** |

Educational only — not financial advice
