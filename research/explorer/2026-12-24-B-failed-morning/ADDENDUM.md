Educational only — not financial advice

# ADDENDUM — changes after PREREG (B5)
1. 2026-12-24, before scoring: sessions 2026-12-02 and 2026-12-15 are dropped too. Their stored bar files stop at 12:02 and 10:43 ET (known fault, topic A17).
2. Disclosed after scoring, found by the skeptic: build_tables.py asks two things of control days that PREREG only implies: the extreme so far is at least 0.20 ATR, and SPY is not already beyond the line at bar k.
3. Known small flaws, left as they are (no verdict changes): hedged rules omit the 1.2 bp borrow on a short SPY leg (flatters losing rules); stocks with no print in the entry bar are dropped before ranking (ranking first moves TEST by at most 0.2 bp); 2026-10-29 differs by up to 0.4 bp in the rebuild (rounding of beta).
4. Backtester: `Backtester.run` was too slow for every pick, so it ran a fixed 60-name-a-day sample (12,840 trades); all picks used the same engine's `simulate()`, which matched on every sampled trade.
5. Post hoc, counted, never findings: 9 variants of T2 (weights, liquidity, thresholds, no skipped bar, no beta fifths) by skeptic 2; 9 overlapping Live cuts.
