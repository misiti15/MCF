Educational only — not financial advice

# RW3-gapdn-rsi5pop-flowsell-short-FD — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing H (primary)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint RW3-gapdn-rsi5pop-flowsell-short-FD --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 279, 'avg': 0.072, 'wo': -0.014, 'worst': -10.22, 'total': 20.0}; FIT (sessions 2026-10-12..2026-11-06, 19 traded) {'n': 118, 'avg': 0.359, 'wo': 0.203, 'worst': -3.75, 'total': 42.3}; CHECK {'n': 161, 'avg': -0.139, 'wo': -0.188, 'worst': -10.22, 'total': -22.4}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [114, -0.039, -4.479], stop [64, -1.127, -72.122], target [104, 0.951, 98.924]; hour: 9 [6, 0.288, 1.73], 10 [53, -0.159, -8.411], 11 [76, 0.166, 12.614], 12 [94, 0.152, 14.325], 13 [29, 0.043, 1.24], 14 [20, 0.114, 2.286], 15 [4, -0.365, -1.462]; spy_day: down [113, 0.435, 49.166], flat [88, -0.14, -12.354], up [81, -0.179, -14.489]; dow: Fri [32, 0.095, 3.04], Mon [50, 0.267, 13.336], Thu [69, 0.676, 46.662], Tue [65, -0.327, -21.269], Wed [66, -0.295, -19.447]; nth_entry_symday: 1st [272, 0.078, 21.325], 2nd [10, 0.1, 0.998]

**FIT** — exit_reason: flatten [30, 0.021, 0.632], stop [22, -1.13, -24.861], target [69, 0.999, 68.912]; hour: 9 [3, -0.051, -0.154], 10 [17, 0.179, 3.038], 11 [32, 0.733, 23.469], 12 [43, 0.479, 20.595], 13 [13, -0.16, -2.079], 14 [10, 0.15, 1.496], 15 [3, -0.56, -1.681]; spy_day: down [65, 0.698, 45.341], flat [40, -0.063, -2.524], up [16, 0.117, 1.867]; dow: Fri [15, 0.098, 1.47], Mon [18, 0.033, 0.598], Thu [42, 0.925, 38.841], Tue [20, 0.048, 0.958], Wed [26, 0.108, 2.816]; nth_entry_symday: 1st [111, 0.394, 43.686], 2nd [10, 0.1, 0.998]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-25 | ICVT | short | 12:05 | 97.34 | 97.86 | 96.84 | 12:55 | 98.08 | stop | -1.53 | None | None | 50.0 | check |
| worst | 2026-10-13 | XLI | short | 12:31 | 167.62 | 168.08 | 166.92 | 14:06 | 168.18 | stop | -1.4 | 0.48 | -1.45 | 94.0 | fit |
| worst | 2026-11-17 | KRE | short | 12:05 | 71.26 | 71.47 | 70.68 | 12:16 | 71.49 | stop | -1.31 | 0.99 | -1.09 | 11.0 | check |
| worst | 2026-11-04 | PDBC | short | 13:05 | 18.62 | 18.69 | 18.55 | 13:22 | 18.69 | stop | -1.28 | 0.08 | -0.98 | 17.0 | fit |
| worst | 2026-11-25 | IEFA | short | 12:00 | 90.92 | 91.34 | 90.54 | 12:09 | 91.41 | stop | -1.27 | 0.09 | -1.18 | 8.0 | check |
| best | 2026-11-05 | APH | short | 11:35 | 74.0 | 74.52 | 72.53 | 12:00 | 72.53 | target | 2.8 | 3.02 | -0.21 | 25.0 | fit |
| best | 2026-11-23 | SU | short | 09:56 | 64.31 | 64.64 | 63.55 | 10:16 | 63.54 | target | 2.29 | 2.54 | -0.18 | 20.0 | check |
| best | 2026-11-05 | BITX | short | 11:35 | 16.17 | 16.32 | 15.84 | 12:01 | 15.84 | target | 2.22 | 2.47 | -0.07 | 26.0 | fit |
| best | 2026-11-05 | QLD | short | 11:20 | 75.23 | 75.81 | 73.99 | 12:04 | 73.97 | target | 2.15 | 2.32 | -0.97 | 44.0 | fit |
| best | 2026-11-05 | TECL | short | 11:20 | 135.89 | 138.29 | 130.75 | 12:29 | 130.68 | target | 2.13 | 2.32 | -0.87 | 68.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 4 of 32 FIT losers (worst 32) were +0.5R first, 2 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 13:00 (13 trades, -2.08R) -> window parts.
- Market state: FIT by SPY day down [65, 0.698, 45.341], flat [40, -0.063, -2.524], up [16, 0.117, 1.867] -> SPY / QQQ gate parts.
- Exits: flatten [30, 0.021, 0.632], stop [22, -1.13, -24.861], target [69, 0.999, 68.912].
- Refire / stacking: 1st [111, 0.394, 43.686], 2nd [10, 0.1, 0.998].

## FIT screen (replay of the FIT sessions, 20 sessions; 31 configurations)

Parent FIT replay: n 217, avg +0.174, w/o best +0.136, worst day -5.310.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-win-early90 | window ends 90 min earlier (1330) | 182 | +0.243 | +0.211 | -3.710 | yes |
| G-adv2x | liquidity floor (min_adv) -> 190M | 127 | +0.255 | +0.181 | -3.000 | yes |
| G-range-lo | day range so far <= 1.2 daily ATR | 156 | +0.240 | +0.175 | -3.110 | yes |
| G-win-late | window starts 30 min later (1020) | 213 | +0.217 | +0.172 | -5.310 | yes |
| G-notmon | no Monday entries | 177 | +0.214 | +0.174 | -5.310 | yes |
| G-win-early | window ends 30 min earlier (1430) | 207 | +0.209 | +0.175 | -4.460 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 221 | +0.214 | +0.157 | -5.050 | yes |
| G-qqq-with | QQQ from open on the trade's side | 132 | +0.213 | +0.155 | -5.310 | yes |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 127 | +0.211 | +0.148 | -5.310 | yes |
| G-notfri | no Friday entries | 192 | +0.185 | +0.143 | -4.460 |  |
(top 10 of 29 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `RW3-gapdn-rsi5pop-flowsell-short-FD-WB5` | window ends 90 min earlier (1330) | 163 / -0.047 / -0.110 / -9.750 | 150 / -0.077 / -0.135 / -9.750 | 3907 / -0.060 / -0.068 / -29.860 | 3248 / -0.069 / -0.076 / -29.860 | -0.2191 (-1.53), 0.0286 (0.48) | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |
| `RW3-gapdn-rsi5pop-flowsell-short-FD-WB6` | liquidity floor (min_adv) -> 190M | 163 / -0.047 / -0.110 / -9.750 | 88 / -0.101 / -0.159 / -5.460 | 3907 / -0.060 / -0.068 / -29.860 | 2348 / -0.063 / -0.071 / -19.490 | -0.0697 (-0.1), 0.2106 (1.89) | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |
| `RW3-gapdn-rsi5pop-flowsell-short-FD-WB7` | window ends 90 min earlier (1330) + liquidity floor (min_adv) -> 190M | 163 / -0.047 / -0.110 / -9.750 | 83 / -0.097 / -0.149 / -5.040 | 3907 / -0.060 / -0.068 / -29.860 | 1917 / -0.074 / -0.081 / -19.490 | -0.023 (-0.03), 0.2257 (1.79) | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR)** |

Educational only — not financial advice
