# P2-B2 pre-registration: GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 599, "sessions": 52, "total_r": 44.64, "avg_r": 0.0745, "wob": 0.0325, "bds": 0.623, "wo2": 0.0241, "day_t": 1.75, "worst_day": -7.19}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1415, q67 = 1435
- gap_pct: q33 = -0.879377, q67 = 0.241756
- atrp: q33 = 3.97583, q67 = 6.30301
- adv20_usd: q33 = 2.70084e+08, q67 = 5.06643e+08
- vwap_dist_pct: q33 = -0.556679, q67 = 0.322224
- from_open_pct: q33 = -0.23097, q67 = 0.721092
- or_range_atr: q33 = 0.358084, q67 = 0.518135
- spy_from0930_pct: q33 = 0.521921, q67 = 1.04962
- spy_rv20: q33 = 15.6688, q67 = 31.8483

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: tod >= 1415
FIT gated: {"n": 414, "sessions": 52, "total_r": 58.15, "avg_r": 0.1405, "wob": 0.0971, "bds": 0.426, "wo2": 0.0864, "day_t": 2.86, "worst_day": -7.19}
