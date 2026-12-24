Educational only — not financial advice

# B6 proposals (nothing here is applied)

**No testing-admission candidate and no decision for the owner.** The rule fails on 2,850 new trades, so the 11-19 admission rule does not apply.

- **P1, backlog line (for the coordinating session):** `s51_earnings_gap_drift` -> status parked, 12 configs, family about 911 tries, "FAIL on the full universe 2016-2026: −0.017R, day t −1.03; gross 33 bp = cost 32 bp". Close t12 (its long half) with it: longs −0.044R, t −2.01.
- **P2, research method:** include dead tickers in long-history studies. Alpaca's asset list omits them, but the bars are there. `code/s0_dead.py` finds them in about 2 minutes (3,159 tickers).
- **P3, research method:** use recorded quotes for event-day spreads (`code/s3_quotes.py`). Typical spread at 10:00 on these stocks: 18 bp, a quarter of them above 34 bp.
- **P4, watch only:** shorts in stocks already down 10% are where the drift is (+71 bp before costs, +0.026R after, t 1.11), but the uptick rule makes the fills doubtful. Not a candidate. First answer topic B28: are our own Live paper fills on such shorts realistic?
