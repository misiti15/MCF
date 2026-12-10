# P2-B1 pre-registration: GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 357, "sessions": 43, "total_r": 20.53, "avg_r": 0.0575, "wob": 0.0202, "bds": 0.675, "wo2": -0.0201, "day_t": 1.16, "worst_day": -19.76}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1415, q67 = 1440
- gap_pct: q33 = -0.833306, q67 = 0.134989
- atrp: q33 = 3.03396, q67 = 4.46622
- adv20_usd: q33 = 1.61445e+08, q67 = 2.89192e+08
- vwap_dist_pct: q33 = -1.79473, q67 = -1.2093
- from_open_pct: q33 = -2.81818, q67 = -1.54923
- or_range_atr: q33 = 0.309558, q67 = 0.467172
- spy_from0930_pct: q33 = -1.19057, q67 = -0.562672
- spy_rv20: q33 = 11.9746, q67 = 20.6412

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: spy_from0930_pct <= -0.562672 and or_range_atr <= 0.467172
FIT gated: {"n": 158, "sessions": 23, "total_r": 39.65, "avg_r": 0.2509, "wob": 0.2742, "bds": 0.301, "wo2": 0.2115, "day_t": 1.58, "worst_day": -3.91}
