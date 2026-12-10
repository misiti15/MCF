# P2-B2 pre-registration: GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 1601, "sessions": 54, "total_r": 255.82, "avg_r": 0.1598, "wob": 0.0358, "bds": 0.805, "wo2": -0.0617, "day_t": 1.67, "worst_day": -158.26}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1105, q67 = 1155
- gap_pct: q33 = -1.59102, q67 = -0.0902937
- atrp: q33 = 3.37784, q67 = 5.03842
- adv20_usd: q33 = 2.15968e+08, q67 = 4.14763e+08
- vwap_dist_pct: q33 = -1.9654, q67 = -1.31779
- from_open_pct: q33 = -3.68702, q67 = -2.48994
- or_range_atr: q33 = 0.39245, q67 = 0.593039
- spy_from0930_pct: q33 = -1.56665, q67 = -0.790627
- spy_rv20: q33 = 17.7, q67 = 25.339

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: from_open_pct >= -3.68702 and or_range_atr >= 0.39245
FIT gated: {"n": 666, "sessions": 48, "total_r": 231.09, "avg_r": 0.347, "wob": 0.2213, "bds": 0.496, "wo2": 0.119, "day_t": 1.57, "worst_day": -35.73}
