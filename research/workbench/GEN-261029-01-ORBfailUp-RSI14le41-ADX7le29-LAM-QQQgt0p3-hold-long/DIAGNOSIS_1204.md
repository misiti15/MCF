Educational only — not financial advice

# GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **graveyard (comeback)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 268, 'avg': 0.095, 'wo': -0.054, 'worst': -22.58, 'total': 25.3}; FIT (sessions 2026-11-03..2026-11-11, 5 traded) {'n': 104, 'avg': -0.06, 'wo': -0.562, 'worst': -22.58, 'total': -6.2}; CHECK {'n': 164, 'avg': 0.193, 'wo': -0.047, 'worst': -3.37, 'total': 31.6}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [210, 0.441, 92.693], stop [58, -1.161, -67.344]; hour: 10 [5, 0.189, 0.947], 11 [241, 0.094, 22.595], 12 [22, 0.082, 1.807]; spy_day: flat [32, -0.141, -4.507], up [236, 0.127, 29.856]; dow: Fri [37, -0.701, -25.949], Mon [24, -0.197, -4.732], Thu [93, 0.36, 33.466], Tue [65, -0.032, -2.104], Wed [49, 0.503, 24.668]; nth_entry_symday: 1st [268, 0.095, 25.349]

**FIT** — exit_reason: flatten [74, 0.383, 28.342], stop [30, -1.152, -34.566]; hour: 10 [2, 1.056, 2.113], 11 [93, -0.075, -6.965], 12 [9, -0.152, -1.371]; spy_day: flat [17, -0.238, -4.046], up [87, -0.025, -2.177]; dow: Fri [29, -0.778, -22.575], Mon [9, -0.474, -4.27], Tue [17, -0.238, -4.046], Wed [49, 0.503, 24.668]; nth_entry_symday: 1st [104, -0.06, -6.223]

## Comeback teardown: every live day (all accounts)

| date | n | R | avg | win | first entry h | SPY fo 09:50 | QQQ fo 09:50 | breadth 09:50 | SPY fo close |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-03 | 7 | -2.65 | -0.379 | 0.29 | 11.08 | 0.17299999296665192 | 0.2939999997615814 | 0.4429999887943268 | 0.153 |
| 2026-11-06 | 29 | -22.57 | -0.778 | 0.10 | 11.42 | 0.7799999713897705 | 0.6549999713897705 | 0.8420000076293945 | 0.44 |
| 2026-11-09 | 9 | -4.27 | -0.474 | 0.22 | 11.10 | 0.6890000104904175 | 1.4019999504089355 | 0.6650000214576721 | 1.616 |
| 2026-11-10 | 10 | -1.39 | -0.139 | 0.50 | 11.10 | 0.07199999690055847 | 0.21899999678134918 | 0.4449999928474426 | 0.13 |
| 2026-11-11 | 49 | +24.67 | +0.503 | 0.71 | 10.92 | -0.14399999380111694 | -0.3779999911785126 | 0.6039999723434448 | 0.478 |
| 2026-11-12 | 17 | -2.22 | -0.131 | 0.41 | 10.93 | 0.4429999887943268 | 0.8109999895095825 | 0.6309999823570251 | 0.508 |
| 2026-11-27 | 8 | -3.37 | -0.422 | 0.25 | 11.92 | -0.652999997138977 | -1.190999984741211 | 0.335999995470047 | 0.434 |
| 2026-11-30 | 15 | -0.46 | -0.031 | 0.40 | 11.27 | 0.0729999989271164 | 0.1770000010728836 | 0.5139999985694885 | 0.143 |
| 2026-12-01 | 48 | +1.94 | +0.040 | 0.46 | 11.00 | 0.2809999883174896 | 0.5130000114440918 | 0.597000002861023 | 0.476 |
| 2026-12-03 | 76 | +35.69 | +0.470 | 0.60 | 10.92 | 0.16500000655651093 | 0.2980000078678131 | 0.5989999771118164 | 0.602 |

Best day 2026-12-03; best day vs the mean of the losing days: n 76.0 vs 13.571; R 35.69 vs -5.279; avg 0.47 vs -0.336; win 0.605 vs 0.31; first_h 10.917 vs 11.26; med_h 11.425 vs 11.56; syms 76.0 vs 13.571; spy_close_fo 0.602 vs 0.489; spy_fo_0950 0.16500000655651093 vs 0.225; qqq_fo_0950 0.2980000078678131 vs 0.338; breadth_0950 0.5989999771118164 vs 0.554

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-06 | LYG | long | 11:26 | 5.13 | 5.08 | None | 14:32 | 5.08 | stop | -1.45 | None | None | 186.0 | fit |
| worst | 2026-12-03 | PPL | long | 11:02 | 35.52 | 35.42 | None | 11:41 | 35.4 | stop | -1.42 | 0.17 | -1.18 | 40.0 | check |
| worst | 2026-11-10 | XNTK | long | 11:39 | 318.64 | 316.9 | None | 12:00 | 316.42 | stop | -1.37 | None | None | 21.0 | fit |
| worst | 2026-12-03 | CX | long | 11:20 | 10.3 | 10.22 | None | 12:37 | 10.21 | stop | -1.35 | None | None | 76.0 | check |
| worst | 2026-11-10 | QYLD | long | 11:35 | 17.54 | 17.45 | None | 11:56 | 17.45 | stop | -1.31 | None | None | 20.0 | fit |
| best | 2026-11-11 | MTCH | long | 11:17 | 40.18 | 39.79 | None | 15:56 | 41.59 | flatten | 3.61 | 3.78 | -0.03 | 279.0 | fit |
| best | 2026-12-03 | AOS | long | 11:35 | 65.15 | 64.73 | None | 15:56 | 66.42 | flatten | 3.0 | 3.29 | -0.29 | 261.0 | check |
| best | 2026-12-03 | UDR | long | 11:02 | 36.61 | 36.46 | None | 15:58 | 37.03 | flatten | 2.63 | 3.17 | -0.32 | 296.0 | check |
| best | 2026-12-03 | JAN | long | 11:06 | 34.21 | 33.91 | None | 15:57 | 34.93 | flatten | 2.36 | None | None | 291.0 | check |
| best | 2026-12-01 | BSP | long | 12:00 | 42.75 | 41.77 | None | 15:56 | 44.99 | flatten | 2.27 | None | None | 235.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 13 of 32 FIT losers (worst 32) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 11:00 (93 trades, -6.96R) -> window parts.
- Market state: FIT by SPY day flat [17, -0.238, -4.046], up [87, -0.025, -2.177] -> SPY / QQQ gate parts.
- Exits: flatten [74, 0.383, 28.342], stop [30, -1.152, -34.566].
- Refire / stacking: 1st [104, -0.06, -6.223].

## FIT screen (replay of the FIT sessions, 7 sessions; 37 configurations)

Parent FIT replay: n 174, avg -0.065, w/o best -0.237, worst day -22.080.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-qqq_fo-0.20 | tighten qqq_fo > 0.3 -> 0.5 (0.20) | 85 | +0.202 | -0.125 | -7.350 | yes |
| E-ts60 | time stop: out at entry + 60 min | 174 | +0.056 | +0.016 | -4.680 | yes |
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 77 | +0.059 | -0.011 | -3.170 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 174 | +0.003 | -0.052 | -4.040 | yes |
| G-notfri | no Friday entries | 103 | +0.104 | -0.157 | -7.350 | yes |
| E-geom-t1s1 | exit geometry hold -> t1s1 (1R target / 1R stop) | 174 | +0.008 | -0.095 | -14.600 | yes |
| G-rsi-10% | tighten rsi <= 41 -> 36.9 (10%) | 102 | +0.059 | -0.150 | -13.860 | yes |
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 144 | +0.009 | -0.142 | -17.220 | yes |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 174 | +0.002 | -0.151 | -9.340 | yes |
| G-rsi-20% | tighten rsi <= 41 -> 32.8 (20%) | 70 | +0.043 | -0.192 | -6.930 | yes |
(top 10 of 35 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long-WB1` | tighten qqq_fo > 0.3 -> 0.5 (0.20) | 127 / +0.195 / -0.125 / -4.000 | 115 / +0.225 / -0.136 / -4.000 | 5631 / +0.161 / +0.029 / -44.640 | 3604 / +0.246 / +0.051 / -33.600 | 0.2082 (1.51), -0.1011 (-0.14) | **PASS** |
| `GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long-WB2` | gap on the trade's side (short: gap down; long: gap up) | 127 / +0.195 / -0.125 / -4.000 | 48 / -0.141 / -0.174 / -3.220 | 5631 / +0.161 / +0.029 / -44.640 | 3153 / +0.169 / +0.070 / -41.830 | -6.308 (-0.89), -1.9026 (-0.81) | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |

Educational only — not financial advice
