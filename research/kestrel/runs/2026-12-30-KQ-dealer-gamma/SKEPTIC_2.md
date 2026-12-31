Educational only — not financial advice

# KQ-05 dealer gamma — skeptic 2 (statistics and inference), run 2026-12-30-KQ

Own code: `code/skeptic_2.py` (one run, no API calls, locked block never read), output `results/skeptic_2.json`.
This file measures; it proposes no live switch, gate or day-type rule (rule 26: ask-first items).

## Numbers first

- **My verdict under the prereg's bars: Block A FAIL, Block B FAIL, Block C FAIL, run FAIL.** Same as the analysts.
  No verdict was softened or hardened against the registered bars.
- I rebuilt A1, A2, B1, B3, C1, C4, C5 on both blocks from the bars: **every coefficient, t and lift matches** the
  analysts and the replication to the printed digits.
- The registered Newey-West t **overstates** the regression results where a few crash days carry them:
  A1 DEV −3.08 becomes **−1.86** with leverage-robust errors; B3 HOLDOUT −2.19 becomes **−0.98**.
- **C1 "missed PROMISING by 0.07" is softer than it reads.** The HOLDOUT t runs from 2.16 to 1.45 depending only
  on the error lag; it is 1.50 without one session; the whole lift sits in the first half of 2026 (+5.8% then
  −0.5%); and about half of it goes away once yesterday's move is in the baseline (+2.14% -> +0.99%).
- Benjamini-Hochberg over the full 18-test family: **0 survivors** (checked three ways).
- Configurations: 31 registered, all run and reported. Extra looks found: 1 by analyst A. Mine: **23 post-hoc
  cuts** (numbers 32-47; 39-45 run for both NGR and ALT1). None can lift a verdict.

Sources: trade rows = "2-year backtest" (the analysts' bar script, LR8 in); everything else = "measurement".
All of my numbers are measurements; I ran no trade.

## Findings

### 1. Newey-West t is not honest on the interaction regressions (changes a number; no verdict change)

The registered test (Newey-West lag 5, normal p) handles autocorrelation, and autocorrelation is not the problem
(residual lag-1 autocorrelation −0.04 to +0.05). The problem is leverage: one session holds up to 52% of the
weight on the tested coefficient (maximum hat value A1 DEV 0.52, A2 DEV 0.56, B3 DEV 0.44, HOLDOUT 0.40-0.52).

| row (measurement) | n | coefficient | Newey-West t (registered) | plain White t | leverage-robust t (HC3) | session-bootstrap two-sided p | w/o best day | w/o top 2 days |
|---|---|---|---|---|---|---|---|---|
| A1 DEV | 352 | −0.0504 | −3.08 | −2.66 | **−1.86** | 0.17 | −0.0326 | +0.0074 |
| A1 HOLDOUT | 247 | −0.0117 | −0.83 | −0.77 | −0.60 | 0.51 | +0.0009 | +0.0084 |
| A2 DEV | 352 | −0.0736 | −2.96 | −3.27 | −2.79 | 0.08 | −0.0604 | −0.0381 |
| A2 HOLDOUT | 247 | −0.0182 | −1.02 | −0.90 | −0.63 | 0.49 | +0.0034 | +0.0182 |
| B3 DEV | 352 | −0.0623 | −0.54 | −0.29 | −0.25 | 0.85 | +0.0419 | +0.1704 |
| B3 HOLDOUT | 247 | −0.2197 | −2.19 | −1.47 | **−0.98** | 0.31 | −0.0166 | +0.0363 |
| B1 DEV | 352 | +0.0090 | +0.23 | +0.20 | +0.20 | 0.83 | −0.0018 | −0.0110 |
| B1 HOLDOUT | 247 | −0.0174 | −0.39 | −0.35 | −0.34 | 0.74 | −0.0052 | +0.0076 |

Best-day share (prereg definition): A1 DEV 35%, A1 HOLDOUT 107%, A2 DEV 18%, A2 HOLDOUT 119%, B3 DEV 167%,
B3 HOLDOUT 92%, B1 DEV 120%, B1 HOLDOUT 70%.

Tariff-shock sensitivity (post hoc 32): A1 on DEV without April 2025 (21 sessions out, n 331) = **−0.0117**,
t −0.53 (leverage-robust −0.42). That is the HOLDOUT value. The DEV "t −3.08" was the tariff weeks.
Post hoc 35: B3 on the HOLDOUT without 2026-11-20 = −0.0166, t −0.12.
Post hoc 33 (returns scaled by trailing vol, as the paper does): A1 = −0.027 (t −1.34) DEV, −0.021 (t −1.52)
HOLDOUT. Same sign, not significant: scaling does not rescue it.

Correction: keep the verdicts; in the write-up quote the leverage-robust t next to the registered one for A1, A2
and B3, and call B3 HOLDOUT "t −2.19 registered, −0.98 leverage-robust", not "the one line with a t above 2".
For future pre-registrations of interaction tests on intraday returns: register HC3 or the session-bootstrap p,
and scale returns by volatility.

### 2. C1 sits on a knife edge that the registered t hides (changes a number; verdict stays FAIL)

HOLDOUT, 247 forecasts, lift +2.42%, registered Clark-West t 1.89 (measurement):

| check | DEV (232) | HOLDOUT (247) |
|---|---|---|
| Clark-West t, error lag 0 / 1 / **5 (registered)** / 10 / 20 | 2.54 / 2.42 / **2.41** / 2.41 / 2.23 | 2.16 / 2.14 / **1.89** / 1.67 / 1.45 |
| Clark-West t w/o best day / w/o top 2 days | 2.22 / 1.91 | **1.50** / 1.31 |
| Lift w/o best day / top 2 / top 5 days | +2.30% / +1.89% / +1.01% | +1.45% / +1.01% / **−0.18%** |
| Best-day share of the lift | 15% | 40% (2026-11-20) |
| Plain loss-difference t (no Clark-West adjustment) | 1.60 | **1.03** |
| Share of the test statistic that is the Clark-West adjustment | 33% | 48% |
| Block bootstrap (blocks of 5 sessions): chance the lift is <= 0 | 4.5% | **19%** |
| Block bootstrap 95% interval of the lift | −0.5% .. +5.9% | −2.5% .. +6.3% |
| Share of days the signal model was closer | 53% | 50% |
| Kurtosis of the daily test series | 8.5 | 20.6 |

Post hoc 36, HOLDOUT by half-year: 2026 H1 (123 sessions) lift **+5.75%**, t 2.83; 2026 H2 (124) lift **−0.50%**,
t 0.46. Post hoc 46, by trailing-vol tercile (DEV cuts): low vol −1.1% (n 47), mid −0.3% (n 109), high vol
**+7.2%** (n 91, t 2.35). Post hoc 47, by weekday: Mon +2.9%, Tue +0.6%, Wed +3.2%, Thu −4.2%, Fri +8.4%; no
single weekday t above 1.6.

Reading: the statistic is fat-tailed, half of it is the Clark-West credit for estimating one more coefficient,
and the gain comes from a handful of high-volatility days in the first half of 2026. "Short by 0.07 of a t" is
true of the registered number and is the wrong picture of the evidence: with a longer lag or without one day it
is short by 0.3-0.5.

Correction: Block C stays FAIL. Replace "narrowly" and "missed by 0.07" in ANALYST_C.md with the lag range
(1.45-2.16), the t w/o best day (1.50) and the half-year split.

### 3. Part of the C1 / C5 lift is yesterday's move, not gamma (changes a number)

Inputs only (post hoc 38, measurement): the registered baseline already explains **72% (DEV) / 68% (HOLDOUT)** of
the variance of NGR, so C1 tests the remaining third. NGR is not the volatility level: rank correlation with
trailing vol −0.12 / +0.03, with |morning move| +0.06 / −0.01, Friday −0.00 / −0.08, monthly expiry −0.09 / −0.12.
But it does carry yesterday: rank correlation with the prior day's return +0.18 / +0.24, and for **ALT1 +0.36 /
+0.53**. ALT1 is "free of the morning move" because it is taken at the prior close, which makes it a reading of
where yesterday finished against the strikes. Down day yesterday -> put-heavy -> bigger range today is the
ordinary leverage effect, and the baseline's 20-day vol is too slow to hold it.

Walk-forward lift with extra decision-time controls in the baseline (post hoc 39-45; 594 sessions that have every
prior-day input; Clark-West t lag 5; "coef" = signal coefficient in one fit on the block with its Newey-West t):

| baseline | NGR DEV lift (t) | NGR HOLDOUT lift (t) | NGR HOLDOUT coef (t) | ALT1 DEV lift (t) | ALT1 HOLDOUT lift (t) |
|---|---|---|---|---|---|
| 39 registered, same sample | +3.79% (2.56) | +2.14% (1.87) | −0.144 (−2.69) | +1.95% (1.85) | +2.24% (1.80) |
| 40 + prior-day log range | +1.16% (1.52) | +1.41% (1.69) | −0.118 (−2.40) | +0.12% (0.96) | +1.43% (1.66) |
| 41 + prior 5-day mean log range | +1.97% (1.92) | +2.36% (2.12) | −0.139 (−2.98) | +0.79% (1.31) | +2.24% (1.96) |
| 42 + prior-day return and its negative part | +1.54% (1.51) | **+0.99% (1.21)** | −0.134 (−2.03) | +0.71% (1.12) | **+1.04% (1.19)** |
| 43 + morning move squared and negative part | +3.45% (2.47) | +2.37% (1.98) | −0.143 (−2.64) | +2.20% (2.02) | +2.16% (1.77) |
| 44 + weekday dummies and monthly expiry | +5.44% (3.12) | +2.27% (1.96) | −0.147 (−2.77) | +3.55% (2.47) | +2.78% (1.95) |
| 45 + all of 40-44 | **−1.00% (−0.79)** | +1.40% (1.84) | −0.125 (−2.40) | −0.09% (0.28) | +1.39% (1.70) |

- Not the calendar, not a non-linear morning-move effect, not the slow vol level (rows 41, 43, 44 leave it alone).
- **Yesterday's return takes about half** of the HOLDOUT lift (2.14% -> 0.99%), for NGR and ALT1 alike.
- With every control in, the DEV lift is gone (−1.0%); the HOLDOUT keeps +1.4% (t 1.84).
- The in-block coefficient stays negative in all 28 fits (HOLDOUT t −1.85 to −2.98). So something survives, at
  about half the size.

Tariff sensitivity (post hoc 37): April 2025 out of training and out of DEV scoring: DEV lift +1.54% (t 1.80, was
+2.72% / 2.41); HOLDOUT +2.59% (t 1.96). The DEV C1 result leaned on April 2025; the HOLDOUT one did not.

Correction: ANALYST_C.md's "C5 shows the NGR result is not the morning move in disguise" should read "not the
morning move, but about half is the prior day's move". Any future test of NGR as a day-size input must put the
prior day's return and range in the baseline before the freeze.

### 4. Benjamini-Hochberg family: mixed one- and two-sided p-values (cosmetic; 0 survivors either way)

The 18 HOLDOUT p-values as reported, ranked: C4 0.027 (needs 0.0056), B3 0.0288 (0.0111), C5 0.032 (0.0167),
C7 0.089 (0.0222), A11 0.151, C3 0.181. **No survivor.** C2-C5 use one-sided Clark-West p while the other 14 are
two-sided; all two-sided: B3 0.0288, C4 0.054, C5 0.064. No survivor. C3 enters at p 0.181 with a **negative**
HOLDOUT lift (−1.11%): the survivor rule never asked for lift > 0 on a forecast secondary. Not triggered here.
Correction: state the one- vs two-sided mix in the integration note; in a future prereg add "lift > 0" to the
survivor conditions and fix one convention.

### 5. HOLDOUT "scored once": four scripts, not one (cosmetic)

The prereg says one script run for all 31 configurations. In fact the HOLDOUT was scored by `analyst_A.py`,
`analyst_B.py`, `analyst_C.py` and, for A1 / B1 / C1, `replicate.py` (its output file is older than the analysts'
HOLDOUT files). Analyst C ran DEV twice (stated). What I could verify: `PREREG.md` and `code/signal.py` hash to
`PREREG.sha256`; `signal_cuts.json` holds the registered cuts (0.03200 / 0.24411, mean 0.105344, sd 0.296082); the
HOLDOUT regime counts are 114 / 69 / 64 as registered; my independent numbers match. I found no sign of a cut,
list or rule changed after a HOLDOUT number existed. File times all fall within about 25 minutes and cannot prove
the order of runs. `results/B_holdout.md` was edited after its JSON (text only; the JSON numbers match mine).
Correction: say "scored once per script, four scripts, no changes between" instead of "one script run".

### 6. Configuration count and un-registered looks (cosmetic)

- All 31 registered rows are run and reported in both blocks where scoreable (13 + 10 + 8). Complete.
- Analyst A computed one un-registered number: the fade trade on all valid days (−0.044R DEV / −0.064R HOLDOUT,
  2-year backtest, derived as a weighted mean of registered rows). It should be numbered 32 "post hoc".
- Analyst C's in-sample sign fits for C2-C5 (8 fits) are needed for the "same sign on DEV" rule; they are stated
  as not the registered test. Fine.
- Skeptic 2 adds 23 post-hoc cuts (list in `results/skeptic_2.json`, `post_hoc_cuts`). Honest total for this
  run: 31 registered + 1 (analyst A) + 23 (this file) = **55**, plus whatever skeptic 1 ran.

### 7. Power note and false-positive rate (cosmetic)

- Regression power checks out: 80% power needs t 3.23, partial correlation 0.206 (R-squared 4.2%); the published
  1.6% gives 34%. Consistent with every "about 1 in 3" claim in the reports.
- If C1's true effect were exactly what was seen (expected t 1.89), the chance of PASS on a fresh 247 sessions is
  31% and of PROMISING-or-better 47%. Analyst C's "about half the time" is right for PROMISING, not for PASS.
- Trade power was understated: the prereg assumed an R standard deviation near 1; the actual figure is about 0.70
  (A9) and 0.64 (B7), so the regime trades had standard errors near 0.06-0.09R, not 0.09-0.13R. The trades were
  better powered than stated and still lost.
- False PROMISING "about 1 in 8": the three primaries give 7.3%; Benjamini-Hochberg at q 0.10 allows up to 10% for
  the family before the same-sign condition (about half of that after it). Range 12-17%, so "1 in 8 to 1 in 6".

### 8. The one repeatable fact survives my checks, and it is not gamma (no change)

sign(day's move from the prior close) x last-half-hour return, all valid days (measurement, before costs):

| block | n | avg bp | w/o best day | best-day share | day-clustered t | Newey-West t | w/o top 2 days | lag-1 autocorrelation |
|---|---|---|---|---|---|---|---|---|
| DEV | 352 | −3.26 | −3.55 | n/a | −2.57 | −2.87 | −3.73 | −0.08 |
| HOLDOUT | 247 | −2.69 | −3.01 | n/a | −2.30 | −2.45 | −3.25 | −0.06 |
| DEV w/o April 2025 (post hoc 34) | 331 | −2.95 | −3.12 | n/a | −2.53 | | −3.30 | |

Not autocorrelated, not carried by a day, not the tariff weeks. It is a reference row with no gamma in it, it
matches research/outsider_1222, and at about 3 bp it is below the LR8 cost of 2.3-2.9 bp plus stops (analyst A's
registered trades: momentum −0.186R / −0.183R, day t −4.24 / −4.14, 2-year backtest). Not a trade.

## Verdict under the prereg's bars

| block | bar check | verdict |
|---|---|---|
| A | A1 HOLDOUT t −0.83 (leverage-robust −0.60), designated trade A10 −0.168R, no secondary survivor | **FAIL** |
| B | B1 HOLDOUT t −0.39, sign differs from DEV, designated trade B9 −0.082R, B3 does not survive (and is one day) | **FAIL** |
| C | C1 HOLDOUT Clark-West t 1.89 < 1.96, no secondary survivor | **FAIL** |
| run | no block passes or is promising | **FAIL** |

Nothing is INFRA: data, signal and scoring replicate exactly.

## What the results do support

1. **Direction: nothing.** A start-of-day, same-day-expiry SPY open-interest gamma ratio does not tell afternoon
   momentum from reversal at 12:00, 13:00 or 15:30. The HOLDOUT intervals rule out a large effect (B1: −11.7 ..
   +8.4 points per sd), not a small one.
2. **Day size: a weak, same-sign lean, unproven.** Call-heavy days had a smaller rest-of-day range in both blocks
   (coefficient −0.11 DEV, −0.14 HOLDOUT per sd; negative in all 28 of my re-fits). About half of it is
   yesterday's move, the out-of-sample gain is concentrated in high-volatility days and in 2026 H1, and it failed
   the registered bar. Worth one line in KNOWLEDGE.md as "seen twice, small, confounded with the prior day". It
   is not evidence for a feature yet; a re-test needs a fresh pre-registration with the prior-day controls in the
   baseline and new sessions (the 2026 block is now spent).
3. **SPY's last half hour leans about 3 bp against the day's move** (both blocks, robust), below cost.
4. **Method lesson:** on intraday-return interactions the Newey-West t overstated the evidence by a factor of
   1.5-2 whenever a crash week was in the sample. The leave-two-out column, the session bootstrap and the
   leverage-robust t all caught it.

## Files

- `code/skeptic_2.py`
- `results/skeptic_2.json`
- `SKEPTIC_2.md` (this file)
