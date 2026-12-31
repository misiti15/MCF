Educational only — not financial advice

# KQ-05 Block A — DEV results (analyst A)

DEV block only (2024-03-01..2024-10-31 and 2025-03-03..2025-12-31, valid sessions). 13 Block A configurations run (A1-A7, A8a, A8b, A9-A12), exactly as registered in PREREG.md. The HOLDOUT had not been scored when this file was written.

## Numbers first

- Sessions: **352** (2024-03-01 .. 2025-12-31); NGR regimes low / mid / high = 118 / 117 / 117.
- A1 (primary) interaction b3 = **-0.0504**, Newey-West t **-3.08**, p 0.002, bootstrap 95% CI -0.0837 .. +0.0366 (measurement).
- Last half hour (LH): mean +0.09 bp, sd 24.0 bp; ROD_pc sd 103 bp; ROD_50 sd 82 bp; median 1R (stop distance) 20.5 bp; days with a zero signal return (no trade): 0.
- Rank correlation of ngr_z with ROD_pc +0.34, with the morning move g_s +0.75 (measurement).

## Regressions (source: measurement; outcome LH in bp; coefficient shown = the tested one)

Tested coefficient: A1, A2, A3, A6, A7, A8 = the ROD x signal interaction (bp of LH per bp of ROD per 1 sd of the signal); A4, A5 = the plain slope of LH on ROD. 'w/o best day' / 'w/o top 2 days' = coefficient after dropping the one / two sessions whose removal moves it most toward zero (second one chosen after the first is out); best-day share = 1 − (coefficient w/o best day / coefficient).

| # | test | n | coefficient | NW t (lag 5) | p | bootstrap 95% CI | coef w/o best day | best-day share | coef w/o top 2 days | R-sq |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | PRIMARY: LH on ROD_pc x ngr_z, morning-move controls | 352 | -0.0504 | -3.08 | 0.002 | -0.0837 .. +0.0366 | -0.0326 | 35% | +0.0074 | 4.9% |
| A2 | secondary: same with ROD_50 | 352 | -0.0736 | -2.96 | 0.003 | -0.1272 .. +0.0190 | -0.0604 | 18% | -0.0381 | 5.6% |
| A3 | reference: A1 without the two g_s terms | 352 | -0.0172 | -1.07 | 0.284 | -0.0425 .. +0.0263 | -0.0020 | 88% | +0.0087 | 2.3% |
| A4 | reference: plain slope of LH on rod_pc, no gamma | 352 | -0.0087 | -0.32 | 0.749 | -0.0660 .. +0.0327 | -0.0002 | 98% | +0.0062 | 0.1% |
| A5 | reference: plain slope of LH on rod_50, no gamma | 352 | +0.0032 | +0.09 | 0.929 | -0.0731 .. +0.0477 | -0.0210 | 754% | -0.0346 | 0.0% |
| A6 | secondary: A1 form with ALT1 (prior-close NGR) | 352 | -0.0299 | -3.71 | 0.000 | -0.0516 .. +0.0276 | -0.0165 | 45% | +0.0101 | 5.0% |
| A7 | secondary: A1 form with ALT2 (OI imbalance) | 352 | -0.0481 | -2.15 | 0.032 | -0.0837 .. +0.0457 | -0.0272 | 43% | +0.0157 | 3.9% |
| A8a | reference, DEV only: A1 on 'same day' stamp sessions | 136 | -0.0113 | -0.37 | 0.711 | -0.0768 .. +0.0953 | +0.0086 | 177% | +0.0261 | 6.9% |
| A8b | reference, DEV only: A1 on 'D-1' stamp sessions | 216 | -0.0597 | -3.79 | 0.000 | -0.1024 .. +0.0847 | -0.0360 | 40% | +0.0239 | 6.7% |

All coefficients of each regression (coefficient [NW t]):

- A1: const +0.3177 [+0.21]; rod_pc -0.0385 [-1.68]; ngr_z +5.0669 [+2.47]; rod_pcxngr_z -0.0504 [-3.08]; g_s -3.4153 [-0.96]; rod_pcxg_s +0.0547 [+3.66]. Sessions dropped for the leave-out columns: 2025-04-04, 2025-04-09.
- A2: const -0.0773 [-0.06]; rod_50 -0.0421 [-1.47]; ngr_z +5.0145 [+2.32]; rod_50xngr_z -0.0736 [-2.96]; g_s -5.1507 [-1.80]; rod_50xg_s +0.0730 [+2.10]. Sessions dropped for the leave-out columns: 2025-04-07, 2025-04-09.
- A3: const +0.9334 [+0.62]; rod_pc -0.0302 [-1.44]; ngr_z +2.2010 [+1.20]; rod_pcxngr_z -0.0172 [-1.07]. Sessions dropped for the leave-out columns: 2025-04-04, 2025-04-09.
- A4: const +0.1501 [+0.11]; rod_pc -0.0087 [-0.32]. Sessions dropped for the leave-out columns: 2025-04-16, 2025-04-10.
- A5: const +0.0805 [+0.06]; rod_50 +0.0032 [+0.09]. Sessions dropped for the leave-out columns: 2025-04-09, 2025-04-07.
- A6: const -0.3322 [-0.21]; rod_pc -0.0324 [-1.38]; alt1_z +2.4564 [+1.82]; rod_pcxalt1_z -0.0299 [-3.71]; g_s +2.4009 [+0.84]; rod_pcxg_s -0.0023 [-0.11]. Sessions dropped for the leave-out columns: 2025-04-04, 2025-04-09.
- A7: const +0.5786 [+0.38]; rod_pc -0.0371 [-1.63]; alt2_z +4.7323 [+2.23]; rod_pcxalt2_z -0.0481 [-2.15]; g_s -3.0718 [-0.79]; rod_pcxg_s +0.0457 [+2.26]. Sessions dropped for the leave-out columns: 2025-04-09, 2025-04-04.
- A8a: const +0.5512 [+0.24]; rod_pc -0.0527 [-1.83]; ngr_z +7.3307 [+2.83]; rod_pcxngr_z -0.0113 [-0.37]; g_s -4.0963 [-0.96]; rod_pcxg_s +0.0301 [+0.85]. Sessions dropped for the leave-out columns: 2024-03-05, 2024-08-08.
- A8b: const +0.6783 [+0.35]; rod_pc -0.0381 [-1.29]; ngr_z +1.9210 [+0.69]; rod_pcxngr_z -0.0597 [-3.79]; g_s +0.2504 [+0.05]; rod_pcxg_s +0.0571 [+3.77]. Sessions dropped for the leave-out columns: 2025-04-04, 2025-04-09.

## Trades (source: 2-year backtest (engine: this run's 1-minute bar script, LR8 costs))

Decision 15:30 on sign(ROD_pc), entry = open of the 15:30 bar, exit = open of the 15:59 bar, stop 1R live from the entry bar (bars 15:30..15:58), 1R = entry x sigma_used / sqrt(252) x sqrt(29/390). The six figures are on after-cost R, one row per session. Test: A9 = its own day t; A10-A12 = Welch t of the regime days minus the same-direction trade on all other valid days.

| # | trade | n | avg R after LR8 | bootstrap 95% CI | avg R w/o best day | best-day share | day t | avg R w/o top 2 days | win rate | bp before cost | LR8 cost bp | stopped | test t (p) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A9 | reference trade: momentum 15:30 -> 15:59, all valid days | 352 | -0.186 | -0.271 .. -0.098 | -0.195 | n/a | -4.24 | -0.203 | 43% | -1.95 | 2.72 | 24% | -4.24 (0.000) (own day t) |
| A10 | secondary trade: momentum, low NGR | 118 | -0.268 | -0.417 .. -0.118 | -0.284 | n/a | -3.44 | -0.301 | 40% | -4.85 | 2.92 | 31% | -1.30 (0.193); diff -0.122R vs 234 other days at -0.145R |
| A11 | secondary trade: momentum, high NGR | 117 | -0.111 | -0.276 .. +0.057 | -0.137 | n/a | -1.32 | -0.160 | 46% | +0.61 | 2.67 | 22% | +1.14 (0.255); diff +0.112R vs 235 other days at -0.223R |
| A12 | secondary trade: fade, high NGR | 117 | -0.098 | -0.258 .. +0.070 | -0.136 | n/a | -1.18 | -0.157 | 43% | +0.62 | 2.57 | 19% | -0.78 (0.438); diff -0.081R vs 235 other days at -0.017R |

## Descriptive tables (measurement; not configurations): sign(ROD) x LH in bp, by signal tercile

| table | tercile | n | avg bp | bootstrap 95% CI | avg w/o best day | best-day share | day t | avg w/o top 2 days |
|---|---|---|---|---|---|---|---|---|
| A1/A3 sign(ROD_pc) x LH by NGR tercile | low | 118 | -6.60 | -12.20 .. -1.10 | -7.50 | n/a | -2.30 | -8.02 |
| A1/A3 sign(ROD_pc) x LH by NGR tercile | mid | 117 | -2.74 | -6.02 .. +0.51 | -3.23 | n/a | -1.66 | -3.53 |
| A1/A3 sign(ROD_pc) x LH by NGR tercile | high | 117 | -0.42 | -4.07 .. +3.17 | -0.91 | n/a | -0.23 | -1.32 |
| A1/A3 sign(ROD_pc) x LH by NGR tercile | all | 352 | -3.26 | -5.76 .. -0.78 | -3.55 | n/a | -2.57 | -3.73 |
| A2 sign(ROD_50) x LH by NGR tercile | low | 118 | -4.55 | -10.29 .. +0.94 | -5.44 | n/a | -1.57 | -6.20 |
| A2 sign(ROD_50) x LH by NGR tercile | mid | 117 | -1.55 | -4.83 .. +1.68 | -2.03 | n/a | -0.93 | -2.32 |
| A2 sign(ROD_50) x LH by NGR tercile | high | 117 | -3.27 | -6.92 .. +0.23 | -3.78 | n/a | -1.80 | -4.22 |
| A2 sign(ROD_50) x LH by NGR tercile | all | 352 | -3.13 | -5.68 .. -0.66 | -3.42 | n/a | -2.47 | -3.67 |
| A6 sign(ROD_pc) x LH by ALT1 tercile | low | 118 | -6.60 | -12.20 .. -1.17 | -7.50 | n/a | -2.33 | -8.05 |
| A6 sign(ROD_pc) x LH by ALT1 tercile | mid | 117 | -1.73 | -5.42 .. +1.79 | -2.11 | n/a | -0.92 | -2.48 |
| A6 sign(ROD_pc) x LH by ALT1 tercile | high | 117 | -1.44 | -4.71 .. +1.76 | -1.92 | n/a | -0.86 | -2.32 |
| A6 sign(ROD_pc) x LH by ALT1 tercile | all | 352 | -3.26 | -5.76 .. -0.78 | -3.55 | n/a | -2.57 | -3.73 |
| A7 sign(ROD_pc) x LH by ALT2 tercile | low | 118 | -4.55 | -10.17 .. +0.79 | -5.43 | n/a | -1.63 | -5.93 |
| A7 sign(ROD_pc) x LH by ALT2 tercile | mid | 117 | -4.31 | -7.96 .. -0.99 | -4.82 | n/a | -2.40 | -5.26 |
| A7 sign(ROD_pc) x LH by ALT2 tercile | high | 117 | -0.92 | -4.52 .. +2.63 | -1.41 | n/a | -0.50 | -1.81 |
| A7 sign(ROD_pc) x LH by ALT2 tercile | all | 352 | -3.26 | -5.76 .. -0.78 | -3.55 | n/a | -2.57 | -3.73 |

Bootstrap: 10,000 session resamples, seed 20261230, percentile. Newey-West lag 5; p-values from the normal distribution.
