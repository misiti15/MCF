Educational only — not financial advice

# KQ-05 Dealer gamma — independent replication (run 2026-12-30-KQ)

Written from scratch in `code/replicate.py` from `data/oi.csv.gz`, `data/facts.csv` and `data/spy_1min.csv.gz`,
following PREREG.md only. Not read: any ANALYST_*.md, anything in `results/` written by others, `code/analyst_*.py`,
and `code/signal.py`. `data/signal.csv` was used only for the session-by-session comparison and for the `valid` /
`block` flags. Every test below runs on MY rebuilt signal. All numbers here are **measurements** (no trade row was
replicated: the task was the one primary test per block). Configurations run in this replication: 3 (A1, B1, C1),
each on DEV and HOLDOUT, one script run, no re-runs with changed settings. Full output: `results/replication.json`.

## 1. Numbers first

| item | DEV | HOLDOUT |
|---|---|---|
| Signal (NGR) vs `signal.csv`: max abs difference | 0.0000005 (352 sessions) | 0.0000005 (247 sessions) |
| Signal correlation / sign flips | 1.000000 / 0 | 1.000000 / 0 |
| **A1** b3 (ROD_pc x ngr_z), Newey-West t, p | −0.0504, t **−3.08**, p 0.0021 | −0.0117, t **−0.83**, p 0.41 |
| **B1** b (ngr_z), Newey-West t, p | +0.0090, t **+0.23**, p 0.82 | −0.0174, t **−0.39**, p 0.70 |
| **C1** lift, Clark-West t (one-sided p) | +2.72%, t **2.41** (0.008) | +2.42%, t **1.89** (0.029) |

Read against the registered bars (my numbers only; the integration step decides):
- A1: HOLDOUT |t| 0.83, far below 2.39 and below 1.96. Same sign as DEV, not significant.
- B1: nothing on either block; the sign differs between DEV and HOLDOUT.
- C1: HOLDOUT Clark-West t 1.89, below both 2.39 and 1.96. Lift is positive on both blocks and the coefficient is
  negative on both (high NGR -> smaller range, the naive direction), but it does not reach the registered threshold.

## 2. Signal comparison (measurement, inputs only)

| set | sessions | max abs diff NGR | correlation | sign flips |
|---|---|---|---|---|
| valid, all | 599 | 4.98e-07 | 0.9999999999996 | 0 |
| valid, DEV | 352 | 4.98e-07 | 0.9999999999996 | 0 |
| valid, HOLDOUT | 247 | 4.98e-07 | 0.9999999999996 | 0 |
| half days (not tested) | 6 | 4.53e-07 | 0.999999999998 | 0 |

- The differences are the 6-digit rounding of `signal.csv`. Call gamma and put gamma match within 4.5e-06
  (relative); sigma used matches exactly; ngr_z within 5.6e-06.
- My DEV mean 0.105344, sd 0.296082 (sample sd, n−1), median +0.142, 71.3% above zero. HOLDOUT mean +0.0410,
  sd 0.2970, median +0.049, 56.7% above zero. All agree with PREREG section 1.
- Regimes with the cuts as printed in PREREG (0.03200 / 0.24411): DEV 117 / 118 / 117, HOLDOUT 114 / 69 / 64.
  One DEV session differs from `signal.csv`: 2025-09-22, NGR 0.032004, is "low" in the file (unrounded cut
  0.0320045) and "mid" with the printed cut. See ambiguity 1. It touches no primary test.
- Rank correlation of NGR with the morning move, 599 valid sessions: +0.73 with the raw prior close -> 09:50 return
  (matches PREREG), +0.76 with the control g_s actually used in the regressions.
- 4 further non-valid sessions get a number from my code that `signal.csv` leaves blank (the stale-OI days);
  they are not used anywhere.

## 3. Block A, test A1 (measurement)

LH = a + b1 ROD_pc + b2 ngr_z + b3 (ROD_pc x ngr_z) + b4 g_s + b5 (ROD_pc x g_s); returns in bp; Newey-West lag 5.

| | n | b3 | w/o best day | best-day share | Newey-West t | w/o top 2 days | p (two-sided) | bootstrap 95% |
|---|---|---|---|---|---|---|---|---|
| DEV | 352 | −0.0504 | −0.0326 | 35% | −3.08 | **+0.0074** | 0.0021 | −0.084 .. +0.037 |
| HOLDOUT | 247 | −0.0117 | +0.0009 | 107% | −0.83 | +0.0084 | 0.41 | −0.041 .. +0.030 |

- The DEV result is carried by two sessions: drop them and b3 changes sign. The session bootstrap interval on DEV
  includes zero although the Newey-West t is −3.08: the two do not agree, which is what a one- or two-day result
  looks like.
- Other coefficients (DEV / HOLDOUT): a 0.32 / 1.35; b1 −0.0385 / −0.0258; b2 5.07 / 2.51; b4 −3.41 / −2.52;
  b5 +0.0547 / +0.0009.

Descriptive table, sign(ROD_pc) x LH in bp, by NGR tercile (measurement, before any cost; not a configuration):

| block | tercile | n | avg bp | w/o best day | best-day share | day t | w/o top 2 days |
|---|---|---|---|---|---|---|---|
| DEV | low | 117 | −6.61 | −7.51 | n/a | −2.29 | −8.04 |
| DEV | mid | 118 | −2.77 | −3.26 | n/a | −1.69 | −3.55 |
| DEV | high | 117 | −0.42 | −0.91 | n/a | −0.23 | −1.32 |
| HOLDOUT | low | 114 | −3.41 | −4.12 | n/a | −1.73 | −4.63 |
| HOLDOUT | mid | 69 | −1.09 | −1.85 | n/a | −0.51 | −2.59 |
| HOLDOUT | high | 64 | −3.14 | −3.74 | n/a | −1.86 | −4.10 |

Every cell is negative: the last half hour went against the rest-of-day move in every tercile on both blocks
(reversal, not momentum), most strongly in the low tercile on DEV. That is the opposite of what the naive mechanism
predicts for low NGR as a level, and the same direction as MCF's earlier price-proxy failure.

## 4. Block B, test B1 (measurement)

agree12 = a + b ngr_z + c g_s (linear probability); Newey-West lag 5. No session had m12 or a12 exactly zero.

| | n | base rate agree12 | b | w/o best day | best-day share | Newey-West t | w/o top 2 days | p | bootstrap 95% |
|---|---|---|---|---|---|---|---|---|---|
| DEV | 352 | 50.9% | +0.0090 | −0.0018 | 120% | +0.23 | −0.0111 | 0.82 | −0.076 .. +0.103 |
| HOLDOUT | 247 | 46.2% | −0.0174 | −0.0052 | 70% | −0.39 | +0.0076 | 0.70 | −0.117 .. +0.084 |

- c (g_s): −0.021 DEV, −0.071 HOLDOUT.
- Agreement rate by tercile (low / mid / high): DEV 49.6% / 50.8% / 52.1%; HOLDOUT 48.2% / 44.9% / 43.8%.

Descriptive table, sign(m12) x a12 in bp, by NGR tercile (measurement, before any cost; not a configuration):

| block | tercile | n | avg bp | w/o best day | best-day share | day t | w/o top 2 days |
|---|---|---|---|---|---|---|---|
| DEV | low | 117 | −6.63 | −8.11 | n/a | −0.72 | −9.19 |
| DEV | mid | 118 | −0.06 | −3.58 | n/a | −0.01 | −4.29 |
| DEV | high | 117 | +1.45 | −0.02 | 101% | +0.35 | −1.28 |
| HOLDOUT | low | 114 | +1.62 | −0.25 | 115% | +0.31 | −2.08 |
| HOLDOUT | mid | 69 | +0.34 | −1.75 | 613% | +0.07 | −3.16 |
| HOLDOUT | high | 64 | −3.29 | −4.72 | n/a | −0.97 | −5.48 |

No cell has a day t beyond 1, and every positive cell turns negative without its best day.

## 5. Block C, test C1 (measurement)

Target ln[(high − low over 09:50..15:59) / O0950]; baseline = constant, ln(09:30-09:50 range / px_0950),
ln(sigma_used), g_s, |g_s|; expanding refit over all valid sessions by date, first forecast after 120 sessions.

| | forecasts | SSE baseline | SSE with NGR | lift | lift w/o best day | lift w/o top 2 days | Clark-West t (NW 5) | one-sided p | bootstrap 95% of lift |
|---|---|---|---|---|---|---|---|---|---|
| DEV | 232 | 45.578 | 44.341 | +2.72% | +2.30% | +1.89% | 2.41 | 0.008 | −0.4% .. +5.8% |
| HOLDOUT | 247 | 45.081 | 43.989 | +2.42% | +1.45% | +1.01% | 1.89 | 0.029 | −1.5% .. +6.4% |

- Coefficient of ngr_z in one fit per block: DEV −0.107 (Newey-West t −2.05, 352 sessions); HOLDOUT −0.144
  (t −2.69, 247 sessions). Same sign on both, the naive direction.
- Without the Clark-West adjustment (plain t of the per-session squared-error difference) the lift is weaker:
  t 1.69 on DEV, 1.17 on HOLDOUT. Both bootstrap intervals include zero.
- "w/o best day" for a lift is my own reading (drop the forecast session with the largest squared-error gain,
  then the two largest); the prereg defines it only for trades and coefficients.
- This is the one place where something is left to work with: a small, same-signed, positive lift on both blocks
  that does not depend on one or two days. It is a day-size reading, not a direction signal, and it is below the
  registered threshold.

## 6. Things in the prereg I found ambiguous while implementing

1. **Tercile cuts are printed to 5 decimals** (0.03200 / 0.24411) but the frozen values in `signal_cuts.json` are
   0.0320045 / 0.2441057. One DEV session (2025-09-22, NGR 0.032004) changes tercile depending on which is used
   (PREREG counts 118 / 117 / 117; the printed cut gives 117 / 118 / 117). Affects tercile tables and regime trades
   by one session, no primary test.
2. **Units of the regressions.** Not stated whether returns enter in bp or as raw logs. I used bp. The t-values do
   not depend on it, the coefficients do (b3 scales by 1/10,000 the other way).
3. **Newey-West details.** Lag 5 Bartlett is given; a small-sample factor n/(n−k) is not. I used none. With it the
   A1 t is −3.06 (DEV) / −0.81 (HOLDOUT), B1 +0.23 / −0.38. Also not stated: the lag runs across the locked-block
   gap on DEV (2024-10-31 -> 2025-04-01 treated as neighbours) and across the DEV -> HOLDOUT boundary in nothing
   (blocks fitted separately). I kept sessions in date order and ignored the gap.
4. **"Drop the session that moves the coefficient most toward zero."** I took the session whose removal gives the
   smallest signed coefficient in the original direction (so it may cross zero), then repeated on the reduced set
   (greedy, not the best pair). Leave-one-out re-fits use ordinary least squares.
5. **Bootstrap.** "10,000 resamples, seed 20261230, percentile" does not name the generator or what is resampled
   for C1. I used numpy `default_rng`, resampled sessions (rows) for A1 / B1 and the forecast-session errors for C1
   (no refit of the walk-forward). Interval ends will differ slightly from another implementation.
6. **C1 "all earlier valid sessions".** I took valid = the 599 sessions, so HOLDOUT forecasts are fitted on all 352
   DEV sessions plus earlier HOLDOUT sessions. The "first forecast after 120 sessions" count starts from the first
   valid session (2024-03-01), which gives exactly 232 DEV forecasts.
7. **Clark-West statistic.** I used f = e0² − (e1² − (f0 − f1)²), t = mean(f) / Newey-West (lag 5) standard error
   of the mean, no small-sample factor, normal p.
8. **C1 range numerator.** "Highest high − lowest low over the bars 09:50..15:59" taken on raw bar highs / lows
   including the 09:50 bar itself (370 bars on every valid session).
9. **Morning-move wording.** Section 1 quotes the +0.73 rank correlation for the raw prior close -> 09:50 return;
   against the control g_s that the tests use it is +0.76.
10. **Half-day T.** "T to 13:00" is not given as a formula; (190/390)/252 reproduces the file. Not used in any test.
11. **Sample sd.** `ngr_z` scaling uses the n−1 standard deviation (0.296082); the population value would be
    0.295661. Not stated; the n−1 value reproduces the file.

## 7. Files

- `code/replicate.py` — the whole replication, one run
- `results/replication.json` — every number above, unrounded
- `REPLICATION.md` — this file
