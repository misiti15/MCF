# P2-B2 pre-registration: GEN-261026-08-RSIslopege19-Ret5mge0p063-DayRngVsPrevge1p2-OPEN-SPYup-holdtr-short
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 753, "sessions": 91, "total_r": 308.7, "avg_r": 0.41, "wob": -0.2204, "bds": 1.414, "wo2": -0.2674, "day_t": -1.35, "worst_day": -85.48}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1005, q67 = 1015
- gap_pct: q33 = -1.28037, q67 = -0.0144383
- atrp: q33 = 2.63261, q67 = 3.74524
- adv20_usd: q33 = 1.36489e+08, q67 = 3.10145e+08
- vwap_dist_pct: q33 = 0.845442, q67 = 2.02362
- from_open_pct: q33 = 1.19004, q67 = 2.94427
- or_range_atr: q33 = 0.458969, q67 = 0.748252
- spy_from0930_pct: q33 = 0.198747, q67 = 1.09289
- spy_rv20: q33 = 10.667, q67 = 20.3211

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: gap_pct <= -0.0144383 and adv20_usd >= 1.36489e+08
FIT gated: {"n": 336, "sessions": 67, "total_r": 270.76, "avg_r": 0.8058, "wob": -0.1153, "bds": 1.095, "wo2": -0.191, "day_t": -1.11, "worst_day": -13.83}
