Educational only — not financial advice

# GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing G (testing)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 295, 'avg': 0.111, 'wo': 0.042, 'worst': -6.85, 'total': 32.6}; FIT (sessions 2026-10-29..2026-11-16, 6 traded) {'n': 135, 'avg': -0.03, 'wo': -0.157, 'worst': -6.85, 'total': -4.1}; CHECK {'n': 160, 'avg': 0.229, 'wo': 0.123, 'worst': 1.06, 'total': 36.7}. Proven (avg R > 0 and w/o best day > 0): **yes** -> exit / frequency parts only.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [211, 0.04, 8.392], stop [23, -1.153, -26.524], target [61, 0.832, 50.765]; hour: 14 [280, 0.128, 35.858], 15 [15, -0.215, -3.226]; spy_day: down [197, 0.171, 33.637], flat [98, -0.01, -1.005]; dow: Fri [83, 0.164, 13.589], Mon [124, 0.104, 12.939], Thu [54, -0.001, -0.045], Tue [19, 0.214, 4.075], Wed [15, 0.138, 2.074]; nth_entry_symday: 1st [295, 0.111, 32.633]

**FIT** — exit_reason: flatten [104, 0.001, 0.097], stop [15, -1.158, -17.363], target [16, 0.826, 13.212]; hour: 14 [127, -0.006, -0.82], 15 [8, -0.404, -3.235]; spy_day: down [110, 0.025, 2.791], flat [25, -0.274, -6.846]; dow: Fri [43, -0.195, -8.382], Mon [61, 0.134, 8.156], Thu [31, -0.124, -3.829]; nth_entry_symday: 1st [135, -0.03, -4.055]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-16 | ALNT | short | 14:00 | 75.05 | 76.87 | 73.46 | 15:53 | 77.7 | stop | -1.48 | None | None | 113.0 | fit |
| worst | 2026-11-20 | TTWO | short | 14:06 | 205.59 | 209.18 | 202.42 | 14:20 | 210.64 | stop | -1.44 | 0.16 | -3.65 | 14.0 | check |
| worst | 2026-11-20 | PPC | short | 14:11 | 27.78 | 28.17 | 27.51 | 14:48 | 28.26 | stop | -1.28 | None | None | 37.0 | check |
| worst | 2026-10-29 | JBS | short | 14:01 | 12.05 | 12.14 | 11.94 | 14:52 | 12.14 | stop | -1.22 | None | None | 51.0 | fit |
| worst | 2026-10-29 | VYX | short | 14:07 | 8.06 | 8.17 | 7.96 | 15:17 | 8.17 | stop | -1.2 | None | None | 70.0 | fit |
| best | 2026-10-29 | FA | short | 14:31 | 21.13 | 21.31 | 20.89 | 15:46 | 20.89 | target | 1.32 | None | None | 75.0 | fit |
| best | 2026-10-29 | XERS | short | 14:03 | 10.86 | 10.97 | 10.72 | 14:55 | 10.72 | target | 1.27 | None | None | 53.0 | fit |
| best | 2026-11-20 | SPCX | short | 14:06 | 130.16 | 132.07 | 128.0 | 15:55 | 128.01 | target | 1.12 | 1.35 | -0.21 | 109.0 | check |
| best | 2026-11-20 | CAPR | short | 14:40 | 7.95 | 8.25 | 7.62 | 15:18 | 7.63 | target | 1.07 | None | None | 38.0 | check |
| best | 2026-11-20 | IONQ | short | 14:00 | 21.42 | 22.18 | 20.64 | 15:55 | 20.61 | target | 1.02 | 1.17 | -0.05 | 114.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 1 of 25 FIT losers (worst 25) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 15:00 (8 trades, -3.23R) -> window parts.
- Market state: FIT by SPY day down [110, 0.025, 2.791], flat [25, -0.274, -6.846] -> SPY / QQQ gate parts.
- Exits: flatten [104, 0.001, 0.097], stop [15, -1.158, -17.363], target [16, 0.826, 13.212].
- Refire / stacking: 1st [135, -0.03, -4.055].

## FIT screen (replay of the FIT sessions, 13 sessions; 10 configurations)

Parent FIT replay: n 232, avg +0.012, w/o best -0.121, worst day -10.660.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-geom-t05s1 | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 242 | +0.075 | -0.027 | -6.170 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 239 | +0.017 | -0.071 | -9.200 |  |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 249 | +0.016 | -0.099 | -10.490 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 232 | -0.063 | -0.065 | -4.130 |  |
| E-geom-holdtr | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 232 | -0.001 | -0.141 | -11.420 |  |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 228 | +0.008 | -0.199 | -10.120 |  |
| E-ts60 | time stop: out at entry + 60 min | 232 | -0.115 | -0.126 | -10.070 |  |
| E-geom-t1s05 | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 176 | +0.061 | -0.317 | -10.490 |  |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 232 | -0.043 | -0.218 | -15.670 |  |
(top 10 of 9 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short-WB1` | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 152 / +0.303 / +0.181 / -1.000 | 152 / +0.248 / +0.290 / -1.290 | 4422 / -0.015 / -0.039 / -77.000 | 4686 / -0.023 / -0.035 / -77.130 | -1.3982 (-0.67), -0.2302 (-0.49) | **FAIL (check: FAIL avgR worst-day; 2y: PASS)** |

Educational only — not financial advice
