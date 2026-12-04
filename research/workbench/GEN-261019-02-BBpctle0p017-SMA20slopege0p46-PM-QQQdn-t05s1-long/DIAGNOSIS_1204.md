Educational only — not financial advice

# GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing E (testinge)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 26, 'avg': 0.081, 'wo': 0.023, 'worst': -1.25, 'total': 2.1}; FIT (sessions 2026-10-28..2026-11-16, 5 traded) {'n': 9, 'avg': 0.122, 'wo': -0.088, 'worst': -1.25, 'total': 1.1}; CHECK {'n': 17, 'avg': 0.06, 'wo': -0.041, 'worst': -0.96, 'total': 1.0}. Proven (avg R > 0 and w/o best day > 0): **yes** -> exit / frequency parts only.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [7, -0.044, -0.309], stop [4, -1.067, -4.269], target [15, 0.446, 6.685]; hour: 13 [14, 0.148, 2.073], 14 [11, 0.001, 0.01], 15 [1, 0.025, 0.025]; spy_day: down [15, 0.201, 3.022], flat [11, -0.083, -0.914]; dow: Fri [10, 0.057, 0.571], Mon [1, 0.625, 0.625], Thu [1, -1.252, -1.252], Tue [9, -0.057, -0.509], Wed [5, 0.534, 2.672]; nth_entry_symday: 1st [26, 0.081, 2.108]

**FIT** — exit_reason: flatten [1, -0.903, -0.903], stop [1, -1.252, -1.252], target [7, 0.464, 3.25]; hour: 13 [7, -0.003, -0.021], 14 [2, 0.558, 1.115]; spy_day: down [5, 0.432, 2.158], flat [4, -0.266, -1.064]; dow: Fri [4, 0.383, 1.533], Mon [1, 0.625, 0.625], Thu [1, -1.252, -1.252], Tue [1, -0.903, -0.903], Wed [2, 0.546, 1.092]; nth_entry_symday: 1st [9, 0.122, 1.094]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-10-29 | VSAT | long | 13:07 | 79.95 | 78.64 | 80.46 | 13:53 | 78.35 | stop | -1.25 | -0.04 | -1.14 | 45.0 | fit |
| worst | 2026-11-20 | SOXL | long | 14:16 | 33.21 | 30.28 | 34.55 | 15:55 | 30.18 | stop | -1.04 | 0.12 | -1.09 | 99.0 | check |
| worst | 2026-11-20 | LSCC | long | 14:16 | 100.43 | 97.9 | 101.27 | 15:28 | 97.93 | stop | -1.01 | 0.08 | -1.02 | 72.0 | check |
| worst | 2026-11-24 | NXT | long | 14:02 | 68.61 | 66.53 | 69.69 | 15:03 | 66.64 | stop | -0.97 | 0.09 | -1.18 | 61.0 | check |
| worst | 2026-11-10 | SOXS | long | 13:02 | 57.59 | 54.84 | 58.42 | 15:56 | 55.12 | flatten | -0.9 | 0.23 | -1.0 | 175.0 | fit |
| best | 2026-11-18 | WULF | long | 14:07 | 11.93 | 11.69 | 12.2 | 15:07 | 12.2 | target | 1.13 | 1.18 | -0.34 | 59.0 | check |
| best | 2026-11-20 | SOXS | long | 13:21 | 78.69 | 76.09 | 80.33 | 14:17 | 80.35 | target | 0.63 | 0.66 | -0.81 | 56.0 | check |
| best | 2026-11-16 | OSCR | long | 13:36 | 30.75 | 30.24 | 31.07 | 13:52 | 31.08 | target | 0.62 | 0.71 | -0.06 | 16.0 | fit |
| best | 2026-10-28 | HIMS | long | 14:16 | 29.12 | 28.68 | 29.38 | 14:27 | 29.4 | target | 0.58 | 0.69 | -0.21 | 11.0 | fit |
| best | 2026-11-24 | SVIX | long | 13:57 | 16.77 | 16.18 | 17.19 | 15:56 | 17.11 | flatten | 0.56 | None | None | 119.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 2 FIT losers (worst 2) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 13:00 (7 trades, -0.02R) -> window parts.
- Market state: FIT by SPY day down [5, 0.432, 2.158], flat [4, -0.266, -1.064] -> SPY / QQQ gate parts.
- Exits: flatten [1, -0.903, -0.903], stop [1, -1.252, -1.252], target [7, 0.464, 3.25].
- Refire / stacking: 1st [9, 0.122, 1.094].

## FIT screen (replay of the FIT sessions, 14 sessions; 10 configurations)

Parent FIT replay: n 21, avg +0.163, w/o best +0.000, worst day -1.950.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 19 | +0.286 | +0.170 | -0.200 | yes |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 21 | +0.163 | +0.000 | -1.950 |  |
| E-geom-t05s05 | exit geometry t05s1 -> t05s05 (0.5R target / 0.5R stop) | 14 | +0.303 | -0.208 | -2.270 |  |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 21 | +0.119 | -0.066 | -1.950 |  |
| E-geom-t1s1 | exit geometry t05s1 -> t1s1 (1R target / 1R stop) | 19 | +0.204 | -0.151 | -2.080 |  |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 20 | +0.104 | -0.097 | -2.060 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 21 | +0.031 | -0.048 | -0.920 |  |
| E-ts60 | time stop: out at entry + 60 min | 21 | +0.060 | -0.087 | -1.400 |  |
| E-geom-holdtr | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 19 | +0.133 | -0.304 | -2.080 |  |
(top 10 of 9 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long-WB1` | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 18 / +0.085 / +0.018 / -0.310 | 16 / -0.063 / -0.188 / -2.130 | 535 / +0.046 / +0.030 / -7.950 | 500 / +0.020 / +0.003 / -6.740 | -0.6304 (-1.49), -0.0988 (-1.37) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
