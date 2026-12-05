# Round 6 census — ADD-C (3 more NEW families), pre-registered 2026-12-05 ~02:20 ET before these are scored anywhere
Educational only — not financial advice. Written AFTER the T2 confirmation of the first 5 finalists (all failed T2:
E1 -0.370, E1a -0.685, E1b -0.390, K1 -0.124, I1b -0.147 LIVE-L) and the ADD-B T3 lines (no finalist).

Lesson applied (stricter, never looser): an ADD-C config is a T3 finalist only if, in addition to section 4 (gross >=
+0.15, LIVE-L > 0, n >= 50), its T3 LIVE-L avg R w/o best day > 0 AND LIVE-L avg R > 0 in BOTH 2021 and 2022.
Same engine, windows and BENCH PASS bar. New columns: hi120 / lo120 = max high / min low of the prior 120 sessions
(min 60; T3 warm-up starts 2020-10-01); fomc = scheduled FOMC statement day (14:00 ET; list in r6lib.FOMC);
rv950 = RTH volume 09:30-09:50 today / mean of the prior 20 sessions.

| id | family / cause | side | window | conditions | geom |
|---|---|---|---|---|---|
| U1 HI120-L | anchoring: first intraday cross above the 120-day high with volume (George-Hwang) | long | 10:00-14:00 | close > hi120, open < hi120, volumeRatio >= 2 | holdtr |
| U2 LO120-S | same, below the 120-day low | short | 10:00-14:00 | close < lo120, open > lo120, volumeRatio >= 2 | holdtr |
| V1 FOMC-IX | pre-FOMC drift (Lucca-Moench), index ETFs, out before 14:00 | long | 10:00 | SPY/QQQ/IWM/DIA, fomc, time stop 235 min (~13:55) | hold |
| V2 FOMC-MEGA | same, mega-cap stocks | long | 10:00 | adv20 >= $1.5B, not an ETF, fomc, ts 235 | hold |
| W1 INPLAY-L | stocks in play (Zarattini-Barbon-Aziz): extreme opening relative volume, with the opening drive | long | 09:50 | rv950 >= 3, fromOpen > 0, vwap_atr > 0 | holdtr |
| W2 INPLAY-S | same, down | short | 09:50 | rv950 >= 3, fromOpen < 0, vwap_atr < 0 | holdtr |
Configs tried: 47 + 6 = 53.
