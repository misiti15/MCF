# P2-B1 pre-registration: GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 2408, "sessions": 55, "total_r": 266.68, "avg_r": 0.1107, "wob": -0.0392, "bds": 1.299, "wo2": -0.1369, "day_t": 0.08, "worst_day": -76.69}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1400, q67 = 1415
- gap_pct: q33 = -1.39477, q67 = 0.337608
- atrp: q33 = 4.01509, q67 = 6.10249
- adv20_usd: q33 = 1.19491e+08, q67 = 2.95521e+08
- vwap_dist_pct: q33 = -0.32766, q67 = 0.370862
- from_open_pct: q33 = -1.73834, q67 = -0.197725
- or_range_atr: q33 = 0.333362, q67 = 0.473178
- spy_from0930_pct: q33 = -1.49557, q67 = -0.794728
- spy_rv20: q33 = 17.8118, q67 = 46.4543

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: from_open_pct <= -0.197725 and or_range_atr >= 0.333362
FIT gated: {"n": 1087, "sessions": 50, "total_r": 303.2, "avg_r": 0.2789, "wob": 0.046, "bds": 0.878, "wo2": -0.0977, "day_t": -0.01, "worst_day": -24.77}
