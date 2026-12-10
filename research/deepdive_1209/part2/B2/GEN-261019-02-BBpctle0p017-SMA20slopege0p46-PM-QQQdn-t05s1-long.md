# P2-B2 pre-registration: GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 109, "sessions": 44, "total_r": 18.69, "avg_r": 0.1714, "wob": 0.1569, "bds": 0.127, "wo2": 0.1435, "day_t": 2.99, "worst_day": -2.42}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1325, q67 = 1400
- gap_pct: q33 = -0.422692, q67 = 1.74346
- atrp: q33 = 6.83892, q67 = 10.2533
- adv20_usd: q33 = 3.005e+08, q67 = 5.11313e+08
- vwap_dist_pct: q33 = 0.557757, q67 = 1.23989
- from_open_pct: q33 = -0.253017, q67 = 2.80882
- or_range_atr: q33 = 0.35758, q67 = 0.559685
- spy_from0930_pct: q33 = -0.790356, q67 = -0.408934
- spy_rv20: q33 = 10.3801, q67 = 17.3386

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: spy_rv20 >= 10.3801 and from_open_pct >= -0.253017
FIT gated: {"n": 47, "sessions": 25, "total_r": 18.34, "avg_r": 0.3903, "wob": 0.3808, "bds": 0.107, "wo2": 0.3725, "day_t": 11.01, "worst_day": -0.54}
