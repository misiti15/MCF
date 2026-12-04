Educational only — not financial advice

# GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Setup Generator (gen)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 158, 'avg': 0.07, 'wo': -0.025, 'worst': -45.26, 'total': 11.0}; FIT (sessions 2026-11-05..2026-11-17, 4 traded) {'n': 100, 'avg': -0.048, 'wo': -0.216, 'worst': -45.26, 'total': -4.8}; CHECK {'n': 58, 'avg': 0.272, 'wo': 0.109, 'worst': -0.92, 'total': 15.8}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [87, 1.066, 92.749], stop [71, -1.151, -81.723]; hour: 10 [137, 0.039, 5.37], 11 [21, 0.269, 5.656]; spy_day: down [104, 0.444, 46.144], flat [54, -0.65, -35.118]; dow: Fri [8, 0.384, 3.071], Mon [25, 0.458, 11.44], Thu [50, 0.364, 18.207], Tue [71, -0.293, -20.772], Wed [4, -0.23, -0.921]; nth_entry_symday: 1st [158, 0.07, 11.025]

**FIT** — exit_reason: flatten [48, 1.139, 54.652], stop [52, -1.143, -59.417]; hour: 10 [90, -0.11, -9.9], 11 [10, 0.513, 5.135]; spy_day: down [52, 0.779, 40.495], flat [48, -0.943, -45.26]; dow: Mon [25, 0.458, 11.44], Thu [10, 1.471, 14.709], Tue [65, -0.476, -30.915]; nth_entry_symday: 1st [100, -0.048, -4.765]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-19 | SLDE | short | 10:46 | 26.66 | 26.75 | None | 11:32 | 26.77 | stop | -1.4 | None | None | 46.0 | check |
| worst | 2026-11-10 | SNY | short | 10:50 | 48.01 | 48.3 | None | 12:28 | 48.38 | stop | -1.39 | 0.67 | -1.4 | 98.0 | fit |
| worst | 2026-11-20 | DOG | short | 11:01 | 23.21 | 23.28 | None | 11:38 | 23.28 | stop | -1.37 | None | None | 38.0 | check |
| worst | 2026-11-17 | DOG | short | 10:45 | 22.39 | 22.46 | None | 10:51 | 22.47 | stop | -1.36 | None | None | 6.0 | fit |
| worst | 2026-11-19 | BCE | short | 10:45 | 21.08 | 21.23 | None | 12:09 | 21.26 | stop | -1.35 | 0.33 | -1.41 | 84.0 | check |
| best | 2026-11-05 | ACI | short | 10:53 | 13.94 | 14.08 | None | 15:56 | 13.24 | flatten | 5.06 | 6.11 | -0.7 | 302.0 | fit |
| best | 2026-11-16 | SLB | short | 10:46 | 51.11 | 51.36 | None | 15:55 | 50.09 | flatten | 4.07 | 4.99 | -0.02 | 309.0 | fit |
| best | 2026-11-24 | SCO | short | 10:52 | 22.12 | 22.34 | None | 15:56 | 21.23 | flatten | 4.04 | 4.93 | -0.13 | 304.0 | check |
| best | 2026-11-17 | TU | short | 10:46 | 9.58 | 9.66 | None | 15:55 | 9.29 | flatten | 3.6 | None | None | 309.0 | fit |
| best | 2026-11-19 | U | short | 10:56 | 49.26 | 50.03 | None | 15:55 | 46.71 | flatten | 3.29 | 3.68 | -0.65 | 299.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 7 of 51 FIT losers (worst 51) were +0.5R first, 2 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 10:00 (90 trades, -9.90R) -> window parts.
- Market state: FIT by SPY day down [52, 0.779, 40.495], flat [48, -0.943, -45.26] -> SPY / QQQ gate parts.
- Exits: flatten [48, 1.139, 54.652], stop [52, -1.143, -59.417].
- Refire / stacking: 1st [100, -0.048, -4.765].

## FIT screen (replay of the FIT sessions, 9 sessions; 32 configurations)

Parent FIT replay: n 117, avg -0.455, w/o best -0.566, worst day -72.600.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-breadth-0.10 | tighten breadth < 0.3 -> 0.2 (0.10) | 19 | +0.544 | +0.843 | +3.370 |  |
| G-breadth-0.05 | tighten breadth < 0.3 -> 0.25 (0.05) | 24 | +0.616 | +0.464 | +6.970 |  |
| G-qqq-with | QQQ from open on the trade's side | 37 | +0.522 | +0.410 | +4.520 |  |
| G-bb_pctb12-20% | tighten bb_pctb12 >= 0.81 -> 0.972 (20%) | 38 | +0.168 | -0.336 | -16.660 |  |
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 10 | +0.009 | -0.284 | -4.340 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 117 | -0.173 | -0.260 | -29.630 | yes |
| G-bb_pctb12-10% | tighten bb_pctb12 >= 0.81 -> 0.891 (10%) | 70 | -0.095 | -0.525 | -38.800 | yes |
| G-atr-hi | daily ATR >= 2% of price (skip the slow names) | 119 | -0.254 | -0.527 | -64.670 | yes |
| E-geom-holdtr | exit geometry hold -> holdtr (1R stop, no target, 1R trail once +1R) | 127 | -0.274 | -0.575 | -72.670 |  |
| G-range-lo | day range so far <= 1.2 daily ATR | 122 | -0.335 | -0.566 | -72.600 | yes |
(top 10 of 30 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short-WB1` | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 21 / +0.245 / – / +5.140 | 21 / -0.135 / – / -2.830 | 1532 / -0.115 / -0.159 / -78.320 | 1532 / -0.091 / -0.134 / -73.690 | -7.9664 (None), 0.4643 (0.96) | **FAIL (check: FAIL avgR worst-day; 2y: PASS)** |
| `GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short-WB2` | tighten bb_pctb12 >= 0.81 -> 0.891 (10%) | 21 / +0.245 / – / +5.140 | 11 / +0.415 / – / +4.570 | 1532 / -0.115 / -0.159 / -78.320 | 890 / -0.084 / -0.128 / -50.150 | -0.5696 (None), 1.277 (1.64) | **FAIL (check: FAIL worst-day; 2y: PASS)** |
| `GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short-WB3` | no-progress exit: out at entry + 30 min unless it has reached +0.5R + tighten bb_pctb12 >= 0.81 -> 0.891 (10%) | 21 / +0.245 / – / +5.140 | 11 / -0.100 / – / -1.100 | 1532 / -0.115 / -0.159 / -78.320 | 890 / -0.092 / -0.137 / -45.810 | -6.2396 (None), 1.187 (1.28) | **FAIL (check: FAIL avgR worst-day; 2y: PASS)** |

Educational only — not financial advice
