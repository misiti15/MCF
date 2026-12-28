Educational only — not financial advice

# I2 pre-registration: RSI (2, 5, 14; level and turn) (Indicator Explorer, 2026-12-28)

**Question.** Does a stock's RSI help guess Hunch's next 3-minute bar, does it add anything to what Hunch v2 already reads, and does it separate
winners from losers in our setups? Report only: no order, setup, exit, gate or Hunch change follows from this.

**Method = I1's plan, unchanged:** `../ind-vwap/PREREG.md` (rows, label M1, folds, statistics, T1-T4 models and settings, verdict rule, "not allowed" list),
with its code (`../ind-vwap/code/ielib.py`, `t1.py`, `t1_added.py`, `t2.py`, `t2_score.py`, `t3_live*.py`, `t3_screen.py`, `t4*.py`) copied and given new reading lists.
**This file states only what differs.** Where the two disagree, this file wins; anything not covered here follows I1.
Written before any RSI reading was compared with any outcome.

## Known before writing (not blind)
- **Hunch v2 already has two RSI inputs,** `rsi14` and `rsi5` (3-min closes, Wilder), both in its context half. Its micro half has none.
  So "incremental" is again two questions: what v2 loses without them (FULL over NORSI) and what 13 more readings add (PLUS over FULL).
- **I1 results on these same rows are known:** verdict WEAK. The last bar's own move (`ret1`, +0.0624% skill) explained the fresh-event reading, the tiny edges were gone after
  the next bar's first minute, market-wide readings over-fit, extra columns cost skill even when scrambled, and the Live lean hung on 2026-11-25. FULL over base was +0.314%.
- RSI is built from recent bar moves, and short RSI (2, 5) is largely the last bars' move. A standalone RSI skill that is only `ret1` in another form is the expected trap, so that check is planned here, not added later.
- B16 (2-year backtest): RSI turns were not worth their cost over 15-120 minutes. A next-bar lift is guess quality, not a trade.
- **Reused holdout:** the test months were already used by the Hunch studies and by I1. Only the Live v2 guesses of 12-10..12-24 are later than v2's fit, and I1 has scored them once for VWAP.
- Looked at while planning, with no outcome attached: each reading's own distribution and missing rate, trade / signal counts, signal times, file layouts, and I1's rule table (setup names and conditions).

## The 15 readings
At bar b's close, bars <= b only; definitions are `code/build_rsi.py` as committed with this plan. RSI runs on across sessions, so the overnight gap is one of its moves.

| Reading | What it is |
|---|---|
| `rsi14`, `rsi5` | v2's own inputs: Wilder RSI on 3-min closes |
| `r_2`, `r_7` | same, length 2 and 7 |
| `r_zone14` (category) | `rsi14` cut at 20, 30, 45, 55, 70, 80 (7 zones) |
| `r_s2`, `r_s5`, `r_s14` | the RSI our setups use (`mcf.research.heat._rsi_simple`: plain averages on 5-min closes), at the last 5-min bar already closed. It can be up to 4 minutes old, as it would be Live |
| `r_slope14` | `rsi14` now minus 3 bars ago |
| `r_turn5` | `rsi5` now minus 1 bar ago |
| `r_pop5` (category) | latest event of the last 3 bars: `rsi5` went above 80 (+1) or below 20 (-1), else 0 |
| `r_snap5` (category) | latest event of the last 3 bars: `rsi5` came back above 20 (+1) or back below 80 (-1), else 0 |
| `r_div` (category) | 20-bar high without a 20-bar high in RSI(14) = -1; 20-bar low without a low in RSI(14) = +1; else 0 |
| `r_spy14` | SPY's own `rsi14` (one value for all names) |
| `r_rel14` | `rsi14` minus the average of the 200 names that traded in that bar |

These are not 15 independent ideas; many are close copies. Holm and the queue bar treat them as 15, which is the strict side.

## T1. Each reading alone
As I1: `ielib.Bin1` (20 bins, k = 2000, the 4 categories as categories), controls `ret1` and ticker rate, Holm over 15, **queue bar t >= 3.73 (15 indicators x 15 readings, unchanged)**,
the ticker-rate second baseline for readings that pass Holm, and the bounce check (first-minute label) for all 15.
- **Planned from the start, all 15: over the last bar's move.** Joint table of 20 `ret1` bins x the reading's own `Bin1` cells (missing = its own cell), each cell shrunk with k = 2000 to its `ret1` bin's rate, scored against the
  `ret1`-only table (`t1_added.py` method). Holm over these 15 is printed too. It cannot change the verdict (the rule is fixed), but **every sentence about a T1 pass must carry this number and the bounce number.**
- Described, no extra fits: next-bar up-rate per `r_zone14` zone, on the full label and on the first-minute label (I1's band table).

## T2. On top of Hunch v2
Same model, settings, 1.0M rows and seed 0 as I1.

| Version | Inputs |
|---|---|
| FULL | as v2 (I1's specification and seed). Its skill over base must reproduce I1's +0.3136% (`t2_paired.csv`); if not, stop and find out why before any other comparison is read |
| NORSI | FULL minus `rsi14`, `rsi5` (this changes only the context half; the micro half never had them) |
| PLUS | FULL + the 13 `r_*` readings in both halves |
| PLACEBO | PLUS with the 13 readings scrambled: whole sessions swapped, so each name and bar keeps its place and the 13 readings and 200 names stay together. One random swap per fold (seed 0), training sessions among training sessions, test sessions among the test month's, no test session keeping its own |
| L-FULL | logistic parts only |
| L-level / L-setup5m / L-turn / L-market | L-FULL + (`r_2`, `r_7`, `r_zone14`) / (`r_s2`, `r_s5`, `r_s14`) / (`r_slope14`, `r_turn5`, `r_pop5`, `r_snap5`, `r_div`) / (`r_spy14`, `r_rel14`) |

- **Primary (verdict): PLUS over FULL, and FULL over NORSI.** Bounce check on FULL, NORSI, PLUS. Forward check on Live `p_v2` as in I1 (12-10..12-24, once, no verdict weight).
- **Placebo, described:** PLACEBO over FULL (what 13 useless columns cost) and PLUS over PLACEBO (do the real readings beat scrambled ones?). Neither can lift the verdict: a reading that only beats noise columns is no help to Hunch.

## T3. In setups
- **Reading at entry:** the setups' own RSI, `_rsi_simple` on 5-min closes, at the last 5-min bar that had closed by the signal time. Side-signed x: **`RSI14 - 50` and `RSI5 - 50` primary**; `rsiSlope` (RSI14 now minus 3 bars ago) described.
  Positive x = the stock was already moving the trade's way.
- **RSI needs earlier bars** (15 closes for RSI14, 6 for RSI5, 18 for rsiSlope), and the Live 1-min files hold the trade's day only. Order, fixed now:
  (1) `bars1` (200 Hunch names) with full history; (2) else the previous session's file in `live1`, if that symbol is there; (3) else today's bars alone, only once they hold enough closes; (4) else dropped and counted.
  One price source per trade; the raw `live1` pair is not used across a split. No new download. Counted beforehand on Live without the Graveyard: about 98% of trades have RSI5, 89% RSI14, 85% rsiSlope.
  What is lost is early-morning entries in names outside the 200, so coverage and average R are printed by time of day for kept and dropped trades.
- **USES RSI** = an entry condition that is really evaluated reads the stock's own RSI in any form: `rsi`, `rsi2`, `rsi5`, `rsi7`, `rsiSlope`, `rsiHeat`, RSI divergence (`bull_div`, `bear_div`), the ST triggers and filters `rsi50`, `rsi14`, `rsi5`, `rsi_ext`, `rsi5_ext`, `rsi50_with`,
  or the heat score (RSI is one of its parts; marked "composite"). A name with "rsi" in it proves nothing. Exits do not count; RSI of the market only = NOT, listed. Unreadable = "unknown", left out.
  `t3_live_rules.py` is reused: conditions read from the code, then checked by shuffling the frame's RSI columns (with `rsiHeat`, `heat` and the divergence flags rebuilt from them) and seeing whether the rule changes. Disagreements are read by hand.
  **The list is written to `results/t3_live_rules.csv` before any R is loaded.**
- **Parity check before R is loaded:** for USES setups with a plain RSI level or cross condition, the share of trades whose rebuilt RSI meets that condition. If below 95%, the gap is explained before scoring.
- **Primary = 4 Live slopes** (RSI14, RSI5 x USES / NOT), Holm over 4. USES minus NOT described. **Planned sensitivity:** the same 4 with the composite (heat) setups counted as NOT.
- **Little range left:** a setup that triggers on an RSI level only enters inside a narrow band of that RSI. Its slope then says little, and a flat line does not mean the RSI rule is useless.
  The within-setup sd of x is printed for USES and NOT, and any sentence about USES carries this caveat.
- **Live** and **Live Graveyard** separate, never pooled. Every result also without its best day, without 2026-11-25, and before / after ARENA 12-02 (described); I1's list of rule changes goes next to the figures.
- **2-year screen** (screen costs): the saved I1 signals carry no RSI and the frames are gone, and rebuilding them does not fit this run's disk limit. So I1's written fallback applies: **the 200 Hunch names only**, RSI from `bars1`,
  same signals and R. That is 74,186 signals in the 246 setups that keep 20+ signals, over 92 sessions (before missing readings), about a fifth of I1's screen; labelled "200 names" everywhere and not compared one to one with I1's screen rows.

## T4. Stability
- **Months:** Brier skill per calendar month for the 15 readings (h = 1, 2, 3), PLUS over FULL and FULL over NORSI; 15 full months count, December is shown.
- **Horizon:** the 15 readings refitted on close h bars later, h = 2 and 3, **and on bar 2 alone and bar 3 alone** (planned now; [added] in I1). The h = 1 fitted models scored on h = 2 and 3 for the two primary comparisons (planned now; `t4_models.py`).

## Verdict rule
I1's, word for word, with NORSI in place of NOVWAP: STRONG / USEFUL / WEAK / NONE, bars 0.02%, 12 of 15 and 9 of 15 full months, bounce and log-loss clauses.
Not raised or lowered by the `ret1` check, the placebo, T3 or the forward check; those are printed next to it. A WEAK that comes only from readings that add nothing over `ret1` or vanish after the first minute is reported in those words.

## Planned configurations
| Test | Always scored | Conditional | Count |
|---|---|---|---|
| T1 | 15 readings + 2 controls + 15 bounce + 15 over `ret1` | up to 15 ticker second baselines | 47 to 62 |
| T2 | 9 versions + 3 bounce + 1 forward | | 13 |
| T3 | 3 readings x 2 groups x (Live, Graveyard, screen) = 18, + 4 composite sensitivity | | 22 |
| T4 | 15 readings x (h2, h3, bar 2, bar 3) = 60, + 2 comparisons x 2 horizons = 4 | | 64 |
| **Total** | **146** | **15** | **146 to 161** |

Splits, monthly tables, best-day removals and companion metrics of the same fit are not extra configurations. Later checks by skeptics are counted on top and labelled. The queue stood at 298 before this run.
A bug fix after a result exists goes in AMENDMENTS.md with both numbers. Anything else outside this plan is marked [added] and counted.
