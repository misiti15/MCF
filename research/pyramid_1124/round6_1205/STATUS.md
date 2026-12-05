# Pyramid Round 6 — interim STATUS (2026-12-05 ~03:55 ET; first version 03:10 ET)
Educational only — not financial advice. Research only (no config / ledger / assignments / accounts / orders).
Locked block 2024-11-01..2025-02-28 never read (frames by month, 1-minute walk and rv/personality tables through the
pyarrow locked filter, daily tables through `r6lib.read_daily`). Disclosure: once, in a smoke test at ~01:20 ET, the
2024-26 daily table was loaded whole (it holds locked rows); locked rows were dropped before any feature was computed
and nothing from them was used or shown; since then it is read only through the filter.

## STEP 1 — done
bench_cache built 01:21 ET: t3 (2021-01-04..2022-12-30, 465 names), t2 (2023-01-03..2024-09-13, 472 names), frames +
context + daily + head rows; READY written and both waiting agents told.

## STEP 2 — mechanism census so far
Pre-registrations (all committed + pushed before the configs they cover were scored): PREREG.md (29), ADD-A (6),
ADD1 refinement (8), ADD-B (4), ADD-C (6, stricter finalist bar), ADD-D (4), ADD2 refinement (4), ADD3 (2; family X
went to 4 refinements, above the 2-per-family cap — disclosed), ADD-E (2), ADD-F (4), ADD-G (4). **73 configs tried.**

- T3 (mining): median gross +0.012R per trade over the 68 configs with >= 50 trades; 8 reach gross >= +0.15.
- T3 finalists: 7 (E1, E1a, E1b LETF-L; K1 TOW-S; I1b GFILL-S-spy; X1a, X1b EXT-S). **All 7 fail on T2** (LIVE-L:
  E1 -0.370, E1a -0.685, E1b -0.390, K1 -0.124, I1b -0.147, X1a -0.007, X1b +0.011 but w/o best day -0.041).
- 2024-26 check: E1 +0.050 (FIT +0.386 / CHECK -0.382), K1 -0.069, I1b -0.191, X1a/X1b FIT -0.57 / -0.47.
- ADD3 cost variants of X1b (R = 0.5 ATR): T2 -0.172 / -0.158 -> wider R lowers gross (the edge is front-loaded).
- **BENCH PASS: 0 of 73.** No deploy stub.

Honest read so far: on this ~470-name liquid universe, new intraday mechanisms (day-2, sector lead-lag, VWAP bands,
last-hour momentum, LETF rebalance, catalyst gaps, shock bars, NR7, gap fill, first pullback, tug-of-war, 3-day
reversal, index momentum, idiosyncratic reversion, turn-of-month, 120-day breakouts, pre-FOMC, stocks in play,
over-extension, news gaps vs sector, pre-holiday, intraday personality, OR compression, trend-day persistence) show
~0 gross edge out of the mining window. The only cross-window positive GROSS is the over-extension short (X1a/X1b
gross +0.17..+0.19 on T2) and it dies on LIVE-L costs and in 2025. Work continues to 05:15 ET.

## Update 03:55 ET
- Census closed at 73 configs (ADD-E pre-holiday, ADD-F intraday personality, ADD-G OR compression / trend-day added
  after the 03:10 note: all T3 gross <= +0.06, no finalist). **BENCH PASS still 0 of 73; no deploy stub.**
- REPORT.md drafted (finalist cards, every T3 line, families, data gaps, next steps).
- Running: a registered DIAGNOSTIC (PREREG_DIAG.md, no selection) of all 73 configs on 2024-26 split by names in vs
  outside the ~470-name bench list, to see whether the wider universe carries more gross edge.

## Final (04:05 ET)
Diagnostic done: names outside the bench list show no more gross edge (median +0.002 vs +0.014). Final: 73 configs,
0 BENCH PASS, no deploy stub. See REPORT.md.
