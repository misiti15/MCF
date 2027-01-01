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

## Critic review (before scoring)
Done 2027-01-01 before any fit, with no label, forward return or R read. Script: `code/prereg_check.py` (input against input only).

**Checked, no bug found (`bblib.py` unchanged, no pack rebuild needed).**
- **Plain-loop recomputation:** AAPL, SPY, RWM (thin) x sessions 2026-12-24 (13:00 half day), 12-30, 12-31 = 330 bars per name. All 13 own-stock readings and `m1c` match `bblib.bb_feats`: 0 missing-value mismatches, largest difference 1e-10 (`bb_z20d` 8e-6, from float32 prices in its squared-sum form), categories and `bb_walk20` exact.
- **Point in time:** 1-min data cut after bar b's last minute and everything rebuilt, 38 cut points per name (114 in all): every reading at b identical (difference 0). No reading uses a bar after b.
- **`bb_z12_5m` alignment:** the bar used is j = floor(3(b+1)/5) - 1, so 5(j+1) <= 3(b+1) always (asserted on every row): the 5-min bar is complete at the 3-min close, and is 0 to 2 minutes old.
- **`bb_z20d`:** the prior 19 session closes come from `rolling(19).sum().shift(1)` over session last closes, so today's own close is never in it; only the current bar's close is added. The loop version agrees.
- **Day boundaries:** every in-day window, lag and run restarts each session (`groupby(date)`); the bar sigma and ATR carry over from earlier sessions only. bblib's bar sigma equals Hunch v2's own (`r0_bp / z0`) to 1e-15.
- **Hunch's back-fill of no-trade bars at the start of a session** (`bars3`: `.bfill()`) puts a later close into bars before a name's first trade. It cannot reach a scored row: rows need a trade at b, so the first trade is at or before b. Left as is (Hunch code, not ours).
- **Cross-name readings:** `bb_xs20` ranks only names that traded in that same bar; `bb_spy20` is SPY's value at the same bar. For SPY's own rows `bb_spy20` = `bb_z20` (1 name of 200; noted, not changed).
- **Configuration count:** 47 + 6 + 36 + 30 = 119 always, up to 152 with the conditionals. Agrees with the table.

**Clarified (each one only tightens; no reading added, verdict rule not loosened).**
1. **Missing cell = time of day (missing control).** `bb_z12_5m` and `bb_z60` do not exist before the bar closing 10:30 (b < 19: 13 of the 121 guessable bars); `bb_dz3` and `bb_re20` miss the first 3 and 1. In `Bin1` the missing cell would then score the early-session base rate, which is not a band reading. So for every reading T1 also prints the skill **on rows where the reading exists** (same fit, same rows' base-rate reference), and a Holm or queue-bar pass counts only if it also holds on those rows. Same fit, not an extra configuration.
2. **After-last-bar control, exact form:** `ret1` quintiles cut on the training rows; cell = quintile x the reading's bin (missing its own bin), shrunk with k = 2000 to the training base rate; scored as paired Brier skill of the two-way table over `ret1` alone (the same 5 quintiles, same k), day-clustered 95% CI.
3. **WEAK wording:** a Holm pass whose after-last-bar CI is not above 0, or whose first-minute skill is <= 0, is reported as "WEAK (last-bar echo / bounce)", next to the reading's name. The verdict word does not change; the label is mandatory.
4. **Which "incremental":** the verdict line names the comparison that carried it. FULL over NOZ alone says v2's existing `z10` / `zopen` matter; it is not evidence that the 15 new readings add anything and must not be written up as such. The months count and the bounce check are for that same comparison (already in the rule).
5. **Queue bar and Holm** are on the next-bar label, Brier skill, positive side only, t from `ielib.skill` (day-clustered), as I1.
6. **PLACEBO, exact form:** seed 0; one random permutation of the pack's sessions per name, the same permutation for all 15 columns of that name (values move by bar number b; a half-day source leaves later bars missing); drawn once over all sessions, before any fit.
7. **T3 bar anchoring (one form only):** `bb_z20`, `bb_width20`, `bb_squeeze`, `kc_z20` use 3-min bars stepped back from the last complete minute before the signal, inside the session from 09:30, a leading part-bar dropped, same minimum bar counts as the table; `bb_z12_5m` uses the 09:30 five-minute grid, last bar complete at the signal minute (the form the setups themselves read); `bb_z20d` = prior 19 daily closes + the last complete minute's close. A second anchoring would be [added] and counted.
8. **Float16 storage** rounds the stored readings (about 3 significant digits); bins are cut on the stored values, and the pack is the single source for T1, T2 and T4.

**Left open, stated so nobody fills it in later:** the 15 readings overlap heavily (`bb_out20`, `bb_re20`, `bb_walk20`, `bb_dz3`, `bb_xs20` are all functions of `bb_z20`), so several passing together is one finding, not several.

**Pack spot-check (added when the build finished, 438 sessions 2025-04-04..2026-12-31; still no outcome read).** Stored values against a fresh `bb_feats` for the same 3 names x 3 sessions, bars 6..126: 0 missing-value mismatches in all 13 own-stock readings, largest relative difference 0.05% (float16 rounding), categories exact. `bb_xs20` equals the rank of the stored `bb_z20` among names that traded (largest difference 0.008, rounding ties); `bb_spy20` equals SPY's stored `bb_z20` exactly.
