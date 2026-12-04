Educational only — not financial advice

# GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LUNCH-QQQltm0p6-hold-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Graveyard (graveyard)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LUNCH-QQQltm0p6-hold-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 110, 'avg': -0.155, 'wo': -0.257, 'worst': -19.92, 'total': -17.1}; FIT (sessions 2026-10-30..2026-11-17, 5 traded) {'n': 64, 'avg': 0.191, 'wo': 0.114, 'worst': -0.45, 'total': 12.2}; CHECK {'n': 46, 'avg': -0.637, 'wo': -0.734, 'worst': -19.92, 'total': -29.3}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [65, 0.504, 32.729], stop [45, -1.107, -49.806]; hour: 11 [60, -0.294, -17.638], 12 [35, 0.106, 3.721], 13 [14, -0.15, -2.101], 14 [1, -1.059, -1.059]; spy_day: down [90, 0.026, 2.361], flat [2, 0.242, 0.485], up [18, -1.107, -19.922]; dow: Fri [29, 0.179, 5.201], Mon [19, 0.386, 7.343], Thu [24, -0.191, -4.582], Tue [6, -0.041, -0.249], Wed [32, -0.775, -24.791]; nth_entry_symday: 1st [110, -0.155, -17.077]

**FIT** — exit_reason: flatten [53, 0.462, 24.492], stop [11, -1.115, -12.264]; hour: 11 [24, 0.178, 4.264], 12 [28, 0.354, 9.917], 13 [11, -0.081, -0.893], 14 [1, -1.059, -1.059]; spy_day: down [64, 0.191, 12.228]; dow: Fri [27, 0.082, 2.227], Mon [17, 0.403, 6.858], Thu [14, 0.242, 3.392], Tue [6, -0.041, -0.249]; nth_entry_symday: 1st [64, 0.191, 12.228]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-25 | LQDA | short | 11:31 | 55.0 | 55.94 | None | 11:56 | 56.11 | stop | -1.21 | 0.13 | -1.18 | 26.0 | check |
| worst | 2026-11-25 | HSBC | short | 11:45 | 79.92 | 80.33 | None | 12:00 | 80.38 | stop | -1.21 | 0.39 | -1.06 | 14.0 | check |
| worst | 2026-11-05 | FUTU | short | 11:31 | 91.76 | 93.17 | None | 12:30 | 93.39 | stop | -1.19 | 0.14 | -1.07 | 59.0 | fit |
| worst | 2026-11-19 | KO | short | 11:31 | 95.65 | 96.01 | None | 12:50 | 96.02 | stop | -1.18 | 0.13 | -1.06 | 79.0 | check |
| worst | 2026-11-05 | RIVN | short | 11:32 | 13.12 | 13.36 | None | 15:54 | 13.37 | stop | -1.17 | 1.32 | -1.11 | 261.0 | fit |
| best | 2026-11-17 | HZN | short | 11:36 | 82.63 | 83.24 | None | 15:55 | 80.96 | flatten | 2.71 | None | None | 260.0 | fit |
| best | 2026-11-20 | META | short | 11:32 | 572.62 | 579.35 | None | 15:56 | 559.36 | flatten | 1.95 | 2.07 | -0.47 | 264.0 | check |
| best | 2026-11-23 | SQQQ | short | 11:42 | 47.02 | 47.55 | None | 15:56 | 46.15 | flatten | 1.59 | 3.77 | -0.19 | 254.0 | check |
| best | 2026-11-16 | IEMG | short | 12:06 | 72.39 | 72.78 | None | 15:55 | 71.81 | flatten | 1.44 | 1.67 | -0.03 | 229.0 | fit |
| best | 2026-11-05 | NTNX | short | 11:32 | 59.93 | 60.93 | None | 15:56 | 58.56 | flatten | 1.36 | 1.53 | -0.22 | 264.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 10 of 23 FIT losers (worst 23) were +0.5R first, 7 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 14:00 (1 trades, -1.06R) -> window parts.
- Market state: FIT by SPY day down [64, 0.191, 12.228] -> SPY / QQQ gate parts.
- Exits: flatten [53, 0.462, 24.492], stop [11, -1.115, -12.264].
- Refire / stacking: 1st [64, 0.191, 12.228].

## FIT screen (replay of the FIT sessions, 13 sessions; 31 configurations)

Parent FIT replay: n 96, avg +0.396, w/o best +0.033, worst day -1.880.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 61 | +0.659 | +0.422 | -0.980 | yes |
| G-gapdir-against | gap against the trade (short: gap up; long: gap down) | 3 | +1.365 | -0.381 | -0.760 |  |
| G-notfri | no Friday entries | 63 | +0.638 | +0.141 | -1.880 | yes |
| E-geom-t1s1 | exit geometry hold -> t1s1 (1R target / 1R stop) | 126 | +0.410 | +0.280 | -1.490 |  |
| E-ts60 | time stop: out at entry + 60 min | 112 | +0.441 | +0.172 | -1.900 | yes |
| E-geom-holdtr | exit geometry hold -> holdtr (1R stop, no target, 1R trail once +1R) | 111 | +0.373 | +0.182 | -1.970 |  |
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 34 | +0.365 | +0.185 | -2.040 |  |
| G-qqq_fo-0.10 | tighten qqq_fo < -0.6 -> -0.7 (0.10) | 93 | +0.438 | +0.080 | -1.880 | yes |
| G-from_pc_atr-10% | tighten from_pc_atr <= -0.96 -> -1.056 (10%) | 77 | +0.423 | +0.090 | -1.840 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 86 | +0.505 | -0.005 | -2.880 |  |
(top 10 of 29 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LUNCH-QQQltm0p6-hold-short-WB1` | entry on the far side of VWAP (short above VWAP; long below) | 51 / -0.598 / -0.713 / -22.650 | 20 / -0.691 / -0.764 / -5.570 | 852 / -0.013 / -0.119 / -61.470 | 490 / +0.005 / -0.126 / -36.950 | 2.7776 (0.93), 0.1219 (0.15) | **FAIL (check: FAIL avgR; 2y: PASS)** |
| `GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LUNCH-QQQltm0p6-hold-short-WB2` | no Friday entries | 51 / -0.598 / -0.713 / -22.650 | 48 / -0.713 / -0.774 / -22.650 | 852 / -0.013 / -0.119 / -61.470 | 540 / -0.150 / -0.183 / -18.730 | -0.625 (-1.0), -0.6483 (-0.57) | **FAIL (check: FAIL avgR; 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
