# SMALLCAP_1205 addendum 2 — verdict state + diagnostics (2026-12-05 ~10:55 ET, before the diagnostics are run)

Educational only — not financial advice.

## Verdict state (fixed before anything below)
- Finalists after the refinement wave: **D2CL only** (D2CLa/b, LSLa/b failed the T3 finalist bar; out/t3_add1.json).
- D2CL scored once on T2 and 2024-26: T2 SC −0.336 (gross −0.223, 45 trades, day t −2.33); 2024-26 SC −0.675 (P24,
  9 trades) / −0.302 (P25, 78 trades). **BENCH FAIL. Passes: 0 of 18 configs (+ GG0 info only).** No deploy stub.

## Diagnostics (information only; nothing selected, refined or deployed from them; verdicts above are final)
- DIAG-A gross map: every config (18 + GG0) on T2 and 2024-26, all raw signals before the book filters: gross / SC
  mean, n, and day t of gross; plus the book numbers. Answers "is there any gross edge in small caps?" next to the
  round-6 bench median (+0.012R gross per trade on T3).
- DIAG-B survivorship: raw-signal gross by data source (Alpaca active list / Alpaca inactive list / corporate-action
  delisted tickers) per window.
- CHK-Q real quotes: every T3 BOOK trade (all configs) re-costed at the prevailing SIP NBBO at the entry time (start of
  the entry bar) and at the exit time (end of the exit bar; stop / target times inside a bar are unknown, so this is an
  approximation): realized quoted spread vs the frozen cell mean.
- CHK-1M: every T3 BOOK trade re-walked on 1-minute bars (same rules: entry at the first 1-minute open at/after the
  entry-bar start; stop / target / trail on 1-minute bars; stop first inside a minute; flat 15:55): gross vs the 5-minute walk.
