Educational only — not financial advice.

# OV-06 "What did the big movers look like at 09:50?" — pre-registration (written 2026-12-08 before any score)

North Star: identify the day's moves beforehand. Anchor (owner 2026-11-14): decision at 09:50, features from the
09:30-09:50 bars and earlier only.

## Data
- Move Hunt catalogue `research/bdi/moves/moves.csv`, set = "all" (top 25 long + top 25 short per day), sessions
  2026-10-29..2026-12-03 (22 sessions; 12-04 / 12-07 are past the end of the stored 1-minute cache and are dropped).
- Bars: the stored Alpaca SIP 1-minute RTH bar cache (the 2-year backtest cache, `wbt cache_hist`, 1,226 names, through
  2026-12-03). Source label: "1-minute bar cache, live-period sessions" (bar data, not Live trades). Movers outside the
  cache are counted and excluded.
- Premarket volume: Alpaca GET 1-minute SIP bars 04:00-09:30 for the universe (dates are outside the locked block);
  dropped if the fetch fails. Earnings: `swarmlib.earnings()` react dates. Sector ETF: research/rework/web_families/
  sector_map.json (299 names; others missing). Short float proxy: FINRA short volume ends 2026-10-09 -> not available.

## Universe and labels
- Universe per day: cache names with price >= $5 and ADV20 >= $95M (prior 20 sessions, the Move Hunt floor), excluding
  ETFs in the sector list / index ETFs (SPY QQQ IWM DIA + the sector ETFs).
- **L2 (primary, actionable)**: Move Hunt definition anchored at 09:50: from the 09:50 decision price (close of the 09:49
  bar) the max high (long) / min low (short) over the next 90 minutes, in daily ATR14 units; top 25 long + top 25 short
  per day = movers (a name can be both; label = either).
- **L1**: catalogue membership (moves.csv set all, either side, any decision time).
- Non-movers: every other universe name the same day (a superset of a matched random sample).

## Features (known at 09:50)
abs gap % (open vs prior close); gap in ATR; 09:30-09:50 range / ATR; abs 09:30-09:50 return / ATR; RVOL at 09:50 (cum
volume 09:30-09:50 / mean of the same over the prior 20 sessions); abs distance from session VWAP at 09:50 in ATR;
prior-day range / ATR; ATR % of price; premarket volume / ADV20 (shares); earnings react date today or yesterday (binary);
abs sector-ETF 09:30-09:50 return % (mapped names). 11 features.

## Method (out of sample by date)
Sessions sorted; first 11 = FIT, last 11 = TEST. On FIT pick each feature's orientation (high or low decile). Score =
per-day cross-sectional decile (top 10% of names each day by the oriented feature; binary earnings = flag set). Precision
= mover share in the top decile; lift = precision / base rate (mover share of the whole universe that day), pooled over
TEST days; day-clustered t of (daily precision - daily base). Also one combined score = mean per-day percentile rank of
the 3 best FIT features (chosen on FIT only).
Configs: 11 features x 2 labels + combined x 2 labels = 24.

## Verdict
PASS if >= 1 feature (or the combined score) gives >= 2x base rate on TEST for L2 with day-clustered t >= 2 and the same
orientation as FIT; PROMISING if >= 2x on one label only or t in [1.5, 2); FAIL otherwise. Analysis only; any setup idea ->
research/backlog.jsonl status idea, tags ["overnight1207"]. Note: SWARM_1207 found SIZE (how far a name moves) predictable,
DIRECTION not; this study measures size precursors, so direction is reported only descriptively.
