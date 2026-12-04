Educational only — not financial advice

# GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **graveyard (comeback)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 396, 'avg': 0.032, 'wo': -0.189, 'worst': -63.57, 'total': 12.6}; FIT (sessions 2026-10-22..2026-11-16, 10 traded) {'n': 112, 'avg': -0.014, 'wo': -0.213, 'worst': -11.72, 'total': -1.6}; CHECK {'n': 284, 'avg': 0.05, 'wo': -0.268, 'worst': -63.57, 'total': 14.2}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [245, 0.726, 177.951], stop [151, -1.095, -165.363]; hour: 10 [386, 0.015, 5.629], 11 [10, 0.696, 6.959]; spy_day: down [175, -0.555, -97.094], flat [110, -0.006, -0.654], up [111, 0.994, 110.336]; dow: Fri [91, -0.787, -71.625], Mon [56, 0.46, 25.788], Thu [37, -0.765, -28.323], Tue [89, -0.029, -2.617], Wed [123, 0.727, 89.366]; nth_entry_symday: 1st [396, 0.032, 12.588]

**FIT** — exit_reason: flatten [68, 0.674, 45.8], stop [44, -1.077, -47.386]; hour: 10 [107, -0.079, -8.478], 11 [5, 1.378, 6.892]; spy_day: down [37, 0.177, 6.557], flat [72, -0.112, -8.047], up [3, -0.032, -0.095]; dow: Fri [18, -0.277, -4.989], Mon [18, 1.022, 18.395], Thu [13, -0.617, -8.015], Tue [48, -0.244, -11.717], Wed [15, 0.316, 4.742]; nth_entry_symday: 1st [112, -0.014, -1.585]

## Comeback teardown: every live day (all accounts)

| date | n | R | avg | win | first entry h | SPY fo 09:50 | QQQ fo 09:50 | breadth 09:50 | SPY fo close |
|---|---|---|---|---|---|---|---|---|---|
| 2026-10-22 | 4 | -4.26 | -1.066 | 0.00 | 10.60 | -0.007000000216066837 | -0.04699999839067459 | 0.6140000224113464 | -0.608 |
| 2026-10-23 | 4 | +1.53 | +0.382 | 0.75 | 10.33 | 0.1080000028014183 | 0.3449999988079071 | 0.5239999890327454 | 0.093 |
| 2026-10-28 | 12 | +4.84 | +0.403 | 0.58 | 10.47 | -0.22200000286102295 | -0.46700000762939453 | 0.4740000069141388 | -0.026 |
| 2026-10-29 | 8 | -2.70 | -0.337 | 0.38 | 10.85 | -0.1459999978542328 | -0.5260000228881836 | 0.5860000252723694 | -0.164 |
| 2026-10-30 | 11 | -4.62 | -0.420 | 0.27 | 10.42 | -0.14100000262260437 | -0.15800000727176666 | 0.3479999899864197 | -1.227 |
| 2026-11-05 | 1 | -1.06 | -1.057 | 0.00 | 10.97 | -1.2419999837875366 | -1.972000002861023 | 0.23199999332427979 | -3.348 |
| 2026-11-10 | 48 | -11.72 | -0.244 | 0.46 | 10.83 | 0.07199999690055847 | 0.21899999678134918 | 0.4449999928474426 | 0.13 |
| 2026-11-11 | 3 | -0.10 | -0.032 | 0.33 | 10.45 | -0.14399999380111694 | -0.3779999911785126 | 0.6039999723434448 | 0.478 |
| 2026-11-13 | 3 | -1.90 | -0.632 | 0.00 | 10.37 | -0.6169999837875366 | -0.828000009059906 | 0.3919999897480011 | -0.847 |
| 2026-11-16 | 18 | +18.39 | +1.022 | 0.78 | 10.42 | -0.17100000381469727 | -0.1120000034570694 | 0.48899999260902405 | -1.189 |
| 2026-11-17 | 11 | -6.86 | -0.624 | 0.27 | 10.58 | 0.0729999989271164 | -0.24699999392032623 | 0.6480000019073486 | -1.281 |
| 2026-11-18 | 38 | -12.91 | -0.340 | 0.37 | 10.42 | -0.492000013589859 | -0.8309999704360962 | 0.35499998927116394 | -0.421 |
| 2026-11-19 | 24 | -20.31 | -0.846 | 0.08 | 10.35 | 0.20999999344348907 | 0.527999997138977 | 0.5070000290870667 | -2.627 |
| 2026-11-20 | 65 | -63.57 | -0.978 | 0.05 | 10.38 | 0.003000000026077032 | -0.2630000114440918 | 0.6439999938011169 | -2.612 |
| 2026-11-23 | 18 | -0.24 | -0.013 | 0.39 | 10.85 | -0.7540000081062317 | -1.3830000162124634 | 0.5009999871253967 | -0.257 |
| 2026-11-25 | 35 | +80.97 | +2.313 | 1.00 | 10.35 | -0.7950000166893005 | -1.0809999704360962 | 0.289000004529953 | 1.748 |
| 2026-11-27 | 8 | -3.07 | -0.383 | 0.25 | 10.35 | -0.652999997138977 | -1.190999984741211 | 0.335999995470047 | 0.434 |
| 2026-11-30 | 20 | +7.63 | +0.382 | 0.60 | 10.42 | 0.0729999989271164 | 0.1770000010728836 | 0.5139999985694885 | 0.143 |
| 2026-12-01 | 30 | +15.96 | +0.532 | 0.70 | 10.33 | 0.2809999883174896 | 0.5130000114440918 | 0.597000002861023 | 0.476 |
| 2026-12-02 | 35 | +16.57 | +0.473 | 0.80 | 10.42 | 0.3199999928474426 | 0.42399999499320984 | 0.8169999718666077 | 0.329 |

Best day 2026-11-25; best day vs the mean of the losing days: n 35.0 vs 18.615; R 80.97 vs -10.254; avg 2.313 vs -0.536; win 1.0 vs 0.219; first_h 10.35 vs 10.571; med_h 10.517 vs 10.696; syms 35.0 vs 18.615; spy_close_fo 1.748 vs -0.95; spy_fo_0950 -0.7950000166893005 vs -0.295; qqq_fo_0950 -1.0809999704360962 vs -0.544; breadth_0950 0.289000004529953 vs 0.478

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-12-02 | BTCZ | long | 10:26 | 5.41 | 5.3 | None | 11:50 | 5.28 | stop | -1.39 | None | None | 85.0 | check |
| worst | 2026-11-19 | FN | long | 10:35 | 333.44 | 325.03 | None | 11:53 | 322.41 | stop | -1.33 | 0.28 | -1.24 | 78.0 | check |
| worst | 2026-11-20 | EXK | long | 10:27 | 5.8 | 5.66 | None | 12:38 | 5.65 | stop | -1.26 | None | None | 132.0 | check |
| worst | 2026-11-20 | UEC | long | 10:34 | 5.57 | 5.45 | None | 11:56 | 5.44 | stop | -1.25 | None | None | 81.0 | check |
| worst | 2026-11-18 | UUUU | long | 10:37 | 5.93 | 5.8 | None | 11:55 | 5.79 | stop | -1.25 | None | None | 78.0 | check |
| best | 2026-11-25 | GENI | long | 10:31 | 5.0 | 4.88 | None | 15:56 | 5.66 | flatten | 5.31 | None | None | 325.0 | check |
| best | 2026-11-25 | METU | long | 10:31 | 18.48 | 17.96 | None | 15:57 | 20.7 | flatten | 4.3 | 4.4 | -0.33 | 325.0 | check |
| best | 2026-11-25 | HL | long | 10:51 | 10.47 | 10.25 | None | 15:56 | 11.3 | flatten | 3.74 | 4.25 | -0.18 | 305.0 | check |
| best | 2026-11-25 | QXO | long | 10:21 | 10.88 | 10.59 | None | 15:57 | 11.97 | flatten | 3.73 | 4.58 | -0.19 | 336.0 | check |
| best | 2026-11-16 | VIXY | long | 10:56 | 18.45 | 18.11 | None | 15:55 | 19.75 | flatten | 3.72 | None | None | 299.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 10 of 29 FIT losers (worst 29) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 10:00 (107 trades, -8.48R) -> window parts.
- Market state: FIT by SPY day down [37, 0.177, 6.557], flat [72, -0.112, -8.047], up [3, -0.032, -0.095] -> SPY / QQQ gate parts.
- Exits: flatten [68, 0.674, 45.8], stop [44, -1.077, -47.386].
- Refire / stacking: 1st [112, -0.014, -1.585].

## FIT screen (replay of the FIT sessions, 18 sessions; 37 configurations)

Parent FIT replay: n 150, avg -0.390, w/o best -0.442, worst day -47.770.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 18 | +0.794 | +0.511 | -4.140 |  |
| G-breadth-with | breadth on the trade's side (long: >= 0.5; short: <= 0.5) | 7 | +0.335 | -0.517 | -2.070 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 150 | -0.104 | -0.144 | -11.170 | yes |
| G-spy_fo-0.10 | tighten spy_fo < 0 -> -0.1 (0.10) | 133 | -0.199 | -0.247 | -16.780 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 160 | -0.264 | -0.301 | -24.500 | yes |
| E-ts60 | time stop: out at entry + 60 min | 150 | -0.266 | -0.309 | -37.040 | yes |
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 9 | -0.187 | -0.438 | -1.860 |  |
| G-spy-noadverse | skip strongly adverse tape: SPY from open not >= 0.3% against the trade | 120 | -0.355 | -0.419 | -47.770 | yes |
| E-geom-holdtr | exit geometry hold -> holdtr (1R stop, no target, 1R trail once +1R) | 150 | -0.376 | -0.435 | -49.490 |  |
| E-geom-t1s1 | exit geometry hold -> t1s1 (1R target / 1R stop) | 150 | -0.383 | -0.436 | -49.770 |  |
(top 10 of 35 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long-WB1` | tighten spy_fo < 0 -> -0.1 (0.10) | 341 / +0.484 / -0.086 / -49.600 | 253 / +0.448 / -0.423 / -49.600 | 1460 / +0.239 / +0.078 / -46.210 | 1104 / +0.093 / -0.001 / -40.560 | -4.6972 (-1.34), -1.0953 (-0.96) | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |
| `GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long-WB2` | skip strongly adverse tape: SPY from open not >= 0.3% against the trade | 341 / +0.484 / -0.086 / -49.600 | 177 / +0.547 / +0.353 / -8.330 | 1460 / +0.239 / +0.078 / -46.210 | 1111 / +0.225 / +0.011 / -46.210 | -6.1993 (-0.42), -0.4417 (-1.87) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |
| `GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long-WB3` | tighten spy_fo < 0 -> -0.1 (0.10) + skip strongly adverse tape: SPY from open not >= 0.3% against the trade | 341 / +0.484 / -0.086 / -49.600 | 89 / +0.507 / +0.051 / -7.320 | 1460 / +0.239 / +0.078 / -46.210 | 702 / -0.100 / -0.150 / -40.560 | -10.8965 (-0.72), -1.8667 (-1.64) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
