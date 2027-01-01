Educational only — not financial advice

# I12 pre-registration: bar micro-structure — the last bars' body / wicks, close location, streaks, bar patterns (Indicator Explorer, 2027-01-01)

**Question.** Does the shape of the last few 3-minute bars (where the bar closed inside its range, how big its body and wicks were, how many closes in a row went one way, inside / outside / engulfing / pin bars) help guess Hunch's next 3-minute bar,
does it add anything to what Hunch v2 already reads, and does it separate winners from losers in our setups?
**Report only.** This run measures next-bar guess quality. No order, setup, exit or Hunch change follows from it, and **no result here may be written up as a gate, a switch or a filter** (owner stop list, rule 26).
Protocol: `../INDICATORS.md`. **Method = I1's plan** (`../ind-vwap/PREREG.md`; newest form `../ind-market/PREREG.md`): same rows, label, folds, models, settings, statistics and verdict rule, so results compare. Written before any reading was compared with any outcome.

## Known before writing (not blind)
- **Hunch v2 already reads the last bar's shape.** Its micro half (`mcf/hunch/v2.py` `symbol_micro`, `_m1_last`) has, for the bar just closed: `clv0` (close location, -1 = closed at the low, +1 = at the high), `body` ((close - open) / range), `uwick`, `lwick` (wick shares of the range), `at_hi`, `at_lo` (closed exactly at the high / low); `clv1` (close location of the bar before); `m_last_clv` (close location of the last 1-minute bar inside the 3-minute bar). Hunch v1 / the context half has `pressure` = close location x relative volume. **These 9 are v2's own micro-structure inputs** (8 micro half, 1 context half).
- Close relatives that v2 also has, not counted as "bar shape" in the primary test: `cbv_bp`, `cbv_z` (close against the bar's own VWAP), `clvflow5`, `flow5` (close location / bar colour weighted by volume over 5 bars; I6's inputs), `z0`..`z3` (the last four bar returns in sigma units), `rng_sig` (range size; I8).
- **Known by construction:** (1) v2 has NO streak count, NO multi-bar range location and NO bar-pattern flag as such, but its GBT half can rebuild most of them from `z0`..`z3`, `clv0`, `clv1`, `body`. So PLUS over FULL asks only what the explicit forms add. (2) NOMICRO cannot remove direction: `z0`, `ret1`, `cbv_*` and `flow5` stay in. (3) Within one bar |body| + uwick + lwick = 1 and clv0 - body = lwick - uwick, so the four own readings of the last bar are three numbers, not four.
- **Bounce is the first suspect.** A bar that closes at its high more often closed on the ask, and the next print is then more often lower with no real move (bid-ask bounce). I1 found every edge gone after the next bar's first minute. So a NEGATIVE link from close location to "next bar up" is expected, and the first-minute label is a planned check for all readings.
- **Tick size.** On low-priced names a 3-minute range is often 1-3 cents, so shares take a few lumpy values, and a bar with no range has clv0 = body = 0. A split by tick size is planned (no verdict).
- **I1 on these rows** (`../ind-vwap/NOTES.md`): WEAK; `ret1` alone +0.0624% (t 9.2); the v2-like FULL +0.3136% over the base rate; 13 extra columns cost -0.0194% and scrambled dummy columns cost -0.0145% (over-fitting, not harm); the check "adds beyond the last bar's move" mattered.
- **In the code** (rules read, no outcome):
  - `mcf/features.py` has no bar-shape column. `mcf/research/setup_lab.py` (lines 79-80) builds `upper_wick`, `lower_wick` = wick share of the **5-minute** decision bar (missing when the bar has no range); `mcf/research/arena/indicators.py` registers both ("struct"). The Setup Generator (`mcf/research/generator/spec.py`) can pick them as a trigger (`UpWick`, `LowWick`, condition ">= cut").
  - In the account configs today, 13 different GEN setups carry a wick condition (11 `upper_wick >=` 0.33 / 0.44 / 0.59 / 0.71, 2 `lower_wick >=` 0.33), mostly in the Setup Generator account; counted on names only, no trade looked at.
  - No Live rule reads close location, a streak count, an inside / outside bar, an engulfing bar or a pin-bar flag by name. Several opening-range classes read the COLOUR of the opening candle (`setups.py`, `beginner_setups.py`, `research_setups.py`: "close > open" of the 09:30-09:44 / first-range candle) and the `buyPressure` column is close-location based (I6 covered it).
- **These bars are not a virgin holdout.** The test months were used by the Hunch studies and by I1-I11. The setup holdouts Apr-Jun 2026 and 09-16..10-05 2026 lie inside them (no setup is chosen here; the T3 screen leaves them out). The live v2 guesses of 12-10..12-31 were scored by earlier Explorer runs for other indicators.
- Looked at while planning, no outcome attached: file layouts, rule texts, setup names, and the self-test of `code/build.py` on the last 3 sessions (shapes, value ranges, identities with v2's own inputs, a plain-loop recomputation, a cut-off test).

## Data
- **2-year backtest bars:** 1-min SIP, split-adjusted, Hunch's 200 names, 2025-03-03..2026-12-31 (462 sessions; starts after the locked block, which is never read). First 24 sessions are warm-up: the pack holds about 438 sessions, 2025-04-04..2026-12-31.
- **Rows:** Hunch's 3-min bars closing 09:51..15:51 that had a trade, with a next bar that had a trade. **Label M1:** next close > this close, a tie = no.
- **Folds** (`ielib.Pack.folds`, unchanged): test months 2025-09..2026-12, **336 sessions, 16 full months**; fit on up to 240 sessions strictly before the month.
- **Parity check before any other fit:** FULL scored on I1's 332 sessions is printed next to I1's +0.3136%. Outside +-0.0005 points: look for a build bug first; if the cause is refetched bars, every T2 sentence carries both numbers.
- **Live** (run kind "paper"): closed trades 2026-10-06..2026-12-31, LR8 costs (`mcf.costs`), Graveyard always separate. **2-year screen:** see T3.
- Caveats as I1: the 200 names were picked on late-2026 liquidity; features are stored as float16 (categories are whole numbers and survive it).

## The 16 readings
Built by `code/build.py` + `code/mslib.py` as committed with this plan (the docstring of `mslib.py` repeats these definitions; `mslib.ms_feats` is the one function for the pack and for T3).
**Every reading at bar b's close uses only that session's 3-min bars up to b** (Hunch's own bars; a bar with no trade carries the last close, so it is an unchanged close with no range). Nothing from the prior session enters; `ms_pin` also uses Hunch's ATR(14) at bar b.
Per bar: rng = high - low; clv = ((close - low) - (high - close)) / rng; uw = high - max(open, close); lw = min(open, close) - low. d = sign(close - previous close).

**(a) The last bar — all six are Hunch v2's own inputs, scored as they are.**

| Reading | What it is |
|---|---|
| `clv0` | close location of the last bar, -1 (at the low) .. +1 (at the high); 0 if no range |
| `body` | (close - open) / rng, -1 .. +1 |
| `uwick` | upper wick share, uw / rng, 0 .. 1 |
| `lwick` | lower wick share, lw / rng, 0 .. 1 |
| `clv1` | close location of the bar before |
| `m_last_clv` | close location of the last 1-minute bar inside the 3-minute bar |

**(b) The last 3 bars** (H3 / L3 = highest high / lowest low of the three).

| Reading | What it is |
|---|---|
| `ms_clv3` | mean close location of the last 3 bars |
| `ms_body3` | 3-bar body over 3-bar range: (close now - open two bars ago) / (H3 - L3) |
| `ms_pos3` | close location inside the 3-bar range: ((close - L3) - (H3 - close)) / (H3 - L3) |
| `ms_wick3` | net lower-wick share: (sum of the 3 lower wicks - sum of the 3 upper wicks) / (sum of the 3 ranges); above 0 = lows were rejected more than highs |

**(c) Streaks** (counted inside the session, ending at this bar).

| Reading | What it is |
|---|---|
| `ms_streak` (category) | signed count of closes in a row in one direction: +n after n up closes, -n after n down closes, 0 if the last close did not change; clipped at +-8 |
| `ms_hhll` (category) | (bars in a row with a higher high) minus (bars in a row with a lower low); clipped at +-8 |
| `ms_updn5` (category) | up closes minus down closes over the last 5 bars, -5 .. +5 |

**(d) Bar patterns against the previous bar.**

| Reading | What it is |
|---|---|
| `ms_inout` (category) | +2 outside bar (higher high AND lower low) that closed up, -2 outside bar that closed down, +1 inside bar (high not higher, low not lower) that closed up, -1 inside bar that closed down, 0 neither or close = open |
| `ms_engulf` (category) | +1 bullish engulfing (previous bar down, this bar up, open <= previous close and close > previous open), -1 bearish engulfing (mirror), 0 otherwise |
| `ms_pin` (category) | wick rejection: +1 if the lower wick is at least 2/3 of the range (hammer), -1 if the upper wick is at least 2/3 (shooting star), only when the range is at least 0.5 x ATR(14); 0 otherwise |

- The fixed numbers (3 bars, 5 bars, clip 8, 2/3, 0.5 x ATR) are the usual textbook forms, set now; no variant of any of them is scored.
- Not 16 independent ideas (see "known by construction"); Holm and the queue bar treat them as 16, the strict side. Missing = its own cell in `Bin1`, the mean in the logistic parts. Categories enter the T2 models as ordered numbers.
- `at_hi`, `at_lo` and `pressure` are v2's own too; they are removed in NOMICRO but not scored alone (`at_hi` / `at_lo` are the two ends of `clv0`; `pressure` was scored by I6).

## Statistics (all tests)
- As I1: skill = 100 x (1 - loss / reference loss), Brier (**primary**) and log-loss; 95% CI clustered by day (`ielib.skill`), with the best day's share and the value without it and without the top 2 days; the day-and-ticker t next to each primary.
- **T1 multiple testing:** two-sided p from the day-clustered t (335 df), positive skill required. Holm across the 16 (first step |t| >= 2.98). **Queue bar: t >= 3.73**, the same as I1.
- Every fit runs once with the settings below. A bug fix after a result exists goes in AMENDMENTS.md with both numbers. Anything not in this plan is marked [added] and counted.

## T1. Each reading alone
As I1: `ielib.Bin1`, 20 training-quantile bins, k = 2000, the 6 categories as categories, all training rows; against the training base rate: Brier and log-loss skill, hit rate next to the majority rate, ECE, calibration slope. The direction of each reading's link (up-rate in the top cells against the bottom cells) is printed: continuation or reversal.
Splits (no verdict): the 5 time buckets; hindsight SPY day type (terciles on the 336 test sessions); tick size (training terciles of `tick_bp`).
- **Controls (counted, 2):** `ret1` alone; the per-ticker base rate.
- **For all 16 (counted, 4 each):**
  1. **First-minute (bounce) label:** refit on "next bar's close > the close of its own first minute".
  2. **Over `ret1` ("adds beyond the last bar's move"):** 20 `ret1` bins x the reading's cells, k = 2000, against the `ret1`-only table. Planned because I1 found it matters; here it matters more, since body, close location and streak all carry the last bar's direction.
  3. **Over the ticker rate:** p = logit(ticker rate) + logit(Bin1) - logit(base), against the ticker rate.
  4. **Tie check:** refit and scored on rows whose next close changed (zero-range bars and ties cluster on low-priced names).
- Holm over 16 is printed for each check table. None changes the verdict, but **every sentence about a T1 pass carries those four numbers and the value without the top 2 days.**
- **Label fixed now:** if no reading passes Holm in the over-`ret1` table, a WEAK is written "WEAK (last bar's move only)"; if none passes on the first-minute label, "WEAK (bounce)". Scoreboard cell: best of 16 alone and best of 16 over `ret1`, side by side.

## T2. On top of Hunch v2
Same v2-like model, settings, 1.0M training rows and seed 0 as I1 (micro half = mean of HistGradientBoosting and `ielib.LR`; context half = `ielib.LR` with ticker intercepts; logit mean).

| Version | Inputs |
|---|---|
| FULL | as v2 |
| **NOMICRO** | FULL minus v2's nine own micro-structure inputs: `clv0`, `clv1`, `body`, `uwick`, `lwick`, `at_hi`, `at_lo`, `m_last_clv` (micro half), `pressure` (context half) |
| NOMICRO-WIDE | NOMICRO minus `cbv_bp`, `cbv_z`, `clvflow5`, `flow5` too (13 inputs). An upper limit that overlaps I6's NO-FLOW; described |
| **PLUS** | FULL + the 10 `ms_*` readings in both halves |
| PLACEBO | PLUS with the 10 scrambled by whole sessions (I2's method: one swap per fold, seed 0, training within training, test within the test month, no session keeps its own; the 10 readings and 200 names stay together). The same number of added columns with the same shape |
| L-FULL | logistic parts only |
| L-3bar / L-streak / L-pattern | L-FULL + group (b) 4 / group (c) 3 / group (d) 3 |

- **Primary: paired skill of PLUS over FULL and of FULL over NOMICRO** on the same test rows, 95% CI (verdict) and 97.5% CI printed. The L-groups only describe where a gain sits.
- Printed before any fit (input against input): the linear R-squared of each removed input on the inputs kept (NOMICRO, NOMICRO-WIDE), and of each `ms_*` on FULL's inputs.
- **Over-fitting or real harm? Fixed now, from PLUS over PLACEBO (paired) and PLACEBO over FULL:**
  - PLUS over FULL below 0 and PLUS over PLACEBO not below 0 (CI includes 0) = "costs skill the way scrambled columns do: over-fitting, no evidence the readings mislead".
  - PLUS over FULL below 0 and PLUS over PLACEBO with its CI below 0 = "worse than scrambled columns: real harm".
  - PLUS over FULL with its CI above 0 but PLUS over PLACEBO not above 0 = the verdict line carries "not told apart from scrambled columns".
  - PLUS over PLACEBO above 0 is never quoted alone as evidence of information.
- **Bounce check:** FULL, NOMICRO and PLUS refitted on the first-minute label; the same paired skills. Ties: the two primaries on rows whose next close changed (a split, no refit).
- **Forward check, scored once, no verdict weight:** logit(PLUS) - logit(FULL) from the December fold (fitted on data before 12-01) added to the logit of the REAL live `p_v2`, against `p_v2` itself. Source: `origin/mcf-data-hunch`, guesses 2026-12-10..12-31 (all sessions available, expected 15), backfill rows out. Its standard error is printed first. These sessions were scored by earlier Explorer runs for other indicators, so it can agree or contradict, not prove.

## T3. In setups
- **Reading at entry:** `mslib.ms_feats` on the traded stock's own 3-min bars (Hunch's grid, built from its 1-min bars), at the last 3-min bar that closed at or before the signal time. **Side-signed: x = side x reading** (higher = the last bars leaned the trade's way). **Primary: x1 = side x `clv0`, x2 = side x `ms_streak`.** Described: side x `ms_pos3`, `ms_body3`, `ms_wick3`, `ms_hhll`. Signals with no bar yet are dropped and counted.
- **USES bar shape** = an entry condition that is really evaluated for that setup reads the wick, body or close location of a bar: `upper_wick`, `lower_wick` (the 5-min decision bar), or any rule found on reading that tests a bar's close location, a count of bars in a row, or an inside / outside / engulfing bar. Decided by the rule that runs, not a word search. **NOT** = everything else that can be read, including opening-candle colour only (listed as CANDLE_COLOUR, a described subgroup) and `buyPressure` / flow readers (I6). Unreadable = "unknown", left out.
  Start from I5's rule file (`../ind-rs/results/t3_live_rules.csv`), re-read for setups it lacks. **`results/t3_live_rules.csv` is written and committed before any R is loaded.**
- **Decided now, on counts:** a group with fewer than 2 setups of >= 20 trades, fewer than 200 trades or fewer than 20 traded sessions = "too few to test", still counted. (About 13 GEN setups carry a wick condition, so USES may well be too few; then the NOT group and the all-setups row carry T3, and that is said.)
- **Test (as I1):** R after costs on x, both centred within setup (setups with >= 20 trades), x scaled to one within-setup sd and clipped at 5: slope in R per sd, day-clustered; top minus bottom within-setup third; AUC; how many setups lean each way. **Primary = 4 Live slopes (x1, x2 times USES / NOT), Holm over 4**, p from t with (days - 1) df.
- **Checks of the 4 primary slopes (counted, 8):** one trade per bet (same stock, side, 5-min bar); I1's same-bar-same-side control.
- **Wording rule:** "passes" only if Holm p < 0.05 on raw trades and the one-per-bet t is at least 2. A USES setup already cuts on the reading, so its x has a narrow range and a flat slope there does not judge its rule. A slope is a description; it is not a gate proposal.
- **For every Live figure:** best day's share, without the best day and the top 2 days, day t, without 2026-11-25, before / after ARENA 12-02 (described: size 0.125%, -2R per-setup stop, cost filter and SHOCK-V all start that day), and the rule-change list for 2026-10-06..12-31 from `research/ledger.jsonl`.
- **Live** and **Live Graveyard** are separate tables, never pooled. **2-year screen** separate again, never pooled: I1's recipe (every Live lab setup with its own module, first qualifying bar per stock-day, own exits, screen costs, months 2026-01..03, 2026-08, 2026-09-01..15); if the frames do not fit the disk or time budget, the same months on the 200 Hunch names, labelled so; if that fails, "not run" with the reason.

## T4. Stability
- **Months:** Brier skill per calendar month for the 16 readings, PLUS over FULL and FULL over NOMICRO. **All 16 months are full and all count.**
- **Horizon:** the 16 readings refitted on "close h bars later > this close" for h = 2 and 3, and on bar 2 alone and bar 3 alone, each against its own base rate; the h = 1 models of PLUS over FULL and FULL over NOMICRO scored at h = 2 and 3.

## Verdict rule (fixed; I1's, with NOMICRO in place of NOVWAP)
"Incremental" = PLUS over FULL **or** FULL over NOMICRO; all conditions must hold for the same one of the two.
- **STRONG** = at least one reading passes the queue bar in T1 (t >= 3.73), **and** incremental Brier skill with its 95% CI above 0 and at least **0.02%**, positive in >= 75% of full months (**12 of 16**), and it survives the bounce check (paired skill on the first-minute label, CI above 0).
- **USEFUL** = incremental CI above 0 and >= 60% of full months positive (**10 of 16**), but smaller, or partly bounce, or otherwise short of STRONG.
- **WEAK** = standalone skill only (at least one reading passes Holm in T1).
- **NONE** = neither.
- Gaps closed as I1: "partly bounce" = the first-minute skill is above 0 but its CI is not. If it is 0 or below, the gain is all bounce and cannot count as USEFUL; WEAK or NONE then applies. If log-loss has the opposite sign to Brier, STRONG becomes USEFUL.
- The setup result (T3) is printed next to the verdict and cannot raise it. Labels, qualifiers, controls, placebo rows, splits and the forward check are printed next to it and never raise or lower it.

## Planned configurations
| Test | Always scored | Count |
|---|---|---|
| T1 | 16 readings + 2 controls + 16 x 4 checks (bounce, over `ret1`, over ticker, tie) | 82 |
| T2 | 9 versions (FULL, NOMICRO, NOMICRO-WIDE, PLUS, PLACEBO, L-FULL, 3 L-groups) + 3 bounce refits + 1 forward | 13 |
| T3 | 6 readings x 2 groups x (Live, Graveyard, screen) = 36; + 4 primary slopes x 2 checks = 8 | 44 |
| T4 | 16 readings x 4 = 64; + 2 comparisons x 2 horizons = 4 | 68 |
| **Total** | | **207** |

Splits of the same predictions (time, day type, tick size, months, sub-windows, CANDLE_COLOUR subgroup rows of the same fit), day removals, before / after dates and companion metrics of the same fit are not extra configurations. Dropped or failed ones are still counted. Skeptics' checks are counted on top and labelled.

## Changed or filled in against the brief
- 16 readings: 6 of v2's own + 10 new. Family (a) is entirely v2's own; no new single-bar form is added because body, wicks and close location of one bar are already all there.
- **16 full months:** the 75% and 60% bars are **12 of 16** and **10 of 16**.
- NOMICRO has 9 inputs (`at_hi`, `at_lo` and `pressure` are removed but not scored alone).
- The scrambled-columns control is the whole-session PLACEBO of I2-I11 (same column count as PLUS).
- Added to the brief's T1 from the start: the over-ticker table and the tie check for all 16, and the tick-size split.
- `ielib.py` is I1's file, unchanged. The pack has no VWAP variants and no extra files; `mslib.py` holds the reading definitions so T3 uses the same code.

## Not allowed
As I1: no tuning after a result, no threshold, bucket, bar count or band picked from the tables, no change to Hunch v2 (a side-by-side shadow variant needs the owner), no locked block, no orders.
And (rule 26): **no gate, filter, switch or per-setup Live filter proposal from a bar pattern, a streak or a close location, for any setup or group, whatever T3 shows.** PROPOSALS goes only to the Hunch synthesis.
