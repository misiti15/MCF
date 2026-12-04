Educational only — not financial advice

# NM-RWR4-ns2-up3-qqqup-slopedn-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing E (testinge)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint NM-RWR4-ns2-up3-qqqup-slopedn-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 43, 'avg': 0.217, 'wo': 0.221, 'worst': -1.74, 'total': 9.4}; FIT (sessions 2026-10-26..2026-11-20, 5 traded) {'n': 34, 'avg': 0.112, 'wo': -0.133, 'worst': -1.74, 'total': 3.8}; CHECK {'n': 9, 'avg': 0.614, 'wo': 0.408, 'worst': 0.22, 'total': 5.5}. Proven (avg R > 0 and w/o best day > 0): **yes** -> exit / frequency parts only.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [1, -0.405, -0.405], stop [5, -1.071, -5.354], target [37, 0.408, 15.11]; hour: 9 [9, 0.639, 5.755], 10 [13, -0.137, -1.783], 11 [21, 0.256, 5.379]; spy_day: down [2, 0.207, 0.414], flat [3, 0.619, 1.856], up [38, 0.186, 7.081]; dow: Fri [4, -0.13, -0.522], Mon [5, -0.348, -1.74], Thu [25, 0.216, 5.39], Tue [4, 0.63, 2.519], Wed [5, 0.741, 3.705]; nth_entry_symday: 1st [43, 0.217, 9.351]

**FIT** — exit_reason: flatten [1, -0.405, -0.405], stop [5, -1.071, -5.354], target [28, 0.342, 9.583]; hour: 9 [3, 0.448, 1.343], 10 [11, -0.242, -2.666], 11 [20, 0.257, 5.147]; spy_day: down [2, 0.207, 0.414], flat [1, 0.929, 0.929], up [31, 0.08, 2.481]; dow: Fri [4, -0.13, -0.522], Mon [5, -0.348, -1.74], Thu [24, 0.215, 5.158], Tue [1, 0.929, 0.929]; nth_entry_symday: 1st [34, 0.112, 3.825]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-06 | FER | short | 10:50 | 58.8 | 59.16 | 58.58 | 11:14 | 59.2 | stop | -1.19 | 0.16 | -1.06 | 24.0 | fit |
| worst | 2026-10-26 | RIOT | short | 11:01 | 12.68 | 12.93 | 12.47 | 11:18 | 12.93 | stop | -1.09 | 0.28 | -1.0 | 17.0 | fit |
| worst | 2026-10-26 | IREN | short | 10:51 | 25.22 | 25.98 | 24.99 | 11:01 | 25.99 | stop | -1.05 | 0.07 | -1.03 | 11.0 | fit |
| worst | 2026-10-26 | NBIS | short | 10:51 | 158.92 | 163.17 | 157.01 | 11:08 | 163.2 | stop | -1.03 | 0.1 | -1.0 | 17.0 | fit |
| worst | 2026-11-12 | VRT | short | 10:47 | 209.34 | 214.01 | 206.86 | 11:16 | 213.9 | stop | -1.0 | 0.23 | -1.03 | 30.0 | fit |
| best | 2026-12-02 | TEM | short | 09:51 | 64.49 | 65.4 | 63.22 | 10:12 | 63.21 | target | 1.39 | 1.56 | -0.34 | 21.0 | check |
| best | 2026-12-02 | CBRS | short | 09:50 | 120.87 | 123.32 | 118.52 | 10:02 | 118.45 | target | 0.95 | 1.17 | -0.71 | 12.0 | check |
| best | 2026-11-10 | SPCX | short | 09:55 | 143.41 | 145.19 | 141.74 | 10:47 | 141.73 | target | 0.93 | 1.01 | -0.83 | 51.0 | fit |
| best | 2026-10-26 | APLD | short | 11:00 | 18.45 | 18.83 | 18.15 | 14:54 | 18.15 | target | 0.77 | 0.79 | -0.57 | 234.0 | fit |
| best | 2026-12-01 | TENB | short | 10:47 | 49.42 | 50.13 | 48.93 | 11:37 | 48.94 | target | 0.66 | 0.78 | -0.59 | 50.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 6 FIT losers (worst 6) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 10:00 (11 trades, -2.67R) -> window parts.
- Market state: FIT by SPY day down [2, 0.207, 0.414], flat [1, 0.929, 0.929], up [31, 0.08, 2.481] -> SPY / QQQ gate parts.
- Exits: flatten [1, -0.405, -0.405], stop [5, -1.071, -5.354], target [28, 0.342, 9.583].
- Refire / stacking: 1st [34, 0.112, 3.825].

## FIT screen (replay of the FIT sessions, 20 sessions; 11 configurations)

Parent FIT replay: n 48, avg +0.195, w/o best -0.239, worst day -2.770.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-geom-holdtr | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 48 | +0.429 | -0.035 | -2.110 | yes |
| E-geom-t1s1 | exit geometry t05s1 -> t1s1 (1R target / 1R stop) | 48 | +0.396 | -0.065 | -2.270 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 50 | +0.288 | -0.029 | -2.250 | yes |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 48 | +0.195 | -0.239 | -2.770 |  |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 48 | -0.126 | -0.139 | -2.770 |  |
| E-ts60 | time stop: out at entry + 60 min | 48 | +0.052 | -0.356 | -3.350 |  |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 45 | -0.072 | -0.495 | -2.210 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 48 | -0.333 | -0.350 | -12.360 |  |
| E-geom-t05s05 | exit geometry t05s1 -> t05s05 (0.5R target / 0.5R stop) | 24 | -0.728 | -0.802 | -13.900 |  |
(top 10 of 9 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `NM-RWR4-ns2-up3-qqqup-slopedn-short-WB1` | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 4 / +0.459 / +0.454 / +0.450 | 4 / +0.168 / -0.106 / -1.140 | 316 / +0.042 / -0.004 / -14.390 | 283 / -0.078 / -0.107 / -29.010 | -0.291 (-0.59), -0.3673 (-1.27) | **FAIL (check: FAIL (only 4 trades: no evidence); 2y: FAIL avgR w/o-best worst-day)** |
| `NM-RWR4-ns2-up3-qqqup-slopedn-short-WB2` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 4 / +0.459 / +0.454 / +0.450 | 4 / +0.467 / +0.463 / +0.460 | 316 / +0.042 / -0.004 / -14.390 | 352 / -0.063 / -0.115 / -41.710 | 0.0082 (6.79), -0.3565 (-1.27) | **FAIL (check: FAIL (only 4 trades: no evidence); 2y: FAIL avgR w/o-best worst-day)** |
| `NM-RWR4-ns2-up3-qqqup-slopedn-short-WB3` | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) + R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 4 / +0.459 / +0.454 / +0.450 | 4 / +0.304 / +0.060 / -1.110 | 316 / +0.042 / -0.004 / -14.390 | 296 / -0.136 / -0.160 / -29.310 | -0.155 (-0.32), -0.5399 (-1.85) | **FAIL (check: FAIL (only 4 trades: no evidence); 2y: FAIL avgR w/o-best worst-day)** |

Educational only — not financial advice
