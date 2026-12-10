# P2-B1 pre-registration: L3-gap-slope-fromopen-FD
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 3009, "sessions": 115, "total_r": 90.23, "avg_r": 0.03, "wob": -0.1359, "bds": 3.789, "wo2": -0.165, "day_t": 0.27, "worst_day": -116.59}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1125, q67 = 1240
- gap_pct: q33 = -5.06166, q67 = -3.59184
- atrp: q33 = 4.8064, q67 = 7.33869
- adv20_usd: q33 = 1.2113e+08, q67 = 3.54005e+08
- vwap_dist_pct: q33 = 1.63986, q67 = 2.78415
- from_open_pct: q33 = 4.16667, q67 = 5.56724
- or_range_atr: q33 = 0.506387, q67 = 0.71924
- spy_from0930_pct: q33 = 0.33967, q67 = 1.93994
- spy_rv20: q33 = 19.9039, q67 = 32.5007

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: adv20_usd >= 1.2113e+08 and from_open_pct >= 4.16667
FIT gated: {"n": 1344, "sessions": 89, "total_r": 89.26, "avg_r": 0.0664, "wob": -0.0625, "bds": 1.571, "wo2": -0.0937, "day_t": 0.72, "worst_day": -46.08}
