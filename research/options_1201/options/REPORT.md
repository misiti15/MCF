# Options translation — do the dip signals work as call trades? (2026-12-01)

*Educational only — not financial advice.* Research only: read-only Alpaca market-data GETs, no orders, no trading
endpoints, no secrets written. The locked block 2024-11-01..2025-02-28 was never requested. Rules frozen in
`PREREG.md` (commit 75dbc3405d) before any option price was fetched. **Configurations tried: 22** (+ descriptive subsets).

## Bottom line (plain words)
- **None of the 22 option set-ups beats the same option bought on a random day by more than noise.** Best gap
  t = 1.26 (bar for STRONG: 2.84). One config (#20) technically meets the pre-registered "WORKS (weak)" rule, but its
  CHECK average is negative (-1.1%) and almost all of its gain comes from FIT (2025 spring/summer rebound).
- **Calls on the 1-2 day RSI(2) dip lose money on average in every one of the 11 configs** (-0.7% to -9.7% of premium
  per trade, after costs). In this 11-name, 2024-26 sample the dip did not even beat random days in the stock itself
  (+0.33-0.37% vs +0.32-0.33% per 2-day hold).
- **Calls on the 3-7 day 2-ATR stretch are slightly positive overall (+1% to +6% of premium), but only because of FIT**;
  in CHECK (2025-10..2026-11) every 3-7 day config is negative (-1% to -7%) and the control is about as bad.
- **Debit spreads (0.65/0.30) always lose more than the plain call here** (-2% to -9%): two legs pay two spreads and the
  cap removes the big winners that pay for the losers.
- **The IV filter (IV/RV20 below the FIT median) did not help** — it made both horizons slightly worse. By IV/RV quintile
  there is no clean pattern (low IV/RV was the *worst* bucket for 1-2 day holds).
- **Rough rule of thumb from 15,000 priced trades:** a 0.50-delta call needs the stock to rise about **+0.4%** over the
  hold just to break even (spread + time decay), and the average move after these signals is about that size.
  The call then behaves like ~10-18x leveraged stock with a floor at -100%.

## What was tested
| Item | Value |
|---|---|
| Universe | SPY, QQQ, IWM, NVDA, TSLA, AAPL, MSFT, AMZN, META, GOOGL, AMD (cheapest option spreads per the data scout) |
| 1-2 day signal | edge_12day C1 (RSI(2) < 10, close > SMA50), buy at signal-day close, sell at close of day 2 |
| 3-7 day signal | 2-ATR stretch (edge_37day C3 / edge_12day C2), buy at close, sell at close of day 5 |
| Control | 2 random days per signal, same name and split, identical option rules (seed 1201) |
| Prices | Real Alpaca OPRA 15-min option bars, vwap of the 15:45-16:00 bar as mid; 2024-01-18 .. 2026-11 (T2 real part, FIT, CHECK) |
| Contract choice | Friday expiry nearest the target DTE; strike nearest the target delta (BS delta at the contract's own IV) |
| Costs | half the scout's spread x 1.5 stress on each side, each leg, + $0.05/contract/side |
| Events | 1-2 day: 149 signals / 297 controls; 3-7 day: 354 / 702 (70 event-expiries had no tradeable contracts) |

## Results — all 22 configs (real prices, pooled T2-real + FIT + CHECK)
Return = net P&L / premium paid at mid. "Per $100" = expected $ per $100 of premium (the most you can lose).

| # | Config | n sig | Avg sig | Median | Win | Worst | Per $100 | Avg random-day | Gap | Gap t | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1-2d call 0.70 7DTE | 149 | -2.1% | -10% | 43% | -95% | -$2.1 | -0.7% | -1.3% | -0.20 | FAIL |
| 2 | 1-2d call 0.50 7DTE | 149 | -4.1% | -19% | 40% | -98% | -$4.1 | +1.5% | -5.6% | -0.62 | FAIL |
| 3 | 1-2d call 0.30 7DTE | 149 | -5.6% | -34% | 34% | -98% | -$5.6 | +6.6% | -12.2% | -0.96 | FAIL |
| 4 | 1-2d call 0.70 14DTE | 143 | -1.3% | -7% | 45% | -77% | -$1.3 | -2.4% | +1.1% | 0.22 | FAIL |
| 5 | 1-2d call 0.50 14DTE | 143 | -0.7% | -10% | 41% | -82% | -$0.7 | -0.7% | +0.1% | 0.01 | FAIL |
| 6 | 1-2d call 0.30 14DTE | 143 | -0.8% | -16% | 38% | -88% | -$0.8 | +3.3% | -4.1% | -0.43 | FAIL |
| 7 | 1-2d spread .65/.30 7DTE | 149 | -6.6% | -8% | 44% | -99% | -$6.6 | -8.8% | +2.2% | 0.44 | FAIL |
| 8 | 1-2d spread .65/.30 14DTE | 143 | -6.9% | -9% | 41% | -80% | -$6.9 | -10.2% | +3.2% | 0.87 | FAIL |
| 9 | 1-2d call 0.50 14DTE +50/-50 | 143 | -5.2% | -14% | 42% | -71% | -$5.2 | -6.7% | +1.5% | 0.32 | FAIL |
| 10 | 1-2d spread 14DTE +50/-50 | 143 | -7.4% | -8% | 41% | -72% | -$7.4 | -10.4% | +3.0% | 0.85 | FAIL |
| 11 | 1-2d call 0.50 14DTE IV-filter | 55 | -9.7% | -22% | 31% | -70% | -$9.7 | -7.8% | -1.9% | -0.26 | FAIL |
| 12 | 3-7d call 0.70 21DTE | 354 | +2.4% | +0% | 50% | -98% | +$2.4 | -2.2% | +4.6% | 0.89 | FAIL (CHECK gap < 0) |
| 13 | 3-7d call 0.50 21DTE | 354 | +4.3% | -7% | 46% | -101% | +$4.3 | -0.6% | +4.9% | 0.70 | FAIL (CHECK gap < 0) |
| 14 | 3-7d call 0.30 21DTE | 354 | +5.8% | -22% | 39% | -101% | +$5.8 | +1.5% | +4.3% | 0.47 | FAIL (CHECK gap < 0) |
| 15 | 3-7d call 0.70 40DTE | 342 | +0.9% | +1% | 51% | -92% | +$0.9 | -1.0% | +2.0% | 0.49 | FAIL |
| 16 | 3-7d call 0.50 40DTE | 342 | +3.2% | -2% | 48% | -97% | +$3.2 | +0.2% | +3.1% | 0.57 | FAIL (CHECK gap < 0) |
| 17 | 3-7d call 0.30 40DTE | 342 | +3.9% | -10% | 42% | -98% | +$3.9 | +2.0% | +1.9% | 0.27 | FAIL |
| 18 | 3-7d spread .65/.30 21DTE | 354 | -2.4% | +4% | 53% | -102% | -$2.4 | -7.8% | +5.3% | 1.26 | FAIL (mean < 0) |
| 19 | 3-7d spread .65/.30 40DTE | 342 | -2.7% | +0% | 50% | -95% | -$2.7 | -5.8% | +3.0% | 0.91 | FAIL |
| 20 | 3-7d call 0.50 40DTE +50/-50 | 342 | +2.0% | +4% | 52% | -95% | +$2.0 | -1.6% | +3.6% | 0.83 | WORKS (weak) — see below |
| 21 | 3-7d spread 40DTE +50/-50 | 342 | -2.7% | +2% | 51% | -92% | -$2.7 | -5.1% | +2.4% | 0.74 | FAIL |
| 22 | 3-7d call 0.50 40DTE IV-filter | 151 | +1.3% | -2% | 48% | -83% | +$1.3 | +1.3% | -0.0% | -0.01 | FAIL |

Full per-split table (T2 / FIT / CHECK / T2+FIT / C6-only / ETF-only, with stock returns, best-week share, breadth,
fallback share): `results.csv`. Every trade: `trades.csv.gz`.

**#20 in plain words:** a ~40-day, 0.50-delta call bought at the close of a 2-ATR stretch, sold at +50% / -50% or
after 5 days. Pooled +2.0% per trade vs -1.6% on random days, but by period the signal side is T2 +0.3%, FIT +13.7%,
CHECK -1.1%; best week = 47% of all profit (just under the 50% bar); 7 of 11 names positive; gap t 0.83. This is
a technical pass of a lenient rule, not an edge.

## By period (the regime problem again) — `fig_by_period.png`
The 3-7 day calls look good only in FIT (2024-10 + 2025-03..09, the post-April-2025 rebound: e.g. #13 +35% vs +13% on
random days). In CHECK (2025-10..2026-11) the signal side is -4% to -7% for plain calls, and in T2-real (2024-01..09)
about +1%. Same regime dependence edge_12day, edge_37day and ultimate_1119 found: dip-buying pays only in some tapes.

## Entry choices — what the grid says (all within noise; read as tendencies, not rules)
- **Days to expiry:** longer is less bad. For 1-2 day holds, 14 DTE beat 7 DTE in every delta (7-DTE 0.30-delta calls
  had a -34% median). For 3-7 day holds, 21 vs 40 DTE was similar on average; 40 DTE had smaller losses per trade.
  Matches the literature: expiry at least 3x the hold.
- **Delta:** 0.70 (in-the-money) gives the highest win rate (45-51%) and smallest median loss; 0.30 (out-of-the-money)
  gives the lowest win rate (34-42%) and a mean that depends on a few big winners. 0.50 sits in between.
- **Structure:** the 0.65/0.30 call spread lost more than the plain call in all 8 spread configs (two legs = two spreads).
  Spreads did lose *less than their own random-day control* (+2% to +5% gap), the most consistent sign in the grid, but
  still below zero.
- **Exit:** +50%/-50% bracket cut the worst trades (worst -71% instead of -82%) but lowered the mean on 1-2 day holds;
  on 3-7 day holds it raised the median (+4%) but lowered the mean slightly.
- **IV filter:** no help (#11, #22). IV/RV quintiles (config 5 and 16, signal + control pooled) showed no monotone pattern.
- **Weekday:** Mon-Wed entries were a bit better than Thu-Fri for 3-7 day signal calls (+7.3% vs -1.4%, config 16),
  consistent with the weekend-decay literature, but not pre-registered as a config and not tested for significance.
- **ETFs only (SPY/QQQ/IWM, no earnings risk):** 1-2 day calls on the RSI(2) dip (configs 1-10) averaged +4% to +12% vs -7% to -12%
  on random days (gap t 1.2-2.2), but n = 41-43 and FIT was negative (-8% to -16%); IWM carries most of it. Worth a
  forward watch-list, not a rule.

## Stock vs option (same days)
Stock return per trade (costs in): 1-2 day signal +0.33-0.37% vs random +0.32-0.33%; 3-7 day signal +0.71% vs random +0.33-0.41%.
The option magnifies whatever the stock does (slope ~18x for a 14-DTE 0.50 call over 2 days, ~10x for a 40-DTE call
over 5 days) after first paying about 0.4% of stock move in spread and decay (`fig_breakeven.png`). With a stock edge
of 0-0.4% per trade, there is nothing left after that toll.

## Checks and caveats
- **Model-filled prices:** when the chosen contract had no trade in the 15:45 bar, it was priced with Black-Scholes at its
  own last implied vol (share by config 4%-80%; highest for 0.70-delta and 40-DTE contracts, spreads 23-74%). Using only
  fully traded trades makes every config worse (e.g. #16 signal -8.4% vs control -6.6%), so the headline numbers are, if
  anything, optimistic.
- **Black-Scholes model check (`bs_check.csv`):** on the real-price period the RV-based model gives similar averages to
  real prices for 14-40 DTE calls (e.g. #16: model +3.7% vs real +3.2%). On T2a (2023-01..2024-01-17, model only) it
  shows signal calls at +10% to +50% vs control +0% to +18% at sigma x1.0 — 2023 was a strong year for dip buying —
  but the band (x0.8 to x1.2) is wide and this is not scored.
- **Earnings:** no historical earnings dates under the Alpaca-only rule, so single-name holds may span reports
  (IV crush). The ETF-only line is the clean check.
- **Costs** are from a single spread snapshot (2026-12-01) x1.5 stress; real fills could be better or worse.
- **Rule-change context:** no MCF live rule/config change applies — this is a stand-alone research study on daily bars,
  separate from the live intraday setups and `research/ledger.jsonl` items.
- No re-runs after scoring; no rules changed. The chart script was edited once to fix a swapped label (no numbers changed).

## Files
`PREREG.md`, `fetch_under.py`, `fetch_opts.py`, `score.py`, `chart.py`, `results.csv`, `bs_check.csv`, `results.json`,
`trades.csv.gz`, `fig_configs.png`, `fig_breakeven.png`, `fig_by_period.png`.
Reproduce (repo root, with Alpaca market-data keys in the environment):
`python research/options_1201/options/fetch_under.py <scratch>` then `fetch_opts.py <scratch>` then `score.py <scratch>` then `chart.py`.

*Educational only — not financial advice.*
