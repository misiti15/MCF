Educational only — not financial advice

# KQ-05 Block B — HOLDOUT results (analyst B, run 2026-12-30-KQ)

HOLDOUT = 2026-01-02..2026-12-29, 247 valid sessions, scored ONCE in a single script run after `results/B_dev.md` was written. Cut points, scaling and the designated trade are frozen from DEV. Configurations: the same 10 (prereg # 14-23).

## Numbers first

- B1 PRIMARY (measurement): base rate 46%; coefficient **-1.7 points per 1 sd of NGR**, Newey-West t **-0.39**, p 0.700 (bar: p < 0.0167). DEV was +0.9 points, t +0.23; same sign: no.
- Designated trade B9 (2-year backtest, LR8 in): n 64, avg -0.082R, w/o best day -0.097R.
- Block B verdict by the prereg bars: **FAIL unless the 18-test Benjamini-Hochberg family (all blocks) keeps a Block B secondary: see 'secondaries'**.

Sessions: **247** (2026-01-02..2026-12-29); regimes low / mid / high = 114 / 69 / 64; sessions with m12 exactly zero: 0, a12 exactly zero: 0.

### Regression rows — HOLDOUT (measurement; coefficient on the gamma term; Newey-West lag 5)

Units: B1, B2, B5, B6 = change in the agreement rate (1.00 = 100 points) per 1 sd of the signal; B3 = change in the slope of a12 on m12 per 1 sd of NGR.

| # | id | kind | what | n | base rate | coefficient | day-clustered t (NW) | p | bootstrap 95% CI | w/o best day | best-day share | w/o top 2 days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 14 | B1 | PRIMARY | agree12 on ngr_z (+ g_s) | 247 | 46% | -0.0174 | -0.39 | 0.700 | -0.1168 .. +0.0843 | -0.0052 | 70% | +0.0076 |
| 15 | B2 | secondary | agree13 on ngr_z (+ g_s) | 246 | 54% | +0.0021 | +0.04 | 0.968 | -0.0924 .. +0.1081 | -0.0076 | 460% | -0.0157 |
| 16 | B3 | secondary | a12 on m12 x ngr_z (controls) | 247 | - | -0.2197 | -2.19 | 0.029 | -0.4398 .. +0.2105 | -0.0166 | 92% | +0.0363 |
| 18 | B5 | secondary | agree12 on alt1_z (+ g_s) | 247 | 46% | -0.0169 | -0.54 | 0.590 | -0.0793 .. +0.0493 | -0.0088 | 48% | -0.0006 |
| 19 | B6 | secondary | agree12 on alt2_z (+ g_s) | 247 | 46% | +0.0042 | +0.09 | 0.925 | -0.0966 .. +0.1067 | -0.0043 | 202% | -0.0128 |

### B4 (# 17, reference, no control) — HOLDOUT (measurement)

Base rate of agree12: **46%** of 247 sessions. Low minus high tercile: **+4.5 points**, two-proportion z +0.58, p 0.564, bootstrap 95% CI -11.2 .. +19.7 points.

Descriptive table (not a configuration): sign(m12) x a12 in bp, one row per session.

| NGR tercile | n | agreement rate | avg bp | w/o best day | best-day share | day-clustered t | w/o top 2 days | bootstrap 95% CI |
|---|---|---|---|---|---|---|---|---|
| low | 114 | 48% | +1.62 | -0.25 | 115% | +0.31 | -2.08 | -8.16 .. +12.14 |
| mid | 69 | 45% | +0.34 | -1.75 | 613% | +0.07 | -3.16 | -8.87 .. +9.83 |
| high | 64 | 44% | -3.29 | -4.72 | n/a | -0.97 | -5.48 | -9.94 .. +3.22 |
| all | 247 | 46% | -0.01 | -0.88 | n/a | -0.00 | -1.72 | -5.55 .. +5.84 |

### Trade rows — HOLDOUT (2-year backtest; engine: this run's bar script `code/analyst_B.py`; LR8 costs in)

Decision 12:00 on sign(m12); entry open of the 12:00 bar; exit open of the 15:55 bar; stop 1R = one-sigma move over 235 minutes; one trade per session. The six figures are on after-cost R.

| # | id | kind | what | n | avg R after LR8 | w/o best day | best-day share | day-clustered t | w/o top 2 days | bootstrap 95% CI | win rate | bp before costs | cost bp | stopped | total R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 | B7 | reference | momentum, all days | 247 | -0.067 | -0.076 | n/a | -1.65 | -0.084 | -0.147 .. +0.015 | 43% | -0.16 | 2.53 | 13% | -16.5 |
| 21 | B8 | secondary | momentum, low NGR | 114 | -0.061 | -0.081 | n/a | -0.86 | -0.098 | -0.197 .. +0.079 | 42% | +0.71 | 2.66 | 17% | -6.9 |
| 22 | B9 | secondary | momentum, high NGR | 64 | -0.082 | -0.097 | n/a | -1.64 | -0.112 | -0.179 .. +0.013 | 42% | -2.72 | 2.26 | 3% | -5.3 |
| 23 | B10 | secondary | fade, high NGR | 64 | -0.022 | -0.039 | n/a | -0.44 | -0.049 | -0.123 .. +0.074 | 50% | +0.69 | 2.26 | 3% | -1.4 |

Registered test statistic of the regime trades (regime days minus the same-direction trade on all other valid days, Welch t):

| id | regime avg R | other days n | other days avg R | difference | Welch t | p | bootstrap 95% CI of the difference |
|---|---|---|---|---|---|---|---|
| B8 | -0.061 | 133 | -0.072 | +0.011 | +0.14 | 0.892 | -0.152 .. +0.179 |
| B9 | -0.082 | 183 | -0.062 | -0.021 | -0.29 | 0.776 | -0.163 .. +0.118 |
| B10 | -0.022 | 183 | -0.022 | -0.000 | -0.00 | 0.996 | -0.141 .. +0.144 |
| B7 (reference: mean vs 0) | -0.067 | - | - | - | -1.65 | 0.099 | - |

Median stop distance 61.5 bp; avg R before costs of B7 -0.026.

## Secondaries for the Benjamini-Hochberg family (18 tests over all blocks, q = 0.10)

| id | HOLDOUT p | same sign as DEV | own avg R and w/o best day > 0 (trades) | can survive (p <= 0.10) | survives whatever the other blocks show (p <= 0.0056) |
|---|---|---|---|---|---|
| B2 | 0.9684 | yes | - | no | no |
| B3 | 0.0288 | yes | - | yes | no |
| B5 | 0.5902 | no | - | no | no |
| B6 | 0.9253 | yes | - | no | no |
| B8 | 0.8919 | yes | no | no | no |
| B9 | 0.7756 | no | no | no | no |
| B10 | 0.9961 | yes | no | no | no |

## Family check added by hand after the run (no re-scoring)

B3 (p 0.0288) is the only Block B secondary under 0.10. With the other blocks' HOLDOUT p-values as they stood in
`results/A_holdout.json` and `results/C_holdout.json` at 04:08 UTC (C4 0.027, C5 0.032, C7 0.089, the rest
above 0.15) it ranks 2nd of 18 and needs p <= 0.0111: it does not survive Benjamini-Hochberg at q = 0.10.
92% of the B3 coefficient comes from one session (2026-11-20) and its bootstrap interval includes zero.
**Block B verdict: FAIL.** To be redone by the orchestrator if blocks A or C change.
