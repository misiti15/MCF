# P2-B1 pre-registration: GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 904, "sessions": 67, "total_r": 174.53, "avg_r": 0.1931, "wob": -0.042, "bds": 1.113, "wo2": -0.1248, "day_t": -0.49, "worst_day": -28.83}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1355, q67 = 1415
- gap_pct: q33 = -3.25565, q67 = -1.28806
- atrp: q33 = 4.03902, q67 = 6.09745
- adv20_usd: q33 = 1.14421e+08, q67 = 2.69157e+08
- vwap_dist_pct: q33 = -0.574164, q67 = 0.145019
- from_open_pct: q33 = -3.96552, q67 = -2.37149
- or_range_atr: q33 = 0.453366, q67 = 0.735641
- spy_from0930_pct: q33 = -2.12498, q67 = -0.55476
- spy_rv20: q33 = 19.6192, q67 = 46.4543

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: adv20_usd >= 1.14421e+08 and from_open_pct >= -3.96552
FIT gated: {"n": 402, "sessions": 42, "total_r": 101.5, "avg_r": 0.2525, "wob": 0.0431, "bds": 0.916, "wo2": -0.0806, "day_t": 1.09, "worst_day": -12.56}
