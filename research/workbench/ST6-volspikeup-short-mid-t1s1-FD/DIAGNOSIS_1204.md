Educational only — not financial advice

# ST6-volspikeup-short-mid-t1s1-FD — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing C (livelab)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint ST6-volspikeup-short-mid-t1s1-FD --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 58, 'avg': -0.114, 'wo': -0.193, 'worst': -4.64, 'total': -6.6}; FIT (sessions 2026-10-13..2026-11-12, 7 traded) {'n': 17, 'avg': -0.008, 'wo': -0.075, 'worst': -3.25, 'total': -0.1}; CHECK {'n': 41, 'avg': -0.158, 'wo': -0.28, 'worst': -4.64, 'total': -6.5}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [44, -0.084, -3.706], stop [8, -1.082, -8.656], target [6, 0.957, 5.739]; hour: 9 [1, 0.283, 0.283], 10 [2, 1.138, 2.276], 11 [4, -0.145, -0.579], 12 [12, -0.099, -1.192], 13 [9, -0.45, -4.052], 14 [27, -0.101, -2.735], 15 [3, -0.207, -0.622]; spy_day: down [32, 0.03, 0.946], flat [13, -0.372, -4.835], up [13, -0.21, -2.733]; dow: Fri [31, -0.225, -6.976], Mon [10, -0.497, -4.966], Thu [4, 0.526, 2.105], Tue [6, 0.029, 0.175], Wed [7, 0.434, 3.04]; nth_entry_symday: 1st [47, -0.075, -3.548], 2nd [9, -0.192, -1.728], 3rd+ [2, -0.673, -1.346]

**FIT** — exit_reason: flatten [10, -0.039, -0.386], stop [3, -1.072, -3.216], target [4, 0.866, 3.464]; hour: 11 [1, 0.912, 0.912], 12 [2, -0.279, -0.558], 13 [6, -0.518, -3.11], 14 [7, 0.27, 1.893], 15 [1, 0.724, 0.724]; spy_day: down [2, 0.783, 1.566], flat [5, 0.202, 1.01], up [10, -0.271, -2.714]; dow: Fri [8, -0.407, -3.253], Mon [1, 0.578, 0.578], Thu [4, 0.526, 2.105], Tue [2, 0.495, 0.99], Wed [2, -0.279, -0.558]; nth_entry_symday: 1st [16, 0.005, 0.076], 2nd [1, -0.215, -0.215]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-23 | MLI | short | 15:01 | 51.57 | 52.0 | 51.21 | 15:24 | 52.05 | stop | -1.17 | 0.09 | -1.02 | 23.0 | check |
| worst | 2026-11-06 | SPXC | short | 13:26 | 140.41 | 142.69 | 138.89 | 13:49 | 142.97 | stop | -1.15 | -0.02 | -1.01 | 22.0 | fit |
| worst | 2026-11-23 | IR | short | 11:46 | 82.24 | 83.05 | 81.69 | 13:22 | 83.1 | stop | -1.11 | 0.19 | -1.02 | 97.0 | check |
| worst | 2026-11-23 | MLI | short | 14:46 | 51.59 | 52.02 | 51.23 | 15:25 | 52.04 | stop | -1.1 | 0.37 | -1.03 | 38.0 | check |
| worst | 2026-11-13 | S | short | 13:26 | 21.96 | 22.27 | 21.53 | 15:13 | 22.27 | stop | -1.09 | 0.2 | -1.07 | 107.0 | check |
| best | 2026-11-18 | CRWV | short | 10:00 | 48.64 | 49.85 | 46.69 | 11:55 | 46.68 | target | 1.61 | 1.66 | -0.15 | 115.0 | check |
| best | 2026-10-13 | HUM | short | 14:36 | 424.89 | 429.81 | 419.99 | 15:55 | 419.96 | target | 0.99 | 1.06 | -0.42 | 79.0 | fit |
| best | 2026-11-12 | DKNG | short | 11:50 | 19.19 | 19.56 | 18.85 | 15:28 | 18.83 | target | 0.91 | 1.25 | -0.44 | 217.0 | fit |
| best | 2026-10-22 | CVE | short | 14:20 | 32.34 | 32.62 | 32.1 | 15:40 | 32.1 | target | 0.84 | 0.93 | -0.25 | 79.0 | fit |
| best | 2026-11-05 | AMZN | short | 15:00 | 260.65 | 263.34 | 258.67 | 15:31 | 258.67 | target | 0.72 | 0.79 | -0.13 | 31.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 8 FIT losers (worst 8) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 13:00 (6 trades, -3.11R) -> window parts.
- Market state: FIT by SPY day down [2, 0.783, 1.566], flat [5, 0.202, 1.01], up [10, -0.271, -2.714] -> SPY / QQQ gate parts.
- Exits: flatten [10, -0.039, -0.386], stop [3, -1.072, -3.216], target [4, 0.866, 3.464].
- Refire / stacking: 1st [16, 0.005, 0.076], 2nd [1, -0.215, -0.215].

## FIT screen (replay of the FIT sessions, 23 sessions; 31 configurations)

Parent FIT replay: n 46, avg -0.111, w/o best -0.186, worst day -3.290.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 16 | +0.033 | -0.203 | -3.160 |  |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 22 | -0.021 | -0.175 | -2.100 | yes |
| G-win-late | window starts 30 min later (1020) | 44 | -0.069 | -0.142 | -3.290 | yes |
| G-notmon | no Monday entries | 42 | -0.070 | -0.146 | -3.290 | yes |
| G-notfri | no Friday entries | 31 | -0.057 | -0.164 | -3.160 | yes |
| E-ts60 | time stop: out at entry + 60 min | 48 | -0.068 | -0.168 | -3.860 | yes |
| E-geom-t05s1 | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 51 | -0.084 | -0.158 | -3.160 | yes |
| G-px20 | price >= $20 | 46 | -0.086 | -0.157 | -3.240 | yes |
| G-win-early | window ends 30 min earlier (1430) | 37 | -0.102 | -0.170 | -3.340 |  |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 60 | -0.117 | -0.161 | -5.890 |  |
(top 10 of 29 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `ST6-volspikeup-short-mid-t1s1-FD-WB1` | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 52 / -0.029 / -0.138 / -3.570 | 41 / -0.006 / -0.096 / -3.570 | 539 / +0.015 / +0.004 / -4.280 | 279 / +0.015 / -0.007 / -4.330 | 0.1379 (0.34), -0.0207 (-0.27) | **PASS** |
| `ST6-volspikeup-short-mid-t1s1-FD-WB2` | window starts 30 min later (1020) | 52 / -0.029 / -0.138 / -3.570 | 49 / -0.077 / -0.138 / -3.570 | 539 / +0.015 / +0.004 / -4.280 | 531 / +0.020 / +0.009 / -3.950 | -0.2543 (-1.0), 0.0131 (0.95) | **FAIL (check: FAIL avgR; 2y: PASS)** |
| `ST6-volspikeup-short-mid-t1s1-FD-WB3` | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) + window starts 30 min later (1020) | 52 / -0.029 / -0.138 / -3.570 | 39 / -0.040 / -0.096 / -3.570 | 539 / +0.015 / +0.004 / -4.280 | 274 / +0.020 / -0.002 / -4.330 | -0.0072 (-0.01), -0.014 (-0.18) | **FAIL (check: FAIL avgR; 2y: PASS)** |

Educational only — not financial advice
