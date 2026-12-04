Educational only — not financial advice

# GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Setup Generator (gen)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 259, 'avg': 0.293, 'wo': 0.018, 'worst': -10.38, 'total': 76.0}; FIT (sessions 2026-10-30..2026-11-17, 6 traded) {'n': 174, 'avg': 0.377, 'wo': -0.072, 'worst': -6.98, 'total': 65.5}; CHECK {'n': 85, 'avg': 0.123, 'wo': -0.344, 'worst': -10.38, 'total': 10.4}. Proven (avg R > 0 and w/o best day > 0): **yes** -> exit / frequency parts only.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [135, 0.802, 108.334], stop [124, -0.261, -32.381]; hour: 11 [219, 0.402, 88.006], 12 [40, -0.301, -12.054]; spy_day: down [212, 0.207, 43.847], flat [45, 0.578, 26.005], up [2, 3.05, 6.1]; dow: Fri [91, 0.668, 60.784], Mon [12, -0.639, -7.669], Thu [80, -0.043, -3.423], Tue [59, 0.439, 25.907], Wed [17, 0.021, 0.353]; nth_entry_symday: 1st [259, 0.293, 75.953]

**FIT** — exit_reason: flatten [90, 0.828, 74.498], stop [84, -0.107, -8.975]; hour: 11 [140, 0.534, 74.829], 12 [34, -0.274, -9.305]; spy_day: down [174, 0.377, 65.523]; dow: Fri [84, 0.79, 66.331], Mon [8, -1.016, -8.129], Thu [64, 0.109, 6.96], Tue [18, 0.02, 0.361]; nth_entry_symday: 1st [174, 0.377, 65.523]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-16 | SKYD | long | 11:02 | 7.25 | 7.14 | None | 11:16 | 7.13 | stop | -1.32 | None | None | 14.0 | fit |
| worst | 2026-11-19 | ZTS | long | 11:02 | 82.42 | 81.58 | None | 14:59 | 81.44 | stop | -1.22 | 0.21 | -1.19 | 237.0 | check |
| worst | 2026-11-05 | C | long | 12:35 | 118.06 | 117.35 | None | 13:00 | 117.26 | stop | -1.21 | 0.15 | -1.07 | 25.0 | fit |
| worst | 2026-11-19 | HLT | long | 11:11 | 363.47 | 361.06 | None | 11:53 | 360.78 | stop | -1.2 | 0.36 | -1.09 | 43.0 | check |
| worst | 2026-11-16 | OWL | long | 11:01 | 9.47 | 9.33 | None | 13:21 | 9.33 | stop | -1.18 | 0.29 | -1.02 | 139.0 | fit |
| best | 2026-11-25 | SMCI | long | 11:02 | 21.42 | 20.86 | None | 15:55 | 23.26 | flatten | 3.27 | 3.33 | -0.32 | 294.0 | check |
| best | 2026-11-05 | DASH | long | 11:01 | 168.66 | 166.85 | None | 14:24 | 174.38 | stop | 3.11 | 4.72 | -0.7 | 203.0 | fit |
| best | 2026-11-25 | TXN | long | 11:12 | 252.5 | 247.12 | None | 15:55 | 267.77 | flatten | 2.83 | 3.14 | -0.08 | 283.0 | check |
| best | 2026-11-24 | QXO | long | 11:02 | 10.45 | 10.24 | None | 15:56 | 10.97 | flatten | 2.39 | 2.7 | -0.33 | 293.0 | check |
| best | 2026-11-05 | DRAM | long | 11:04 | 38.45 | 37.98 | None | 11:49 | 39.55 | stop | 2.3 | 3.89 | -0.43 | 45.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 17 of 47 FIT losers (worst 47) were +0.5R first, 8 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 12:00 (34 trades, -9.30R) -> window parts.
- Market state: FIT by SPY day down [174, 0.377, 65.523] -> SPY / QQQ gate parts.
- Exits: flatten [90, 0.828, 74.498], stop [84, -0.107, -8.975].
- Refire / stacking: 1st [174, 0.377, 65.523].

## FIT screen (replay of the FIT sessions, 13 sessions; 11 configurations)

Parent FIT replay: n 258, avg +0.607, w/o best +0.162, worst day -12.260.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-geom-hold | exit geometry holdtr -> hold (1R stop, no target) | 208 | +0.748 | +0.217 | -6.910 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 245 | +0.727 | +0.189 | -11.070 | yes |
| E-trail-tight | trail 1R -> 0.75R behind the best once +1R (trail_r 0.75) | 260 | +0.603 | +0.201 | -12.400 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 253 | +0.523 | +0.156 | -6.710 |  |
| E-geom-t1s1 | exit geometry holdtr -> t1s1 (1R target / 1R stop) | 263 | +0.445 | +0.186 | -12.520 |  |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 305 | +0.511 | +0.109 | -12.260 |  |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 272 | +0.467 | +0.110 | -3.120 |  |
| E-ts60 | time stop: out at entry + 60 min | 258 | +0.305 | +0.193 | -4.600 |  |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 157 | +0.711 | -0.323 | -8.790 |  |
(top 10 of 9 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long-WB1` | exit geometry holdtr -> hold (1R stop, no target) | 101 / +0.214 / -0.370 / -9.160 | 101 / +0.218 / -0.381 / -9.640 | 2366 / +0.006 / -0.042 / -55.600 | 2316 / -0.093 / -0.133 / -55.600 | 0.057 (0.23), -1.3554 (-1.84) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |
| `GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long-WB2` | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 101 / +0.214 / -0.370 / -9.160 | 98 / +0.297 / -0.377 / -8.930 | 2366 / +0.006 / -0.042 / -55.600 | 1949 / -0.048 / -0.087 / -43.050 | 1.2475 (1.02), -0.6387 (-1.19) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
