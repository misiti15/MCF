Educational only — not financial advice

# NS2-sma50break-overbought-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **graveyard (comeback)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint NS2-sma50break-overbought-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 139, 'avg': -0.13, 'wo': -0.191, 'worst': -29.16, 'total': -18.0}; FIT (sessions 2026-10-08..2026-11-18, 10 traded) {'n': 72, 'avg': -0.377, 'wo': -0.414, 'worst': -29.16, 'total': -27.1}; CHECK {'n': 67, 'avg': 0.136, 'wo': 0.036, 'worst': -8.16, 'total': 9.1}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [21, -0.087, -1.825], stop [62, -1.113, -68.984], target [54, 0.95, 51.294]; hour: 9 [18, 0.709, 12.766], 10 [55, -0.329, -18.107], 11 [64, -0.221, -14.173]; spy_day: down [16, 0.07, 1.126], flat [22, 0.285, 6.26], up [99, -0.272, -26.9]; dow: Fri [6, 0.726, 4.358], Mon [9, 0.289, 2.599], Thu [66, -0.443, -29.208], Tue [27, 0.295, 7.974], Wed [29, -0.181, -5.238]; nth_entry_symday: 1st [137, -0.142, -19.514]

**FIT** — exit_reason: flatten [9, -0.053, -0.481], stop [41, -1.112, -45.578], target [20, 0.873, 17.452]; hour: 9 [2, -0.118, -0.237], 10 [30, -0.453, -13.587], 11 [38, -0.389, -14.783]; spy_day: down [11, -0.168, -1.848], flat [8, -0.206, -1.645], up [51, -0.492, -25.114]; dow: Fri [2, 0.878, 1.757], Mon [3, 0.547, 1.642], Thu [46, -0.637, -29.288], Tue [12, -0.083, -1.0], Wed [7, -0.245, -1.716]; nth_entry_symday: 1st [70, -0.409, -28.607]

## Comeback teardown: every live day (all accounts)

| date | n | R | avg | win | first entry h | SPY fo 09:50 | QQQ fo 09:50 | breadth 09:50 | SPY fo close |
|---|---|---|---|---|---|---|---|---|---|
| 2026-10-12 | 1 | +0.20 | +0.195 | 1.00 | 10.25 | -0.04500000178813934 | -0.24400000274181366 | 0.3580000102519989 | -0.191 |
| 2026-10-13 | 7 | -1.84 | -0.263 | 0.43 | 10.33 | 0.13600000739097595 | 0.5550000071525574 | 0.3869999945163727 | 0.054 |
| 2026-10-14 | 2 | +1.84 | +0.921 | 1.00 | 10.77 | 0.15700000524520874 | 0.2980000078678131 | 0.43799999356269836 | -0.931 |
| 2026-10-15 | 42 | -29.16 | -0.694 | 0.19 | 9.83 | -0.014000000432133675 | 0.013000000268220901 | 0.4790000021457672 | 0.573 |
| 2026-10-20 | 5 | +0.84 | +0.168 | 0.60 | 10.77 | 0.032999999821186066 | -0.23899999260902405 | 0.7129999995231628 | 0.382 |
| 2026-10-22 | 4 | -0.13 | -0.033 | 0.50 | 10.17 | -0.007000000216066837 | -0.04699999839067459 | 0.6140000224113464 | -0.608 |
| 2026-10-26 | 2 | +1.45 | +0.723 | 1.00 | 11.17 | 0.10999999940395355 | 0.08100000023841858 | 0.5550000071525574 | 0.367 |
| 2026-11-06 | 2 | +1.76 | +0.878 | 1.00 | 11.45 | 0.7799999713897705 | 0.6549999713897705 | 0.8420000076293945 | 0.44 |
| 2026-11-18 | 5 | -3.56 | -0.712 | 0.20 | 9.93 | -0.492000013589859 | -0.8309999704360962 | 0.35499998927116394 | -0.421 |
| 2026-11-19 | 1 | +0.37 | +0.372 | 1.00 | 11.18 | 0.20999999344348907 | 0.527999997138977 | 0.5070000290870667 | -2.627 |
| 2026-11-20 | 4 | +2.60 | +0.650 | 1.00 | 9.95 | 0.003000000026077032 | -0.2630000114440918 | 0.6439999938011169 | -2.612 |
| 2026-11-23 | 4 | -0.73 | -0.183 | 0.50 | 9.85 | -0.7540000081062317 | -1.3830000162124634 | 0.5009999871253967 | -0.257 |
| 2026-11-24 | 8 | +6.95 | +0.869 | 1.00 | 9.85 | 0.4009999930858612 | 0.0949999988079071 | 0.7590000033378601 | 0.145 |
| 2026-11-25 | 11 | -8.16 | -0.742 | 0.18 | 9.92 | -0.7950000166893005 | -1.0809999704360962 | 0.289000004529953 | 1.748 |
| 2026-11-30 | 2 | +1.69 | +0.844 | 1.00 | 11.33 | 0.0729999989271164 | 0.1770000010728836 | 0.5139999985694885 | 0.143 |
| 2026-12-01 | 7 | +2.03 | +0.290 | 0.71 | 9.85 | 0.2809999883174896 | 0.5130000114440918 | 0.597000002861023 | 0.476 |
| 2026-12-02 | 11 | +4.64 | +0.422 | 0.46 | 9.85 | 0.3199999928474426 | 0.42399999499320984 | 0.8169999718666077 | 0.329 |
| 2026-12-03 | 19 | -0.29 | -0.015 | 0.42 | 10.27 | 0.16500000655651093 | 0.2980000078678131 | 0.5989999771118164 | 0.602 |

Best day 2026-11-24; best day vs the mean of the losing days: n 8.0 vs 13.143; R 6.948 vs -6.268; avg 0.869 vs -0.377; win 1.0 vs 0.346; first_h 9.85 vs 10.043; med_h 9.875 vs 10.727; syms 8.0 vs 13.143; spy_close_fo 0.145 vs 0.242; spy_fo_0950 0.4009999930858612 vs -0.252; qqq_fo_0950 0.0949999988079071 vs -0.354; breadth_0950 0.7590000033378601 vs 0.461

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-10-22 | FLUT | short | 10:30 | 79.34 | 80.23 | 78.37 | 11:29 | 80.52 | stop | -1.37 | 0.52 | -1.4 | 59.0 | fit |
| worst | 2026-11-25 | WYNN | short | 10:57 | 84.14 | 85.11 | 83.41 | 12:04 | 85.33 | stop | -1.27 | 0.77 | -1.03 | 67.0 | check |
| worst | 2026-10-15 | GFS | short | 11:21 | 47.91 | 48.44 | 47.34 | 11:44 | 48.55 | stop | -1.26 | 0.72 | -1.52 | 23.0 | fit |
| worst | 2026-10-15 | ONDS | short | 11:05 | 6.14 | 6.23 | 6.04 | 11:11 | 6.23 | stop | -1.26 | 0.23 | -1.02 | 6.0 | fit |
| worst | 2026-11-18 | VFC | short | 10:16 | 20.77 | 20.93 | 20.51 | 10:21 | 20.95 | stop | -1.24 | 0.34 | -1.11 | 5.0 | fit |
| best | 2026-12-02 | TEM | short | 09:53 | 64.64 | 65.4 | 62.49 | 10:22 | 62.46 | target | 2.83 | 3.15 | -0.18 | 29.0 | check |
| best | 2026-12-02 | CBRS | short | 09:51 | 121.46 | 123.32 | 116.92 | 10:24 | 116.88 | target | 2.44 | 2.72 | -0.61 | 33.0 | check |
| best | 2026-11-24 | SCO | short | 10:48 | 21.95 | 22.18 | 21.6 | 11:49 | 21.61 | target | 1.47 | 1.53 | -0.87 | 62.0 | check |
| best | 2026-12-02 | BMNR | short | 09:56 | 14.46 | 14.75 | 14.05 | 10:38 | 14.06 | target | 1.4 | 1.52 | -0.09 | 42.0 | check |
| best | 2026-12-02 | CRWV | short | 09:51 | 52.86 | 54.32 | 50.82 | 10:39 | 50.83 | target | 1.39 | 1.43 | -0.71 | 48.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 13 of 45 FIT losers (worst 45) were +0.5R first, 4 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 11:00 (38 trades, -14.78R) -> window parts.
- Market state: FIT by SPY day down [11, -0.168, -1.848], flat [8, -0.206, -1.645], up [51, -0.492, -25.114] -> SPY / QQQ gate parts.
- Exits: flatten [9, -0.053, -0.481], stop [41, -1.112, -45.578], target [20, 0.873, 17.452].
- Refire / stacking: 1st [70, -0.409, -28.607].

## FIT screen (replay of the FIT sessions, 29 sessions; 31 configurations)

Parent FIT replay: n 221, avg +0.146, w/o best +0.038, worst day -6.830.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-notmon | no Monday entries | 207 | +0.187 | +0.083 | -6.830 | yes |
| G-adv2x | liquidity floor (min_adv) -> 190M | 155 | +0.187 | +0.070 | -3.560 | yes |
| G-ext-fo | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 148 | +0.272 | -0.026 | -5.460 |  |
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 213 | +0.173 | +0.069 | -6.830 | yes |
| G-spy-noadverse | skip strongly adverse tape: SPY from open not >= 0.3% against the trade | 97 | +0.136 | +0.091 | -3.380 |  |
| G-notfri | no Friday entries | 179 | +0.171 | +0.038 | -6.830 | yes |
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 219 | +0.157 | +0.051 | -6.830 |  |
| E-geom-holdtr | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 219 | +0.157 | +0.042 | -9.670 |  |
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 177 | +0.167 | +0.030 | -6.830 |  |
| G-px20 | price >= $20 | 217 | +0.146 | +0.034 | -6.830 |  |
(top 10 of 29 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `NS2-sma50break-overbought-short-WB1` | no Monday entries | 74 / -0.040 / -0.197 / -8.180 | 70 / -0.057 / -0.228 / -8.180 | 1657 / -0.051 / -0.086 / -24.500 | 1406 / -0.020 / -0.060 / -21.570 | -0.1354 (-0.48), 0.1696 (1.79) | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |
| `NS2-sma50break-overbought-short-WB2` | liquidity floor (min_adv) -> 190M | 74 / -0.040 / -0.197 / -8.180 | 40 / -0.169 / -0.370 / -5.470 | 1657 / -0.051 / -0.086 / -24.500 | 1183 / -0.076 / -0.106 / -22.360 | -0.4802 (-0.68), -0.0202 (-0.18) | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR)** |
| `NS2-sma50break-overbought-short-WB3` | no Monday entries + liquidity floor (min_adv) -> 190M | 74 / -0.040 / -0.197 / -8.180 | 37 / -0.186 / -0.410 / -5.470 | 1657 / -0.051 / -0.086 / -24.500 | 971 / -0.031 / -0.065 / -14.970 | -0.4939 (-0.66), 0.1619 (1.12) | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |

Educational only — not financial advice
