Educational only — not financial advice

# I14 pre-registration: Bollinger / mean-reversion bands and z-scores (Indicator Explorer, 2027-01-01)

**Question.** Does a stock's position against its own rolling bands (how many standard deviations the close sits from its recent average, band breaks, re-entries, squeezes) help guess Hunch's next 3-minute bar, does it add anything to what Hunch v2 already reads, and does it separate winners from losers in our setups?
**Report only.** No order, setup, exit, gate, filter or Hunch change follows from this run (owner stop list, rule 26).
Protocol: `../INDICATORS.md`. **Method = I1's plan** (`../ind-vwap/PREREG.md`): same rows, label, folds, models, settings, statistics and verdict rule, so results compare. Only what differs is written here. Written before any reading was compared with any outcome.

## Known before writing (not blind)
- **I1 (VWAP) result:** std bands around VWAP had no next-bar skill (-0.0003%); a fresh VWAP cross had a tiny fade (+0.0052%) that was gone after the next bar's first minute (bid-ask bounce suspected). The last bar's own move scored +0.0624%. A Bollinger z-score is largely "how far did the last bars move", so a standalone pass here may be the same short-term reversal, which is why the last-bar control and the first-minute (bounce) check are in from the start.
- **Hunch v2 has no Bollinger input**, but it has relatives: `z0`..`z3` (last four bar moves in sigma units), `z10` (10-bar move in sigma), `zopen` (move from the open in sigma), `vwap_z` (I1), `rsi5`, `rsi14` (I2). "v2's own stretch z-scores" for this run = `z10`, `zopen`.
- **In the code:** `z12` and `bb_pctb12` (`mcf/research/arena/indicators.py`: 12 five-minute closes, population sd, 2-sd band; `bb_pctb12` = (z12 + 2) / 4, the same information). They are trigger choices in the Setup Generator (`mcf/research/generator/spec.py`). No outcome was looked at; only definitions, counts of config lines and file layouts.
- These dates were used in earlier Hunch work, and the 200 names were picked on late-2026 liquidity. Only the live v2 guesses from 12-10 on are truly new, and earlier Explorer runs have scored those too.

## Data
As I1, with the bars extended: 1-min SIP bars 2025-03-03..2026-12-31 (after the locked block, which is never read), Hunch's 200 names, built through Hunch's own code (`code/build.py`). Folds: test months 2025-09..2026-12, fit on up to 240 sessions strictly before the month. December 2026 is now a full month: **16 full months** (the 75% and 60% bars are 12 and 10 of 16).

## The 15 readings (at bar b's close, bars <= b only; `code/bblib.py`, fixed)
In-day windows on Hunch's 3-min closes restart each session. sd = population standard deviation.
| Reading | What it is |
|---|---|
| `bb_z20` | (close - 20-bar average) / 20-bar sd; needs >= 7 bars |
| `bb_z12` | same, 12 bars (>= 7) |
| `bb_z60` | same, 60 bars (>= 20) |
| `bb_z12_5m` | the code's `z12`: 12 five-minute closes from 09:30, read at the last complete 5-min bar (= `bb_pctb12`) |
| `bb_out20` | category: close above the upper 2-sd band (+1), below the lower (-1), inside (0) |
| `bb_re20` | category: last bar closed outside the band, this one back inside (from above +1, from below -1), else 0 |
| `bb_width20` | band width (4 sd) in bp / Hunch's bar sigma |
| `bb_squeeze` | log of 20-bar sd / its average so far today (low = squeeze) |
| `bb_wick20` | category: high poked above the upper band but closed inside (+1); low below the lower and closed inside (-1); else 0 |
| `bb_walk20` | bars in a row closing beyond 1 sd (signed: + above) |
| `kc_z20` | Keltner form: (close - in-day EMA20) / Hunch's 3-min ATR |
| `bb_dz3` | change of `bb_z20` over 3 bars |
| `bb_z20d` | daily Bollinger read intraday: (price - mean) / sd of the prior 19 daily closes and the current price |
| `bb_xs20` | rank of `bb_z20` among the 200 names at that bar |
| `bb_spy20` | SPY's `bb_z20` |
Not 15 independent ideas; Holm and the queue bar treat them as 15 (the strict side). Missing = its own cell in `Bin1`, the mean in logistic parts.

## T1. Each reading alone
I1's T1 unchanged (`ielib.Bin1`, 20 bins, k = 2000; categories for the three marked). Holm across 15; **queue bar t >= 3.73**.
Controls (counted): `ret1` alone, per-ticker base rate, and **after-last-bar**: each reading's skill on top of `ret1` (two-way table: 5 `ret1` quintiles x the reading's bins, same shrinkage) against `ret1` alone.
Bounce check for all 15 (first-minute label). Splits (no verdict): 5 time buckets, hindsight SPY day type.

## T2. On top of Hunch v2
I1's v2-like model per month (1.0M training rows, seed 0, same settings).
| Version | Inputs |
|---|---|
| FULL | as v2 |
| NOZ | FULL minus `z10`, `zopen` |
| PLUS | FULL + the 15 readings in both halves |
| PLUS-OWN | FULL + the 13 own-stock readings (not `bb_xs20`, `bb_spy20`) |
| PLACEBO | FULL + 15 scrambled columns (each reading's values shuffled across whole sessions within a name: same distribution, no information) |
- **Primary: paired Brier skill of PLUS over FULL and of FULL over NOZ**, 95% CI (verdict), 97.5% CI printed. PLUS over PLACEBO is printed next to PLUS over FULL; if PLUS beats FULL but not PLACEBO the verdict line says "not told apart from scrambled columns".
- **Bounce versions** (FULL, NOZ, PLUS on the first-minute label) are run **only if** a primary comparison has its CI above 0 (they matter only for USEFUL / STRONG). Not run = counted as planned-conditional, stated.
- **Forward check, once, no verdict weight:** logit(PLUS) - logit(FULL) from the December fold added to the logit of the real live `p_v2`, against `p_v2` itself (`origin/mcf-data-hunch` guesses 2026-12-10..12-31, backfill rows out). Standard error printed first.

## T3. In setups
I1's T3 unchanged in method. Side-signed reading at entry (x = side x reading, so + = entry stretched in the trade's own direction), from 1-min bars aggregated to 3-min bars ending at the last complete minute before the signal: **primary `bb_z20` and `bb_z12_5m`**; described: `bb_width20` (unsigned), `bb_squeeze` (unsigned), `kc_z20` (uses a 14-bar 3-min ATR built the same way), `bb_z20d` (needs daily bars; dropped and said so if the pull fails).
- **USES** = an entry condition that really runs reads a band / z-score of price (`z12`, `bb_pctb12` or an equivalent); list written to a file before any R is loaded. Everything else NOT; unreadable = unknown.
- Live primary = 4 tests (2 readings x USES / NOT), Holm; slope in R per within-setup sd, day-clustered, with the value without the best day and without the top 2 days, best-minus-worst third, and the within same side-and-5-min-bar control. LR8 costs. If USES has fewer than 500 trades or 15 sessions, its rows are shown as "too thin" and the Live family is the 2 NOT tests.
- **Live**, **Live Graveyard** and the **2-year screen** are separate tables, never pooled. Screen = A14's method as in I1 / I12 (`../ind-micro/code/t3_screen_*.py`), months 2026-01..03, 2026-08, 2026-09-01..15, screen costs; fallback: the 200 Hunch names only; then "not run".
- Rule changes inside the Live window are printed with every Live figure (from `research/ledger.jsonl`).

## T4. Stability
Months: Brier skill per calendar month for the 15 readings and both T2 primaries; share of the 16 full months positive. Horizon: the 15 readings refitted on "close h bars later > this close", h = 2, 3, and bar 2 alone / bar 3 alone for any reading that passes Holm in T1.

## Verdict rule (fixed; I1's, NOZ in place of NOVWAP)
"Incremental" = PLUS over FULL **or** FULL over NOZ; all conditions for the same one of the two.
- **STRONG** = at least one reading passes the queue bar in T1 (t >= 3.73), **and** incremental Brier skill with its 95% CI above 0 and at least 0.02%, positive in >= 12 of 16 months, and it survives the bounce check (first-minute label, CI above 0).
- **USEFUL** = incremental CI above 0 and >= 10 of 16 months positive, but smaller, or partly bounce (first-minute skill above 0, CI not), or otherwise short of STRONG. First-minute skill <= 0 = all bounce: cannot be USEFUL.
- **WEAK** = standalone only (at least one reading passes Holm in T1). **NONE** = neither.
- If log-loss has the opposite sign to Brier, STRONG becomes USEFUL. T3, controls, placebo, splits and the forward check are printed next to the verdict and never raise it.

## Planned configurations
| Test | Always | Conditional | Count |
|---|---|---|---|
| T1 | 15 readings + 2 controls + 15 after-last-bar + 15 bounce | | 47 |
| T2 | 5 versions + 1 forward | 3 bounce | 6 to 9 |
| T3 | 6 readings x 2 groups x (Live, Graveyard, screen) | | 36 |
| T4 | 15 x 2 horizons | up to 15 x 2 single-bar | 30 to 60 |
| **Total** | **119** | | **119 to 152** |
Splits, monthly tables and companion metrics of one fit are not extra configurations. Anything outside this plan is marked [added] and counted. Skeptic checks are counted separately.

## Not allowed
No tuning after a result, no threshold or band picked from the tables, no per-setup Live filter or gate proposal (rule 26), no change to Hunch v2, no locked block, no orders.
