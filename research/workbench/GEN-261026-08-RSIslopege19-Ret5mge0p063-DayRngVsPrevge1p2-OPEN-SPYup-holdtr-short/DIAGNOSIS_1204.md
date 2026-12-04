Educational only — not financial advice

# GEN-261026-08-RSIslopege19-Ret5mge0p063-DayRngVsPrevge1p2-OPEN-SPYup-holdtr-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing G (testing)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261026-08-RSIslopege19-Ret5mge0p063-DayRngVsPrevge1p2-OPEN-SPYup-holdtr-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 54, 'avg': -0.005, 'wo': -0.282, 'worst': -3.6, 'total': -0.2}; FIT (sessions 2026-10-29..2026-11-12, 7 traded) {'n': 20, 'avg': -0.39, 'wo': -0.618, 'worst': -2.52, 'total': -7.8}; CHECK {'n': 34, 'avg': 0.222, 'wo': -0.183, 'worst': -3.6, 'total': 7.6}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [10, 0.612, 6.117], stop [44, -0.145, -6.366]; hour: 9 [34, 0.184, 6.256], 10 [20, -0.325, -6.505]; spy_day: down [14, 0.943, 13.196], flat [19, -0.286, -5.428], up [21, -0.382, -8.016]; dow: Fri [2, -1.258, -2.516], Mon [9, -0.395, -3.555], Thu [8, -0.265, -2.122], Tue [24, 0.439, 10.539], Wed [11, -0.236, -2.593]; nth_entry_symday: 1st [54, -0.005, -0.248]

**FIT** — exit_reason: flatten [6, 0.541, 3.245], stop [14, -0.789, -11.049]; hour: 9 [9, -0.36, -3.236], 10 [11, -0.415, -4.568]; spy_day: down [1, 0.731, 0.731], flat [7, -0.678, -4.747], up [12, -0.316, -3.788]; dow: Fri [2, -1.258, -2.516], Mon [4, -0.399, -1.595], Thu [7, -0.138, -0.968], Tue [5, -0.464, -2.32], Wed [2, -0.203, -0.406]; nth_entry_symday: 1st [20, -0.39, -7.804]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-06 | BRX | short | 10:16 | 30.0 | 30.1 | None | 10:31 | 30.11 | stop | -1.39 | 0.42 | -1.05 | 16.0 | fit |
| worst | 2026-10-29 | NTES | short | 10:06 | 111.23 | 111.98 | None | 10:44 | 112.11 | stop | -1.25 | None | None | 38.0 | fit |
| worst | 2026-11-04 | CMS | short | 10:00 | 70.12 | 70.46 | None | 10:44 | 70.51 | stop | -1.25 | 0.71 | -1.06 | 44.0 | fit |
| worst | 2026-11-10 | VAL | short | 09:57 | 78.86 | 79.81 | None | 10:08 | 79.99 | stop | -1.23 | 0.16 | -1.0 | 11.0 | fit |
| worst | 2026-11-17 | MCD | short | 09:55 | 276.91 | 278.7 | None | 10:29 | 278.92 | stop | -1.2 | 0.45 | -1.11 | 34.0 | check |
| best | 2026-11-17 | SHW | short | 09:56 | 354.41 | 356.89 | None | 15:45 | 346.31 | stop | 3.19 | 4.29 | -0.26 | 349.0 | check |
| best | 2026-11-17 | ZTS | short | 09:56 | 85.3 | 86.06 | None | 12:19 | 83.92 | stop | 1.75 | 2.79 | -0.22 | 143.0 | check |
| best | 2026-11-17 | AMRZ | short | 09:55 | 41.11 | 41.55 | None | 12:05 | 40.41 | stop | 1.54 | 2.48 | -0.11 | 130.0 | check |
| best | 2026-11-24 | LMND | short | 10:06 | 37.71 | 38.64 | None | 15:55 | 36.28 | flatten | 1.53 | None | None | 350.0 | check |
| best | 2026-11-17 | PPG | short | 09:56 | 123.31 | 124.15 | None | 12:07 | 122.23 | stop | 1.21 | 2.49 | -0.17 | 132.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 5 of 10 FIT losers (worst 10) were +0.5R first, 2 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 10:00 (11 trades, -4.57R) -> window parts.
- Market state: FIT by SPY day down [1, 0.731, 0.731], flat [7, -0.678, -4.747], up [12, -0.316, -3.788] -> SPY / QQQ gate parts.
- Exits: flatten [6, 0.541, 3.245], stop [14, -0.789, -11.049].
- Refire / stacking: 1st [20, -0.39, -7.804].

## FIT screen (replay of the FIT sessions, 11 sessions; 34 configurations)

Parent FIT replay: n 34, avg -0.245, w/o best -0.411, worst day -4.400.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 3 | +0.721 | -0.126 | -0.250 |  |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 29 | +0.076 | -0.076 | -2.100 | yes |
| G-range-lo | day range so far <= 1.2 daily ATR | 24 | -0.075 | -0.224 | -1.980 | yes |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 23 | -0.109 | -0.249 | -2.950 | yes |
| G-qqq-with | QQQ from open on the trade's side | 1 | +0.047 | – | +0.050 |  |
| G-day_vs_prev_range-20% | tighten day_vs_prev_range >= 1.2 -> 1.44 (20%) | 20 | -0.023 | -0.354 | -3.250 | yes |
| G-day_vs_prev_range-10% | tighten day_vs_prev_range >= 1.2 -> 1.32 (10%) | 24 | -0.081 | -0.344 | -3.250 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 34 | -0.138 | -0.291 | -3.160 | yes |
| G-spy_fo-0.20 | tighten spy_fo > 0 -> 0.2 (0.20) | 22 | -0.096 | -0.341 | -2.950 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 39 | -0.218 | -0.348 | -4.130 | yes |
(top 10 of 32 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261026-08-RSIslopege19-Ret5mge0p063-DayRngVsPrevge1p2-OPEN-SPYup-holdtr-short-WB1` | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 67 / +0.490 / +0.225 / -1.590 | 59 / +0.434 / +0.133 / -1.080 | 1737 / -0.060 / -0.100 / -57.200 | 1503 / -0.057 / -0.098 / -48.830 | -0.8998 (-1.22), 0.0713 (0.49) | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |
| `GEN-261026-08-RSIslopege19-Ret5mge0p063-DayRngVsPrevge1p2-OPEN-SPYup-holdtr-short-WB2` | day range so far <= 1.2 daily ATR | 67 / +0.490 / +0.225 / -1.590 | 62 / +0.438 / +0.145 / -1.590 | 1737 / -0.060 / -0.100 / -57.200 | 1487 / -0.023 / -0.064 / -42.550 | -0.7114 (-1.7), 0.2598 (2.4) | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |

Educational only — not financial advice
