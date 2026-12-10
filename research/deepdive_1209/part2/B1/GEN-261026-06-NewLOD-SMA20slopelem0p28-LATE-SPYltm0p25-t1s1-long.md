# P2-B1 pre-registration: GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 510, "sessions": 45, "total_r": 51.09, "avg_r": 0.1002, "wob": 0.0434, "bds": 0.653, "wo2": -0.0081, "day_t": 1.09, "worst_day": -20.64}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1415, q67 = 1445
- gap_pct: q33 = -1.32718, q67 = -0.148033
- atrp: q33 = 3.50574, q67 = 5.39354
- adv20_usd: q33 = 2.21251e+08, q67 = 4.13867e+08
- vwap_dist_pct: q33 = -2.32946, q67 = -1.61416
- from_open_pct: q33 = -3.7683, q67 = -1.90947
- or_range_atr: q33 = 0.303546, q67 = 0.486363
- spy_from0930_pct: q33 = -1.59871, q67 = -0.826905
- spy_rv20: q33 = 14.8978, q67 = 31.6504

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: spy_from0930_pct <= -0.826905 and gap_pct <= -0.148033
FIT gated: {"n": 214, "sessions": 14, "total_r": 95.28, "avg_r": 0.4452, "wob": 0.4957, "bds": 0.344, "wo2": 0.5117, "day_t": 2.28, "worst_day": -1.57}
