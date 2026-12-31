Educational only — not financial advice

# KQ-05 Block A — HOLDOUT results (analyst A), scored once

HOLDOUT block (2026-01-02..2026-12-29, valid sessions), scored ONCE in a single script run after results/A_dev.md was written. Cut points and z-scaling frozen from the DEV signal (PREREG.md section 4). 11 configurations (A1-A7, A9-A12); A8a / A8b are DEV-only by registration.

## Numbers first

- Sessions: **247** (2026-01-02 .. 2026-12-29); NGR regimes low / mid / high = 114 / 69 / 64.
- A1 (primary) interaction b3 = **-0.0117**, Newey-West t **-0.83**, p 0.409, bootstrap 95% CI -0.0408 .. +0.0298 (measurement).
- Last half hour (LH): mean +0.01 bp, sd 18.6 bp; ROD_pc sd 100 bp; ROD_50 sd 70 bp; median 1R (stop distance) 21.6 bp; days with a zero signal return (no trade): 0.
- Rank correlation of ngr_z with ROD_pc +0.58, with the morning move g_s +0.79 (measurement).

## Regressions (source: measurement; outcome LH in bp; coefficient shown = the tested one)

Tested coefficient: A1, A2, A3, A6, A7, A8 = the ROD x signal interaction (bp of LH per bp of ROD per 1 sd of the signal); A4, A5 = the plain slope of LH on ROD. 'w/o best day' / 'w/o top 2 days' = coefficient after dropping the one / two sessions whose removal moves it most toward zero (second one chosen after the first is out); best-day share = 1 − (coefficient w/o best day / coefficient).

| # | test | n | coefficient | NW t (lag 5) | p | bootstrap 95% CI | coef w/o best day | best-day share | coef w/o top 2 days | R-sq |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | PRIMARY: LH on ROD_pc x ngr_z, morning-move controls | 247 | -0.0117 | -0.83 | 0.409 | -0.0408 .. +0.0298 | +0.0009 | 107% | +0.0084 | 2.5% |
| A2 | secondary: same with ROD_50 | 247 | -0.0182 | -1.02 | 0.308 | -0.0576 .. +0.0601 | +0.0034 | 119% | +0.0182 | 2.8% |
| A3 | reference: A1 without the two g_s terms | 247 | -0.0117 | -1.06 | 0.290 | -0.0330 .. +0.0139 | -0.0054 | 54% | +0.0024 | 2.2% |
| A4 | reference: plain slope of LH on rod_pc, no gamma | 247 | -0.0198 | -1.78 | 0.075 | -0.0506 .. +0.0075 | -0.0144 | 27% | -0.0096 | 1.1% |
| A5 | reference: plain slope of LH on rod_50, no gamma | 247 | -0.0102 | -0.52 | 0.605 | -0.0648 .. +0.0305 | +0.0031 | 130% | +0.0078 | 0.1% |
| A6 | secondary: A1 form with ALT1 (prior-close NGR) | 247 | -0.0035 | -0.32 | 0.748 | -0.0226 .. +0.0298 | +0.0079 | 326% | +0.0121 | 2.7% |
| A7 | secondary: A1 form with ALT2 (OI imbalance) | 247 | -0.0074 | -0.51 | 0.611 | -0.0371 .. +0.0385 | +0.0082 | 211% | +0.0142 | 2.0% |

All coefficients of each regression (coefficient [NW t]):

- A1: const +1.3474 [+1.07]; rod_pc -0.0258 [-1.22]; ngr_z +2.5091 [+1.30]; rod_pcxngr_z -0.0117 [-0.83]; g_s -2.5241 [-0.73]; rod_pcxg_s +0.0009 [+0.07]. Sessions dropped for the leave-out columns: 2026-11-20, 2026-03-31.
- A2: const +0.8275 [+0.70]; rod_50 -0.0258 [-1.09]; ngr_z +2.4575 [+1.29]; rod_50xngr_z -0.0182 [-1.02]; g_s -4.2436 [-1.51]; rod_50xg_s -0.0089 [-0.36]. Sessions dropped for the leave-out columns: 2026-11-20, 2026-03-31.
- A3: const +1.0188 [+0.76]; rod_pc -0.0323 [-2.25]; ngr_z +1.3208 [+1.14]; rod_pcxngr_z -0.0117 [-1.06]. Sessions dropped for the leave-out columns: 2026-11-05, 2026-11-20.
- A4: const +0.0462 [+0.04]; rod_pc -0.0198 [-1.78]. Sessions dropped for the leave-out columns: 2026-12-09, 2026-11-23.
- A5: const -0.0294 [-0.02]; rod_50 -0.0102 [-0.52]. Sessions dropped for the leave-out columns: 2026-12-09, 2026-06-09.
- A6: const +1.0232 [+0.85]; rod_pc -0.0223 [-1.12]; alt1_z +1.8614 [+1.42]; rod_pcxalt1_z -0.0035 [-0.32]; g_s +0.7165 [+0.35]; rod_pcxg_s -0.0104 [-0.96]. Sessions dropped for the leave-out columns: 2026-11-20, 2026-03-27.
- A7: const +1.1610 [+0.91]; rod_pc -0.0221 [-1.09]; alt2_z +1.6190 [+0.78]; rod_pcxalt2_z -0.0074 [-0.51]; g_s -1.6671 [-0.47]; rod_pcxg_s -0.0045 [-0.37]. Sessions dropped for the leave-out columns: 2026-11-20, 2026-03-31.

## Trades (source: 2-year backtest (engine: this run's 1-minute bar script, LR8 costs))

Decision 15:30 on sign(ROD_pc), entry = open of the 15:30 bar, exit = open of the 15:59 bar, stop 1R live from the entry bar (bars 15:30..15:58), 1R = entry x sigma_used / sqrt(252) x sqrt(29/390). The six figures are on after-cost R, one row per session. Test: A9 = its own day t; A10-A12 = Welch t of the regime days minus the same-direction trade on all other valid days.

| # | trade | n | avg R after LR8 | bootstrap 95% CI | avg R w/o best day | best-day share | day t | avg R w/o top 2 days | win rate | bp before cost | LR8 cost bp | stopped | test t (p) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A9 | reference trade: momentum 15:30 -> 15:59, all valid days | 247 | -0.183 | -0.268 .. -0.093 | -0.202 | n/a | -4.14 | -0.210 | 35% | -1.47 | 2.55 | 13% | -4.14 (0.000) (own day t) |
| A10 | secondary trade: momentum, low NGR | 114 | -0.168 | -0.300 .. -0.018 | -0.209 | n/a | -2.33 | -0.225 | 38% | -1.74 | 2.53 | 12% | +0.33 (0.745); diff +0.029R vs 133 other days at -0.197R |
| A11 | secondary trade: momentum, high NGR | 64 | -0.273 | -0.400 .. -0.147 | -0.291 | n/a | -4.27 | -0.308 | 28% | -3.97 | 2.49 | 11% | -1.44 (0.151); diff -0.122R vs 183 other days at -0.152R |
| A12 | secondary trade: fade, high NGR | 64 | -0.017 | -0.146 .. +0.112 | -0.036 | n/a | -0.25 | -0.054 | 52% | +2.19 | 2.35 | 6% | +0.72 (0.474); diff +0.063R vs 183 other days at -0.080R |

## Descriptive tables (measurement; not configurations): sign(ROD) x LH in bp, by signal tercile

| table | tercile | n | avg bp | bootstrap 95% CI | avg w/o best day | best-day share | day t | avg w/o top 2 days |
|---|---|---|---|---|---|---|---|---|
| A1/A3 sign(ROD_pc) x LH by NGR tercile | low | 114 | -3.41 | -7.27 .. +0.33 | -4.12 | n/a | -1.73 | -4.63 |
| A1/A3 sign(ROD_pc) x LH by NGR tercile | mid | 69 | -1.09 | -5.33 .. +3.10 | -1.85 | n/a | -0.51 | -2.59 |
| A1/A3 sign(ROD_pc) x LH by NGR tercile | high | 64 | -3.14 | -6.48 .. +0.12 | -3.74 | n/a | -1.86 | -4.10 |
| A1/A3 sign(ROD_pc) x LH by NGR tercile | all | 247 | -2.69 | -5.00 .. -0.42 | -3.01 | n/a | -2.30 | -3.25 |
| A2 sign(ROD_50) x LH by NGR tercile | low | 114 | -1.87 | -5.78 .. +1.81 | -2.57 | n/a | -0.94 | -3.07 |
| A2 sign(ROD_50) x LH by NGR tercile | mid | 69 | +1.00 | -3.15 .. +5.39 | +0.27 | 74% | +0.46 | -0.49 |
| A2 sign(ROD_50) x LH by NGR tercile | high | 64 | -2.77 | -6.15 .. +0.50 | -3.29 | n/a | -1.64 | -3.77 |
| A2 sign(ROD_50) x LH by NGR tercile | all | 247 | -1.30 | -3.62 .. +0.97 | -1.62 | n/a | -1.10 | -1.85 |
| A6 sign(ROD_pc) x LH by ALT1 tercile | low | 116 | -2.76 | -6.71 .. +1.12 | -3.45 | n/a | -1.39 | -3.96 |
| A6 sign(ROD_pc) x LH by ALT1 tercile | mid | 67 | -0.10 | -4.04 .. +3.90 | -0.87 | n/a | -0.05 | -1.38 |
| A6 sign(ROD_pc) x LH by ALT1 tercile | high | 64 | -5.28 | -8.59 .. -1.96 | -5.91 | n/a | -3.11 | -6.31 |
| A6 sign(ROD_pc) x LH by ALT1 tercile | all | 247 | -2.69 | -5.00 .. -0.42 | -3.01 | n/a | -2.30 | -3.25 |
| A7 sign(ROD_pc) x LH by ALT2 tercile | low | 112 | -4.06 | -8.12 .. -0.22 | -4.79 | n/a | -2.00 | -5.32 |
| A7 sign(ROD_pc) x LH by ALT2 tercile | mid | 76 | -0.69 | -3.88 .. +2.60 | -1.34 | n/a | -0.41 | -1.79 |
| A7 sign(ROD_pc) x LH by ALT2 tercile | high | 59 | -2.67 | -6.79 .. +1.49 | -3.59 | n/a | -1.25 | -4.26 |
| A7 sign(ROD_pc) x LH by ALT2 tercile | all | 247 | -2.69 | -5.00 .. -0.42 | -3.01 | n/a | -2.30 | -3.25 |

Bootstrap: 10,000 session resamples, seed 20261230, percentile. Newey-West lag 5; p-values from the normal distribution.
