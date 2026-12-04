Educational only — not financial advice

# GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Setup Generator (gen)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 20, 'avg': 0.201, 'wo': None, 'worst': 4.01, 'total': 4.0}; FIT (sessions 2026-12-03..2026-12-03, 1 traded) {'n': 20, 'avg': 0.201, 'wo': None, 'worst': 4.01, 'total': 4.0}; CHECK {'n': 0}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [14, 0.791, 11.074], stop [6, -1.177, -7.061]; hour: 11 [5, 0.65, 3.248], 12 [15, 0.051, 0.765]; spy_day: up [20, 0.201, 4.013]; dow: Thu [20, 0.201, 4.013]; nth_entry_symday: 1st [20, 0.201, 4.013]

**FIT** — exit_reason: flatten [14, 0.791, 11.074], stop [6, -1.177, -7.061]; hour: 11 [5, 0.65, 3.248], 12 [15, 0.051, 0.765]; spy_day: up [20, 0.201, 4.013]; dow: Thu [20, 0.201, 4.013]; nth_entry_symday: 1st [20, 0.201, 4.013]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-12-03 | ABVX | long | 11:40 | 85.24 | 83.82 | None | 12:55 | 83.32 | stop | -1.38 | 0.2 | -2.84 | 75.0 | fit |
| worst | 2026-12-03 | INCY | long | 11:41 | 115.71 | 114.7 | None | 11:48 | 114.48 | stop | -1.28 | 0.0 | -1.12 | 7.0 | fit |
| worst | 2026-12-03 | SIMO | long | 12:22 | 171.9 | 167.54 | None | 15:54 | 167.01 | stop | -1.14 | 0.31 | -1.05 | 213.0 | fit |
| worst | 2026-12-03 | BNO | long | 12:35 | 61.24 | 60.83 | None | 14:02 | 60.8 | stop | -1.14 | 0.36 | -1.04 | 87.0 | fit |
| worst | 2026-12-03 | UCO | long | 12:17 | 50.64 | 49.92 | None | 14:01 | 49.9 | stop | -1.07 | -0.08 | -1.0 | 104.0 | fit |
| best | 2026-12-03 | HSY | long | 11:46 | 173.7 | 172.67 | None | 15:56 | 177.26 | flatten | 3.43 | 3.85 | -0.11 | 250.0 | fit |
| best | 2026-12-03 | MTCH | long | 12:56 | 41.1 | 40.73 | None | 15:56 | 42.12 | flatten | 2.73 | 3.07 | -0.14 | 180.0 | fit |
| best | 2026-12-03 | RPRX | long | 12:56 | 71.43 | 71.07 | None | 15:56 | 72.28 | flatten | 2.3 | 2.87 | -0.5 | 180.0 | fit |
| best | 2026-12-03 | OSCR | long | 11:36 | 24.71 | 24.18 | None | 15:56 | 25.54 | flatten | 1.54 | 1.61 | -0.09 | 260.0 | fit |
| best | 2026-12-03 | ALL | long | 12:50 | 260.76 | 259.35 | None | 15:56 | 262.81 | flatten | 1.41 | 1.62 | -0.24 | 186.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 9 FIT losers (worst 9) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 12:00 (15 trades, +0.77R) -> window parts.
- Market state: FIT by SPY day up [20, 0.201, 4.013] -> SPY / QQQ gate parts.
- Exits: flatten [14, 0.791, 11.074], stop [6, -1.177, -7.061].
- Refire / stacking: 1st [20, 0.201, 4.013].

## FIT screen (replay of the FIT sessions, 1 sessions; 32 configurations)

Parent FIT replay: n 21, avg -0.242, w/o best –, worst day -5.080.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-ext-fo | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 2 | +0.728 | – | +1.460 |  |
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 28 | +0.428 | – | +11.990 | yes |
| G-gapdir-against | gap against the trade (short: gap up; long: gap down) | 29 | +0.270 | – | +7.830 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 38 | +0.233 | – | +8.840 | yes |
| G-win-late | window starts 30 min later (1200) | 39 | +0.069 | – | +2.680 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 42 | +0.056 | – | +2.340 | yes |
| E-ts60 | time stop: out at entry + 60 min | 39 | -0.030 | – | -1.180 | yes |
| E-geom-t1s1 | exit geometry hold -> t1s1 (1R target / 1R stop) | 46 | -0.099 | – | -4.540 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 20 | -0.165 | – | -3.310 | yes |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 20 | -0.232 | – | -4.640 |  |
(top 10 of 30 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long-WB1` | daily ATR <= 4% of price (skip the wildest names) | 0 / – / – / – | 0 / – / – / – | 5143 / +0.113 / -0.007 / -50.050 | 3181 / +0.042 / -0.026 / -27.740 | None (None), -2.2206 (-1.09) | **FAIL (check: FAIL (no trades); 2y: FAIL avgR)** |
| `GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long-WB2` | gap against the trade (short: gap up; long: gap down) | 0 / – / – / – | 0 / – / – / – | 5143 / +0.113 / -0.007 / -50.050 | 2924 / +0.176 / +0.001 / -64.510 | None (None), -0.3259 (-0.35) | **FAIL (check: FAIL (no trades); 2y: FAIL worst-day)** |
| `GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long-WB3` | daily ATR <= 4% of price (skip the wildest names) + gap against the trade (short: gap up; long: gap down) | 0 / – / – / – | 0 / – / – / – | 5143 / +0.113 / -0.007 / -50.050 | 1773 / +0.132 / +0.022 / -52.010 | None (None), -1.7267 (-0.77) | **FAIL (check: FAIL (no trades); 2y: PASS)** |

Educational only — not financial advice
