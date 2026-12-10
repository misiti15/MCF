# P2-B1 pre-registration: GEN-261027-04-VWAPatrge0-Gaplem2-FromOpenlem2-PM-SPYdn-t1s1-short
*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*

Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).

FIT base: {"n": 705, "sessions": 51, "total_r": 111.0, "avg_r": 0.1574, "wob": 0.0441, "bds": 0.827, "wo2": -0.0916, "day_t": -0.46, "worst_day": -28.41}

## Candidate features (fixed list, same for every setup)
tod, gap_pct, atrp, adv20_usd, vwap_dist_pct, from_open_pct, or_range_atr, spy_from0930_pct, spy_rv20 (atrp = atr_d / price x 100).
Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:

- tod: q33 = 1305, q67 = 1350
- gap_pct: q33 = -4.44533, q67 = -3.0047
- atrp: q33 = 4.92772, q67 = 7.42824
- adv20_usd: q33 = 1.14535e+08, q67 = 2.81311e+08
- vwap_dist_pct: q33 = 0.12047, q67 = 0.356173
- from_open_pct: q33 = -3.71477, q67 = -2.60951
- or_range_atr: q33 = 0.476178, q67 = 0.812591
- spy_from0930_pct: q33 = -1.80556, q67 = -0.88988
- spy_rv20: q33 = 22.2605, q67 = 46.4543

Plus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.

## FIT selection rule
Eligible: gated n >= 40, sessions >= 10; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half's base; objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= 0.01R.

## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)
PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.

## Configs tried on FIT: 20

## FROZEN finalist: vwap_dist_pct <= 0.356173 and gap_pct <= -3.0047
FIT gated: {"n": 299, "sessions": 29, "total_r": 72.67, "avg_r": 0.243, "wob": 0.1701, "bds": 0.562, "wo2": -0.009, "day_t": -0.51, "worst_day": -3.25}
