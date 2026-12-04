Educational only — not financial advice

# GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing H (primary)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 70, 'avg': 0.07, 'wo': 0.007, 'worst': -2.11, 'total': 4.9}; FIT (sessions 2026-10-30..2026-11-16, 4 traded) {'n': 45, 'avg': -0.031, 'wo': -0.177, 'worst': -2.11, 'total': -1.4}; CHECK {'n': 25, 'avg': 0.253, 'wo': 0.153, 'worst': -0.5, 'total': 6.3}. Proven (avg R > 0 and w/o best day > 0): **yes** -> exit / frequency parts only.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [40, -0.145, -5.812], stop [1, -1.084, -1.084], target [29, 0.407, 11.797]; hour: 14 [69, 0.074, 5.075], 15 [1, -0.174, -0.174]; spy_day: down [70, 0.07, 4.901]; dow: Fri [32, 0.081, 2.578], Mon [26, 0.019, 0.491], Thu [6, -0.083, -0.499], Tue [6, 0.389, 2.331]; nth_entry_symday: 1st [70, 0.07, 4.901]

**FIT** — exit_reason: flatten [33, -0.141, -4.662], stop [1, -1.084, -1.084], target [11, 0.394, 4.329]; hour: 14 [45, -0.031, -1.417]; spy_day: down [45, -0.031, -1.417]; dow: Fri [19, -0.1, -1.908], Mon [26, 0.019, 0.491]; nth_entry_symday: 1st [45, -0.031, -1.417]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-13 | UPS | short | 14:17 | 111.82 | 112.61 | 111.49 | 16:08 | 112.86 | flatten | -1.34 | 0.0 | -0.96 | 111.0 | fit |
| worst | 2026-11-13 | VMRK | short | 14:17 | 64.05 | 64.4 | 63.88 | 09:33 | 64.48 | flatten | -1.3 | 0.16 | -0.71 | 5475.0 | fit |
| worst | 2026-11-02 | ALLY | short | 14:45 | 38.42 | 38.68 | 38.29 | 15:17 | 38.68 | stop | -1.08 | 0.13 | -1.01 | 32.0 | fit |
| worst | 2026-11-13 | AFL | short | 14:00 | 126.76 | 127.41 | 126.51 | 15:56 | 127.42 | flatten | -1.06 | 0.31 | -1.02 | 116.0 | fit |
| worst | 2026-11-19 | CLH | short | 14:00 | 284.48 | 286.78 | 283.39 | 15:55 | 285.93 | flatten | -0.66 | 0.14 | -0.79 | 115.0 | check |
| best | 2026-11-13 | UNM | short | 14:22 | 79.39 | 80.31 | 78.95 | 09:32 | 78.75 | flatten | 0.67 | 0.13 | -0.54 | 5470.0 | fit |
| best | 2026-11-20 | TWLO | short | 14:02 | 175.93 | 178.86 | 174.1 | 14:26 | 174.06 | target | 0.62 | 0.67 | -0.07 | 23.0 | check |
| best | 2026-11-17 | RIO | short | 14:22 | 79.66 | 80.2 | 79.35 | 15:01 | 79.34 | target | 0.57 | 0.66 | -0.04 | 39.0 | check |
| best | 2026-11-19 | OTIS | short | 14:32 | 76.53 | 76.97 | 76.28 | 15:30 | 76.26 | target | 0.55 | 0.66 | -0.15 | 58.0 | check |
| best | 2026-11-17 | B | short | 14:10 | 36.62 | 37.04 | 36.39 | 15:00 | 36.39 | target | 0.54 | 0.6 | -0.24 | 50.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 22 FIT losers (worst 22) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 14:00 (45 trades, -1.42R) -> window parts.
- Market state: FIT by SPY day down [45, -0.031, -1.417] -> SPY / QQQ gate parts.
- Exits: flatten [33, -0.141, -4.662], stop [1, -1.084, -1.084], target [11, 0.394, 4.329].
- Refire / stacking: 1st [45, -0.031, -1.417].

## FIT screen (replay of the FIT sessions, 12 sessions; 10 configurations)

Parent FIT replay: n 66, avg +0.050, w/o best +0.028, worst day -1.810.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-geom-t05s05 | exit geometry t05s1 -> t05s05 (0.5R target / 0.5R stop) | 45 | +0.139 | +0.154 | +0.030 | yes |
| E-geom-holdtr | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 66 | +0.102 | +0.060 | -2.190 | yes |
| E-geom-t1s1 | exit geometry t05s1 -> t1s1 (1R target / 1R stop) | 66 | +0.064 | +0.033 | -2.190 |  |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 60 | +0.054 | +0.023 | -1.600 |  |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 71 | +0.047 | +0.025 | -1.810 |  |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 67 | +0.038 | +0.015 | -1.740 |  |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 66 | +0.035 | +0.004 | -1.810 |  |
| E-ts60 | time stop: out at entry + 60 min | 66 | +0.044 | -0.021 | -1.510 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 66 | -0.038 | -0.051 | -1.690 |  |
(top 10 of 9 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short-WB1` | exit geometry t05s1 -> t05s05 (0.5R target / 0.5R stop) | 31 / +0.346 / +0.227 / +1.450 | 25 / +0.588 / +0.197 / -0.170 | 955 / +0.002 / -0.058 / -7.630 | 600 / -0.107 / -0.133 / -23.760 | 1.327 (0.65), -0.7701 (-0.87) | **FAIL (check: FAIL w/o-best worst-day; 2y: FAIL avgR w/o-best worst-day)** |

Educational only — not financial advice
