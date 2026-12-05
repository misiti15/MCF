# Round 6 census — ADD2 refinement wave for ADD-D families (T3 only), pre-registered 2026-12-05 ~02:30 ET
Educational only — not financial advice. Written after the ADD-D T3 lines, before any T2 / 2024-26 scoring of X or Y.
ADD-D T3: X1 EXT3-S 27 trades, LIVE-L +1.818, gross +1.977, w/o best day +1.315, best day 33%, day t 1.84 — too few
trades (0.05/session, below the 50-trade mining floor and the 0.1/session bar). Y2 GAPIDIO-S gross +0.130. X2 / Y1 negative.
Refinements (<= 2 changes each; ADD-C stricter finalist bar applies):

| id | parent | change(s) | why |
|---|---|---|---|
| X1a EXT2-S | X1 | fromOpen_atr >= 2.0 (was 3.0) | same exhaustion mechanism, more names reach 2 ATRs by 11:00 |
| X1b EXT25-S-noon | X1 | fromOpen_atr >= 2.5; window 10:00-12:00 (was -11:00) | more reps with a milder threshold |
| Y2a GAPIDIO-S-rv3 | Y2 | rv10 >= 3 (was 2) | stronger news-volume confirmation |
| Y2b GAPIDIO-S-gap15 | Y2 | gap_atr <= -1.5 (was -1.0) | larger idiosyncratic shock |
X1 itself stays recorded as a non-finalist (n < 50). Configs tried: 57 + 4 = 61.
