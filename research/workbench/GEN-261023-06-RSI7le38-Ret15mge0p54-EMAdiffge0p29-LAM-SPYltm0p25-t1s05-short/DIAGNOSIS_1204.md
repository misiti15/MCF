Educational only — not financial advice

# GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Setup Generator (gen)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 32, 'avg': 0.746, 'wo': 0.286, 'worst': -1.96, 'total': 23.9}; FIT (sessions 2026-10-30..2026-11-17, 5 traded) {'n': 8, 'avg': -0.476, 'wo': -1.096, 'worst': -1.96, 'total': -3.8}; CHECK {'n': 24, 'avg': 1.153, 'wo': 0.562, 'worst': -1.19, 'total': 27.7}. Proven (avg R > 0 and w/o best day > 0): **yes** -> exit / frequency parts only.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [12, 0.695, 8.343], stop [12, -1.129, -13.554], target [8, 3.634, 29.075]; hour: 10 [6, -0.077, -0.464], 11 [26, 0.936, 24.328]; spy_day: down [14, 0.998, 13.975], flat [17, 0.652, 11.077], up [1, -1.187, -1.187]; dow: Fri [6, 0.509, 3.057], Mon [18, 0.559, 10.067], Thu [4, -0.48, -1.921], Tue [1, -1.448, -1.448], Wed [3, 4.703, 14.11]; nth_entry_symday: 1st [32, 0.746, 23.864]

**FIT** — exit_reason: flatten [2, -0.324, -0.649], stop [5, -1.096, -5.482], target [1, 2.326, 2.326]; hour: 10 [2, -0.324, -0.649], 11 [6, -0.526, -3.156]; spy_day: down [8, -0.476, -3.805]; dow: Fri [4, 0.154, 0.616], Mon [1, -1.01, -1.01], Thu [2, -0.981, -1.962], Tue [1, -1.448, -1.448]; nth_entry_symday: 1st [8, -0.476, -3.805]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-17 | SNAP | short | 11:06 | 5.33 | 5.39 | 5.26 | 11:55 | 5.4 | stop | -1.45 | 0.64 | -1.04 | 49.0 | fit |
| worst | 2026-11-18 | FROG | short | 11:36 | 111.26 | 112.58 | 108.91 | 12:25 | 112.97 | stop | -1.34 | 0.69 | -1.56 | 49.0 | check |
| worst | 2026-11-25 | DKNG | short | 10:41 | 16.34 | 16.55 | 16.01 | 10:55 | 16.57 | stop | -1.19 | 0.19 | -1.13 | 15.0 | check |
| worst | 2026-11-23 | AMKR | short | 11:55 | 34.43 | 34.69 | 33.6 | 15:16 | 34.71 | stop | -1.18 | 1.63 | -1.13 | 201.0 | check |
| worst | 2026-11-23 | DOCN | short | 11:55 | 78.07 | 79.07 | 75.74 | 12:30 | 79.19 | stop | -1.16 | 0.17 | -1.13 | 34.0 | check |
| best | 2026-11-18 | MP | short | 11:06 | 37.28 | 37.34 | 36.33 | 11:39 | 36.32 | target | 16.63 | 17.53 | -0.88 | 33.0 | check |
| best | 2026-11-23 | NBIS | short | 11:56 | 100.93 | 102.84 | 96.25 | 14:48 | 96.25 | target | 2.45 | 2.49 | -0.29 | 172.0 | check |
| best | 2026-11-13 | SOXS | short | 11:52 | 53.51 | 54.66 | 50.81 | 14:17 | 50.8 | target | 2.33 | 2.39 | -0.05 | 145.0 | fit |
| best | 2026-11-23 | APLD | short | 11:55 | 14.19 | 14.41 | 13.71 | 14:34 | 13.72 | target | 2.14 | 2.2 | -0.28 | 159.0 | check |
| best | 2026-11-23 | MSTR | short | 11:56 | 87.32 | 88.38 | 85.21 | 12:41 | 85.16 | target | 1.97 | 2.11 | -0.24 | 45.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 4 of 7 FIT losers (worst 7) were +0.5R first, 1 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 11:00 (6 trades, -3.16R) -> window parts.
- Market state: FIT by SPY day down [8, -0.476, -3.805] -> SPY / QQQ gate parts.
- Exits: flatten [2, -0.324, -0.649], stop [5, -1.096, -5.482], target [1, 2.326, 2.326].
- Refire / stacking: 1st [8, -0.476, -3.805].

## FIT screen (replay of the FIT sessions, 13 sessions; 9 configurations)

Parent FIT replay: n 7, avg +0.275, w/o best -0.180, worst day -1.760.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 7 | +0.518 | +0.161 | -0.050 |  |
| E-ts60 | time stop: out at entry + 60 min | 7 | +0.478 | +0.114 | -0.290 |  |
| E-geom-t05s05 | exit geometry t1s05 -> t05s05 (0.5R target / 0.5R stop) | 7 | +0.345 | +0.112 | -0.150 |  |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 4 | +0.381 | -0.149 | -1.210 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 7 | +0.275 | -0.180 | -1.760 |  |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 8 | +0.098 | -0.144 | -1.600 |  |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 8 | +0.095 | -0.345 | -2.920 |  |
| E-geom-t1s1 | exit geometry t1s05 -> t1s1 (1R target / 1R stop) | 9 | -0.255 | -0.434 | -2.530 |  |
(top 10 of 8 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

No copy: no part met the FIT pick rule (FIT n, +0.02R avg and w/o-best-day not worse).

Educational only — not financial advice
