Educational only — not financial advice

# GEN-261027-04-VWAPatrge0-Gaplem2-FromOpenlem2-PM-SPYdn-t1s1-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing C (livelab)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261027-04-VWAPatrge0-Gaplem2-FromOpenlem2-PM-SPYdn-t1s1-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 70, 'avg': 0.004, 'wo': -0.109, 'worst': -7.11, 'total': 0.3}; FIT (sessions 2026-10-29..2026-11-13, 5 traded) {'n': 26, 'avg': -0.016, 'wo': -0.636, 'worst': -3.14, 'total': -0.4}; CHECK {'n': 44, 'avg': 0.015, 'wo': -0.18, 'worst': -7.11, 'total': 0.7}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [40, -0.117, -4.683], stop [12, -1.113, -13.352], target [18, 1.016, 18.294]; hour: 13 [50, -0.045, -2.228], 14 [18, 0.213, 3.829], 15 [2, -0.671, -1.342]; spy_day: down [67, 0.031, 2.103], flat [3, -0.615, -1.845]; dow: Fri [18, 0.091, 1.637], Mon [10, 0.032, 0.316], Thu [16, 0.346, 5.53], Tue [8, -0.014, -0.11], Wed [18, -0.395, -7.114]; nth_entry_symday: 1st [70, 0.004, 0.259]

**FIT** — exit_reason: flatten [12, -0.049, -0.59], stop [7, -1.123, -7.858], target [7, 1.148, 8.033]; hour: 13 [13, -0.357, -4.646], 14 [11, 0.507, 5.573], 15 [2, -0.671, -1.342]; spy_day: down [23, 0.062, 1.429], flat [3, -0.615, -1.845]; dow: Fri [8, -0.644, -5.152], Thu [16, 0.346, 5.53], Tue [2, -0.397, -0.794]; nth_entry_symday: 1st [26, -0.016, -0.415]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-10-30 | AI | short | 15:00 | 11.67 | 11.86 | 11.49 | 15:51 | 11.88 | stop | -1.24 | None | None | 50.0 | fit |
| worst | 2026-11-05 | BB | short | 13:40 | 8.16 | 8.34 | 8.03 | 14:41 | 8.36 | stop | -1.24 | 0.14 | -1.24 | 61.0 | fit |
| worst | 2026-11-17 | PEGA | short | 13:06 | 30.71 | 31.04 | 30.36 | 13:29 | 31.06 | stop | -1.15 | None | None | 23.0 | check |
| worst | 2026-11-18 | EGO | short | 13:26 | 27.87 | 28.37 | 27.34 | 15:16 | 28.41 | stop | -1.12 | 0.12 | -1.07 | 110.0 | check |
| worst | 2026-11-05 | ABSI | short | 13:30 | 9.47 | 9.74 | 9.21 | 14:52 | 9.74 | stop | -1.09 | None | None | 81.0 | fit |
| best | 2026-11-05 | GLW | short | 14:51 | 106.22 | 107.67 | 104.17 | 15:30 | 104.17 | target | 1.4 | 1.71 | -0.21 | 38.0 | fit |
| best | 2026-11-05 | IVES | short | 14:52 | 33.92 | 34.17 | 33.57 | 15:08 | 33.57 | target | 1.38 | None | None | 16.0 | fit |
| best | 2026-11-05 | ESI | short | 14:51 | 31.32 | 31.69 | 30.83 | 15:29 | 30.82 | target | 1.32 | 1.63 | -0.36 | 38.0 | fit |
| best | 2026-11-05 | KLAC | short | 14:52 | 136.91 | 138.69 | 134.59 | 15:08 | 134.56 | target | 1.3 | 1.51 | -0.34 | 16.0 | fit |
| best | 2026-11-20 | TSEM | short | 13:57 | 118.24 | 121.41 | 114.21 | 15:15 | 114.13 | target | 1.27 | 1.32 | -0.21 | 78.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 1 of 11 FIT losers (worst 11) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 13:00 (13 trades, -4.65R) -> window parts.
- Market state: FIT by SPY day down [23, 0.062, 1.429], flat [3, -0.615, -1.845] -> SPY / QQQ gate parts.
- Exits: flatten [12, -0.049, -0.59], stop [7, -1.123, -7.858], target [7, 1.148, 8.033].
- Refire / stacking: 1st [26, -0.016, -0.415].

## FIT screen (replay of the FIT sessions, 12 sessions; 37 configurations)

Parent FIT replay: n 66, avg -0.307, w/o best -0.330, worst day -11.420.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-vwap_atr-10% | tighten vwap_atr > 0 -> 0.1 (10%) | 30 | -0.096 | -0.172 | -3.230 | yes |
| G-vwap_atr-20% | tighten vwap_atr > 0 -> 0.2 (20%) | 15 | -0.098 | -0.174 | -2.140 |  |
| E-ts60 | time stop: out at entry + 60 min | 67 | -0.138 | -0.177 | -4.280 | yes |
| E-geom-t05s1 | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 104 | -0.039 | -0.362 | -4.610 |  |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 62 | -0.198 | -0.217 | -4.230 | yes |
| G-win-late | window starts 30 min later (1330) | 55 | -0.197 | -0.218 | -5.790 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 75 | -0.204 | -0.211 | -7.900 | yes |
| G-notfri | no Friday entries | 52 | -0.237 | -0.261 | -11.420 | yes |
| G-range-lo | day range so far <= 1.2 daily ATR | 42 | -0.126 | -0.389 | -4.610 |  |
| G-px20 | price >= $20 | 66 | -0.254 | -0.274 | -6.990 | yes |
(top 10 of 35 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261027-04-VWAPatrge0-Gaplem2-FromOpenlem2-PM-SPYdn-t1s1-short-WB1` | tighten vwap_atr > 0 -> 0.1 (10%) | 42 / +0.009 / -0.256 / -7.680 | 12 / +0.230 / -0.140 / -1.890 | 1063 / -0.018 / -0.072 / -45.940 | 493 / -0.026 / -0.099 / -23.230 | 0.5974 (0.21), 0.037 (0.11) | **FAIL (check: PASS; 2y: FAIL w/o-best)** |
| `GEN-261027-04-VWAPatrge0-Gaplem2-FromOpenlem2-PM-SPYdn-t1s1-short-WB2` | time stop: out at entry + 60 min | 42 / +0.009 / -0.256 / -7.680 | 42 / +0.068 / -0.104 / -1.950 | 1063 / -0.018 / -0.072 / -45.940 | 1020 / -0.114 / -0.157 / -43.780 | 0.6164 (0.33), -0.5989 (-1.13) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |
| `GEN-261027-04-VWAPatrge0-Gaplem2-FromOpenlem2-PM-SPYdn-t1s1-short-WB3` | tighten vwap_atr > 0 -> 0.1 (10%) + time stop: out at entry + 60 min | 42 / +0.009 / -0.256 / -7.680 | 12 / +0.186 / +0.115 / -0.130 | 1063 / -0.018 / -0.072 / -45.940 | 489 / -0.096 / -0.163 / -22.450 | 0.4657 (0.15), -0.1718 (-0.39) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |

Educational only — not financial advice
