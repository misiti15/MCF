# STEADY-1201 / RULES: an honest 3-6 indicator rule search

*Educational only — not financial advice.* This is research only. Nothing in config, setups, accounts, assignments or
the ledger changed, and no orders were placed. Alpaca was used only for GET market data: 5-minute SIP bars for
2026-11-05..11-27, 169 symbols. No secrets were used.

- **Pre-registration:** `PREREG.md` and `PREREG.sha256` (hashes of PREREG.md and library.py). They were pushed in
  commit c91eb01c9a before any R was aggregated, FIT included.
- **Data:** 5-minute RTH bars for a point-in-time monthly universe: the top 150 stocks by ADV plus 19 ETFs (346
  symbols in all).
  - Sessions: FIT 170, CHECK 292 (2025-10-01..2026-11-27), T2 427 (2023-01-03..2024-09-13).
  - Row counts (symbol × signal bar): 2.03M FIT, 3.48M CHECK, 5.01M T2.
  - The locked block 2024-11-01..2025-02-28 was dropped at read time and asserted absent.
  - Scratch disk peaked at about 0.7 GB.
- **Costs:** LIVE-L (`research/primshorts_1126/cells_live.json`), charged on every trade.
- **Bracket:** stop = max(ATR14 of 5-minute bars, the width at which LIVE-L's spread/fee term is ≤ 0.06R). That width
  is 82-128 bp for stocks over $20. Target 1R, time stop 60 min, flat at 15:55.
- **Configurations:** 20,000 combos evaluated in the final run. The bug-hit first run also counts, because it was
  looked at. Its random stage and beam rounds 1-2 were identical to the final run (same seed), so about **24,000
  unique combos** (40,000 evaluations). The cumulative count goes from about 10,161 to **about 34,161**.

## Verdict (failures first)
**0 of 20 finalists pass. All 20 have negative after-cost R per trade on both CHECK and T2.**
- On CHECK, R per trade runs from −0.03 to −0.13R. On T2 it runs from −0.03 to −0.15R. F07 took no T2 trades.
- No finalist meets more than 1 of the 7 bars on either block.
- **The search found nothing even in sample.**
  - No combo out of 20,000 met the pre-registered FIT eligibility: ≥ 3 trades a day and ≥ 55% green days.
  - Among the 6,848 combos with ≥ 3 trades a day, the best FIT green-day rate was **51.2%**. Only 7.1% of them had
    positive after-cost R on FIT, and their median was −0.103R per trade.
  - So all 20 finalists were "filled" under the pre-registered fallback: the best FIT day-t among combos with ≥ 3
    trades a day.
- **The reality check over the whole search says the FIT leaders are luck.**
  - White's Reality Check p = **0.616**; Hansen SPA_c p = **0.531**. Both test the best studentised daily statistic,
    3.24, across all 20,000 combos (stationary bootstrap, B = 2,000).
  - Deflated Sharpe of the best daily-Sharpe combo = 0.000. Its daily SR is 0.25, against an expected null maximum
    of 0.91.
- **Why it fails:**
  - Gross R per trade out of sample is about −0.04 to +0.08R.
  - LIVE-L costs about 0.10-0.11R per trade, even with the wide stop.
  - Random entries at the same bars cost about −0.03 to −0.14R.
  - This matches turns_1130 and edgehunt: gross is about 0, and costs are the wall.
- **Green days are structurally out of reach for these rules.**
  - The condition combos fire in clusters, on 5-30% of sessions, and stay silent on the rest.
  - "Green daily" needs a signal that fires every day and wins most days. No combination of these 30 conditions does that.

## Best finalists (after costs, LIVE-L)
| | FIT avg / t / trades a day | CHECK avg / t / green days / green weeks / trades a day | T2 avg / t / green days / green weeks / trades a day |
|---|---|---|---|
| F06 L: EMA20 slope ≥ 0.3, SPY below VWAP, breadth ≥ 0.6, range ≥ 1.5 ATR | +0.127 / 2.47 / 4.7 | −0.057 / −1.50 / 6% / 20% / 2.4 | −0.040 / −1.15 / 4% / 16% / 3.5 |
| F04 S: EMA stack down, day move ≤ −0.5 DA, rvol ≥ 1, breadth ≤ 0.3, 14:05-15:30, gap up ≥ 0.5 DA | +0.321 / 2.78 / 3.5 | −0.027 / −0.33 / 8% / 20% / 1.5 | −0.083 / −1.76 / 7% / 24% / 1.9 |
| F01 L (best FIT t): day move ≥ 0.25, dip from high ≥ 0.75 DA, gap down, flush, ATR ≥ 2% | +0.297 / 3.55 / 3.6 | −0.124 / −2.61 / 11% / 31% / 0.9 | −0.070 / −1.84 / 9% / 25% / 0.7 |

All 20 finalists are in `out/tables.md`, with every pass-bar metric on CHECK and T2 and the 5 closest. The 5
closest, by the mean of CHECK and T2 R per trade, are F06, F04, F12, F08 and F15.
- Every one misses every bar except, in some cases, "beats random". F04 on CHECK, and F08 on both blocks, beat the
  random p95 while still losing money.
- The smallest shortfalls:
  - F04 CHECK −0.027R (t −0.33, about 3.75 t short of the bar);
  - F06 T2 −0.040R.
- Green days run 4-33%, against a 60% bar. Green weeks run 10-41%, against 70%. Positive months run 0-43%, against 75%.

## What the search says about indicator families
These are FIT only and descriptive: the top 200 by FIT t among combos with ≥ 3 trades a day.
- **Trend** appears in 88% of them (69% of all combos). Day move TR4 and the EMA stack TR3 lead.
- **Market** appears in 74% (76% of all). Breadth MK4 is in 49%, against 20% of all combos.
- **Volume** 52% (43%), **gap** 50% (41%, gap-against GP2), **speed** 50% (54%; bar range SP3), **time** 44% (13%;
  mostly the afternoon windows).
- **Mean reversion** 14% (47%) and **breakout** 8% (27%) are under-represented. RSI, %B and VWAP-stretch conditions
  almost never reach the top.
- None of these preferences survived out of sample, so they are not evidence of an edge. At most they show where the
  FIT noise was largest.

## Self-check
- **Lookahead.**
  - Every feature uses bars up to the signal bar's close. Entry is at the next bar's open.
  - Daily ATR and gap come from prior sessions. Relative volume uses the prior 20 sessions at the same bar.
  - Breadth and SPY/QQQ use the same bar's close.
  - Inside a bar the stop is taken first, and gaps through the stop fill at the open.
- **Overlapping trades:** one open trade per symbol per rule. Same-day correlation is handled by day-clustered t and
  by daily-series bootstraps.
- **Survivorship:**
  - The cache pools (469 names for T2, 1,226 for FIT/CHECK) were assembled later. The point-in-time ADV ranking cannot
    undo that.
  - The short easy-to-borrow flag is a 2026-10 snapshot.
  - Both effects most likely flatter results, and the results are still negative.
- **Data snooping:**
  - The budget was fixed in advance. The Reality Check and SPA cover the full search.
  - CHECK and T2 were each scored once. Bonferroni ×20 was applied (raw t ≥ 3.42 needed); it did not matter.
- **Bug, disclosed.**
  - In run 1, the day-t exploded (about 1e16) for combos whose trades all fell on one day, and the beam chased them.
  - The fix was a numerical guard: t is undefined with fewer than 2 trade days or zero se. The search was then re-run
    with the same seed and budget. Run 1's outputs are kept in `out/run1_buggy/`.
  - Run 1 selected nearly the same finalists (17 of 20 rule strings appear in both).
  - Design weakness: few-day combos with huge t still drew beam parents, which wasted part of the beam budget.
    The finalist rule (≥ 3 trades a day) was not affected.
- **Other caveats:**
  - Half-days, such as 2026-11-27, include post-13:00 prints in both the cache and the fetched bars.
  - LR8 was not computed.
- **Rule-change context:** none applies. This is a backtest of new rules; live ledger changes do not affect it.

## Round 2 plan (owner update 2026-12-01: keep going; rigor unchanged)
**What round 1 teaches.** Per-trade gross on these 30 conditions is about 0 ± 0.08R, and costs are about 0.10R.
Adding more conditions of the same kind will not clear that wall. Round 2 needs new information, or a cheaper fill.

**Larger library.** Roughly 70 conditions. It keeps round 1's 30 and adds these families:
1. **Sector:**
   - stock vs its sector ETF since the open, and over 5 days;
   - the sector ETF's own VWAP side and trend;
   - sector rank within the 11 SPDRs.
2. **Universe breadth, extended:**
   - the advance/decline share since the open;
   - the share of names at new 30-minute highs or lows;
   - the change in breadth over 30 minutes.
3. **VIX/VXX state:**
   - VXX vs its VWAP and its day change;
   - VXX vs its 20-day level (calm / normal / stressed);
   - the direction of the intraday volatility trend.
4. **Cross-asset:**
   - TLT, UUP and HYG side vs VWAP and their day move;
   - the HYG−TLT risk-on spread;
   - GLD.
5. **Prior-day and multi-day:**
   - position vs the prior day's high, low and close;
   - prior-day range and close location;
   - 2-5-day returns, an NR7 day, an inside day;
   - distance from the 20- and 50-day averages;
   - days since a 20-day high.
6. **Opening range:**
   - the 5, 15 and 30-minute OR width in ATR;
   - a break of, or a fail at, the OR high or low;
   - distance to the OR midpoint.
7. **Cost-aware limit entries.** These change the fill, not the signal:
   - a limit at the signal close −0.1 or −0.2 ATR, valid 2 bars;
   - charged at the LIVE-L target cell, which is cheaper;
   - only the trades that fill count;
   - adverse selection is measured against the market-entry twin.
- Also tested: a daily-level signal that fires on most days (a cross-sectional rank: the top/bottom k names each day
  by a score) instead of sparse AND-combos. Round 1 shows sparse combos cannot be "green daily".

**The honest split design.**
- **FIT (2024-10 + 2025-03..09):** iterate freely. Every look is logged, and every combo counts toward the configuration total.
- **Internal walk-forward inside FIT:**
  - rolling 3-month fit → 1-month test, 7 folds;
  - a candidate must be positive after costs in ≥ 5 of 7 folds, and on the pooled out-of-fold days, before it can be
    nominated.
  - The Reality Check / SPA is run on the out-of-fold daily series of everything tried.
- **Freeze:** at most 20 nominees in a pre-registered file (rules, bracket, pass bar), committed and hashed.
- **CHECK, then T2:** each touched once, with Bonferroni over the nominees and the same 7 bars as round 1. No
  re-tuning after a touch. A rework becomes a new lineage, under rule 18's rising t-bar.
- **Forward paper log:** survivors run in shadow (log-only, no orders) for ≥ 20 sessions and ≥ 60 trades, at the
  same bars, before any backlog entry.
- The locked block 2024-11..2025-02 stays sealed for the final, single confirmation.
- **Budget:** declare it up front (for example ≤ 50,000 combos) and report the cumulative count.

## Files
`PREREG.md`/`.sha256`, `common.py`, `library.py`, `daily_dv.py`, `universe.py`, `fetch_extra.py`, `build.py`,
`engine.py`, `search.py`, `score.py`, `tables.py`.

Outputs in `out/`:
- `search_out.txt`, `search_summary.json`, `search_log.csv.gz` (all 20,000 combos with FIT stats);
- `finalists.json`, `condition_importance.csv`, `oos_out.txt`, `oos_results.json`, `tables.md`;
- `run1_buggy/`.

*Educational only — not financial advice.*
