Educational only — not financial advice

# GEN-261027-03-NewLOD-DayPosle0p19-SMA20dlem0p59-LAM-SPYgt0p5-hold-long — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **graveyard (comeback)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint GEN-261027-03-NewLOD-DayPosle0p19-SMA20dlem0p59-LAM-SPYgt0p5-hold-long --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 75, 'avg': -0.023, 'wo': -0.32, 'worst': -11.9, 'total': -1.7}; FIT (sessions 2026-11-02..2026-11-09, 4 traded) {'n': 18, 'avg': -0.381, 'wo': -0.725, 'worst': -11.9, 'total': -6.9}; CHECK {'n': 57, 'avg': 0.09, 'wo': -0.286, 'worst': -9.43, 'total': 5.1}. Proven (avg R > 0 and w/o best day > 0): **no** -> gate / threshold / market-state parts allowed as well.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [48, 0.608, 29.2], stop [27, -1.145, -30.922]; hour: 10 [27, -0.361, -9.759], 11 [46, 0.224, 10.293], 12 [2, -1.128, -2.256]; spy_day: down [2, 2.369, 4.738], up [73, -0.088, -6.46]; dow: Fri [3, 0.476, 1.428], Mon [14, -0.511, -7.16], Thu [56, 0.092, 5.143], Tue [1, -0.01, -0.01], Wed [1, -1.123, -1.123]; nth_entry_symday: 1st [75, -0.023, -1.722]

**FIT** — exit_reason: flatten [8, 0.607, 4.859], stop [10, -1.171, -11.713]; hour: 10 [15, -0.304, -4.553], 11 [3, -0.767, -2.302]; spy_day: down [2, 2.369, 4.738], up [16, -0.725, -11.593]; dow: Fri [3, 0.476, 1.428], Mon [14, -0.511, -7.16], Wed [1, -1.123, -1.123]; nth_entry_symday: 1st [18, -0.381, -6.855]

## Comeback teardown: every live day (all accounts)

| date | n | R | avg | win | first entry h | SPY fo 09:50 | QQQ fo 09:50 | breadth 09:50 | SPY fo close |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-02 | 2 | +4.74 | +2.369 | 1.00 | 10.53 | 0.11299999803304672 | 0.03200000151991844 | 0.6320000290870667 | -0.55 |
| 2026-11-04 | 1 | -1.12 | -1.123 | 0.00 | 10.68 | 0.5429999828338623 | 1.378000020980835 | 0.47699999809265137 | 0.557 |
| 2026-11-06 | 3 | +1.43 | +0.476 | 1.00 | 10.55 | 0.7799999713897705 | 0.6549999713897705 | 0.8420000076293945 | 0.44 |
| 2026-11-09 | 12 | -11.90 | -0.991 | 0.00 | 10.52 | 0.6890000104904175 | 1.4019999504089355 | 0.6650000214576721 | 1.616 |
| 2026-11-12 | 32 | -9.43 | -0.295 | 0.34 | 10.85 | 0.4429999887943268 | 0.8109999895095825 | 0.6309999823570251 | 0.508 |
| 2026-12-01 | 1 | -0.01 | -0.010 | 0.00 | 11.93 | 0.2809999883174896 | 0.5130000114440918 | 0.597000002861023 | 0.476 |
| 2026-12-03 | 24 | +14.57 | +0.607 | 0.58 | 10.62 | 0.16500000655651093 | 0.2980000078678131 | 0.5989999771118164 | 0.602 |

Best day 2026-12-03; best day vs the mean of the losing days: n 24.0 vs 11.5; R 14.573 vs -5.615; avg 0.607 vs -0.605; win 0.583 vs 0.086; first_h 10.617 vs 10.996; med_h 11.183 vs 11.131; syms 24.0 vs 11.5; spy_close_fo 0.602 vs 0.789; spy_fo_0950 0.16500000655651093 vs 0.489; qqq_fo_0950 0.2980000078678131 vs 1.026; breadth_0950 0.5989999771118164 vs 0.592

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-11-09 | DOG | long | 10:41 | 21.86 | 21.76 | None | 12:11 | 21.75 | stop | -1.37 | None | None | 91.0 | fit |
| worst | 2026-11-09 | RWM | long | 10:37 | 14.33 | 14.27 | None | 11:07 | 14.27 | stop | -1.35 | 237.07 | 234.43 | 30.0 | fit |
| worst | 2026-11-12 | OC | long | 11:43 | 120.91 | 119.18 | None | 13:52 | 118.78 | stop | -1.27 | -0.06 | -1.18 | 130.0 | check |
| worst | 2026-12-03 | TIGO | long | 11:27 | 81.61 | 80.7 | None | 12:22 | 80.54 | stop | -1.22 | None | None | 55.0 | check |
| worst | 2026-11-12 | CPNG | long | 10:56 | 15.58 | 15.4 | None | 14:47 | 15.39 | stop | -1.19 | 0.78 | -1.07 | 230.0 | check |
| best | 2026-11-02 | PSQ | long | 10:32 | 26.35 | 26.17 | None | 15:56 | 27.0 | flatten | 3.48 | 3.69 | -0.1 | 324.0 | fit |
| best | 2026-12-03 | BNTX | long | 11:00 | 93.86 | 92.91 | None | 15:56 | 96.99 | flatten | 3.26 | None | None | 296.0 | check |
| best | 2026-12-03 | BAX | long | 11:55 | 25.24 | 25.01 | None | 15:56 | 25.94 | flatten | 2.94 | 3.48 | -0.04 | 241.0 | check |
| best | 2026-12-03 | AWK | long | 11:05 | 152.83 | 151.9 | None | 15:56 | 154.99 | flatten | 2.28 | 2.7 | -0.23 | 291.0 | check |
| best | 2026-12-03 | SCO | long | 11:51 | 19.56 | 19.33 | None | 15:58 | 20.08 | flatten | 2.25 | 2.46 | -0.22 | 246.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 4 of 10 FIT losers (worst 10) were +0.5R first, 2 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 10:00 (15 trades, -4.55R) -> window parts.
- Market state: FIT by SPY day down [2, 2.369, 4.738], up [16, -0.725, -11.593] -> SPY / QQQ gate parts.
- Exits: flatten [8, 0.607, 4.859], stop [10, -1.171, -11.713].
- Refire / stacking: 1st [18, -0.381, -6.855].

## FIT screen (replay of the FIT sessions, 6 sessions; 36 configurations)

Parent FIT replay: n 26, avg -0.482, w/o best -0.877, worst day -9.740.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| G-win-late | window starts 30 min later (1100) | 18 | +0.358 | -0.333 | -3.040 | yes |
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 35 | -0.156 | -0.268 | -5.190 | yes |
| G-ext-fo | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 12 | +0.148 | -0.647 | -3.100 | yes |
| E-ts60 | time stop: out at entry + 60 min | 26 | -0.070 | -0.497 | -5.180 | yes |
| G-gapdir-against | gap against the trade (short: gap up; long: gap down) | 17 | -0.225 | -0.521 | -4.140 | yes |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 26 | -0.247 | -0.574 | -5.180 | yes |
| G-breadth-with | breadth on the trade's side (long: >= 0.5; short: <= 0.5) | 26 | -0.400 | -0.752 | -9.740 | yes |
| G-noext-fo | not stretched from the open (|from open| < 0.5 ATR on the entry side) | 18 | -0.355 | -0.797 | -7.480 | yes |
| G-notmon | no Monday entries | 14 | -0.200 | -1.035 | -5.180 |  |
| G-atr-lo | daily ATR <= 4% of price (skip the wildest names) | 7 | -0.705 | -0.573 | -2.860 |  |
(top 10 of 34 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `GEN-261027-03-NewLOD-DayPosle0p19-SMA20dlem0p59-LAM-SPYgt0p5-hold-long-WB1` | window starts 30 min later (1100) | 47 / +0.044 / -0.323 / -10.520 | 38 / +0.112 / -0.283 / -7.000 | 851 / +0.123 / +0.018 / -11.080 | 682 / +0.211 / +0.060 / -9.070 | 0.7219 (0.5), 0.4774 (0.84) | **PASS** |
| `GEN-261027-03-NewLOD-DayPosle0p19-SMA20dlem0p59-LAM-SPYgt0p5-hold-long-WB2` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 47 / +0.044 / -0.323 / -10.520 | 11 / +0.270 / +0.113 / +0.900 | 851 / +0.123 / +0.018 / -11.080 | 429 / +0.128 / +0.071 / -6.480 | 0.2924 (0.05), -0.6 (-0.6) | **PASS** |

Educational only — not financial advice
