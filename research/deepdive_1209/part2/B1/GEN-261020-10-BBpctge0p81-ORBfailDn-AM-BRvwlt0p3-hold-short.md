# P2-B1 pre-registration: GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 607, "sessions": 34, "total_r": -22.84, "avg_r": -0.0376, "wob": -0.1517, "bds": NaN, "wo2": -0.1897, "day_t": -0.6, "worst_day": -28.93}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1045, q67 = 1055
- gap_pct: q33 = -0.196666, q67 = 0.489268
- atrp: q33 = 2.52226, q67 = 3.68346
- adv20_usd: q33 = 1.34341e+08, q67 = 3.46503e+08
- vwap_dist_pct: q33 = 0.160311, q67 = 0.366517
- from_open_pct: q33 = -0.765536, q67 = -0.0324886
- or_range_atr: q33 = 0.355508, q67 = 0.577367
- spy_from0930_pct: q33 = -0.774898, q67 = -0.413077
- spy_rv20: q33 = 10.2467, q67 = 17.8118

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: gap_pct >= -0.196666 and tod <= 1055
FIT gated: {"n": 345, "sessions": 28, "total_r": 45.36, "avg_r": 0.1315, "wob": -0.0429, "bds": 1.319, "wo2": -0.0934, "day_t": 1.39, "worst_day": -11.82}
