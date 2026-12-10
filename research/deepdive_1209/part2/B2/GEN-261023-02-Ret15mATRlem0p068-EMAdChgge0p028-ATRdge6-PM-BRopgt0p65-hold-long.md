# P2-B2 pre-registration: GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 439, "sessions": 54, "total_r": 79.38, "avg_r": 0.1808, "wob": 0.0538, "bds": 0.738, "wo2": 0.0264, "day_t": 0.68, "worst_day": -5.11}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1350, q67 = 1420
- gap_pct: q33 = -1.43939, q67 = 0.697586
- atrp: q33 = 7.03592, q67 = 8.78577
- adv20_usd: q33 = 1.40194e+08, q67 = 3.79702e+08
- vwap_dist_pct: q33 = -0.887498, q67 = 1.21728
- from_open_pct: q33 = -1.52262, q67 = 2.72185
- or_range_atr: q33 = 0.352755, q67 = 0.53187
- spy_from0930_pct: q33 = 0.583843, q67 = 1.6848
- spy_rv20: q33 = 15.6688, q67 = 31.8483

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: spy_from0930_pct >= 0.583843 and spy_rv20 >= 15.6688
FIT gated: {"n": 231, "sessions": 19, "total_r": 81.43, "avg_r": 0.3525, "wob": 0.1282, "bds": 0.72, "wo2": 0.0771, "day_t": 0.55, "worst_day": -2.27}
