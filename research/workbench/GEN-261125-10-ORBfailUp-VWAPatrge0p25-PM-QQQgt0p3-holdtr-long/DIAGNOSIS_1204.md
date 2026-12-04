Educational only — not financial advice

# GEN-261125-10-ORBfailUp-VWAPatrge0p25-PM-QQQgt0p3-holdtr-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Setup Generator (gen)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261125-10-ORBfailUp-VWAPatrge0p25-PM-QQQgt0p3-holdtr-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 31, 'avg': 0.06, 'wo': -0.352, 'worst': -5.25, 'total': 1.9}; FIT (sessions 2026-11-30..2026-12-01, 2 traded) {'n': 16, 'avg': -0.515, 'wo': -0.656, 'worst': -5.25, 'total': -8.2}; CHECK {'n': 15, 'avg': 0.673, 'wo': 0.519, 'worst': 1.56, 'total': 10.1}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [22, 0.402, 8.848], stop [9, -0.776, -6.988]; hour: 13 [17, -0.257, -4.375], 14 [12, 0.42, 5.037], 15 [2, 0.599, 1.198]; spy_day: flat [8, -0.656, -5.247], up [23, 0.309, 7.106]; dow: Mon [8, -0.656, -5.247], Thu [12, 0.712, 8.544], Tue [8, -0.374, -2.995], Wed [3, 0.519, 1.557]; nth_entry_symday: 1st [31, 0.06, 1.859]

**FIT** — exit_reason: flatten [9, -0.079, -0.714], stop [7, -1.075, -7.527]; hour: 13 [9, -0.965, -8.689], 14 [6, 0.023, 0.138], 15 [1, 0.309, 0.309]; spy_day: flat [8, -0.656, -5.247], up [8, -0.374, -2.995]; dow: Mon [8, -0.656, -5.247], Tue [8, -0.374, -2.995]; nth_entry_symday: 1st [16, -0.515, -8.242]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-30 | HST | long | 13:21 | 25.19 | 25.04 | None | 14:23 | 25.03 | stop | -1.23 | 0.03 | -1.04 | 62.0 | fit |
| worst | 2026-11-30 | HELE | long | 13:08 | 37.76 | 37.38 | None | 13:58 | 37.32 | stop | -1.23 | None | None | 49.0 | fit |
| worst | 2026-11-30 | VNQ | long | 13:07 | 96.32 | 95.95 | None | 14:36 | 95.93 | stop | -1.18 | 0.07 | -1.07 | 89.0 | fit |
| worst | 2026-12-01 | SMPL | long | 13:16 | 12.78 | 12.63 | None | 15:47 | 12.63 | stop | -1.17 | None | None | 151.0 | fit |
| worst | 2026-11-30 | IYR | long | 13:16 | 102.09 | 101.68 | None | 14:58 | 101.67 | stop | -1.17 | 0.16 | -1.11 | 102.0 | fit |
| best | 2026-12-03 | RHI | long | 13:56 | 36.75 | 36.33 | None | 15:56 | 37.3 | flatten | 1.28 | None | None | 120.0 | check |
| best | 2026-12-03 | GPC | long | 14:36 | 121.97 | 121.13 | None | 15:56 | 123.06 | flatten | 1.27 | 1.75 | -0.35 | 80.0 | check |
| best | 2026-12-02 | CAH | long | 14:40 | 267.29 | 265.74 | None | 15:55 | 269.29 | flatten | 1.25 | 1.39 | -0.14 | 75.0 | check |
| best | 2026-12-03 | KMB | long | 13:11 | 108.99 | 108.42 | None | 15:56 | 109.64 | flatten | 1.11 | 1.25 | -0.33 | 165.0 | check |
| best | 2026-12-03 | LCII | long | 15:01 | 103.1 | 102.35 | None | 15:56 | 103.79 | flatten | 0.89 | None | None | 55.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 1 of 6 FIT losers (worst 6) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 13:00 (9 trades, -8.69R) -> window parts.
- Market state: FIT by SPY day flat [8, -0.656, -5.247], up [8, -0.374, -2.995] -> SPY / QQQ gate parts.
- Exits: flatten [9, -0.079, -0.714], stop [7, -1.075, -7.527].
- Refire / stacking: 1st [16, -0.515, -8.242].

## FIT screen (replay of the FIT sessions, 2 sessions; 33 configurations)

Parent FIT replay: n 8, avg +0.056, w/o best -0.036, worst day -0.180.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-range-lo | day range so far <= 1.2 daily ATR | 6 | +0.434 | +0.216 | +0.860 |  |
| G-win-late | window starts 30 min later (1330) | 7 | +0.212 | +0.208 | +0.620 |  |
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 6 | +0.325 | -0.036 | -0.180 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 8 | +0.128 | +0.038 | +0.190 | yes |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 8 | +0.089 | +0.005 | +0.030 | yes |
| E-ts60 | time stop: out at entry + 60 min | 8 | +0.096 | -0.027 | -0.130 | yes |
| E-trail-tight | trail 1R -> 0.75R behind the best once +1R (trail_r 0.75) | 8 | +0.087 | -0.036 | -0.180 | yes |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 8 | +0.056 | -0.036 | -0.180 |  |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 8 | +0.056 | -0.036 | -0.180 |  |
| G-qqq-with | QQQ from open on the trade's side | 8 | +0.056 | -0.036 | -0.180 |  |
(top 10 of 31 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261125-10-ORBfailUp-VWAPatrge0p25-PM-QQQgt0p3-holdtr-long-WB1` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 16 / +0.535 / +0.411 / +1.640 | 16 / +0.169 / +0.302 / +1.210 | 2506 / +0.014 / -0.005 / -39.240 | 2429 / -0.007 / -0.028 / -17.290 | -2.9226 (None), -0.2683 (-0.64) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: FAIL avgR w/o-best)** |
| `GEN-261125-10-ORBfailUp-VWAPatrge0p25-PM-QQQgt0p3-holdtr-long-WB2` | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 16 / +0.535 / +0.411 / +1.640 | 15 / +0.555 / +0.519 / +2.070 | 2506 / +0.014 / -0.005 / -39.240 | 2013 / -0.009 / -0.033 / -34.660 | -0.1121 (None), -0.2707 (-1.36) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |
| `GEN-261125-10-ORBfailUp-VWAPatrge0p25-PM-QQQgt0p3-holdtr-long-WB3` | no-progress exit: out at entry + 30 min unless it has reached +0.5R + R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 16 / +0.535 / +0.411 / +1.640 | 15 / +0.110 / -0.010 / -0.110 | 2506 / +0.014 / -0.005 / -39.240 | 2044 / -0.016 / -0.037 / -20.900 | -3.4518 (None), -0.3458 (-0.78) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
