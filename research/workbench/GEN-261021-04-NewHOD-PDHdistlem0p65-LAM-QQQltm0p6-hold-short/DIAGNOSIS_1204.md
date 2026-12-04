Educational only — not financial advice

# GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Setup Generator (gen)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 95, 'avg': 0.095, 'wo': -0.183, 'worst': -16.26, 'total': 9.1}; FIT (sessions 2026-10-30..2026-11-18, 4 traded) {'n': 6, 'avg': 1.014, 'wo': 0.164, 'worst': -1.09, 'total': 6.1}; CHECK {'n': 89, 'avg': 0.034, 'wo': -0.28, 'worst': -16.26, 'total': 3.0}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [61, 0.806, 49.142], stop [34, -1.179, -40.076]; hour: 10 [44, 0.244, 10.723], 11 [51, -0.032, -1.657]; spy_day: down [21, 1.418, 29.788], flat [52, -0.054, -2.795], up [22, -0.815, -17.927]; dow: Fri [19, 1.102, 20.945], Mon [1, 0.107, 0.107], Thu [3, 1.864, 5.591], Tue [52, -0.054, -2.795], Wed [20, -0.739, -14.782]; nth_entry_symday: 1st [95, 0.095, 9.066]

**FIT** — exit_reason: flatten [5, 1.436, 7.179], stop [1, -1.095, -1.095]; hour: 10 [3, 1.101, 3.304], 11 [3, 0.927, 2.78]; spy_day: down [6, 1.014, 6.084]; dow: Fri [1, -1.095, -1.095], Mon [1, 0.107, 0.107], Thu [3, 1.864, 5.591], Wed [1, 1.482, 1.482]; nth_entry_symday: 1st [6, 1.014, 6.084]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-25 | HLN | short | 11:56 | 9.43 | 9.48 | None | 12:19 | 9.49 | stop | -1.57 | -0.0 | -1.16 | 23.0 | check |
| worst | 2026-11-24 | MRSH | short | 10:56 | 211.96 | 213.3 | None | 15:50 | 213.73 | stop | -1.41 | 0.58 | -1.14 | 293.0 | check |
| worst | 2026-11-24 | UNG | short | 10:32 | 10.28 | 10.41 | None | 11:15 | 10.44 | stop | -1.35 | 0.44 | -1.15 | 43.0 | check |
| worst | 2026-11-20 | PSQ | short | 10:46 | 29.21 | 29.32 | None | 11:33 | 29.33 | stop | -1.3 | 1.44 | -1.08 | 46.0 | check |
| worst | 2026-11-25 | UDR | short | 10:37 | 36.69 | 36.87 | None | 12:08 | 36.9 | stop | -1.3 | 0.55 | -1.27 | 92.0 | check |
| best | 2026-11-20 | AWK | short | 10:45 | 152.33 | 153.1 | None | 15:55 | 149.88 | flatten | 3.13 | 3.86 | -0.16 | 310.0 | check |
| best | 2026-11-20 | TRV | short | 10:37 | 400.42 | 402.66 | None | 15:55 | 393.57 | flatten | 3.01 | 3.21 | -0.76 | 318.0 | check |
| best | 2026-11-20 | INVH | short | 10:36 | 26.78 | 26.95 | None | 15:55 | 26.26 | flatten | 2.98 | 3.21 | -0.44 | 319.0 | check |
| best | 2026-11-20 | SFM | short | 11:27 | 50.62 | 51.2 | None | 15:55 | 48.95 | flatten | 2.84 | 3.19 | -0.36 | 268.0 | check |
| best | 2026-11-05 | UL | short | 10:48 | 68.83 | 69.24 | None | 15:56 | 67.71 | flatten | 2.68 | 3.19 | -0.67 | 309.0 | fit |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 0 of 1 FIT losers (worst 1) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 11:00 (3 trades, +2.78R) -> window parts.
- Market state: FIT by SPY day down [6, 1.014, 6.084] -> SPY / QQQ gate parts.
- Exits: flatten [5, 1.436, 7.179], stop [1, -1.095, -1.095].
- Refire / stacking: 1st [6, 1.014, 6.084].

## FIT screen (replay of the FIT sessions, 14 sessions; 32 configurations)

Parent FIT replay: n 12, avg +1.690, w/o best -0.337, worst day -2.180.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-qqq_fo-0.10 | tighten qqq_fo < -0.6 -> -0.7 (0.10) | 9 | +2.615 | +1.913 | +1.910 | yes |
| G-qqq_fo-0.20 | tighten qqq_fo < -0.6 -> -0.8 (0.20) | 9 | +2.615 | +1.913 | +1.910 | yes |
| G-win-early | window ends 30 min earlier (1130) | 9 | +2.613 | +0.418 | -1.080 | yes |
| G-range-lo | day range so far <= 1.2 daily ATR | 7 | +2.330 | +0.405 | -1.100 |  |
| G-gapdir-against | gap against the trade (short: gap up; long: gap down) | 9 | +2.155 | +0.405 | -1.100 | yes |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 3 | +1.539 | +0.405 | -1.100 |  |
| G-dist_pdh_atr-20% | tighten dist_pdh_atr <= -0.65 -> -0.78 (20%) | 10 | +1.757 | -0.082 | -1.080 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 12 | +1.707 | -0.286 | -1.980 |  |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 12 | +1.690 | -0.337 | -2.180 |  |
| G-spy-with | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 12 | +1.690 | -0.337 | -2.180 |  |
(top 10 of 30 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short-WB1` | tighten qqq_fo < -0.6 -> -0.7 (0.10) | 37 / +1.019 / +0.005 / -4.450 | 55 / +0.797 / +0.145 / -4.190 | 454 / +0.043 / +0.009 / -24.870 | 407 / +0.080 / +0.043 / -24.870 | 1.5269 (1.12), 0.1685 (0.73) | **FAIL (check: FAIL avgR; 2y: PASS)** |
| `GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short-WB2` | window ends 30 min earlier (1130) | 37 / +1.019 / +0.005 / -4.450 | 36 / +1.067 / +0.034 / -3.750 | 454 / +0.043 / +0.009 / -24.870 | 393 / +0.042 / +0.007 / -24.870 | 0.1734 (1.0), -0.0397 (-0.26) | **PASS** |
| `GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short-WB3` | tighten qqq_fo < -0.6 -> -0.7 (0.10) + window ends 30 min earlier (1130) | 37 / +1.019 / +0.005 / -4.450 | 52 / +0.859 / +0.177 / -3.500 | 454 / +0.043 / +0.009 / -24.870 | 331 / +0.093 / +0.051 / -24.870 | 1.7422 (1.28), 0.144 (0.52) | **FAIL (check: FAIL avgR; 2y: PASS)** |

Educational only — not financial advice
