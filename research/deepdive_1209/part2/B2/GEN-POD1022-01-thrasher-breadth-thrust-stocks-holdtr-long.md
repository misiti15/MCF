# P2-B2 pre-registration: GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 1209, "sessions": 15, "total_r": 190.22, "avg_r": 0.1573, "wob": 0.0539, "bds": 0.686, "wo2": -0.022, "day_t": 0.78, "worst_day": -80.34}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1035, q67 = 1125
- gap_pct: q33 = -1.28254, q67 = 0.0760748
- atrp: q33 = 3.17667, q67 = 4.87585
- adv20_usd: q33 = 7.19525e+08, q67 = 1.20114e+09
- vwap_dist_pct: q33 = 0.469046, q67 = 0.902855
- from_open_pct: q33 = 0.660152, q67 = 1.72477
- or_range_atr: q33 = 0.33053, q67 = 0.50886
- spy_from0930_pct: q33 = 0.0896941, q67 = 0.358468
- spy_rv20: q33 = 25.339, q67 = 46.4543

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 18

## FROZEN finalist: vwap_dist_pct >= 0.469046
FIT gated: {"n": 806, "sessions": 15, "total_r": 156.82, "avg_r": 0.1946, "wob": 0.0979, "bds": 0.537, "wo2": -0.0111, "day_t": 0.77, "worst_day": -62.4}
