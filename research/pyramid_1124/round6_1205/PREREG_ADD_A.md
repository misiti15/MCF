# Round 6 census — ADD-A (more families), pre-registered 2026-12-05 ~01:30 ET BEFORE any census config was scored
Educational only — not financial advice. Same windows, engine, selection rule and BENCH PASS bar as PREREG.md.
New census column: pd3_ret_atr = (C[-1] - C[-4]) / ATR known before today (3-day move into today); is_ix = SPY/QQQ/IWM/DIA.

| id | family / cause | side | window | conditions | geom |
|---|---|---|---|---|---|
| K1 TOW-S | overnight/intraday tug of war (Lou-Polk-Skouras): no-news gap-up gives back intraday | short | 10:00-10:30 | gap_atr>=1.0, rv10<=1.5, fromOpen<0, vwap_atr<0 | hold |
| K2 TOW-L | same, no-news gap-down recovers | long | 10:00-10:30 | gap_atr<=-1.0, rv10<=1.5, fromOpen>0, vwap_atr>0 | hold |
| N1 REV3-L | short-term (3-day) reversal, intraday confirmation | long | 10:00-11:30 | pd3_ret_atr<=-3.0, fromOpen>0, vwap_atr>0 | hold |
| N2 REV3-S | same, after a 3-day run-up | short | 10:00-11:30 | pd3_ret_atr>=3.0, fromOpen<0, vwap_atr<0 | hold |
| O1 IXMOM-L | index intraday momentum (Gao-Han-Li-Zhou), index ETFs only | long | 15:00 | is_ix, fp10>=0.5, from_pc_atr>0 | hold |
| O2 IXMOM-S | same, down | short | 15:00 | is_ix, fp10<=-0.5, from_pc_atr<0 | hold |
Configs tried: 29 + 6 = 35.
