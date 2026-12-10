# P2-B2 pre-registration: GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 69, "sessions": 23, "total_r": 12.09, "avg_r": 0.1753, "wob": 0.1027, "bds": 0.525, "wo2": 0.054, "day_t": 1.09, "worst_day": -4.4}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1045, q67 = 1120
- gap_pct: q33 = 0.716929, q67 = 5.35943
- atrp: q33 = 3.95576, q67 = 7.09004
- adv20_usd: q33 = 2.56696e+08, q67 = 4.75002e+08
- vwap_dist_pct: q33 = -0.484955, q67 = 0.440081
- from_open_pct: q33 = 0.846916, q67 = 3.11814
- or_range_atr: q33 = 0.54457, q67 = 0.819644
- spy_from0930_pct: q33 = -0.617457, q67 = -0.373179
- spy_rv20: q33 = 17.3467, q67 = 21.8055

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 18

## FROZEN finalist: atrp <= 7.09004
FIT gated: {"n": 46, "sessions": 18, "total_r": 12.63, "avg_r": 0.2747, "wob": 0.1686, "bds": 0.546, "wo2": 0.1144, "day_t": 1.46, "worst_day": -2.16}
