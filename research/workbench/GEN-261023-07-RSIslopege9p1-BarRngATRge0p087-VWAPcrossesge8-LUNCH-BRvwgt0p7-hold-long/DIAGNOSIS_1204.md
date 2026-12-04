Educational only — not financial advice

# GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing G (testing)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 182, 'avg': 0.313, 'wo': -0.253, 'worst': -19.37, 'total': 56.9}; FIT (sessions 2026-10-23..2026-11-18, 7 traded) {'n': 53, 'avg': -0.401, 'wo': -0.512, 'worst': -19.37, 'total': -21.3}; CHECK {'n': 129, 'avg': 0.606, 'wo': -0.157, 'worst': -6.31, 'total': 78.1}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [143, 0.709, 101.366], stop [39, -1.14, -44.475]; hour: 11 [18, -0.308, -5.546], 12 [131, 0.493, 64.547], 13 [33, -0.064, -2.11]; spy_day: down [33, -0.587, -19.368], flat [54, -0.125, -6.772], up [95, 0.874, 83.031]; dow: Fri [20, -0.29, -5.803], Mon [33, -0.24, -7.917], Thu [14, 0.018, 0.247], Tue [27, -0.127, -3.419], Wed [88, 0.838, 73.782]; nth_entry_symday: 1st [182, 0.313, 56.891]

**FIT** — exit_reason: flatten [32, 0.096, 3.063], stop [21, -1.158, -24.313]; hour: 11 [8, -0.211, -1.689], 12 [38, -0.432, -16.405], 13 [7, -0.451, -3.157]; spy_day: down [33, -0.587, -19.368], flat [8, 0.0, 0.001], up [12, -0.157, -1.884]; dow: Fri [2, -0.273, -0.545], Mon [4, -0.769, -3.077], Thu [1, -1.337, -1.337], Tue [6, 0.128, 0.765], Wed [40, -0.426, -17.057]; nth_entry_symday: 1st [53, -0.401, -21.251]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-11 | PFF | long | 12:27 | 28.39 | 28.33 | None | 14:04 | 28.33 | stop | -1.47 | None | None | 97.0 | fit |
| worst | 2026-10-29 | ENB | long | 11:31 | 49.11 | 49.0 | None | 12:51 | 48.99 | stop | -1.34 | 0.27 | -1.14 | 81.0 | fit |
| worst | 2026-11-18 | NTRS | long | 12:26 | 172.66 | 171.33 | None | 15:50 | 171.05 | stop | -1.28 | 0.14 | -1.04 | 204.0 | fit |
| worst | 2026-11-18 | IWS | long | 12:26 | 168.42 | 167.7 | None | 14:06 | 167.63 | stop | -1.23 | None | None | 101.0 | fit |
| worst | 2026-10-27 | TTAN | long | 11:47 | 82.71 | 81.81 | None | 15:36 | 81.65 | stop | -1.23 | 0.32 | -1.07 | 230.0 | fit |
| best | 2026-11-25 | ITOT | long | 12:01 | 153.21 | 152.35 | None | 15:55 | 156.87 | flatten | 4.23 | None | None | 235.0 | check |
| best | 2026-11-25 | IWD | long | 12:01 | 251.6 | 250.68 | None | 15:56 | 255.4 | flatten | 4.07 | None | None | 235.0 | check |
| best | 2026-11-25 | AVLV | long | 12:00 | 89.13 | 88.74 | None | 15:55 | 90.7 | flatten | 4.03 | None | None | 235.0 | check |
| best | 2026-11-25 | IWV | long | 12:01 | 399.28 | 396.97 | None | 15:56 | 408.51 | flatten | 3.95 | None | None | 235.0 | check |
| best | 2026-11-25 | IEMG | long | 12:01 | 66.72 | 66.15 | None | 15:55 | 68.79 | flatten | 3.63 | 3.68 | -0.04 | 235.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 4 of 34 FIT losers (worst 34) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 12:00 (38 trades, -16.41R) -> window parts.
- Market state: FIT by SPY day down [33, -0.587, -19.368], flat [8, 0.0, 0.001], up [12, -0.157, -1.884] -> SPY / QQQ gate parts.
- Exits: flatten [32, 0.096, 3.063], stop [21, -1.158, -24.313].
- Refire / stacking: 1st [53, -0.401, -21.251].

## FIT screen (replay of the FIT sessions, 19 sessions; 36 configurations)

Parent FIT replay: n 99, avg -0.137, w/o best -0.267, worst day -17.340.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-ext-fo | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 3 | +0.791 | +0.538 | +0.540 |  |
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 10 | +0.199 | -0.103 | -1.100 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 91 | -0.064 | -0.099 | -6.530 | yes |
| E-ts60 | time stop: out at entry + 60 min | 92 | -0.071 | -0.117 | -7.630 | yes |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 92 | -0.060 | -0.154 | -10.310 | yes |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 75 | -0.035 | -0.187 | -6.410 | yes |
| G-qqq-with | QQQ from open on the trade's side | 80 | -0.048 | -0.192 | -7.610 | yes |
| G-vwap_cross_n-20% | tighten vwap_cross_n >= 8 -> 9.6 (20%) | 28 | -0.072 | -0.228 | -6.460 |  |
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 51 | -0.112 | -0.200 | -5.900 | yes |
| G-breadth-0.05 | tighten breadth > 0.7 -> 0.75 (0.05) | 62 | -0.094 | -0.263 | -16.020 | yes |
(top 10 of 34 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long-WB1` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 167 / +0.768 / -0.097 / -6.530 | 161 / +0.723 / -0.100 / -3.730 | 3147 / +0.207 / +0.019 / -61.660 | 3051 / +0.223 / +0.029 / -60.070 | -1.7064 (-0.87), 0.177 (0.34) | **FAIL (check: FAIL avgR; 2y: PASS)** |
| `GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long-WB2` | SPY exit: out when SPY moves 0.3% against the lot | 167 / +0.768 / -0.097 / -6.530 | 167 / +0.703 / -0.213 / -8.910 | 3147 / +0.207 / +0.019 / -61.660 | 3122 / -0.020 / -0.070 / -44.020 | -1.5688 (-3.06), -4.3759 (-1.2) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: FAIL avgR w/o-best)** |
| `GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long-WB3` | no-progress exit: out at entry + 30 min unless it has reached +0.5R + SPY exit: out when SPY moves 0.3% against the lot | 167 / +0.768 / -0.097 / -6.530 | 161 / +0.719 / -0.104 / -3.730 | 3147 / +0.207 / +0.019 / -61.660 | 3098 / +0.017 / -0.033 / -23.640 | -1.7982 (-0.9), -3.6704 (-1.0) | **FAIL (check: FAIL avgR; 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
