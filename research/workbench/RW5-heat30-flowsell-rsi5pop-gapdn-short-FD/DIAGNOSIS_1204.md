Educational only — not financial advice

# RW5-heat30-flowsell-rsi5pop-gapdn-short-FD — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing H (primary)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint RW5-heat30-flowsell-rsi5pop-gapdn-short-FD --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 272, 'avg': 0.046, 'wo': -0.026, 'worst': -15.5, 'total': 12.4}; FIT (sessions 2026-10-12..2026-11-06, 19 traded) {'n': 127, 'avg': 0.318, 'wo': 0.221, 'worst': -3.44, 'total': 40.4}; CHECK {'n': 145, 'avg': -0.193, 'wo': -0.23, 'worst': -15.5, 'total': -28.0}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [124, -0.101, -12.554], stop [53, -1.136, -60.188], target [97, 0.892, 86.552]; hour: 9 [4, -0.324, -1.296], 10 [32, 0.142, 4.535], 11 [62, -0.048, -2.962], 12 [97, 0.224, 21.685], 13 [55, -0.136, -7.468], 14 [23, -0.076, -1.749], 15 [1, 1.064, 1.064]; spy_day: down [87, 0.435, 37.849], flat [117, 0.019, 2.244], up [70, -0.375, -26.283]; dow: Fri [24, 0.219, 5.254], Mon [53, 0.175, 9.277], Thu [59, 0.244, 14.398], Tue [77, -0.092, -7.099], Wed [61, -0.131, -8.019]; nth_entry_symday: 1st [268, 0.053, 14.241], 2nd [6, -0.072, -0.431]

**FIT** — exit_reason: flatten [42, -0.008, -0.332], stop [18, -1.15, -20.7], target [69, 0.91, 62.797]; hour: 9 [4, -0.324, -1.296], 10 [22, 0.442, 9.73], 11 [23, 0.248, 5.694], 12 [38, 0.599, 22.76], 13 [26, 0.156, 4.068], 14 [16, 0.051, 0.809]; spy_day: down [51, 0.579, 29.536], flat [63, 0.269, 16.955], up [15, -0.315, -4.726]; dow: Fri [13, 0.012, 0.157], Mon [17, 0.417, 7.09], Thu [35, 0.518, 18.117], Tue [37, 0.182, 6.732], Wed [27, 0.358, 9.669]; nth_entry_symday: 1st [123, 0.343, 42.196], 2nd [6, -0.072, -0.431]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-10-20 | TT | short | 10:17 | 455.22 | 457.8 | 451.43 | 10:23 | 458.43 | stop | -1.34 | 0.43 | -1.43 | 6.0 | fit |
| worst | 2026-10-21 | TCOM | short | 11:51 | 39.13 | 39.33 | 38.97 | 13:43 | 39.36 | stop | -1.27 | 0.02 | -1.25 | 112.0 | fit |
| worst | 2026-10-20 | TT | short | 10:15 | 454.59 | 457.8 | 451.43 | 10:23 | 458.43 | stop | -1.27 | 0.15 | -1.34 | 7.0 | fit |
| worst | 2026-12-03 | YUM | short | 12:11 | 164.96 | 165.75 | 164.18 | 14:19 | 165.85 | stop | -1.24 | -0.06 | -1.02 | 128.0 | check |
| worst | 2026-12-01 | BWA | short | 10:50 | 51.04 | 51.51 | 50.63 | 12:38 | 51.59 | stop | -1.23 | 0.01 | -1.11 | 108.0 | check |
| best | 2026-11-30 | AMT | short | 11:55 | 186.85 | 187.79 | 185.56 | 15:40 | 185.55 | target | 1.35 | 1.54 | -0.53 | 225.0 | check |
| best | 2026-12-03 | OVV | short | 11:56 | 63.35 | 63.75 | 62.81 | 13:39 | 62.82 | target | 1.32 | 1.39 | -0.05 | 103.0 | check |
| best | 2026-10-14 | FLEX | short | 12:51 | 101.74 | 103.0 | 100.08 | 13:50 | 100.01 | target | 1.31 | 1.45 | -0.33 | 59.0 | fit |
| best | 2026-11-03 | KMI | short | 10:40 | 33.26 | 33.46 | 33.0 | 14:11 | 33.0 | target | 1.25 | 1.29 | -0.59 | 211.0 | fit |
| best | 2026-11-03 | VFLO | short | 11:00 | 53.8 | 53.92 | 53.64 | 14:40 | 53.64 | target | 1.23 | 1.17 | -0.6 | 220.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 10 of 31 FIT losers (worst 31) were +0.5R first, 1 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 9:00 (4 trades, -1.30R) -> window parts.
- Market state: FIT by SPY day down [51, 0.579, 29.536], flat [63, 0.269, 16.955], up [15, -0.315, -4.726] -> SPY / QQQ gate parts.
- Exits: flatten [42, -0.008, -0.332], stop [18, -1.15, -20.7], target [69, 0.91, 62.797].
- Refire / stacking: 1st [123, 0.343, 42.196], 2nd [6, -0.072, -0.431].

## FIT screen (replay of the FIT sessions, 20 sessions; 31 configurations)

Parent FIT replay: n 180, avg +0.193, w/o best +0.134, worst day -5.430.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-qqq-with | QQQ from open on the trade's side | 105 | +0.342 | +0.280 | -5.430 | yes |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 103 | +0.323 | +0.252 | -5.430 | yes |
| E-geom-t1s05 | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 110 | +0.334 | +0.177 | -5.480 | yes |
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 94 | +0.313 | +0.153 | -4.350 | yes |
| G-win-late | window starts 30 min later (1020) | 184 | +0.243 | +0.173 | -5.430 | yes |
| G-notfri | no Friday entries | 151 | +0.228 | +0.163 | -4.560 | yes |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 162 | +0.231 | +0.136 | -5.430 | yes |
| G-win-early90 | window ends 90 min earlier (1330) | 141 | +0.209 | +0.139 | -4.560 |  |
| G-win-early | window ends 30 min earlier (1430) | 169 | +0.203 | +0.141 | -4.560 |  |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 164 | +0.238 | +0.104 | -4.410 |  |
(top 10 of 29 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB5` | QQQ from open on the trade's side | 116 / -0.179 / -0.244 / -8.030 | 72 / -0.167 / -0.274 / -13.650 | 3373 / -0.058 / -0.065 / -16.440 | 1607 / -0.018 / -0.032 / -15.460 | 0.4875 (0.75), 0.4009 (2.66) | **FAIL (check: FAIL w/o-best worst-day; 2y: PASS)** |
| `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB6` | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 116 / -0.179 / -0.244 / -8.030 | 53 / -0.024 / -0.154 / -7.940 | 3373 / -0.058 / -0.065 / -16.440 | 1622 / -0.001 / -0.014 / -15.460 | 1.0827 (1.92), 0.4691 (3.09) | **PASS** |

Educational only — not financial advice
