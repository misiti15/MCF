Educational only — not financial advice

# GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Setup Generator (gen)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 47, 'avg': 0.02, 'wo': -0.068, 'worst': -4.37, 'total': 0.9}; FIT (sessions 2026-10-29..2026-11-24, 3 traded) {'n': 10, 'avg': -0.415, 'wo': -0.602, 'worst': -4.37, 'total': -4.1}; CHECK {'n': 37, 'avg': 0.137, 'wo': 0.04, 'worst': 0.09, 'total': 5.1}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [37, 0.334, 12.371], stop [10, -1.144, -11.437]; hour: 13 [29, 0.216, 6.265], 14 [17, -0.325, -5.517], 15 [1, 0.186, 0.186]; spy_day: flat [9, -0.602, -5.418], up [38, 0.167, 6.352]; dow: Fri [1, 1.272, 1.272], Thu [10, -0.096, -0.957], Tue [8, -0.547, -4.373], Wed [28, 0.178, 4.992]; nth_entry_symday: 1st [47, 0.02, 0.934]

**FIT** — exit_reason: flatten [7, -0.088, -0.613], stop [3, -1.178, -3.533]; hour: 13 [4, -0.129, -0.516], 14 [6, -0.605, -3.629]; spy_day: flat [9, -0.602, -5.418], up [1, 1.272, 1.272]; dow: Fri [1, 1.272, 1.272], Thu [1, -1.044, -1.044], Tue [8, -0.547, -4.373]; nth_entry_symday: 1st [10, -0.415, -4.145]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-24 | ABVX | long | 14:40 | 78.89 | 77.53 | None | 15:55 | 77.08 | stop | -1.36 | 0.08 | -1.24 | 75.0 | fit |
| worst | 2026-11-25 | BTCZ | long | 13:50 | 5.4 | 5.29 | None | 14:22 | 5.29 | stop | -1.25 | None | None | 32.0 | check |
| worst | 2026-11-25 | MSTZ | long | 13:51 | 7.91 | 7.66 | None | 14:03 | 7.64 | stop | -1.16 | None | None | 12.0 | check |
| worst | 2026-11-25 | SBIT | long | 13:16 | 55.93 | 55.35 | None | 14:22 | 55.29 | stop | -1.16 | None | None | 65.0 | check |
| worst | 2026-12-03 | ABVX | long | 14:15 | 82.85 | 81.4 | None | 14:29 | 81.22 | stop | -1.15 | 0.03 | -1.13 | 15.0 | check |
| best | 2026-11-25 | PANW | long | 13:01 | 344.86 | 338.67 | None | 15:55 | 357.1 | flatten | 1.96 | 2.17 | -0.22 | 174.0 | check |
| best | 2026-11-25 | DDOG | long | 13:00 | 153.99 | 151.72 | None | 15:55 | 158.32 | flatten | 1.89 | 2.05 | -0.09 | 175.0 | check |
| best | 2026-12-02 | SWKS | long | 13:41 | 75.59 | 74.41 | None | 15:55 | 77.7 | flatten | 1.77 | 1.97 | -0.87 | 135.0 | check |
| best | 2026-12-03 | ETHA | long | 13:55 | 35.62 | 35.07 | None | 15:56 | 36.48 | flatten | 1.53 | 1.85 | -0.55 | 120.0 | check |
| best | 2026-11-06 | NXT | long | 13:52 | 102.17 | 100.47 | None | 15:57 | 104.36 | flatten | 1.27 | 1.5 | -0.12 | 125.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 2 of 5 FIT losers (worst 5) were +0.5R first, 2 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 14:00 (6 trades, -3.63R) -> window parts.
- Market state: FIT by SPY day flat [9, -0.602, -5.418], up [1, 1.272, 1.272] -> SPY / QQQ gate parts.
- Exits: flatten [7, -0.088, -0.613], stop [3, -1.178, -3.533].
- Refire / stacking: 1st [10, -0.415, -4.145].

## FIT screen (replay of the FIT sessions, 19 sessions; 36 configurations)

Parent FIT replay: n 31, avg -0.123, w/o best -0.173, worst day -3.070.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 24 | +0.128 | -0.035 | -1.520 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 54 | -0.035 | -0.043 | -1.310 | yes |
| G-notmon | no Monday entries | 23 | -0.033 | -0.085 | -1.740 | yes |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 31 | -0.043 | -0.079 | -3.070 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 28 | -0.067 | -0.144 | -2.920 | yes |
| G-win-early | window ends 30 min earlier (1430) | 29 | -0.070 | -0.150 | -3.070 | yes |
| G-px20 | price >= $20 | 30 | -0.091 | -0.138 | -1.990 | yes |
| E-ts60 | time stop: out at entry + 60 min | 54 | -0.095 | -0.140 | -4.940 | yes |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 44 | -0.124 | -0.133 | -3.950 |  |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 32 | -0.108 | -0.154 | -2.700 |  |
(top 10 of 34 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long-WB1` | entry on the far side of VWAP (short above VWAP; long below) | 37 / +0.468 / +0.130 / -1.290 | 20 / -0.080 / -0.185 / -2.560 | 967 / +0.163 / +0.094 / -9.010 | 551 / +0.007 / -0.018 / -8.120 | -4.7298 (-1.09), -1.3029 (-1.55) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: FAIL avgR w/o-best)** |
| `GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long-WB2` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 37 / +0.468 / +0.130 / -1.290 | 37 / +0.389 / -0.040 / -2.130 | 967 / +0.163 / +0.094 / -9.010 | 910 / +0.088 / +0.011 / -11.470 | -0.7346 (-1.85), -0.6574 (-1.96) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: FAIL avgR w/o-best worst-day)** |

Educational only — not financial advice
