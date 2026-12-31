Educational only — not financial advice

# KQ-05 dealer gamma — Analyst B report: afternoon continue or reverse (Block B), run 2026-12-30-KQ

Block B exactly as frozen in `PREREG.md` (sections 5-8 and 12). Signal `data/signal.csv` used as given. DEV first
(`results/B_dev.md`), then the HOLDOUT once (`results/B_holdout.md`). This is a **measurement**; nothing here
proposes a live switch, gate or day-type rule (rule 26: ask-first).

## Numbers first

| item | DEV (352 sessions) | HOLDOUT (247 sessions, scored once) |
|---|---|---|
| Base rate: 12:00-15:55 move agrees with the 09:50-12:00 move (measurement) | 51% | 46% |
| **B1 PRIMARY**: change in that rate per 1 sd of NGR, morning move controlled (measurement) | +0.9 points, t +0.23, p 0.82 | **−1.7 points, t −0.39, p 0.70** (bar p < 0.0167) |
| Same sign on both blocks | | **no** |
| Designated trade B9 (momentum on high-NGR days; 2-year backtest, LR8 in) | 117 trades, −0.006R, day t −0.08 | **64 trades, −0.082R, w/o best day −0.097R, day t −1.64** |
| Base-rate trade B7 (momentum, every day; 2-year backtest, LR8 in) | 352 trades, −0.026R, day t −0.73 | 247 trades, −0.067R, day t −1.65 |
| Best secondary: B3 (slope of afternoon on morning move x NGR; measurement) | −0.062, t −0.54 | −0.220, t −2.19, p 0.029; **92% from one session (2026-11-20)**, bootstrap interval −0.44 .. +0.21 |

**Verdict for Block B by the prereg bars: FAIL.** The gamma estimate does not tell afternoon continuation from
reversal at the 12:00 or 13:00 split: every agreement-rate coefficient is inside ±3.1 points per sd with |t| < 0.7,
the sign flips between blocks on the primary, and no regime trade is positive after LR8 costs on either block.

What the null covers: the HOLDOUT bootstrap interval of B1 is −11.7 .. +8.4 points per 1 sd of NGR. The prereg
said about 15 points per sd were needed for 80% power, so a large effect is ruled out; a small one (a few points)
is not.

## Verdict steps (prereg section 7)

1. PASS needs HOLDOUT B1 p < 0.0167 with the DEV sign, and the designated trade positive. B1: p 0.70, opposite
   sign. Designated trade (B9, because the DEV coefficient was positive): −0.082R, w/o best day −0.097R. **Not met.**
2. PROMISING (i) needs the same sign and |t| >= 1.96. t −0.39, opposite sign. **Not met.**
3. PROMISING (ii) needs a Block B gamma secondary to survive Benjamini-Hochberg (18 tests over all blocks,
   q = 0.10) with the DEV sign (trades: own avg R and avg R w/o best day > 0).
   - B2, B5, B6, B8, B9, B10: HOLDOUT p 0.59-1.00, above 0.10, so they cannot survive whatever the other blocks show.
     All three regime trades also have negative own R.
   - **B3**: p 0.0288, same sign as DEV. Alone it would need p <= 0.0056. With the other blocks' HOLDOUT p-values
     as they stood in `results/A_holdout.json` and `results/C_holdout.json` at 04:08 UTC (read only, not checked
     by me: C4 0.027, C5 0.032, C7 0.089, A11 0.151, the rest larger), B3 ranks 2nd of 18 and needs p <= 0.0111.
     **It does not survive.** It could survive only if at least 5 other secondaries finished below 0.0288 (rank 6
     threshold 0.0333); the orchestrator should redo this line if blocks A or C change.
   **Not met -> FAIL.**

## Tables: DEV vs HOLDOUT side by side

Fixed meanings (prereg section 6). Regression rows: "coefficient" is the estimate; "w/o best day" = re-estimated
after dropping the one session whose removal moves it most toward zero; "w/o top 2 days" drops a second session
chosen the same way from what is left; best-day share = 1 − (w/o best day / coefficient), so above 100% means the
sign flips without that session. Day-clustered t = Newey-West (Bartlett, lag 5) t; p from the normal
distribution. Bootstrap = 10,000 session resamples, seed 20261230, percentile 95% interval. Units: B1, B2, B5,
B6 in agreement-rate units (0.01 = 1 point) per 1 sd of the signal; B3 = change in the slope of a12 on m12 per
1 sd of NGR. Trade rows: all six figures on R after LR8 costs, one trade per session; best-day share shown only
when the total is positive.

### Regressions, DEV vs HOLDOUT (measurement)

| # | id | block | n | coefficient | day-clustered t (NW) | p | bootstrap 95% CI | w/o best day | best-day share | w/o top 2 days |
|---|---|---|---|---|---|---|---|---|---|---|
| 14 | B1 | DEV | 352 | +0.0090 | +0.23 | 0.820 | -0.0760 .. +0.1032 | -0.0018 | 120% | -0.0110 |
| 14 | B1 | HOLDOUT | 247 | -0.0174 | -0.39 | 0.700 | -0.1168 .. +0.0843 | -0.0052 | 70% | +0.0076 |
| 15 | B2 | DEV | 350 | +0.0306 | +0.68 | 0.498 | -0.0557 .. +0.1195 | +0.0220 | 28% | +0.0122 |
| 15 | B2 | HOLDOUT | 246 | +0.0021 | +0.04 | 0.968 | -0.0924 .. +0.1081 | -0.0076 | 460% | -0.0157 |
| 16 | B3 | DEV | 352 | -0.0623 | -0.54 | 0.592 | -0.4022 .. +0.6257 | +0.0419 | 167% | +0.1704 |
| 16 | B3 | HOLDOUT | 247 | -0.2197 | -2.19 | 0.029 | -0.4398 .. +0.2105 | -0.0166 | 92% | +0.0363 |
| 18 | B5 | DEV | 352 | +0.0121 | +0.51 | 0.611 | -0.0393 .. +0.0704 | +0.0064 | 47% | +0.0014 |
| 18 | B5 | HOLDOUT | 247 | -0.0169 | -0.54 | 0.590 | -0.0793 .. +0.0493 | -0.0088 | 48% | -0.0006 |
| 19 | B6 | DEV | 352 | +0.0203 | +0.48 | 0.629 | -0.0641 .. +0.1140 | +0.0109 | 46% | +0.0028 |
| 19 | B6 | HOLDOUT | 247 | +0.0042 | +0.09 | 0.925 | -0.0966 .. +0.1067 | -0.0043 | 202% | -0.0128 |

### B4 agreement rates, DEV vs HOLDOUT (measurement, reference, no control)

| block | base rate | low | mid | high | low − high (points) | z | p | bootstrap 95% CI (points) |
|---|---|---|---|---|---|---|---|---|
| DEV | 51% (n 352) | 50% (n 118) | 50% (n 117) | 52% (n 117) | -2.1 | -0.33 | 0.743 | -14.8 .. +10.7 |
| HOLDOUT | 46% (n 247) | 48% (n 114) | 45% (n 69) | 44% (n 64) | +4.5 | +0.58 | 0.564 | -11.2 .. +19.7 |

### sign(m12) x a12 in bp by NGR tercile, DEV vs HOLDOUT (measurement, descriptive)

| tercile | block | n | avg bp | w/o best day | best-day share | day-clustered t | w/o top 2 days | bootstrap 95% CI |
|---|---|---|---|---|---|---|---|---|
| low | DEV | 118 | -6.26 | -7.72 | n/a | -0.69 | -8.79 | -26.57 .. +8.57 |
| low | HOLDOUT | 114 | +1.62 | -0.25 | 115% | +0.31 | -2.08 | -8.16 .. +12.14 |
| mid | DEV | 117 | -0.38 | -3.93 | n/a | -0.07 | -4.65 | -9.54 .. +10.24 |
| mid | HOLDOUT | 69 | +0.34 | -1.75 | 613% | +0.07 | -3.16 | -8.87 .. +9.83 |
| high | DEV | 117 | +1.45 | -0.02 | 101% | +0.35 | -1.28 | -6.55 .. +9.38 |
| high | HOLDOUT | 64 | -3.29 | -4.72 | n/a | -0.97 | -5.48 | -9.94 .. +3.22 |
| all | DEV | 352 | -1.74 | -2.92 | n/a | -0.47 | -3.42 | -9.59 .. +4.81 |
| all | HOLDOUT | 247 | -0.01 | -0.88 | n/a | -0.00 | -1.72 | -5.55 .. +5.84 |

### Trades, DEV vs HOLDOUT (2-year backtest, engine: this run's bar script, LR8 costs in; R after costs)

| # | id | block | n | avg R | w/o best day | best-day share | day-clustered t | w/o top 2 days | bootstrap 95% CI | win rate | bp before costs | total R | regime − other days | Welch t | p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 | B7 | DEV | 352 | -0.026 | -0.035 | n/a | -0.73 | -0.043 | -0.097 .. +0.043 | 47% | +1.20 | -9.3 | - | -0.73 (vs 0) | 0.466 |
| 20 | B7 | HOLDOUT | 247 | -0.067 | -0.076 | n/a | -1.65 | -0.084 | -0.147 .. +0.015 | 43% | -0.16 | -16.5 | - | -1.65 (vs 0) | 0.099 |
| 21 | B8 | DEV | 118 | -0.011 | -0.024 | n/a | -0.18 | -0.037 | -0.130 .. +0.111 | 48% | +1.84 | -1.3 | +0.023 | +0.30 | 0.761 |
| 21 | B8 | HOLDOUT | 114 | -0.061 | -0.081 | n/a | -0.86 | -0.098 | -0.197 .. +0.079 | 42% | +0.71 | -6.9 | +0.011 | +0.14 | 0.892 |
| 22 | B9 | DEV | 117 | -0.006 | -0.032 | n/a | -0.08 | -0.055 | -0.138 .. +0.132 | 48% | +1.77 | -0.6 | +0.031 | +0.38 | 0.701 |
| 22 | B9 | HOLDOUT | 64 | -0.082 | -0.097 | n/a | -1.64 | -0.112 | -0.179 .. +0.013 | 42% | -2.72 | -5.3 | -0.021 | -0.29 | 0.776 |
| 23 | B10 | DEV | 117 | -0.056 | -0.091 | n/a | -0.82 | -0.103 | -0.183 .. +0.081 | 42% | -0.69 | -6.5 | -0.046 | -0.53 | 0.593 |
| 23 | B10 | HOLDOUT | 64 | -0.022 | -0.039 | n/a | -0.44 | -0.049 | -0.123 .. +0.074 | 50% | +0.69 | -1.4 | -0.000 | -0.00 | 0.996 |

More detail on the trades (2-year backtest, LR8 in): cost per trade 2.3-2.7 bp (2.0 bp on a time exit, about 5 bp
on a stop exit); median stop distance 58 bp (DEV) / 62 bp (HOLDOUT); stopped out on 13% of DEV and 13% of HOLDOUT
trades; avg R before costs of B7 +0.015 (DEV) / −0.026 (HOLDOUT). Costs leave out the quoted spread (about
0.15-0.2 bp on SPY; prereg limitation 10).

## Configurations run: 10, no others

| # (prereg) | id | kind | what | run on |
|---|---|---|---|---|
| 14 | B1 | PRIMARY regression | agree12 on ngr_z + g_s | DEV, then HOLDOUT once |
| 15 | B2 | secondary regression | agree13 on ngr_z + g_s | DEV, then HOLDOUT once |
| 16 | B3 | secondary regression | a12 on m12 x ngr_z with controls | DEV, then HOLDOUT once |
| 17 | B4 | reference rates | agreement, low vs high tercile, no control | DEV, then HOLDOUT once |
| 18 | B5 | secondary regression | B1 form with ALT1 | DEV, then HOLDOUT once |
| 19 | B6 | secondary regression | B1 form with ALT2 | DEV, then HOLDOUT once |
| 20 | B7 | reference trade | momentum 12:00 -> 15:55, all days | DEV, then HOLDOUT once |
| 21 | B8 | secondary trade | momentum, low NGR | DEV, then HOLDOUT once |
| 22 | B9 | secondary trade | momentum, high NGR (designated) | DEV, then HOLDOUT once |
| 23 | B10 | secondary trade | fade, high NGR | DEV, then HOLDOUT once |

Script runs: `dev` once, plus one DEV-only load of the same functions to print three sessions for a hand check
(no HOLDOUT bars loaded); `holdout` once (the script refuses a second run while `results/B_holdout.json` exists). No code change after
the HOLDOUT run. Cut points, z-scaling and regimes come from `data/signal.csv` unchanged.

## What the numbers say, in plain words

- **The afternoon does not follow the morning in SPY.** From 09:50 to 12:00 and then 12:00 to 15:55 the two
  moves agree 51% of the time on DEV and 46% on the HOLDOUT (measurement). The product sign(m12) x a12 averages
  −1.7 bp (DEV) and −0.0 bp (HOLDOUT), day t −0.47 and −0.00. That is the same picture as the earlier failed
  price-proxy test (research/outsider_1222).
- **The gamma reading does not sort those days.** Agreement by NGR tercile (low / mid / high): 50 / 50 / 52% on
  DEV, 48 / 45 / 44% on the HOLDOUT. Low minus high: −2.1 points then +4.5 points, z −0.33 and +0.58. The
  HOLDOUT ordering is the one the theory predicts (more continuation when put-heavy), DEV is the other way, and
  neither is distinguishable from zero.
- **ALT1 (pre-open, nearly free of the morning move) and ALT2 (no option model) agree:** |t| <= 0.54 on both blocks.
- **No trade pays its costs.** Momentum after noon: −0.026R / −0.067R all days; −0.011R / −0.061R on low-NGR
  days; −0.006R / −0.082R on high-NGR days. Fade on high-NGR days: −0.056R / −0.022R. Regime minus other days:
  between −0.046R and +0.031R, |Welch t| <= 0.53.
- **B3 is the one line with a t above 2 (HOLDOUT −2.19), and it is one day.** Dropping 2026-11-20 takes the
  coefficient from −0.220 to −0.017; dropping 2026-03-09 as well turns it positive (+0.036). The session
  bootstrap interval (−0.44 .. +0.21) includes zero; the Newey-West t understates how much one session carries. On DEV
  the same coefficient is −0.062 (t −0.54) and turns positive without 2025-04-10. I read it as noise from
  large-move days, not as a gamma effect.

## Honest salvage angle

- For this block: none that the numbers support. The sign in the HOLDOUT (B1 −1.7 points, B4 low minus high
  +4.5 points, B3 negative) leans the way the theory says, but at t −0.4 to −2.2 with one-day carry it is not
  evidence.
- A useful negative: a 09:50 -> noon direction read on SPY, with or without this gamma estimate, is not a
  day-type signal for the afternoon. That saves a later test of "trade with the morning after lunch".
- If the gamma estimate has value, the prereg expected it in day size (Block C), not in direction. That is
  analyst C's block and I did not score it.

## Not run (post-hoc ideas, no numbers computed)

1. B3 with the m12 terms winsorised (or ranks) so that one large-move session cannot carry the interaction.
2. The fade trade on all days (mirror of B7). Not registered; B7's before-cost result (+1.2 bp DEV, −0.2 bp
   HOLDOUT) already says a mirror could not cover about 2.5 bp of cost.
3. The same block on days with a large morning move only (|m12| above its median), where hedging flow should
   matter most.
4. A gamma estimate that includes intraday 0DTE volume (not available from start-of-day OI).

## Checks done

- DEV mode drops HOLDOUT bars at load, before any outcome; locked block 2024-11-01..2025-02-28 asserted absent
  from signal rows and bars. 352 DEV + 247 HOLDOUT sessions, each with 391 bars; no session has m12 or a12
  exactly zero (2 DEV and 1 HOLDOUT sessions dropped from B2 for a zero m13 or a13).
- Three DEV sessions checked by hand against the bars (2024-08-05, 2025-04-09, 2025-10-10): price points, stop
  price, exit reason, cost and R match.
- The HOLDOUT run recomputed DEV and asserted it equal to the saved DEV results before writing.
- Newey-West rows are in date order; sessions on either side of the locked-block gap are treated as adjacent.
- `PREREG.md` and `code/signal.py` hashes match `PREREG.sha256` at the time of the run.

## Files

- `code/analyst_B.py` — re-runnable; `dev` and `holdout` modes; seed 20261230
- `results/B_dev.md`, `results/B_dev.json` — DEV block
- `results/B_holdout.md`, `results/B_holdout.json` — HOLDOUT, scored once
- `results/B_tables.md` — the side-by-side tables above
- `ANALYST_B.md` — this file

## Integration corrections (added 2026-12-31 by the integration step; the text above is unchanged)

Full table: `INTEGRATION.md` section 4. Block B verdict unchanged: **FAIL**.

- B3 HOLDOUT is ~~"the one line with a t above 2 (−2.19)"~~: −2.19 is the registered Newey-West t; one session
  holds 40-52% of the weight, the leverage-robust t is **−0.98** and the session-bootstrap p is 0.31 (measurement).
  Without 2026-11-20 it is −0.0166 (t −0.12).
- The Benjamini-Hochberg line was redone with the final A and C numbers: B3 ranks 2nd of 18 (needs p <= 0.0111,
  has 0.0288), or 1st with every p two-sided (needs 0.0056). No survivor either way.
- Trade power was better than the prereg assumed: the R standard deviation is about 0.64, so the regime trades had
  standard errors near 0.06-0.09R, not ~~0.09-0.13R~~. They still lost.
- Dividend-corrected prior close (post hoc): B1 +0.0102 (t 0.26) DEV, −0.0191 (t −0.43) HOLDOUT.
