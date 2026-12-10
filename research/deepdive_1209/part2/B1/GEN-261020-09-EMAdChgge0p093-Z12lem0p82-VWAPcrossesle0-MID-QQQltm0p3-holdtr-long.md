# P2-B1 pre-registration: GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 898, "sessions": 57, "total_r": 110.82, "avg_r": 0.1234, "wob": -0.0503, "bds": 1.342, "wo2": -0.2391, "day_t": -1.81, "worst_day": -48.32}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1105, q67 = 1120
- gap_pct: q33 = -2.72196, q67 = -0.899428
- atrp: q33 = 3.72451, q67 = 6.50737
- adv20_usd: q33 = 2.78521e+08, q67 = 5.7686e+08
- vwap_dist_pct: q33 = -1.75823, q67 = -1.10746
- from_open_pct: q33 = -4.81971, q67 = -3.10435
- or_range_atr: q33 = 0.421803, q67 = 0.669048
- spy_from0930_pct: q33 = -0.988397, q67 = -0.64307
- spy_rv20: q33 = 14.0155, q67 = 19.7496

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: spy_from0930_pct <= -0.64307 and tod <= 1120
FIT gated: {"n": 457, "sessions": 14, "total_r": 203.44, "avg_r": 0.4452, "wob": 0.1742, "bds": 0.724, "wo2": -0.1618, "day_t": 1.24, "worst_day": -39.49}
