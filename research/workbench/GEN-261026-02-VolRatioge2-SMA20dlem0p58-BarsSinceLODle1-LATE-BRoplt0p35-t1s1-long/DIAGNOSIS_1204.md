Educational only — not financial advice

# GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Graveyard (graveyard)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 74, 'avg': -0.506, 'wo': -0.707, 'worst': -38.3, 'total': -37.4}; FIT (sessions 2026-10-30..2026-11-17, 3 traded) {'n': 25, 'avg': -0.009, 'wo': -0.533, 'worst': -5.74, 'total': -0.2}; CHECK {'n': 49, 'avg': -0.76, 'wo': -0.851, 'worst': -38.3, 'total': -37.2}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [30, -0.324, -9.723], stop [33, -1.115, -36.791], target [11, 0.825, 9.073]; hour: 14 [69, -0.538, -37.126], 15 [5, -0.063, -0.315]; spy_day: down [74, -0.506, -37.441]; dow: Fri [55, -0.555, -30.518], Mon [4, -0.564, -2.257], Thu [4, 0.269, 1.078], Tue [11, -0.522, -5.744]; nth_entry_symday: 1st [74, -0.506, -37.441]

**FIT** — exit_reason: flatten [10, -0.057, -0.568], stop [6, -1.118, -6.709], target [9, 0.784, 7.057]; hour: 14 [21, 0.011, 0.228], 15 [4, -0.112, -0.447]; spy_day: down [25, -0.009, -0.219]; dow: Fri [10, 0.778, 7.782], Mon [4, -0.564, -2.257], Tue [11, -0.522, -5.744]; nth_entry_symday: 1st [25, -0.009, -0.219]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-17 | LHX | long | 14:46 | 258.9 | 257.65 | 262.35 | 14:46 | 257.41 | stop | -1.3 | 0.15 | -1.08 | 0.0 | fit |
| worst | 2026-11-20 | UPRO | long | 14:36 | 107.39 | 104.68 | 108.56 | 15:55 | 104.03 | stop | -1.26 | 0.39 | -1.36 | 79.0 | check |
| worst | 2026-11-20 | ALL | long | 14:35 | 269.97 | 268.04 | 271.52 | 15:31 | 267.75 | stop | -1.22 | 0.06 | -1.13 | 56.0 | check |
| worst | 2026-11-20 | VV | long | 14:31 | 319.48 | 318.36 | 321.64 | 15:30 | 318.29 | stop | -1.21 | None | None | 59.0 | check |
| worst | 2026-11-20 | DTM | long | 14:35 | 111.98 | 110.74 | 112.7 | 15:53 | 110.54 | stop | -1.21 | 0.02 | -1.07 | 77.0 | check |
| best | 2026-11-20 | APD | long | 14:30 | 298.41 | 296.81 | 300.08 | 15:18 | 300.08 | target | 1.02 | 1.15 | -0.44 | 48.0 | check |
| best | 2026-11-19 | SLS | long | 14:51 | 14.28 | 13.69 | 14.87 | 15:36 | 14.87 | target | 1.0 | None | None | 45.0 | check |
| best | 2026-10-30 | GDXU | long | 14:06 | 62.14 | 59.63 | 64.37 | 15:55 | 64.4 | target | 0.89 | 1.0 | -0.54 | 109.0 | fit |
| best | 2026-10-30 | QLD | long | 14:36 | 80.95 | 80.11 | 81.69 | 15:10 | 81.7 | target | 0.87 | 0.96 | -0.15 | 34.0 | fit |
| best | 2026-10-30 | POWL | long | 14:36 | 153.83 | 150.96 | 156.14 | 15:50 | 156.16 | target | 0.8 | None | None | 74.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 1 of 11 FIT losers (worst 11) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 15:00 (4 trades, -0.45R) -> window parts.
- Market state: FIT by SPY day down [25, -0.009, -0.219] -> SPY / QQQ gate parts.
- Exits: flatten [10, -0.057, -0.568], stop [6, -1.118, -6.709], target [9, 0.784, 7.057].
- Refire / stacking: 1st [25, -0.009, -0.219].

## FIT screen (replay of the FIT sessions, 13 sessions; 36 configurations)

Parent FIT replay: n 37, avg +0.285, w/o best -0.568, worst day -5.550.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-geom-holdtr | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 37 | +0.667 | -0.568 | -5.550 | yes |
| G-win-late | window starts 30 min later (1430) | 27 | +0.386 | -0.363 | -3.090 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 43 | +0.327 | -0.305 | -3.960 | yes |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 37 | +0.288 | -0.375 | -3.660 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 40 | +0.104 | -0.201 | -1.900 |  |
| G-ext-fo | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 29 | +0.415 | -0.514 | -2.690 | yes |
| G-notmon | no Monday entries | 33 | +0.391 | -0.561 | -5.550 | yes |
| G-gapdir-against | gap against the trade (short: gap up; long: gap down) | 29 | +0.428 | -0.638 | -4.650 |  |
| G-volumeRatio-10% | tighten volumeRatio >= 2 -> 2.2 (10%) | 33 | +0.278 | -0.529 | -5.550 |  |
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 24 | +0.324 | -0.577 | -4.730 |  |
(top 10 of 34 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long-WB1` | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 16 / -0.542 / -0.853 / -7.680 | 16 / -0.542 / -0.853 / -7.680 | 854 / +0.036 / +0.010 / -21.040 | 846 / -0.019 / -0.035 / -21.040 | 0.0 (None), -0.5063 (-1.68) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |
| `GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long-WB2` | window starts 30 min later (1430) | 16 / -0.542 / -0.853 / -7.680 | 42 / -0.547 / -0.618 / -22.880 | 854 / +0.036 / +0.010 / -21.040 | 509 / +0.048 / +0.027 / -11.760 | -7.1558 (None), -0.0705 (-0.17) | **FAIL (check: FAIL worst-day; 2y: PASS)** |
| `GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long-WB3` | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) + window starts 30 min later (1430) | 16 / -0.542 / -0.853 / -7.680 | 42 / -0.580 / -0.655 / -24.250 | 854 / +0.036 / +0.010 / -21.040 | 506 / +0.015 / -0.004 / -11.740 | -7.8385 (None), -0.2504 (-0.57) | **FAIL (check: FAIL avgR worst-day; 2y: FAIL avgR)** |

Educational only — not financial advice
