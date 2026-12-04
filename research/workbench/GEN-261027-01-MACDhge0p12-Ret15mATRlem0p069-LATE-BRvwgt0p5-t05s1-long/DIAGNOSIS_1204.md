Educational only — not financial advice

# GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing E (testinge)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 55, 'avg': -0.009, 'wo': -0.129, 'worst': -2.76, 'total': -0.5}; FIT (sessions 2026-10-27..2026-11-18, 7 traded) {'n': 17, 'avg': 0.179, 'wo': 0.137, 'worst': -0.04, 'total': 3.0}; CHECK {'n': 38, 'avg': -0.093, 'wo': -0.347, 'worst': -2.76, 'total': -3.5}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [14, -0.257, -3.594], stop [10, -1.139, -11.387], target [31, 0.467, 14.479]; hour: 14 [52, 0.024, 1.265], 15 [3, -0.589, -1.767]; spy_day: down [3, 0.126, 0.379], flat [31, 0.244, 7.561], up [21, -0.402, -8.442]; dow: Fri [3, 0.007, 0.022], Mon [16, 0.218, 3.492], Thu [4, -0.69, -2.761], Tue [17, 0.099, 1.684], Wed [15, -0.196, -2.939]; nth_entry_symday: 1st [55, -0.009, -0.502]

**FIT** — exit_reason: flatten [6, -0.123, -0.736], stop [1, -1.15, -1.15], target [10, 0.492, 4.922]; hour: 14 [17, 0.179, 3.035]; spy_day: down [3, 0.126, 0.379], flat [12, 0.2, 2.403], up [2, 0.126, 0.253]; dow: Fri [3, 0.007, 0.022], Mon [1, 0.188, 0.188], Tue [8, 0.172, 1.375], Wed [5, 0.29, 1.45]; nth_entry_symday: 1st [17, 0.179, 3.035]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-30 | BNAI | long | 14:00 | 10.36 | 10.06 | 10.55 | 14:20 | 9.94 | stop | -1.5 | None | None | 20.0 | check |
| worst | 2026-11-25 | ZSL | long | 15:03 | 55.59 | 55.01 | 56.37 | 15:28 | 54.94 | stop | -1.18 | 0.23 | -1.11 | 26.0 | check |
| worst | 2026-12-03 | ZCSH | long | 14:27 | 24.47 | 24.03 | 24.87 | 14:35 | 23.98 | stop | -1.17 | None | None | 8.0 | check |
| worst | 2026-12-03 | ABVX | long | 14:15 | 82.85 | 81.4 | 83.45 | 14:29 | 81.21 | stop | -1.16 | 0.03 | -1.13 | 14.0 | check |
| worst | 2026-10-28 | NYT | long | 14:02 | 69.53 | 69.06 | 69.67 | 14:57 | 69.03 | stop | -1.15 | 0.32 | -1.03 | 54.0 | fit |
| best | 2026-10-28 | TTD | long | 14:52 | 12.53 | 12.43 | 12.63 | 15:25 | 12.63 | target | 1.03 | 1.11 | -0.63 | 33.0 | fit |
| best | 2026-10-28 | CBRS | long | 14:56 | 108.79 | 106.85 | 110.72 | 15:20 | 110.76 | target | 0.99 | 1.09 | -0.15 | 25.0 | fit |
| best | 2026-11-24 | UVXY | long | 14:17 | 25.01 | 24.2 | 25.71 | 14:54 | 25.72 | target | 0.87 | 0.89 | -0.07 | 38.0 | check |
| best | 2026-11-24 | VIXY | long | 14:17 | 22.77 | 22.26 | 23.2 | 14:54 | 23.2 | target | 0.84 | None | None | 38.0 | check |
| best | 2026-11-24 | VXX | long | 14:17 | 23.8 | 23.27 | 24.25 | 14:55 | 24.28 | target | 0.83 | 0.99 | -0.15 | 38.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 1 FIT losers (worst 1) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 14:00 (17 trades, +3.04R) -> window parts.
- Market state: FIT by SPY day down [3, 0.126, 0.379], flat [12, 0.2, 2.403], up [2, 0.126, 0.253] -> SPY / QQQ gate parts.
- Exits: flatten [6, -0.123, -0.736], stop [1, -1.15, -1.15], target [10, 0.492, 4.922].
- Refire / stacking: 1st [17, 0.179, 3.035].

## FIT screen (replay of the FIT sessions, 17 sessions; 34 configurations)

Parent FIT replay: n 86, avg +0.105, w/o best +0.068, worst day -3.570.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-geom-t1s1 | exit geometry t05s1 -> t1s1 (1R target / 1R stop) | 84 | +0.206 | +0.180 | -2.180 | yes |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 41 | +0.193 | +0.152 | -0.660 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 79 | +0.176 | +0.134 | -1.420 | yes |
| E-geom-t05s05 | exit geometry t05s1 -> t05s05 (0.5R target / 0.5R stop) | 61 | +0.194 | +0.106 | -3.630 | yes |
| E-geom-holdtr | exit geometry t05s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 84 | +0.146 | +0.113 | -2.920 | yes |
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 64 | +0.134 | +0.118 | -2.340 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 93 | +0.123 | +0.127 | -1.440 |  |
| G-range-lo | day range so far <= 1.2 daily ATR | 38 | +0.170 | +0.058 | -1.080 |  |
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 29 | +0.133 | +0.080 | -0.550 |  |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 78 | +0.115 | +0.077 | -3.570 |  |
(top 10 of 32 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long-WB6` | exit geometry t05s1 -> t1s1 (1R target / 1R stop) | 36 / -0.118 / -0.195 / -2.810 | 36 / +0.005 / -0.130 / -2.480 | 3245 / -0.039 / -0.056 / -66.320 | 3123 / -0.033 / -0.059 / -93.180 | 0.5556 (1.09), 0.0834 (0.34) | **FAIL (check: PASS; 2y: FAIL worst-day)** |
| `GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long-WB7` | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 36 / -0.118 / -0.195 / -2.810 | 22 / +0.089 / +0.023 / -0.610 | 3245 / -0.039 / -0.056 / -66.320 | 2250 / -0.034 / -0.058 / -68.270 | 0.776 (1.37), 0.1878 (0.69) | **PASS** |
| `GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long-WB8` | exit geometry t05s1 -> t1s1 (1R target / 1R stop) + not stretched from the open (|from open| < 0.5 ATR on the entry side) | 36 / -0.118 / -0.195 / -2.810 | 22 / +0.228 / +0.059 / -1.020 | 3245 / -0.039 / -0.056 / -66.320 | 2222 / -0.059 / -0.094 / -92.000 | 1.1598 (1.5), -0.0214 (-0.05) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best worst-day)** |

Educational only — not financial advice
