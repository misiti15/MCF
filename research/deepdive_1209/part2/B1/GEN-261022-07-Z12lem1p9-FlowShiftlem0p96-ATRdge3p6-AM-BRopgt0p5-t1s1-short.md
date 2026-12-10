# P2-B1 pre-registration: GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 575, "sessions": 74, "total_r": 18.56, "avg_r": 0.0323, "wob": -0.0385, "bds": 2.003, "wo2": -0.1092, "day_t": -0.63, "worst_day": -24.71}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1050, q67 = 1055
- gap_pct: q33 = -0.331892, q67 = 0.563507
- atrp: q33 = 4.47684, q67 = 6.28394
- adv20_usd: q33 = 1.43364e+08, q67 = 3.94133e+08
- vwap_dist_pct: q33 = -0.964991, q67 = -0.512684
- from_open_pct: q33 = -0.824324, q67 = 0.195745
- or_range_atr: q33 = 0.307419, q67 = 0.444215
- spy_from0930_pct: q33 = 0.0440099, q67 = 0.370989
- spy_rv20: q33 = 11.9983, q67 = 46.51

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: vwap_dist_pct >= -0.964991 and from_open_pct <= 0.195745
FIT gated: {"n": 227, "sessions": 58, "total_r": 21.75, "avg_r": 0.0958, "wob": 0.0212, "bds": 0.814, "wo2": -0.0472, "day_t": -0.37, "worst_day": -6.44}
