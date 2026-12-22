Educational only — not financial advice.

# BLR-1222 addendum to PREREG.md (written after the skeptic code audit, BEFORE any scoring)

A separate skeptic agent audited code/features.py and code/score.py rule by rule (truncation test: signals recomputed
with the data cut at 16 intraday points on AAPL / SPY / MARA were identical to the full run on every code: no look-ahead).
Changes and labelled deviations, decided before scoring:

- **A1 (data hygiene, all ideas):** 2025-03-03, the first session after the locked gap, is excluded from every idea:
  its "prior session" is 2024-10-31, which makes fake gaps / prior-day levels (e.g. SMCI +45% "gap"). FIT loses one session.
- **A2 (I30):** the daily return across the gap (2024-10-31 -> 2025-03-03) is set to missing in the 60-day beta; beta is
  undefined until 40 daily returns exist (no I30 trades in 2024-10 / early 2025-03).
- **A3 (memory):** score.py reads the signal files month by month (no change in results).
- **Labelled deviations kept as built (not re-run):** I01 compares the prior range with the 7 (4) sessions before it,
  i.e. NR8 / NR5 rather than NR7 / NR4; I14 value area = central 70% of 1-minute volume by typical price (not built around
  the POC); I14 / I15 / I21 "within 0.05 ATR" has no lower bound (a stab through the level counts); I24 "two lows" are any
  bars' lows near VWAP (not swing lows), so it behaves like a VWAP-hover breakout; I29 trigger window starts at the bar
  ending 10:05; I18 dip depth measured on closes. ETB is a 2026 snapshot applied to all history.
- Locked block: no 2024-11..2025-02 data exists in this container (asserted on bars, signals, frames and trades).
