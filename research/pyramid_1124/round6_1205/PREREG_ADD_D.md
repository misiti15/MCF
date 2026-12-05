# Round 6 census — ADD-D (2 more NEW families), pre-registered 2026-12-05 ~02:40 ET before these are scored anywhere
Educational only — not financial advice. Written after ADD-C T3 (no finalist) and the 2024-26 check of the 5 failed
finalists. Same engine, windows, BENCH PASS bar and the ADD-C stricter finalist bar (w/o best day > 0 and both T3 years > 0).
New column: sec_gap = the mapped sector ETF's opening gap (%) that day.

| id | family / cause | side | window | conditions | geom |
|---|---|---|---|---|---|
| X1 EXT3-S | morning over-extension (>= 3 daily ATRs from the open) exhausts | short | 10:00-11:00 | fromOpen_atr >= 3.0 | hold |
| X2 EXT3-L | same, down | long | 10:00-11:00 | fromOpen_atr <= -3.0 | hold |
| Y1 GAPIDIO-L | idiosyncratic (news) gap against the sector, confirmed by volume, continues | long | 10:00-10:30 | gap_atr >= 1, sec_gap <= 0, rv10 >= 2, fromOpen > 0, vwap_atr > 0 | holdtr |
| Y2 GAPIDIO-S | same, down | short | 10:00-10:30 | gap_atr <= -1, sec_gap >= 0, rv10 >= 2, fromOpen < 0, vwap_atr < 0 | holdtr |
Configs tried: 53 + 4 = 57. (Short-squeeze / high-borrow family: NOT testable point-in-time — only 2026 borrow snapshots exist; pre-market-volume ORB: no extended-hours bars. Both logged as data gaps.)
