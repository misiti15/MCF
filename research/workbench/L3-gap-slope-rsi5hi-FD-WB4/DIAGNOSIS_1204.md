Educational only — not financial advice

# L3-gap-slope-rsi5hi-FD-WB4 — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing B (explore1)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint L3-gap-slope-rsi5hi-FD-WB4 --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 239, 'avg': -0.56, 'wo': -0.662, 'worst': -135.96, 'total': -133.8}; FIT (sessions 2026-11-18..2026-11-25, 3 traded) {'n': 222, 'avg': -0.582, 'wo': -0.696, 'worst': -135.96, 'total': -129.2}; CHECK {'n': 17, 'avg': -0.272, 'wo': -0.357, 'worst': -4.3, 'total': -4.6}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [92, -0.461, -42.404], stop [102, -1.078, -109.964], target [45, 0.412, 18.551]; hour: 10 [1, 0.76, 0.76], 11 [6, -0.589, -3.531], 12 [75, -0.768, -57.58], 13 [117, -0.624, -73.022], 14 [40, -0.011, -0.444]; spy_day: down [3, -0.153, -0.46], flat [26, 0.278, 7.228], up [210, -0.669, -140.586]; dow: Fri [1, -1.052, -1.052], Thu [2, 0.363, 0.726], Tue [26, 0.278, 7.228], Wed [210, -0.67, -140.72]; nth_entry_symday: 1st [161, -0.645, -103.838], 2nd [66, -0.443, -29.216], 3rd+ [12, -0.064, -0.764]

**FIT** — exit_reason: flatten [83, -0.502, -41.657], stop [97, -1.078, -104.598], target [42, 0.406, 17.064]; hour: 11 [3, -1.068, -3.205], 12 [68, -0.808, -54.913], 13 [113, -0.635, -71.714], 14 [38, 0.017, 0.642]; spy_day: down [3, -0.153, -0.46], flat [26, 0.278, 7.228], up [193, -0.704, -135.958]; dow: Tue [26, 0.278, 7.228], Wed [196, -0.696, -136.419]; nth_entry_symday: 1st [148, -0.679, -100.534], 2nd [63, -0.444, -27.958], 3rd+ [11, -0.064, -0.699]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-25 | PWB | short | 13:18 | 131.91 | 132.82 | 130.57 | 13:47 | 133.13 | stop | -1.41 | None | None | 29.0 | fit |
| worst | 2026-11-25 | RGLD | short | 12:36 | 235.02 | 236.95 | 232.69 | 12:55 | 237.6 | stop | -1.4 | 0.21 | -1.22 | 20.0 | fit |
| worst | 2026-11-25 | ZBRA | short | 13:27 | 316.72 | 319.37 | 314.76 | 14:06 | 320.07 | stop | -1.33 | 0.67 | -1.07 | 39.0 | fit |
| worst | 2026-11-25 | SNPS | short | 13:01 | 402.8 | 407.36 | 399.81 | 13:45 | 408.18 | stop | -1.23 | 0.14 | -1.11 | 44.0 | fit |
| worst | 2026-12-02 | MTSI | short | 12:45 | 232.29 | 238.01 | 229.9 | 15:50 | 239.08 | stop | -1.21 | 0.26 | -1.08 | 184.0 | check |
| best | 2026-12-02 | STX | short | 10:11 | 605.94 | 616.45 | 597.88 | 10:19 | 597.82 | target | 0.76 | 0.92 | -0.19 | 8.0 | check |
| best | 2026-11-24 | TXG | short | 14:02 | 58.2 | 59.51 | 57.33 | 14:44 | 57.29 | target | 0.66 | 0.86 | -0.29 | 43.0 | fit |
| best | 2026-11-25 | ENTG | short | 14:40 | 128.83 | 131.89 | 126.79 | 15:30 | 126.77 | target | 0.66 | 0.86 | -0.09 | 49.0 | fit |
| best | 2026-11-25 | GLW | short | 14:41 | 100.63 | 102.87 | 99.23 | 15:36 | 99.21 | target | 0.62 | 0.68 | -0.04 | 56.0 | fit |
| best | 2026-11-24 | TER | short | 13:47 | 216.64 | 222.22 | 213.2 | 14:58 | 213.21 | target | 0.61 | 0.67 | -0.06 | 71.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 1 of 39 FIT losers (worst 39) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 13:00 (113 trades, -71.71R) -> window parts.
- Market state: FIT by SPY day down [3, -0.153, -0.46], flat [26, 0.278, 7.228], up [193, -0.704, -135.958] -> SPY / QQQ gate parts.
- Exits: flatten [83, -0.502, -41.657], stop [97, -1.078, -104.598], target [42, 0.406, 17.064].
- Refire / stacking: 1st [148, -0.679, -100.534], 2nd [63, -0.444, -27.958], 3rd+ [11, -0.064, -0.699].

## FIT screen (replay of the FIT sessions, 6 sessions; 30 configurations)

Parent FIT replay: n 47, avg +0.064, w/o best -0.524, worst day -4.800.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-vwap-other | entry on the trade side of VWAP (short below VWAP; long above) | 4 | +0.341 | – | +1.360 |  |
| E-ts60 | time stop: out at entry + 60 min | 47 | -0.151 | -0.147 | -4.800 |  |
| G-win-early | window ends 30 min earlier (1430) | 46 | +0.087 | -0.478 | -4.800 | yes |
| G-win-late | window starts 30 min later (1020) | 47 | +0.064 | -0.524 | -4.800 |  |
| G-gapdir-with | gap on the trade's side (short: gap down; long: gap up) | 47 | +0.064 | -0.524 | -4.800 |  |
| G-notmon | no Monday entries | 47 | +0.064 | -0.524 | -4.800 |  |
| G-notfri | no Friday entries | 47 | +0.064 | -0.524 | -4.800 |  |
| G-px20 | price >= $20 | 47 | +0.064 | -0.524 | -4.800 |  |
| G-adv2x | liquidity floor (min_adv) -> 50M | 47 | +0.064 | -0.524 | -4.800 |  |
| G-atr-hi | daily ATR >= 2% of price (skip the slow names) | 47 | +0.064 | -0.524 | -4.800 |  |
(top 10 of 29 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `L3-gap-slope-rsi5hi-FD-WB4-WB1` | window ends 30 min earlier (1430) | 27 / -0.429 / -0.479 / -9.330 | 26 / -0.424 / -0.476 / -8.780 | 1560 / -0.021 / -0.042 / -36.710 | 1466 / -0.026 / -0.049 / -36.710 | 0.1377 (1.0), -0.0236 (-0.43) | **PASS** |

Educational only — not financial advice
