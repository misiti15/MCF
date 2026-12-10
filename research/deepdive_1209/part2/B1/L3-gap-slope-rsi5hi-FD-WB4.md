# P2-B1 pre-registration: L3-gap-slope-rsi5hi-FD-WB4
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 592, "sessions": 67, "total_r": 68.43, "avg_r": 0.1156, "wob": -0.0056, "bds": 1.032, "wo2": -0.0571, "day_t": 2.29, "worst_day": -36.59}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1155, q67 = 1345
- gap_pct: q33 = -5.20922, q67 = -3.57725
- atrp: q33 = 5.88318, q67 = 8.22615
- adv20_usd: q33 = 1.82264e+08, q67 = 6.33878e+08
- vwap_dist_pct: q33 = 2.01608, q67 = 2.91829
- from_open_pct: q33 = 2.25286, q67 = 6.12372
- or_range_atr: q33 = 0.475757, q67 = 0.658499
- spy_from0930_pct: q33 = 0.0069, q67 = 1.93994
- spy_rv20: q33 = 19.6192, q67 = 32.5007

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: gap_pct <= -3.57725 and tod >= 1155
FIT gated: {"n": 268, "sessions": 41, "total_r": 56.67, "avg_r": 0.2115, "wob": 0.1135, "bds": 0.631, "wo2": 0.041, "day_t": 3.65, "worst_day": -19.98}
