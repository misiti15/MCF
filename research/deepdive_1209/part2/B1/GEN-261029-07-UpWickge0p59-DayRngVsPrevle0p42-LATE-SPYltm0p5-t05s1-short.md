# P2-B1 pre-registration: GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 401, "sessions": 37, "total_r": 19.23, "avg_r": 0.048, "wob": -0.1117, "bds": 2.598, "wo2": -0.1492, "day_t": -2.28, "worst_day": -6.79}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1405, q67 = 1435
- gap_pct: q33 = -1.25107, q67 = 0.154572
- atrp: q33 = 3.12989, q67 = 5.20957
- adv20_usd: q33 = 2.40931e+08, q67 = 4.78611e+08
- vwap_dist_pct: q33 = -0.162684, q67 = 0.254177
- from_open_pct: q33 = -0.673929, q67 = 0.0387959
- or_range_atr: q33 = 0.29455, q67 = 0.418704
- spy_from0930_pct: q33 = -1.43169, q67 = -0.790914
- spy_rv20: q33 = 17.091, q67 = 46.4543

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 19

## FROZEN finalist: gap_pct <= 0.154572
FIT gated: {"n": 267, "sessions": 35, "total_r": 36.53, "avg_r": 0.1368, "wob": -0.0984, "bds": 1.385, "wo2": -0.1241, "day_t": -1.18, "worst_day": -4.95}
