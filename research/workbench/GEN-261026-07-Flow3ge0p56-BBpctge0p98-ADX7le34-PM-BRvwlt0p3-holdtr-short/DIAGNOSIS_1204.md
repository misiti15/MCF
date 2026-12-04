Educational only — not financial advice

# GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing A (testing2)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 238, 'avg': 0.416, 'wo': 0.029, 'worst': -2.72, 'total': 98.9}; FIT (sessions 2026-10-30..2026-11-12, 4 traded) {'n': 75, 'avg': -0.022, 'wo': -0.075, 'worst': -2.72, 'total': -1.7}; CHECK {'n': 163, 'avg': 0.617, 'wo': 0.074, 'worst': -1.11, 'total': 100.6}. Proven (avg R > 0 and w/o best day > 0): **yes** -> exit / frequency parts only.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [195, 0.606, 118.155], stop [43, -0.448, -19.25]; hour: 13 [142, 0.573, 81.307], 14 [88, 0.17, 14.929], 15 [8, 0.334, 2.67]; spy_day: down [228, 0.42, 95.726], up [10, 0.318, 3.179]; dow: Fri [99, 0.926, 91.637], Mon [60, 0.056, 3.351], Thu [72, 0.07, 5.032], Tue [7, -0.159, -1.115]; nth_entry_symday: 1st [238, 0.416, 98.905]

**FIT** — exit_reason: flatten [50, 0.274, 13.72], stop [25, -0.616, -15.396]; hour: 13 [32, -0.244, -7.813], 14 [36, 0.102, 3.674], 15 [7, 0.352, 2.464]; spy_day: down [65, -0.075, -4.855], up [10, 0.318, 3.179]; dow: Fri [20, -0.136, -2.72], Mon [10, -0.205, -2.048], Thu [45, 0.069, 3.092]; nth_entry_symday: 1st [75, -0.022, -1.676]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-05 | LVS | short | 13:37 | 40.46 | 40.7 | None | 15:14 | 40.72 | stop | -1.17 | 0.57 | -1.01 | 97.0 | fit |
| worst | 2026-11-16 | CAKE | short | 14:55 | 108.95 | 110.52 | None | 15:25 | 110.72 | stop | -1.17 | -0.01 | -1.05 | 30.0 | check |
| worst | 2026-11-02 | PSA | short | 14:27 | 332.87 | 334.95 | None | 15:23 | 335.1 | stop | -1.16 | 0.1 | -1.06 | 57.0 | fit |
| worst | 2026-10-30 | NTNX | short | 13:56 | 66.61 | 67.2 | None | 15:21 | 67.25 | stop | -1.15 | 0.44 | -1.01 | 85.0 | fit |
| worst | 2026-11-05 | AAL | short | 13:15 | 12.82 | 12.99 | None | 15:45 | 12.99 | stop | -1.14 | 0.56 | -1.03 | 150.0 | fit |
| best | 2026-11-20 | MTUM | short | 13:56 | 61.63 | 62.13 | None | 15:56 | 60.07 | flatten | 3.1 | 3.2 | -0.11 | 120.0 | check |
| best | 2026-11-20 | VYM | short | 13:56 | 156.1 | 156.5 | None | 14:38 | 154.87 | stop | 2.91 | None | None | 42.0 | check |
| best | 2026-11-20 | SRE | short | 13:06 | 77.46 | 77.92 | None | 15:56 | 76.12 | flatten | 2.87 | 3.04 | -0.48 | 171.0 | check |
| best | 2026-11-05 | IWB | short | 14:52 | 404.87 | 405.65 | None | 15:33 | 402.42 | stop | 2.87 | None | None | 41.0 | fit |
| best | 2026-11-20 | CDNS | short | 13:35 | 289.69 | 293.12 | None | 15:55 | 280.17 | flatten | 2.76 | 3.09 | -0.28 | 140.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 12 of 38 FIT losers (worst 38) were +0.5R first, 1 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 13:00 (32 trades, -7.81R) -> window parts.
- Market state: FIT by SPY day down [65, -0.075, -4.855], up [10, 0.318, 3.179] -> SPY / QQQ gate parts.
- Exits: flatten [50, 0.274, 13.72], stop [25, -0.616, -15.396].
- Refire / stacking: 1st [75, -0.022, -1.676].

## FIT screen (replay of the FIT sessions, 10 sessions; 11 configurations)

Parent FIT replay: n 153, avg -0.139, w/o best -0.141, worst day -17.970.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-ts60 | time stop: out at entry + 60 min | 183 | +0.025 | -0.033 | -1.620 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 153 | -0.038 | -0.039 | -4.780 | yes |
| E-geom-t1s1 | exit geometry holdtr -> t1s1 (1R target / 1R stop) | 170 | -0.039 | -0.041 | -5.800 | yes |
| E-geom-hold | exit geometry holdtr -> hold (1R stop, no target) | 78 | -0.089 | -0.093 | -6.420 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 116 | -0.100 | -0.099 | -8.280 | yes |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 155 | -0.141 | -0.143 | -18.000 |  |
| E-trail-tight | trail 1R -> 0.75R behind the best once +1R (trail_r 0.75) | 157 | -0.145 | -0.147 | -20.850 |  |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 73 | -0.236 | -0.243 | -16.860 |  |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 157 | -0.250 | -0.376 | -42.270 |  |
(top 10 of 9 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short-WB1` | time stop: out at entry + 60 min | 213 / +0.562 / +0.169 / +2.010 | 212 / +0.256 / +0.116 / -0.030 | 2913 / -0.027 / -0.051 / -41.750 | 3080 / +0.006 / -0.011 / -27.160 | -16.3451 (-1.16), 0.7312 (1.2) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: PASS)** |
| `GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short-WB2` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 213 / +0.562 / +0.169 / +2.010 | 229 / +0.488 / +0.142 / +1.600 | 2913 / -0.027 / -0.051 / -41.750 | 3250 / -0.011 / -0.032 / -38.000 | -1.9758 (-1.37), 0.3048 (1.21) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: PASS)** |
| `GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short-WB3` | time stop: out at entry + 60 min + R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 213 / +0.562 / +0.169 / +2.010 | 228 / +0.216 / +0.099 / -0.080 | 2913 / -0.027 / -0.051 / -41.750 | 3415 / +0.003 / -0.012 / -27.740 | -17.6245 (-1.17), 0.6454 (1.01) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: PASS)** |

Educational only — not financial advice
