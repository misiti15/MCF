Educational only — not financial advice

# I3 pre-registration: relative volume / cumulative volume against normal (Indicator Explorer, 2026-12-28)

**Question.** Does unusual volume in a stock help guess Hunch's next 3-minute bar, does it add anything to what Hunch v2 already reads, and does it separate
winners from losers in our setups? Report only: no order, setup, exit, gate or Hunch change follows from this.

**Method = I1's plan, unchanged:** `../ind-vwap/PREREG.md` (rows, label M1, folds, statistics, T1-T4 models and settings, verdict rule, "not allowed" list), with its code copied and given
new reading lists, plus the checks I2 planned from the start (`../ind-rsi/PREREG.md`). **This file states only what differs.** Where they disagree, this file wins.
Written before any volume reading was compared with any outcome.

## Known before writing (not blind)
- **Hunch v2 already has many volume inputs.** Volume size against normal: `vol20`, `vol_tod`, `xs_rank_vol` (context half), `lv_tod`, `lv_ew`, `m_last_vsh` (micro half). So "incremental" is again two questions:
  what v2 loses without these six (FULL over NOVOL) and what 13 more readings add (PLUS over FULL). `pressure`, `flow5`, `clvflow5` (signed flow) belong to I6, `ldv` and `m_n` (how liquid / how often it trades) and `lev_dv_rel` (leveraged-ETF trade) are not relative volume; all stay in every version.
- v2 has no reading of volume **since the open** against normal, and that is the one our setups call `rvol`. It is the main new thing here.
- **I1 is known on these same rows:** WEAK; `ret1` alone +0.0624%, FULL over base +0.314%, tiny edges gone after the next bar's first minute, market-wide readings over-fit, extra columns cost skill even when scrambled, Live lean hung on 2026-11-25.
- **The expected trap: ties.** Hunch counts an unchanged close as "not up". More volume means fewer unchanged closes, so volume can raise P(up) and P(down) together. That is skill at guessing ties, not direction. Checked for every reading below.
- Volume has no side. Unsigned readings can only help direction through ties or through a lean that holds on both sides; so 3 readings carry the side of the price move.
- **Reused holdout:** the test months were used by the Hunch studies, I1 and I2. Live v2 guesses of 12-10..12-24 were scored once by I1 (VWAP) and are in I2's plan.
- Looked at while planning, no outcome attached: file layouts, trade counts, symbols traded, signal times.

## The 15 readings
At bar b's close, bars <= b only; definitions are `code/build_rvol.py` as committed with this plan. "Normal" = plain mean of the previous 14 sessions (at least 5) at the same minute, as the setups' own `rvol` (`mcf.backtest.engine.SymbolHistory`).

| Reading | What it is |
|---|---|
| `vol20`, `vol_tod` | v2's own inputs: bar volume / previous 20 bars; bar volume / same bar of the previous 5 sessions |
| `q_cum14` | log of volume since the open / normal by this minute (**the setups' rvol**) |
| `q_open20` | the same for 09:30-09:49, fixed for the day (what the ORB / gap setups rank on) |
| `q_now5` | log of the last 5 bars' volume / normal for those 15 minutes |
| `q_accel` | `q_now5` - `q_cum14`: is volume running above or below its own day so far |
| `q_ratio5`, `q_surge5` | the setups' `volumeRatio` and `volumeSurge` (5-min bars), at the last 5-min bar already closed |
| `q_day` | the setups' `rvol_day`: mean `volumeRatio` since 09:50 |
| `q_trend` | the setups' `vol_trend`: mean `volumeRatio` of the last 3 bars / the 6 before (exists from 10:30) |
| `q_sgn` | bar volume / normal (cap 10), with the sign of this bar's move |
| `q_dir` | volume since the open / normal (cap 10), with the sign of the move since the open |
| `q_climax` (category) | latest event of the last 3 bars: a bar at 3x normal volume or more that closed up (+1) or down (-1), else 0 |
| `q_spy`, `q_mkt` | SPY's `q_cum14`; the median `q_cum14` of the 200 names (one value for all names) |

Not 15 independent ideas; Holm and the queue bar treat them as 15, which is the strict side. A half day counts in the norm as the setups count it.

## T1. Each reading alone
As I1 (Bin1, controls `ret1` and ticker rate, Holm over 15, **queue bar t >= 3.73**, ticker-rate second baseline for readings that pass Holm, first-minute bounce check for all 15), plus for all 15:
- **Over the last bar's move** (I2's joint-table method): 20 `ret1` bins x the reading's cells, k = 2000, against the `ret1`-only table.
- **Tie check:** the same Bin1 model fitted and scored only on rows whose next close differs from this close, against that label's own training base rate.
- Holm over 15 is printed for both. Neither can change the verdict (the rule is fixed), but **every sentence about a T1 pass must carry the bounce, `ret1` and tie numbers.**
- Described, no extra fits: next-bar up / down / unchanged share by zone of volume since the open (< 0.5, 0.5-1, 1-1.5, 1.5-2, 2-3, 3-5, > 5 times normal), and separately for names up and down since the open; full label and first-minute label.

## T2. On top of Hunch v2
Same model, settings, 1.0M rows and seed 0 as I1.

| Version | Inputs |
|---|---|
| FULL | as v2. Its skill over base must reproduce I1's +0.3136%; if not, stop and find out why before any comparison is read |
| NOVOL | FULL minus `vol20`, `vol_tod`, `xs_rank_vol`, `lv_tod`, `lv_ew`, `m_last_vsh` |
| PLUS | FULL + the 13 `q_*` readings in both halves |
| PLACEBO | PLUS with the 13 readings scrambled by whole sessions, as I2 (one swap per fold, seed 0, train within train, test within the test month, no test session keeping its own) |
| L-FULL | logistic parts only |
| L-level / L-setup5m / L-signed / L-market | L-FULL + (`q_cum14`, `q_open20`, `q_now5`, `q_accel`) / (`q_ratio5`, `q_surge5`, `q_day`, `q_trend`) / (`q_sgn`, `q_dir`, `q_climax`) / (`q_spy`, `q_mkt`) |

- **Primary (verdict): PLUS over FULL, and FULL over NOVOL.** Bounce check on FULL, NOVOL, PLUS. Forward check on Live `p_v2` as in I1 (12-10..12-24, once, no verdict weight).
- **Tie check:** the already fitted FULL, NOVOL, PLUS scored only on rows with a changed close, after one shift of the logit per version and month so that its mean fits that month's **training** up-rate among changed closes (no refit). Described.
- **Placebo, described:** PLACEBO over FULL, PLUS over PLACEBO. Neither can lift the verdict.

## T3. In setups
- **Reading at entry**, from 5-min SIP bars (split-adjusted, `code/fetch5.py`) at the last 5-min bar that had closed by the signal time:
  **`q_cum14` and log `volumeRatio` primary, unsigned** (more volume = higher x; the question is whether entries on unusual volume do better); `q_open20`, `q_surge5`, `q_accel` described. Norm needs 5 of the 14 previous sessions, else dropped and counted.
- **USES RVOL** = an entry condition that is really evaluated reads the stock's own volume size: `rvol`, `rank_rvol`, `rank_rvol20`, `volumeRatio`, `volumeSurge`, `vol_climax`, `rvol_day`, `vol_trend`, `volumeHeat`, ST triggers / filters on volume, or the heat score (marked "composite").
  Signed flow alone (`flow3`, `buyPressure`, `obv6`), VWAP, and universe filters (average dollar volume) = NOT; exits do not count; market volume only = NOT. Unreadable = "unknown", left out.
  `t3_live_rules.py` is reused: conditions read from the code, checked by shuffling the frame's volume-size columns; disagreements read by hand. **The list is written to `results/t3_live_rules.csv` before any R is loaded.**
- **Primary = 4 Live slopes** (2 readings x USES / NOT), Holm over 4. Every result also without its best day, without 2026-11-25, and before / after ARENA 12-02; one trade per bet (stock, side, 5-min bar) and same-bar-same-side control as described sensitivity.
  Within-setup sd of x is printed for USES and NOT; a setup that triggers on volume has little range left, so a flat line there does not mean its rule is useless.
- **Live** and **Live Graveyard** separate, never pooled. **2-year screen** (screen costs): **the 200 Hunch names only**, signals rebuilt from `bars1` with I1's recipe on I1's months (2026-01..03, 2026-08, 2026-09-01..15), labelled "200 names" everywhere. If it cannot be built: "not run", with the reason.

## T4. Stability
As I2: the 15 readings per calendar month (15 full months count, December shown), horizons h = 2, 3 and bar 2 / bar 3 alone, and the two primary comparisons at h = 2, 3.

## Verdict rule
I1's, word for word, with NOVOL in place of NOVWAP: STRONG / USEFUL / WEAK / NONE, bars 0.02%, 12 of 15 and 9 of 15 full months, bounce and log-loss clauses.
Not raised or lowered by the `ret1` check, tie check, placebo, T3 or the forward check; those are printed next to it. If the skill is mostly tie-guessing, the verdict line says so in those words.

## Planned configurations
| Test | Always scored | Conditional | Count |
|---|---|---|---|
| T1 | 15 readings + 2 controls + 15 bounce + 15 over `ret1` + 15 tie | up to 15 ticker second baselines | 62 to 77 |
| T2 | 9 versions + 3 bounce + 3 tie + 1 forward | | 16 |
| T3 | 5 readings x 2 groups x (Live, Graveyard, screen) = 30, + 4 one-trade-per-bet + 4 same-bar control | | 38 |
| T4 | 15 readings x 4 = 60, + 2 comparisons x 2 horizons = 4 | | 64 |
| **Total** | **180** | **15** | **180 to 195** |

Splits, monthly tables, best-day removals and companion metrics of the same fit are not extra configurations. Skeptics' checks are counted on top and labelled. The queue stood at 298 (I1) before this run; I2 is running at the same time.
A bug fix after a result exists goes in AMENDMENTS.md with both numbers. Anything else outside this plan is marked [added] and counted.
