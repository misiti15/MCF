Educational only — not financial advice

# KQ-05 Block B — DEV results (analyst B, run 2026-12-30-KQ)

DEV block only (2024-03-01..2024-10-31 and 2025-03-03..2025-12-31). The HOLDOUT bars were dropped at load; no HOLDOUT outcome exists at the time this file is written. Configurations run: 10 (prereg # 14-23), no others.

## Numbers first

- B1 PRIMARY (measurement): base rate of agree12 **51%**; coefficient on ngr_z **+0.9 points per 1 sd**, Newey-West t **+0.23**, p 0.820.
- Sign of the DEV b: positive -> designated trade for the PASS bar = **B9** (frozen).
- B7 base-rate trade (2-year backtest, LR8 in): n 352, avg **-0.026R**, day t -0.73.

Sessions: **352** (2024-03-01..2025-12-31); regimes low / mid / high = 118 / 117 / 117; sessions with m12 exactly zero: 0, a12 exactly zero: 0.

### Regression rows — DEV (measurement; coefficient on the gamma term; Newey-West lag 5)

Units: B1, B2, B5, B6 = change in the agreement rate (1.00 = 100 points) per 1 sd of the signal; B3 = change in the slope of a12 on m12 per 1 sd of NGR.

| # | id | kind | what | n | base rate | coefficient | day-clustered t (NW) | p | bootstrap 95% CI | w/o best day | best-day share | w/o top 2 days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 14 | B1 | PRIMARY | agree12 on ngr_z (+ g_s) | 352 | 51% | +0.0090 | +0.23 | 0.820 | -0.0760 .. +0.1032 | -0.0018 | 120% | -0.0110 |
| 15 | B2 | secondary | agree13 on ngr_z (+ g_s) | 350 | 53% | +0.0306 | +0.68 | 0.498 | -0.0557 .. +0.1195 | +0.0220 | 28% | +0.0122 |
| 16 | B3 | secondary | a12 on m12 x ngr_z (controls) | 352 | - | -0.0623 | -0.54 | 0.592 | -0.4022 .. +0.6257 | +0.0419 | 167% | +0.1704 |
| 18 | B5 | secondary | agree12 on alt1_z (+ g_s) | 352 | 51% | +0.0121 | +0.51 | 0.611 | -0.0393 .. +0.0704 | +0.0064 | 47% | +0.0014 |
| 19 | B6 | secondary | agree12 on alt2_z (+ g_s) | 352 | 51% | +0.0203 | +0.48 | 0.629 | -0.0641 .. +0.1140 | +0.0109 | 46% | +0.0028 |

### B4 (# 17, reference, no control) — DEV (measurement)

Base rate of agree12: **51%** of 352 sessions. Low minus high tercile: **-2.1 points**, two-proportion z -0.33, p 0.743, bootstrap 95% CI -14.8 .. +10.7 points.

Descriptive table (not a configuration): sign(m12) x a12 in bp, one row per session.

| NGR tercile | n | agreement rate | avg bp | w/o best day | best-day share | day-clustered t | w/o top 2 days | bootstrap 95% CI |
|---|---|---|---|---|---|---|---|---|
| low | 118 | 50% | -6.26 | -7.72 | n/a | -0.69 | -8.79 | -26.57 .. +8.57 |
| mid | 117 | 50% | -0.38 | -3.93 | n/a | -0.07 | -4.65 | -9.54 .. +10.24 |
| high | 117 | 52% | +1.45 | -0.02 | 101% | +0.35 | -1.28 | -6.55 .. +9.38 |
| all | 352 | 51% | -1.74 | -2.92 | n/a | -0.47 | -3.42 | -9.59 .. +4.81 |

### Trade rows — DEV (2-year backtest; engine: this run's bar script `code/analyst_B.py`; LR8 costs in)

Decision 12:00 on sign(m12); entry open of the 12:00 bar; exit open of the 15:55 bar; stop 1R = one-sigma move over 235 minutes; one trade per session. The six figures are on after-cost R.

| # | id | kind | what | n | avg R after LR8 | w/o best day | best-day share | day-clustered t | w/o top 2 days | bootstrap 95% CI | win rate | bp before costs | cost bp | stopped | total R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 | B7 | reference | momentum, all days | 352 | -0.026 | -0.035 | n/a | -0.73 | -0.043 | -0.097 .. +0.043 | 47% | +1.20 | 2.39 | 13% | -9.3 |
| 21 | B8 | secondary | momentum, low NGR | 118 | -0.011 | -0.024 | n/a | -0.18 | -0.037 | -0.130 .. +0.111 | 48% | +1.84 | 2.46 | 15% | -1.3 |
| 22 | B9 | secondary | momentum, high NGR | 117 | -0.006 | -0.032 | n/a | -0.08 | -0.055 | -0.138 .. +0.132 | 48% | +1.77 | 2.39 | 13% | -0.6 |
| 23 | B10 | secondary | fade, high NGR | 117 | -0.056 | -0.091 | n/a | -0.82 | -0.103 | -0.183 .. +0.081 | 42% | -0.69 | 2.44 | 15% | -6.5 |

Registered test statistic of the regime trades (regime days minus the same-direction trade on all other valid days, Welch t):

| id | regime avg R | other days n | other days avg R | difference | Welch t | p | bootstrap 95% CI of the difference |
|---|---|---|---|---|---|---|---|
| B8 | -0.011 | 234 | -0.034 | +0.023 | +0.30 | 0.761 | -0.127 .. +0.169 |
| B9 | -0.006 | 235 | -0.037 | +0.031 | +0.38 | 0.701 | -0.124 .. +0.193 |
| B10 | -0.056 | 235 | -0.010 | -0.046 | -0.53 | 0.593 | -0.210 .. +0.122 |
| B7 (reference: mean vs 0) | -0.026 | - | - | - | -0.73 | 0.466 | - |

Median stop distance 58.4 bp; avg R before costs of B7 +0.015.

## Notes

- 'w/o best day' for a regression row = the coefficient after dropping the one session whose removal moves it most toward zero; 'w/o top 2 days' drops a second session chosen the same way from the remaining sample (greedy, one after the other).
- Newey-West rows are in date order; sessions dropped for a zero return and the gap over the locked block are treated as adjacent.
- Costs: `mcf.costs.lot_costs` with `costs.live_model` of /home/user/MCF/config/default.yaml, the exact call of prereg section 5.
- Nothing here proposes a live switch or gate (rule 26).
