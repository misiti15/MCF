Educational only — not financial advice

# L3-gap-slope-lowdist-FD — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Graveyard (graveyard)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint L3-gap-slope-lowdist-FD --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 328, 'avg': -0.378, 'wo': -0.48, 'worst': -144.62, 'total': -123.9}; FIT (sessions 2026-10-13..2026-11-05, 13 traded) {'n': 65, 'avg': 0.03, 'wo': -0.132, 'worst': -2.55, 'total': 2.0}; CHECK {'n': 263, 'avg': -0.479, 'wo': -0.624, 'worst': -144.62, 'total': -125.9}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [123, -0.248, -30.484], stop [138, -1.115, -153.836], target [67, 0.901, 60.389]; hour: 10 [14, 0.661, 9.252], 11 [74, 0.161, 11.892], 12 [102, -0.833, -84.986], 13 [88, -0.676, -59.519], 14 [47, -0.038, -1.77], 15 [3, 0.399, 1.198]; spy_day: down [15, 0.17, 2.553], flat [36, -0.249, -8.961], up [277, -0.424, -117.523]; dow: Fri [11, -0.204, -2.248], Mon [18, 0.234, 4.22], Thu [63, 0.211, 13.315], Tue [32, 0.209, 6.693], Wed [204, -0.715, -145.912]; nth_entry_symday: 1st [328, -0.378, -123.932]

**FIT** — exit_reason: flatten [17, -0.111, -1.892], stop [20, -1.118, -22.358], target [28, 0.937, 26.228]; hour: 10 [12, 0.602, 7.229], 11 [24, -0.17, -4.07], 12 [17, -0.187, -3.179], 13 [5, 0.109, 0.546], 14 [5, 0.079, 0.395], 15 [2, 0.528, 1.057]; spy_day: down [9, 0.118, 1.065], flat [33, -0.255, -8.409], up [23, 0.405, 9.323]; dow: Fri [3, -0.623, -1.87], Mon [15, 0.315, 4.726], Thu [17, -0.174, -2.952], Tue [27, 0.165, 4.443], Wed [3, -0.789, -2.367]; nth_entry_symday: 1st [65, 0.03, 1.979]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-25 | ST | short | 12:16 | 36.03 | 36.37 | 35.55 | 12:55 | 36.53 | stop | -1.55 | None | None | 39.0 | check |
| worst | 2026-11-25 | FEPI | short | 13:21 | 33.38 | 33.68 | 32.96 | 14:13 | 33.76 | stop | -1.34 | None | None | 52.0 | check |
| worst | 2026-12-03 | PRGS | short | 11:46 | 36.84 | 37.42 | 36.33 | 14:04 | 37.58 | stop | -1.33 | None | None | 138.0 | check |
| worst | 2026-11-25 | OR | short | 12:16 | 31.65 | 32.07 | 31.27 | 12:54 | 32.18 | stop | -1.33 | None | None | 38.0 | check |
| worst | 2026-10-26 | UGP | short | 12:25 | 6.4 | 6.47 | 6.35 | 12:34 | 6.47 | stop | -1.32 | None | None | 9.0 | fit |
| best | 2026-10-13 | PENG | short | 12:31 | 79.83 | 80.74 | 78.25 | 13:03 | 78.13 | target | 1.72 | None | None | 31.0 | fit |
| best | 2026-10-26 | CART | short | 10:40 | 54.73 | 55.13 | 54.13 | 11:02 | 54.11 | target | 1.49 | 1.99 | -0.9 | 22.0 | fit |
| best | 2026-11-05 | NTSK | short | 11:51 | 22.45 | 22.82 | 21.95 | 12:45 | 21.94 | target | 1.35 | 1.47 | -0.26 | 54.0 | fit |
| best | 2026-10-20 | CLSK | short | 10:41 | 8.79 | 8.97 | 8.55 | 11:14 | 8.55 | target | 1.34 | 1.45 | -0.34 | 33.0 | fit |
| best | 2026-10-20 | APLD | short | 10:40 | 19.97 | 20.35 | 19.47 | 11:14 | 19.46 | target | 1.31 | 1.35 | -0.45 | 33.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 6 of 24 FIT losers (worst 24) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 11:00 (24 trades, -4.07R) -> window parts.
- Market state: FIT by SPY day down [9, 0.118, 1.065], flat [33, -0.255, -8.409], up [23, 0.405, 9.323] -> SPY / QQQ gate parts.
- Exits: flatten [17, -0.111, -1.892], stop [20, -1.118, -22.358], target [28, 0.937, 26.228].
- Refire / stacking: 1st [65, 0.03, 1.979].

## FIT screen (replay of the FIT sessions, 18 sessions; 30 configurations)

Parent FIT replay: n 90, avg +0.175, w/o best +0.136, worst day -3.180.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-ext-fo | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 48 | +0.275 | +0.221 | -2.180 | yes |
| G-spy-against | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 64 | +0.259 | +0.215 | -3.180 | yes |
| G-vwap-side | entry on the far side of VWAP (short above VWAP; long below) | 89 | +0.202 | +0.188 | -3.180 | yes |
| G-qqq-with | QQQ from open on the trade's side | 33 | +0.172 | +0.199 | -2.080 |  |
| G-notfri | no Friday entries | 84 | +0.200 | +0.161 | -3.180 | yes |
| G-range-lo | day range so far <= 1.2 daily ATR | 53 | +0.199 | +0.144 | -2.180 | yes |
| G-px20 | price >= $20 | 86 | +0.184 | +0.144 | -3.180 |  |
| E-geom-holdtr | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 85 | +0.197 | +0.120 | -3.180 |  |
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 90 | +0.175 | +0.136 | -3.180 |  |
| G-adv2x | liquidity floor (min_adv) -> 50M | 90 | +0.175 | +0.136 | -3.180 |  |
(top 10 of 28 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `L3-gap-slope-lowdist-FD-WB5` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 46 / -0.197 / -0.301 / -6.470 | 32 / -0.084 / -0.159 / -3.150 | 1534 / -0.128 / -0.169 / -46.080 | 859 / -0.174 / -0.186 / -21.480 | 0.3986 (1.26), 0.1541 (0.73) | **FAIL (check: PASS; 2y: FAIL avgR)** |
| `L3-gap-slope-lowdist-FD-WB6` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 46 / -0.197 / -0.301 / -6.470 | 68 / -0.594 / -0.706 / -41.820 | 1534 / -0.128 / -0.169 / -46.080 | 1180 / -0.158 / -0.200 / -46.080 | -1.9571 (-0.87), 0.0327 (0.15) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: FAIL avgR w/o-best)** |
| `L3-gap-slope-lowdist-FD-WB7` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) + SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 46 / -0.197 / -0.301 / -6.470 | 49 / -0.531 / -0.608 / -30.030 | 1534 / -0.128 / -0.169 / -46.080 | 738 / -0.164 / -0.182 / -21.480 | -1.0596 (-0.69), 0.2481 (1.07) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: FAIL avgR)** |

Educational only — not financial advice
