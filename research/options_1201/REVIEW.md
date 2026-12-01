# Skeptic review — options_1201 swarm (2026-12-01)

*Educational only — not financial advice.* Research review only. No orders, no API calls: every number below was
recomputed from the committed files (`edge_12day/trades.csv.gz`, `edge_37day/out/events.csv.gz`,
`options/trades.csv.gz`, `options/bs_check.csv`). The locked block 2024-11-01..2025-02-28 was not read.
Reviewer configurations: 0 new strategies scored; one *re-pricing* check (below) applied to all 22 existing configs.

## Verdict in one paragraph
The swarm's main conclusion holds and gets **stronger** under review: **no tested long-call or call-spread entry has an
edge over buying the same option on a random day, after costs.** The one "WORKS (weak)" config (#20) does not survive a
correction for model-priced fills, and two of the "tendencies" offered as watch-list ideas (ETF-only 1-2 day dip calls;
Mon-Wed entries) mostly disappear. What *does* hold: the plain mechanics (a ~0.50-delta call needs about +0.4% stock move
just to break even; longer expiry and higher delta lose less; spreads pay two spreads), and the stock-level finding that
RSI(2)-dip buying had a small, fragile 2-day edge in 2023-26 only.

## Claims that hold (recomputed)
| Claim | Swarm | Recomputed | Note |
|---|---|---|---|
| edge_12day C6 E1, CHECK+T2 n / 2-day mean | 1023 / +0.42% | 1023 / +0.419% | matches; excess vs base +0.26%, week-clustered t 1.89 (from results.json) |
| C1 E1 n / mean | 1270 / +0.40% | 1270 / +0.40% | matches |
| Survivors dead in EARLY 2016-22 | ~0 excess | C6 raw mean +0.06% (n 2439) vs +0.42% in 2023-26 | regime dependence confirmed |
| edge_37day C3 STRETCH2 pooled excess / t | +0.06% / 0.47 | +0.06% / 0.47 | matches; T2 +0.03%, CHECK +0.11% |
| Options #20 by split (signal side) | T2 +0.3 / FIT +13.7 / CHECK -1.1% | +0.3 / +13.7 / -1.1% | matches |
| #13 CHECK gap < 0 | yes | -1.7% | matches |

**Overlap/clustering was handled correctly.** Naive iid t for C6 raw 2-day return is 5.1; week-clustered is 3.1
(about 8.5 overlapping trades per week, effective n ~370 of 1023). The swarm reported week-clustered t on *excess*
returns (1.89), which is the right number. No inflated t-stats found in the reports.

## Claims that are weakened
### 1. Model-filled ("fallback") option prices are biased upward — the biggest issue
When the chosen contract did not trade in the 15:45 bar, it was re-priced by Black-Scholes at its **last known IV**.
Those trades are not random: they are disproportionately big stock moves (contracts go deep ITM and stop trading), and
the stale IV ignores the usual IV drop when a stock rallies. Test: fit option return on stock return over the *traded*
trades of the same config, then compare with what fallback trades actually booked.

| Config | Fallback actual | Predicted from traded trades at the same stock move |
|---|---|---|
| #5 (1-2d 0.50 14DTE) | +22.8% | +16.2% |
| #13 (3-7d 0.50 21DTE) | +43.6% | +23.8% |
| #16 (3-7d 0.50 40DTE) | +13.1% | +6.4% |

So the REPORT's sentence "using only fully traded trades makes every config worse, so the headline numbers are, if
anything, optimistic" is right about the direction but for the wrong reason: dropping fallback trades also drops the
winners (too pessimistic), while keeping them at stale IV overstates them (too optimistic). Re-pricing fallback trades
from the traded-trade fit (quadratic in stock return, floored at -100%) gives:

| Config | Signal mean (swarm) | Signal mean (re-priced) | Random-day mean (re-priced) | Gap / t (re-priced) | CHECK signal (re-priced) |
|---|---|---|---|---|---|
| #12 3-7d 0.70 21DTE | +2.4% | +1.3% | -2.6% | +3.9% / 0.75 | -5.4% |
| #13 3-7d 0.50 21DTE | +4.3% | +2.1% | -1.5% | +3.7% / 0.54 | -7.9% |
| #14 3-7d 0.30 21DTE | +5.8% | +4.8% | +0.6% | +4.2% / 0.47 | -8.4% |
| #16 3-7d 0.50 40DTE | +3.2% | +0.4% | -1.2% | +1.6% / 0.32 | -6.2% |
| #20 3-7d 0.50 40DTE +50/-50 | **+2.0%** | **-1.6%** | -2.4% | +0.8% / 0.22 | -5.3% |
| #5 1-2d 0.50 14DTE | -0.7% | -2.8% | -1.7% | -1.1% / -0.17 | -3.0% |
| #18 3-7d spread 21DTE | -2.4% | -6.0% | -9.1% | +3.1% / 0.83 | -10.6% |

**#20 no longer meets its own rule (mean > 0), so the swarm has zero passing option configs.** All 22 configs are
negative in CHECK after re-pricing. (This re-pricing is itself a model; treat it as a band: the truth is likely between
"traded only" and the swarm's headline.)

### 2. One-big-trade concentration (3-7 day calls)
#13 signal side: the top 5 of 354 trades are **85% of total profit**; the mean without them is +0.7% (swarm +4.3%).
Best *week* is 38% (under the 50% bar), so the week check passed while a handful of trades carry the result. Several top
trades sit on or right before likely earnings reports (e.g. META 2025-07-30, MSFT 2026-07-23, AMD 2025-08-06) —
the earnings-gap risk the swarm flagged but could not filter.

### 3. ETF-only 1-2 day dip calls ("watch-list idea")
Swarm: +4% to +12% vs -7% to -12% random, gap t 1.2-2.2, n ~42. Recomputed: of 41-43 signals, **IWM (n 17-18) carries
it**; without IWM the gap t is 0.72-0.92 (n 24-25). QQQ signal calls are negative (-5% to -9%). After fallback re-pricing
#5 ETF-only drops from +10.4% to **+2.7%** (random -11.5%). It is a post-hoc subset chosen after ~44 pre-registered
configs across the swarm (12 + 10 + 22) plus many descriptive cuts; the multiple-testing bar is about t 2.75. Not an
idea to act on; at most a forward-only paper watch with a pre-set rule.

### 4. Mon-Wed vs Thu-Fri entries
#16 signal side Mon-Wed +7.3% vs Thu-Fri -1.4% — difference t **1.06**, and the random-day control shows the *opposite*
sign (-0.8% vs +1.6%). Not supported; drop it as a claim (the weekend-decay literature is real, this sample does not show it).

### 5. Black-Scholes model check / T2a 2023 "looks strong"
On the real-price period the RV-based model (sigma = RV20 x name IV/RV ratio) **overstates signal-side call returns** for
short-dated 1-2 day holds by +3.7 to +8.4 points (#1-3), because IV after a dip is above the name's normal IV/RV ratio
(signal entries IV/RV20 median 1.19 vs 1.09 on random days for #5) — the variance-risk-premium bias the brief warned
about. For 3-7 day calls the model inflates the *gap* (e.g. #13 model gap +9.4 pts vs real +4.9). The 2023 (T2a)
model-only "+10% to +50%" signal figures should be read as inflated by several points and are rightly unscored.

## Other checks
- **Lookahead (mild, disclosed):** E1 uses the daily close both to define the signal and as the entry price; the options
  study enters at the 15:45-16:00 vwap while the signal uses the 16:00 close. E2 (next open) bounds it at about -0.1%.
  Not enough to change any verdict, but any live version must decide at ~15:45 with that bar's price.
- **Costs:** spreads are one 15:24 ET snapshot on one day, applied at ATM % to every delta. 0.30-delta OTM calls have
  wider % spreads in the snapshot (e.g. AAPL 31-50 DTE 7.3% vs 4.9% ATM); the x1.5 stress roughly covers it. vwap is
  treated as mid, which can be off in either direction. Costs are not too low; if anything fair.
- **Survivorship:** universes are today's blue chips (NVDA, META, AMD, TSLA ...). This flatters absolute call returns
  (2023-26 bull drift) but not the signal-minus-random gap, which is the verdict metric.
- **Regime:** confirmed in every layer — dip-buying pays in FIT/2025 rebound, not in CHECK for options, not in 2016-22
  for stock. Calendar years for #13 signal calls: 2024 +3.1%, 2025 +17.4%, 2026 -4.1%.
- **Multiple testing:** 44 pre-registered configs across the three scoring studies (+ subsets). Best t anywhere is 1.96
  (stock-level C1). Nothing clears its bar.
- **Rule-change context:** no MCF live rule/config change applies; this is standalone research on daily/15-min bars.

## Bottom line for the owner
With MCF's current signals, buying calls (or call spreads) for 1-2 or 3-7 days does **not** beat buying the same option on
a random day, and after fixing the fill-pricing bias every config loses money in the most recent period (CHECK).
What survives as useful *how-to* knowledge: pick expiry >= 3x the hold, prefer ~0.60-0.70 delta over cheap OTM, avoid
holding through earnings, use liquid names (SPY/QQQ/IWM, mega-caps), and know that a 0.50-delta call needs ~+0.4% just
to break even. Those are risk-control rules, not an edge.

*Educational only — not financial advice.*
