# Round 6 census — ADD-G (2 more NEW families), pre-registered 2026-12-05 ~03:02 ET before they are scored
Educational only — not financial advice. Written after ADD-E (Z1/Z2 negative) and ADD-F (P1-P4 negative) T3 lines.
| id | family / cause | side | window | conditions | geom |
|---|---|---|---|---|---|
| Q1 ORC-L | opening-range COMPRESSION breakout (Crabel): quiet 09:30-09:50 range, first break with volume | long | 10:00-12:00 | OR width <= 0.35 ATR, close > ORH, volumeRatio >= 1.5 | holdtr |
| Q2 ORC-S | same, down | short | 10:00-12:00 | OR width <= 0.35 ATR, close < ORL, volumeRatio >= 1.5 | holdtr |
| Q3 VWT-L | one-sided (trend) day persistence: above VWAP every bar since 09:50, new high late morning | long | 11:30-13:00 | vwap_side_bars >= 18, new_hod | hold |
| Q4 VWT-S | same, down | short | 11:30-13:00 | vwap_side_bars <= -18, new_lod | hold |
(OR width = or_low_dist_atr - or_high_dist_atr = (ORH - ORL)/ATR; plain ORB was a prior failure, the compression filter is the new angle.)
ADD-C stricter finalist bar applies. Configs tried: 69 + 4 = 73.
