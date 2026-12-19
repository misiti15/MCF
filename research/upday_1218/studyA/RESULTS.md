# UPDAY-1218 Study A — "opened up and stayed up": does the up day keep going AFTER 09:50? (2026-12-19, research only)

**Educational only — not financial advice.** Market-only statistics (SPY / QQQ 1-min), no setup R, no new simulator,
no config / setup / ledger / backlog change. Pre-registered in `PREREG.md` (sha256 in `PREREG.timestamp`, written
before any score). Locked block 2024-11-01..2025-02-28 never read (dropped inside every read; daily bars for that
window came back in one range request and were deleted unread). Data: 2016-01-05..2026-12-18, SPY 2,675 / QQQ 2,672
sessions (repo caches 2020-10..2026-12-03 + Alpaca GET SIP 2016-2020-09 and 12-04..12-18). Prior close dividend-adjusted.
Splits: HIST 2016-20/09, TRAIN 2020/10-2025 (IS = HIST+TRAIN, ~2,430 days), VALID 2026-01..10-05 (190), FWD
10-06..12-18 (53). **Configs: 240** (30 states x 2 symbols x 3 horizons + 60 P(up) tests); bar t >= 3 (ref 3.31).
Cost: LR8 index round trip (market in / market out) = **2.2 bp**. All returns are measured FROM the decision time
(>= 09:50; 10:30 for 60-min states) — nothing before 09:50 is traded. Rule-change note: market-only data, no MCF rule
change bears on these numbers.

## Plain English
- **"Opened above yesterday's close and stayed there for 30 minutes" tells you the day will probably CLOSE green,
  but not that it keeps climbing from 10:00.** SPY ALL30 (above prior close every minute 09:30-10:00, 44% of days):
  closes above the prior close 79% of the time (base 55%) — that is mostly the head start. From 10:00 to the close it
  makes +1.2 bp vs +1.4 bp on all days (t -0.07), up-from-10:00 54.4% vs 54.2%. Same for GAPHOLD (gap >= 0.25% and
  held: +1.6 bp, t 0.08), AT10:00 / 10:20 / 10:30 above PC (t -0.5..0.5), plain gaps (GAP0 t -0.6, GAP25 0.4,
  GAP50 2.0 but VALID negative), "above PC at any point" (SPY t 0.85, QQQ 2.06). This matches COMPASS-5M (79%
  "close vs open" = where the day stands) and COMPASS-RD-1126 (state at entry captures a tenth of the day-type gap).
- **The one lead is a different shape: price stayed above its 09:30 OPEN the whole first 45-60 minutes (an orderly
  trend that never dipped below the open), not "above the prior close".** ~12-13% of days (~30 a year).
  | state (UP) | T | IS after-T to close (base) | IS t | VALID (t) | FWD (n) | P(up to close) IS | w/o best day | best-day share |
  |---|---|---|---|---|---|---|---|---|
  | SPY OPN45 | 10:15 | +11.4 bp (+1.6) | 2.32 | +15.2 (1.61) | +7.5 (6) | 59.5% vs 54.1% | +8.6 bp | 25% |
  | SPY OPN60 | 10:30 | +10.6 bp (+1.2) | 2.14 | +22.1 (3.21) | +13.8 (6) | 58.5% vs 54.6% | +7.6 bp | 29% |
  | QQQ OPN45 | 10:15 | +13.2 bp (+2.0) | 2.04 | +32.4 (2.38) | -44.4 (6) | 56.3% vs 55.1% | +9.8 bp | 27% |
  | QQQ OPN60 | 10:30 | +13.5 bp (+1.5) | 2.18 | +31.9 (2.38) | -3.9 (5) | 59.0% vs 55.2% | +9.9 bp | 27% |
  | SPY OPN30 | 10:00 | +8.9 bp (+1.4) | 1.90 | +8.8 (0.84) | -24.8 (8) | 58.0% vs 54.2% | +6.6 bp | 26% |
  After 2.2 bp cost: SPY OPN45 / OPN60 net +9.2 / +8.4 bp per index trade IS. Beats 98.8-98.9% of random same-size
  day sets; positive in 9/10 (SPY OPN45) and 7-8/10 years (others; 2024 Jan-Oct is the weak year). +60/+120 min also
  positive (SPY OPN60 +2.5 / +3.6 bp vs -0.3 / +0.4 base). **Below the t >= 3 bar in-sample → no PASS; it is a lead.**
- **Mirror DOWN side:** QQQ "below the open for 30-60 min" continues down in IS (to close -12..-13 bp vs +1.6;
  r120 t 3.5-3.7, the only tests >= 3) but REVERSES in VALID (t -0.5..-1.2) → **FAIL** by the fixed rule.
  Prior-close DOWN states (ALL30 / GAPHOLD) are flat after 10:00.
- **Pre-registered verdict: 0 of 240 tests PASS** (needs IS t >= 3, VALID and FWD same sign). Nothing near the bar
  on the UP side for "above the prior close" states. FWD (53 days, a falling stretch: base -18..-26 bp after 10:00)
  is too small to judge.

## How this differs from what failed before
COMPASS-LEARN / RD-1126 / DAYTYPE scored point-in-time direction (where SPY stands) and found it does not predict the
move after entry; this study agrees for every prior-close state. The OPN family is a path-quality filter (no dip below
the open for 45-60 min), measured strictly after 10:15 / 10:30, and it is the only family with a consistent sign in
IS, VALID and most years. It is still small (~10 bp on the index), so its use is as a GATE on long setups whose own
edge is larger (a long-only "orderly up morning" context), not as a stand-alone index trade (DAYTYPE: index trades
of a few bp do not survive costs).

## Suggested next step (optimistic, within the rules)
Test "OPN45 / OPN60 = on" as the pre-declared gate for the up-day long build-out in Study B: compare gated vs ungated
2-year-backtest R of existing long setups / generator longs (entries >= 10:15 / 10:30 only), counting configs and
using non-overlap day-clustered t. Generator batch rule would read: "long, entry >= 10:30, only on days SPY (or QQQ)
stayed above its 09:30 open every minute 09:30-10:29". Rule 26 (day-type switch) was flagged; owner asked 12-18.

## Files
`PREREG.md`, `study.py`, `fetch.py`, `results.csv` (every state / symbol / period: freq, means, medians, base, diff,
t, P(up), P(close > PC), w/o best day, best-day share, net of cost), `tests.csv` (240 tests, pass flags),
`random_years.txt`, `obs.csv.gz` (per-day rows).
