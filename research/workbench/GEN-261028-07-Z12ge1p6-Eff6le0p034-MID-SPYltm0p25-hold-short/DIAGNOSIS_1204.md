Educational only — not financial advice

# GEN-261028-07-Z12ge1p6-Eff6le0p034-MID-SPYltm0p25-hold-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Graveyard (graveyard)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261028-07-Z12ge1p6-Eff6le0p034-MID-SPYltm0p25-hold-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 43, 'avg': -0.349, 'wo': -0.451, 'worst': -15.71, 'total': -15.0}; FIT (sessions 2026-10-30..2026-11-17, 5 traded) {'n': 18, 'avg': 0.105, 'wo': -0.12, 'worst': -3.85, 'total': 1.9}; CHECK {'n': 25, 'avg': -0.677, 'wo': -0.878, 'worst': -15.71, 'total': -16.9}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [20, 0.548, 10.952], stop [23, -1.129, -25.978]; hour: 11 [29, -0.65, -18.855], 12 [13, 0.274, 3.563], 13 [1, 0.266, 0.266]; spy_day: down [29, 0.024, 0.683], up [14, -1.122, -15.709]; dow: Fri [12, -0.064, -0.768], Mon [4, 0.21, 0.841], Thu [3, 1.476, 4.427], Tue [3, 0.39, 1.17], Wed [21, -0.986, -20.696]; nth_entry_symday: 1st [43, -0.349, -15.026]

**FIT** — exit_reason: flatten [13, 0.602, 7.826], stop [5, -1.187, -5.936]; hour: 11 [7, 0.107, 0.747], 12 [10, 0.088, 0.878], 13 [1, 0.266, 0.266]; spy_day: down [18, 0.105, 1.89]; dow: Fri [10, -0.405, -4.045], Mon [4, 0.21, 0.841], Thu [1, 3.924, 3.924], Tue [3, 0.39, 1.17]; nth_entry_symday: 1st [18, 0.105, 1.89]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-25 | MRSH | short | 11:56 | 217.28 | 218.41 | None | 12:09 | 218.63 | stop | -1.3 | 0.01 | -1.21 | 12.0 | check |
| worst | 2026-11-17 | EMN | short | 11:45 | 62.59 | 63.12 | None | 12:15 | 63.22 | stop | -1.26 | None | None | 30.0 | fit |
| worst | 2026-11-13 | VLUE | short | 12:41 | 187.86 | 188.97 | None | 15:50 | 189.16 | stop | -1.25 | 0.13 | -1.2 | 188.0 | fit |
| worst | 2026-11-25 | NSC | short | 11:56 | 318.98 | 321.66 | None | 12:10 | 322.05 | stop | -1.21 | -0.07 | -1.01 | 13.0 | check |
| worst | 2026-10-30 | CWST | short | 12:30 | 91.75 | 92.98 | None | 14:14 | 93.19 | stop | -1.21 | None | None | 104.0 | fit |
| best | 2026-11-05 | DOW | short | 11:01 | 33.33 | 33.66 | None | 15:56 | 32.03 | flatten | 3.92 | 4.46 | -0.35 | 295.0 | fit |
| best | 2026-11-17 | RCL | short | 12:11 | 313.81 | 316.23 | None | 15:56 | 306.63 | flatten | 2.92 | 3.05 | -0.89 | 225.0 | fit |
| best | 2026-11-20 | KDP | short | 12:00 | 35.49 | 35.87 | None | 15:56 | 34.81 | flatten | 1.77 | 1.93 | -0.16 | 235.0 | check |
| best | 2026-11-16 | CAT | short | 11:25 | 581.75 | 589.87 | None | 15:55 | 569.13 | flatten | 1.54 | 1.66 | -0.03 | 270.0 | fit |
| best | 2026-11-20 | CAH | short | 12:00 | 275.8 | 277.84 | None | 15:55 | 272.67 | flatten | 1.51 | 1.69 | -0.14 | 235.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 1 of 5 FIT losers (worst 5) were +0.5R first, 1 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 13:00 (1 trades, +0.27R) -> window parts.
- Market state: FIT by SPY day down [18, 0.105, 1.89] -> SPY / QQQ gate parts.
- Exits: flatten [13, 0.602, 7.826], stop [5, -1.187, -5.936].
- Refire / stacking: 1st [18, 0.105, 1.89].

## FIT screen (replay of the FIT sessions, 13 sessions; 33 configurations)

Parent FIT replay: n 13, avg +0.150, w/o best -0.167, worst day -2.410.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 7 | +0.943 | +0.564 | +2.820 |  |
| G-notfri | no Friday entries | 8 | +0.730 | +0.343 | +2.060 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 14 | +0.315 | +0.068 | -2.410 | yes |
| G-win-early | window ends 30 min earlier (1230) | 9 | +0.352 | -0.088 | -1.080 | yes |
| G-eff6-10% | tighten eff6 <= 0.034 -> 0.0306 (10%) | 11 | +0.292 | -0.063 | -1.480 | yes |
| G-range-lo | day range so far <= 1.2 daily ATR | 12 | +0.252 | -0.075 | -2.410 | yes |
| E-geom-holdtr | exit geometry hold -> holdtr (1R stop, no target, 1R trail once +1R) | 13 | +0.208 | -0.098 | -2.410 | yes |
| G-z12-10% | tighten z12 >= 1.6 -> 1.76 (10%) | 6 | +0.228 | -0.140 | -0.400 |  |
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 9 | +0.159 | -0.080 | -1.480 |  |
| G-eff6-20% | tighten eff6 <= 0.034 -> 0.0272 (20%) | 8 | +0.282 | -0.255 | -1.140 |  |
(top 10 of 31 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261028-07-Z12ge1p6-Eff6le0p034-MID-SPYltm0p25-hold-short-WB1` | no Friday entries | 28 / -0.595 / -0.781 / -15.100 | 26 / -0.781 / -0.772 / -15.100 | 367 / -0.034 / -0.079 / -10.780 | 295 / -0.024 / -0.080 / -10.780 | -0.7331 (-1.0), 0.0463 (0.49) | **FAIL (check: FAIL avgR; 2y: PASS)** |
| `GEN-261028-07-Z12ge1p6-Eff6le0p034-MID-SPYltm0p25-hold-short-WB2` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 28 / -0.595 / -0.781 / -15.100 | 30 / -0.513 / -0.654 / -14.570 | 367 / -0.034 / -0.079 / -10.780 | 410 / -0.029 / -0.075 / -10.620 | 0.2543 (0.9), 0.0037 (0.04) | **PASS** |
| `GEN-261028-07-Z12ge1p6-Eff6le0p034-MID-SPYltm0p25-hold-short-WB3` | no Friday entries + R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 28 / -0.595 / -0.781 / -15.100 | 28 / -0.654 / -0.696 / -14.570 | 367 / -0.034 / -0.079 / -10.780 | 330 / -0.020 / -0.077 / -10.620 | -0.3321 (-0.39), 0.0504 (0.42) | **FAIL (check: FAIL avgR; 2y: PASS)** |

Educational only — not financial advice
