# P2-B1 pre-registration: GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 457, "sessions": 74, "total_r": 282.51, "avg_r": 0.6182, "wob": 0.1054, "bds": 0.842, "wo2": 0.0243, "day_t": 1.42, "worst_day": -27.39}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1035, q67 = 1045
- gap_pct: q33 = -0.560643, q67 = 0.820657
- atrp: q33 = 8.96768, q67 = 11.0733
- adv20_usd: q33 = 1.38851e+08, q67 = 4.48394e+08
- vwap_dist_pct: q33 = -1.41459, q67 = -0.56724
- from_open_pct: q33 = -0.517823, q67 = 0.861667
- or_range_atr: q33 = 0.254564, q67 = 0.36907
- spy_from0930_pct: q33 = -0.294107, q67 = -0.107768
- spy_rv20: q33 = 15.6688, q67 = 39.5202

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 19

## FROZEN finalist: gap_pct <= 0.820657 and atrp <= 11.0733
FIT gated: {"n": 206, "sessions": 53, "total_r": 214.61, "avg_r": 1.0418, "wob": 0.2819, "bds": 0.76, "wo2": 0.1657, "day_t": 1.79, "worst_day": -8.93}
