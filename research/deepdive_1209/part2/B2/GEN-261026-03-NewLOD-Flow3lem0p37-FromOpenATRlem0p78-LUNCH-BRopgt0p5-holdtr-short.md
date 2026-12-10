# P2-B2 pre-registration: GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 260, "sessions": 70, "total_r": 36.92, "avg_r": 0.142, "wob": 0.0723, "bds": 0.507, "wo2": 0.0212, "day_t": 0.42, "worst_day": -9.51}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1205, q67 = 1300
- gap_pct: q33 = -0.217643, q67 = 0.360163
- atrp: q33 = 2.04444, q67 = 2.78562
- adv20_usd: q33 = 2.24047e+08, q67 = 3.69342e+08
- vwap_dist_pct: q33 = -1.433, q67 = -0.93319
- from_open_pct: q33 = -3.12159, q67 = -1.97459
- or_range_atr: q33 = 0.489852, q67 = 0.713994
- spy_from0930_pct: q33 = 0.0645846, q67 = 0.36743
- spy_rv20: q33 = 10.2998, q67 = 12.677

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 19

## FROZEN finalist: spy_rv20 >= 10.2998 and adv20_usd >= 2.24047e+08
FIT gated: {"n": 117, "sessions": 38, "total_r": 40.56, "avg_r": 0.3467, "wob": 0.2005, "bds": 0.461, "wo2": 0.0983, "day_t": 0.6, "worst_day": -3.23}
