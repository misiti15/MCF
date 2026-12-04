Educational only — not financial advice

# GEN-261022-08-EMAdChglem0p094-Flow3ge1-RVolDayle0p59-AM-SPYgt0p25-holdtr-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **graveyard (comeback)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261022-08-EMAdChglem0p094-Flow3ge1-RVolDayle0p59-AM-SPYgt0p25-holdtr-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 120, 'avg': 0.083, 'wo': -0.271, 'worst': -18.67, 'total': 9.9}; FIT (sessions 2026-10-23..2026-11-10, 6 traded) {'n': 85, 'avg': -0.335, 'wo': -0.613, 'worst': -18.67, 'total': -28.5}; CHECK {'n': 35, 'avg': 1.097, 'wo': 0.221, 'worst': -0.74, 'total': 38.4}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [48, 0.912, 43.771], stop [72, -0.47, -33.844]; hour: 10 [117, 0.091, 10.664], 11 [3, -0.246, -0.737]; spy_day: down [22, 0.462, 10.174], flat [27, 1.205, 32.531], up [71, -0.462, -32.777]; dow: Fri [20, -0.219, -4.377], Mon [74, 0.371, 27.464], Thu [5, 0.619, 3.094], Tue [5, -0.448, -2.241], Wed [16, -0.876, -14.011]; nth_entry_symday: 1st [120, 0.083, 9.927]

**FIT** — exit_reason: flatten [20, 0.437, 8.734], stop [65, -0.572, -37.189]; hour: 10 [85, -0.335, -28.455]; spy_day: down [22, 0.462, 10.174], flat [3, -1.142, -3.425], up [60, -0.587, -35.203]; dow: Fri [20, -0.219, -4.377], Mon [50, -0.17, -8.493], Tue [2, -1.156, -2.311], Wed [13, -1.021, -13.274]; nth_entry_symday: 1st [85, -0.335, -28.455]

## Comeback teardown: every live day (all accounts)

| date | n | R | avg | win | first entry h | SPY fo 09:50 | QQQ fo 09:50 | breadth 09:50 | SPY fo close |
|---|---|---|---|---|---|---|---|---|---|
| 2026-10-23 | 1 | -1.11 | -1.114 | 0.00 | 10.85 | 0.1080000028014183 | 0.3449999988079071 | 0.5239999890327454 | 0.093 |
| 2026-11-02 | 22 | +10.17 | +0.462 | 0.59 | 10.33 | 0.11299999803304672 | 0.03200000151991844 | 0.6320000290870667 | -0.55 |
| 2026-11-04 | 13 | -13.27 | -1.021 | 0.00 | 10.18 | 0.5429999828338623 | 1.378000020980835 | 0.47699999809265137 | 0.557 |
| 2026-11-06 | 19 | -3.26 | -0.172 | 0.63 | 10.47 | 0.7799999713897705 | 0.6549999713897705 | 0.8420000076293945 | 0.44 |
| 2026-11-09 | 28 | -18.67 | -0.667 | 0.21 | 10.28 | 0.6890000104904175 | 1.4019999504089355 | 0.6650000214576721 | 1.616 |
| 2026-11-10 | 2 | -2.31 | -1.156 | 0.00 | 10.17 | 0.07199999690055847 | 0.21899999678134918 | 0.4449999928474426 | 0.13 |
| 2026-11-11 | 3 | -0.74 | -0.246 | 0.67 | 11.00 | -0.14399999380111694 | -0.3779999911785126 | 0.6039999723434448 | 0.478 |
| 2026-11-12 | 4 | +2.54 | +0.636 | 0.25 | 10.27 | 0.4429999887943268 | 0.8109999895095825 | 0.6309999823570251 | 0.508 |
| 2026-11-23 | 24 | +35.96 | +1.498 | 0.96 | 10.42 | -0.7540000081062317 | -1.3830000162124634 | 0.5009999871253967 | -0.257 |
| 2026-12-01 | 3 | +0.07 | +0.023 | 0.33 | 10.75 | 0.2809999883174896 | 0.5130000114440918 | 0.597000002861023 | 0.476 |
| 2026-12-03 | 1 | +0.55 | +0.549 | 1.00 | 10.68 | 0.16500000655651093 | 0.2980000078678131 | 0.5989999771118164 | 0.602 |

Best day 2026-11-23; best day vs the mean of the losing days: n 24.0 vs 11.0; R 35.956 vs -6.561; avg 1.498 vs -0.729; win 0.958 vs 0.252; first_h 10.417 vs 10.492; med_h 10.433 vs 10.71; syms 24.0 vs 11.0; spy_close_fo -0.257 vs 0.552; spy_fo_0950 -0.7540000081062317 vs 0.341; qqq_fo_0950 -1.3830000162124634 vs 0.604; breadth_0950 0.5009999871253967 vs 0.593

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-04 | VSNT | short | 10:42 | 34.7 | 34.81 | None | 10:46 | 34.88 | stop | -1.84 | None | None | 4.0 | fit |
| worst | 2026-11-09 | BMA | short | 10:58 | 57.06 | 57.99 | None | 12:18 | 58.42 | stop | -1.49 | None | None | 80.0 | fit |
| worst | 2026-11-02 | FCFS | short | 10:56 | 191.32 | 193.97 | None | 11:54 | 194.82 | stop | -1.36 | None | None | 58.0 | fit |
| worst | 2026-11-04 | ROST | short | 10:26 | 242.03 | 243.53 | None | 10:43 | 243.9 | stop | -1.33 | 0.21 | -1.33 | 17.0 | fit |
| worst | 2026-11-04 | FAF | short | 10:26 | 66.64 | 67.24 | None | 10:48 | 67.39 | stop | -1.31 | None | None | 22.0 | fit |
| best | 2026-11-23 | BTC | short | 10:26 | 28.08 | 28.33 | None | 15:00 | 27.09 | stop | 3.9 | None | None | 274.0 | check |
| best | 2026-11-12 | FWRG | short | 10:32 | 13.51 | 13.67 | None | 15:56 | 12.94 | flatten | 3.53 | None | None | 323.0 | check |
| best | 2026-11-02 | KMX | short | 10:51 | 58.21 | 58.8 | None | 15:55 | 56.19 | flatten | 3.37 | 3.5 | -0.08 | 304.0 | fit |
| best | 2026-11-23 | FETH | short | 10:26 | 17.87 | 18.09 | None | 15:56 | 17.14 | flatten | 3.31 | None | None | 330.0 | check |
| best | 2026-11-23 | BITX | short | 10:26 | 10.74 | 10.98 | None | 15:56 | 9.97 | flatten | 3.19 | 3.66 | -0.13 | 330.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 7 of 30 FIT losers (worst 30) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 10:00 (85 trades, -28.45R) -> window parts.
- Market state: FIT by SPY day down [22, 0.462, 10.174], flat [3, -1.142, -3.425], up [60, -0.587, -35.203] -> SPY / QQQ gate parts.
- Exits: flatten [20, 0.437, 8.734], stop [65, -0.572, -37.189].
- Refire / stacking: 1st [85, -0.335, -28.455].

## FIT screen (replay of the FIT sessions, 13 sessions; 40 configurations)

Parent FIT replay: n 75, avg -0.317, w/o best -0.421, worst day -14.890.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-spy-noadverse | skip strongly adverse tape: SPY from open not >= 0.3% against the trade | 5 | +0.416 | +0.036 | +0.110 |  |
| G-rvol_day-20% | tighten rvol_day <= 0.59 -> 0.472 (20%) | 84 | -0.199 | -0.274 | -10.240 | yes |
| G-ext-fo | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 53 | -0.149 | -0.355 | -10.480 | yes |
| G-qqq-with | QQQ from open on the trade's side | 1 | -0.118 | – | -0.120 |  |
| G-rvol_day-10% | tighten rvol_day <= 0.59 -> 0.531 (10%) | 122 | -0.246 | -0.299 | -16.980 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 59 | -0.221 | -0.336 | -9.760 | yes |
| G-gapdir-against | gap against the trade (short: gap up; long: gap down) | 95 | -0.275 | -0.340 | -14.840 | yes |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 75 | -0.260 | -0.359 | -14.890 | yes |
| G-win-late | window starts 30 min later (1020) | 103 | -0.287 | -0.359 | -14.880 | yes |
| G-notfri | no Friday entries | 71 | -0.273 | -0.379 | -14.890 | yes |
(top 10 of 38 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261022-08-EMAdChglem0p094-Flow3ge1-RVolDayle0p59-AM-SPYgt0p25-holdtr-short-WB1` | tighten rvol_day <= 0.59 -> 0.472 (20%) | 28 / +0.679 / +0.583 / +0.590 | 14 / +0.386 / +0.196 / -1.060 | 1053 / +0.020 / -0.064 / -41.070 | 602 / +0.020 / -0.048 / -29.540 | -1.9429 (-2.46), -0.0693 (-0.14) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: PASS)** |
| `GEN-261022-08-EMAdChglem0p094-Flow3ge1-RVolDayle0p59-AM-SPYgt0p25-holdtr-short-WB2` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 28 / +0.679 / +0.583 / +0.590 | 2 / +0.269 / -1.037 / -1.040 | 1053 / +0.020 / -0.064 / -41.070 | 202 / -0.059 / -0.173 / -5.510 | -2.6387 (-2.3), -0.246 (-0.28) | **FAIL (check: FAIL (only 2 trades: no evidence); 2y: FAIL avgR w/o-best)** |
| `GEN-261022-08-EMAdChglem0p094-Flow3ge1-RVolDayle0p59-AM-SPYgt0p25-holdtr-short-WB3` | tighten rvol_day <= 0.59 -> 0.472 (20%) + stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 28 / +0.679 / +0.583 / +0.590 | 0 / – / – / – | 1053 / +0.020 / -0.064 / -41.070 | 93 / +0.075 / -0.088 / -2.280 | -2.7154 (-2.44), -0.107 (-0.12) | **FAIL (check: FAIL (no trades); 2y: FAIL w/o-best)** |

Educational only — not financial advice
