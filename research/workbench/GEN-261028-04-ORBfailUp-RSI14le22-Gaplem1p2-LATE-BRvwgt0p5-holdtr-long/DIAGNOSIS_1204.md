Educational only — not financial advice

# GEN-261028-04-ORBfailUp-RSI14le22-Gaplem1p2-LATE-BRvwgt0p5-holdtr-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing A (testing2)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261028-04-ORBfailUp-RSI14le22-Gaplem1p2-LATE-BRvwgt0p5-holdtr-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 38, 'avg': 0.076, 'wo': -0.047, 'worst': -3.64, 'total': 2.9}; FIT (sessions 2026-10-28..2026-11-13, 5 traded) {'n': 8, 'avg': 0.299, 'wo': 0.116, 'worst': -0.53, 'total': 2.4}; CHECK {'n': 30, 'avg': 0.017, 'wo': -0.22, 'worst': -3.64, 'total': 0.5}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [33, 0.085, 2.789], stop [5, 0.023, 0.117]; hour: 14 [38, 0.076, 2.905]; spy_day: down [4, -0.132, -0.529], flat [14, -0.009, -0.122], up [20, 0.178, 3.557]; dow: Fri [5, -0.195, -0.973], Mon [4, 0.83, 3.32], Thu [14, 0.288, 4.028], Tue [10, -0.28, -2.8], Wed [5, -0.134, -0.668]; nth_entry_symday: 1st [38, 0.076, 2.905]

**FIT** — exit_reason: flatten [7, 0.207, 1.451], stop [1, 0.941, 0.941]; hour: 14 [8, 0.299, 2.391]; spy_day: down [4, -0.132, -0.529], flat [2, 0.891, 1.782], up [2, 0.569, 1.138]; dow: Fri [5, -0.195, -0.973], Mon [1, 1.583, 1.583], Tue [1, 0.841, 0.841], Wed [1, 0.941, 0.941]; nth_entry_symday: 1st [8, 0.299, 2.391]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-24 | OKTA | long | 14:02 | 202.73 | 198.89 | None | 14:56 | 198.65 | stop | -1.09 | 0.1 | -1.06 | 54.0 | check |
| worst | 2026-11-24 | AKAM | long | 14:00 | 90.21 | 88.78 | None | 15:26 | 88.72 | stop | -1.08 | 0.28 | -1.02 | 86.0 | check |
| worst | 2026-12-02 | WDC | long | 14:03 | 330.59 | 322.99 | None | 15:55 | 324.47 | flatten | -0.82 | 0.06 | -0.82 | 112.0 | check |
| worst | 2026-12-02 | STX | long | 14:31 | 587.87 | 575.76 | None | 15:55 | 580.34 | flatten | -0.63 | 0.16 | -0.71 | 84.0 | check |
| worst | 2026-12-03 | PSX | long | 14:22 | 252.31 | 250.04 | None | 15:56 | 251.05 | flatten | -0.58 | -0.04 | -0.91 | 93.0 | check |
| best | 2026-11-30 | FLUT | long | 14:56 | 68.5 | 67.64 | None | 15:55 | 70.38 | flatten | 2.17 | 2.25 | -0.2 | 60.0 | check |
| best | 2026-11-09 | USO | long | 14:44 | 140.31 | 138.85 | None | 15:57 | 142.65 | flatten | 1.58 | 1.76 | -0.55 | 74.0 | fit |
| best | 2026-10-28 | TTD | long | 14:03 | 12.45 | 12.33 | None | 14:46 | 12.58 | stop | 0.94 | 2.17 | -0.09 | 42.0 | fit |
| best | 2026-11-10 | RIVN | long | 14:00 | 13.5 | 13.32 | None | 15:56 | 13.66 | flatten | 0.84 | 1.05 | -0.26 | 116.0 | fit |
| best | 2026-12-03 | ROST | long | 14:02 | 205.44 | 203.49 | None | 15:56 | 207.05 | flatten | 0.8 | 0.89 | -0.07 | 114.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 1 of 2 FIT losers (worst 2) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 14:00 (8 trades, +2.39R) -> window parts.
- Market state: FIT by SPY day down [4, -0.132, -0.529], flat [2, 0.891, 1.782], up [2, 0.569, 1.138] -> SPY / QQQ gate parts.
- Exits: flatten [7, 0.207, 1.451], stop [1, 0.941, 0.941].
- Refire / stacking: 1st [8, 0.299, 2.391].

## FIT screen (replay of the FIT sessions, 13 sessions; 35 configurations)

Parent FIT replay: n 28, avg -0.392, w/o best -0.429, worst day -6.330.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 31 | -0.132 | -0.215 | -2.340 | yes |
| G-rsi-20% | tighten rsi <= 22 -> 17.6 (20%) | 27 | -0.160 | -0.282 | -6.540 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 34 | -0.150 | -0.310 | -6.090 | yes |
| E-ts60 | time stop: out at entry + 60 min | 34 | -0.247 | -0.262 | -4.050 | yes |
| G-win-late | window starts 30 min later (1430) | 38 | -0.171 | -0.395 | -9.820 | yes |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 31 | -0.310 | -0.337 | -6.330 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 24 | -0.330 | -0.361 | -4.030 | yes |
| G-breadth-0.10 | tighten breadth > 0.5 -> 0.6 (0.10) | 17 | -0.322 | -0.377 | -3.640 | yes |
| G-gap-20% | tighten gap <= -1.2 -> -1.44 (20%) | 21 | -0.341 | -0.373 | -5.220 | yes |
| G-rsi-10% | tighten rsi <= 22 -> 19.8 (10%) | 32 | -0.330 | -0.389 | -8.910 | yes |
(top 10 of 33 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261028-04-ORBfailUp-RSI14le22-Gaplem1p2-LATE-BRvwgt0p5-holdtr-long-WB1` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 38 / +0.051 / -0.164 / -4.390 | 33 / +0.015 / -0.065 / -1.600 | 718 / +0.026 / -0.051 / -24.150 | 711 / +0.026 / -0.040 / -5.330 | -0.2407 (-0.17), -0.0015 (-0.01) | **FAIL (check: FAIL avgR; 2y: PASS)** |
| `GEN-261028-04-ORBfailUp-RSI14le22-Gaplem1p2-LATE-BRvwgt0p5-holdtr-long-WB2` | tighten rsi <= 22 -> 17.6 (20%) | 38 / +0.051 / -0.164 / -4.390 | 25 / +0.059 / -0.184 / -2.360 | 718 / +0.026 / -0.051 / -24.150 | 394 / +0.044 / -0.022 / -12.210 | -0.0771 (-0.16), -0.0068 (-0.04) | **FAIL (check: FAIL w/o-best; 2y: PASS)** |
| `GEN-261028-04-ORBfailUp-RSI14le22-Gaplem1p2-LATE-BRvwgt0p5-holdtr-long-WB3` | no-progress exit: out at entry + 30 min unless it has reached +0.5R + tighten rsi <= 22 -> 17.6 (20%) | 38 / +0.051 / -0.164 / -4.390 | 25 / +0.097 / +0.014 / -1.250 | 718 / +0.026 / -0.051 / -24.150 | 394 / +0.019 / -0.026 / -6.950 | 0.0825 (0.1), -0.0622 (-0.24) | **PASS** |

Educational only — not financial advice
