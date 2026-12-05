# Pyramid Round 6 (overnight 2026-12-05) — MECHANISM CENSUS report

Educational only — not financial advice. Research only: no config, ledger, assignment, account or order changes.
Locked block 2024-11-01..2025-02-28 never read (see "Data hygiene"). LIVE-L costs decide; LR8 and gross shown.

## Bottom line
- **73 pre-registered configs in 20 new mechanism families (+ 2 families logged as data gaps). BENCH PASS: 0 of 73.
  No deploy stub; nothing for the Sunday 18:07 seat fill.**
- Mined on T3 (2021-22): median gross edge across the 68 configs with >= 50 trades = **+0.012R per trade**; 8 configs
  reached the +0.15R gross mining bar; 7 became finalists (one had too few trades).
- **All 7 finalists fail on T2** (2023-24). Best T2: X1b over-extension short +0.011R LIVE-L (+0.190 gross) but w/o best
  day -0.041, best day 458%. The LETF-rebalance long (E1) flips from +0.10 (T3) to -0.37 (T2).
- Only cross-window positive GROSS edge: the morning **over-extension short** (stock >= 2-2.5 daily ATRs above its open
  by 10:00-12:00, short, hold to 15:55): gross +0.63 / +0.19 / +0.19 on T3 / T2 / CHECK, but -0.31 in FIT (2025) and
  LIVE-L costs take ~0.15-0.18R a trade. A lead for the backlog, not a pass (and not admissible: no promising parent).
- Same answer as round 5, now for NEW mechanisms: simple intraday conditional rules show ~0 gross edge out of the
  mining window. The universe diagnostic (all 73 on 2024-26) finds NO extra gross edge in the ~700 names outside the
  bench list (median gross +0.002 vs +0.014 inside), so widening to the 1,182-name lab universe is not the fix; true
  small caps (3,000+) and data we lack (auction imbalance, pre-market volume, point-in-time borrow) remain untested.

## Windows, engine
| Window | Dates | Sessions | Universe | Role |
|---|---|---|---|---|
| T3 | 2021-01-04..2022-12-30 | 503 | 465 names (bench_cache/t3) | mine |
| T2 | 2023-01-03..2024-09-13 | 427 | 472 names (bench_cache/t2) | confirm (finalists only, once) |
| 2024-26 | FIT (2024-10, 2025-03..09) + CHECK (2025-10..2026-10-08) | 426 | 1,182 names (history2y lab) | check |
Engine: round5_1205/r5lib.py + WB-TOP30-1204 pipeline unchanged (raw hits -> first-hit chain -> geometry -> 1-minute
walk, flat 15:55 -> testing-account book: cap 100, <= 3/symbol, stop-cost filter 0.15R, shorts ETB >= 90%, price >= $5,
-2R latch). Each config is a lab module (round6_1205/modules/, settings in blocks.json). Census helper columns are
point-in-time (r6lib.py: prior-day features, sector map frozen on T3, rv10/rv15/rv950, fp10, 120-day high/low, FOMC /
pre-holiday / turn-of-month calendars, 60-day intraday personality).

## Pre-registrations (each committed + pushed before its configs were scored)
PREREG.md 29 (+ pre-scoring errata) · ADD-A 6 · ADD1 refinement 8 · ADD-B 4 · ADD-C 6 (stricter finalist bar: w/o best
day > 0 and both T3 years > 0) · ADD-D 4 · ADD2 refinement 4 · ADD3 2 · ADD-E 2 · ADD-F 4 · ADD-G 4 = **73 configs**.
Disclosure: ADD3 took family X to 4 refinements, above the "<= 2 per family" refinement cap (both extra configs failed
and are counted). DIAG (universe map on 2024-26, no selection) registered separately.

## Finalist cards (LIVE-L decides; POOL = T3+T2)
| finalist | window | trades | tr/session | avg R LIVE-L | LR8 | gross | w/o best day | best-day share | day t | green-day % | median day R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E1-LETF-L | T3 | 743 | 1.477 | +0.101 | +0.165 | +0.228 | +0.061 | 41% | 1.03 | 55% | +1.711 |
| E1-LETF-L | T2 | 250 | 0.585 | -0.370 | -0.284 | -0.206 | -0.435 | — | -2.74 | 20% | -3.209 |
| E1-LETF-L | FIT | 198 | 1.165 | +0.386 | +0.458 | +0.512 | +0.161 | 63% | 1.47 | 58% | +1.010 |
| E1-LETF-L | CHECK | 154 | 0.602 | -0.382 | -0.292 | -0.219 | -0.486 | — | -2.04 | 27% | -2.143 |
| E1-LETF-L | POOL | 993 | 1.068 | -0.017 | — | — | -0.049 | — | -0.21 | 43% | — |
| E1a-LETF-L-spy15 | T3 | 272 | 0.541 | +0.160 | +0.221 | +0.283 | +0.049 | 71% | 0.74 | 50% | +1.248 |
| E1a-LETF-L-spy15 | T2 | 79 | 0.185 | -0.685 | -0.614 | -0.536 | -0.836 | — | -3.2 | 0% | -7.783 |
| E1a-LETF-L-spy15 | FIT | 79 | 0.465 | +0.718 | +0.776 | +0.820 | +0.149 | 85% | 1.24 | 75% | +4.391 |
| E1a-LETF-L-spy15 | CHECK | 31 | 0.121 | +0.025 | +0.119 | +0.179 | — | — | — | — | +0.385 |
| E1a-LETF-L-spy15 | POOL | 351 | 0.377 | -0.030 | — | — | -0.124 | — | -0.16 | 36% | — |
| E1b-LETF-L-lev | T3 | 322 | 0.64 | +0.077 | +0.159 | +0.215 | +0.037 | 53% | 0.77 | 57% | +0.459 |
| E1b-LETF-L-lev | T2 | 138 | 0.323 | -0.390 | -0.286 | -0.210 | -0.460 | — | -3.07 | 20% | -2.112 |
| E1b-LETF-L-lev | FIT | 85 | 0.5 | +0.387 | +0.470 | +0.519 | +0.149 | 66% | 1.38 | 58% | +0.466 |
| E1b-LETF-L-lev | CHECK | 70 | 0.273 | -0.382 | -0.277 | -0.213 | -0.502 | — | -1.83 | 27% | -1.461 |
| E1b-LETF-L-lev | POOL | 460 | 0.495 | -0.063 | — | — | -0.093 | — | -0.76 | 45% | — |
| K1-TOW-S | T3 | 214 | 0.425 | +0.202 | +0.252 | +0.356 | -0.387 | 248% | 0.37 | 32% | -1.125 |
| K1-TOW-S | T2 | 134 | 0.314 | -0.124 | -0.065 | +0.051 | -0.295 | — | -0.47 | 22% | -1.166 |
| K1-TOW-S | FIT | 228 | 1.341 | -0.119 | -0.072 | +0.031 | -0.365 | — | -0.41 | 32% | -1.120 |
| K1-TOW-S | CHECK | 478 | 1.867 | -0.045 | +0.007 | +0.102 | -0.189 | — | -0.24 | 31% | -1.137 |
| K1-TOW-S | POOL | 348 | 0.374 | +0.076 | — | — | -0.269 | 402% | 0.22 | 28% | — |
| I1b-GFILL-S-spy | T3 | 1278 | 2.541 | +0.039 | +0.116 | +0.187 | +0.022 | 45% | 0.74 | 50% | +0.123 |
| I1b-GFILL-S-spy | T2 | 1047 | 2.452 | -0.147 | -0.067 | +0.016 | -0.157 | — | -2.88 | 38% | -0.977 |
| I1b-GFILL-S-spy | FIT | 682 | 4.012 | -0.216 | -0.139 | -0.064 | -0.242 | — | -2.88 | 34% | -1.537 |
| I1b-GFILL-S-spy | CHECK | 1761 | 6.879 | -0.180 | -0.099 | -0.045 | -0.199 | — | -2.87 | 41% | -0.912 |
| I1b-GFILL-S-spy | POOL | 2325 | 2.5 | -0.044 | — | — | -0.055 | — | -1.19 | 44% | — |
| X1a-EXT2-S | T3 | 150 | 0.298 | +0.227 | +0.282 | +0.387 | +0.092 | 60% | 0.87 | 31% | -1.146 |
| X1a-EXT2-S | T2 | 206 | 0.482 | -0.007 | +0.046 | +0.171 | -0.080 | — | -0.04 | 25% | -1.178 |
| X1a-EXT2-S | FIT | 203 | 1.194 | -0.570 | -0.526 | -0.406 | -0.642 | — | -4.2 | 16% | -1.207 |
| X1a-EXT2-S | CHECK | 350 | 1.367 | -0.226 | -0.182 | -0.075 | -0.264 | — | -1.65 | 27% | -1.145 |
| X1a-EXT2-S | POOL | 356 | 0.383 | +0.091 | — | — | +0.034 | 63% | 0.59 | 28% | — |
| X1b-EXT25-S-noon | T3 | 84 | 0.167 | +0.463 | +0.520 | +0.627 | +0.277 | 42% | 1.24 | 26% | -1.144 |
| X1b-EXT25-S-noon | T2 | 138 | 0.323 | +0.011 | +0.068 | +0.190 | -0.041 | 458% | 0.06 | 30% | -1.149 |
| X1b-EXT25-S-noon | FIT | 134 | 0.788 | -0.471 | -0.426 | -0.305 | -0.615 | — | -2.46 | 17% | -1.173 |
| X1b-EXT25-S-noon | CHECK | 223 | 0.871 | +0.036 | +0.079 | +0.187 | -0.017 | 147% | 0.21 | 30% | -1.153 |
| X1b-EXT25-S-noon | POOL | 222 | 0.239 | +0.182 | — | — | +0.110 | 40% | 0.98 | 29% | — |

BENCH verdicts (all FAIL): E1 / E1a / E1b — T2 LIVE-L < 0, w/o best day < 0, pooled t < 2. K1 — T3 w/o best day < 0
(best day 248%: 2022-12-13 CPI day, 49 trades), T2 < 0. I1b — T2 < 0, 2024-26 < 0. X1a — T3 best day 60%, T2 < 0.
X1b — T2 w/o best day < 0, best day 458%, pooled t 0.98, 2024-26 FIT -0.471.
Green-day % and median day R are shown as information only (never used to select): no finalist has a median day > 0 on T2.

## Every config on T3 (mining window)
| config | T3 trades | tr/sess | LIVE-L | LR8 | gross | w/o best | day t | green % | 2021 / 2022 LIVE-L |
|---|---|---|---|---|---|---|---|---|---|
| A1-D2-CONT-L | 371 | 0.738 | -0.120 | -0.075 | +0.003 | -0.162 | -1.53 | 42% | -0.1311 / -0.1055 |
| A2-D2-CONT-S | 383 | 0.761 | -0.006 | +0.039 | +0.128 | -0.051 | -0.08 | 46% | 0.0387 / -0.0559 |
| A2a-D2-CONT-S-pd2 | 188 | 0.374 | -0.084 | -0.038 | +0.051 | -0.116 | -0.88 | 48% | 0.114 / -0.2742 |
| A2b-D2-CONT-S-rv3 | 159 | 0.316 | -0.055 | -0.009 | +0.070 | -0.106 | -0.51 | 51% | -0.0889 / -0.0225 |
| A3-D2-FADE-S | 241 | 0.479 | -0.326 | -0.281 | -0.187 | -0.358 | -3.2 | 28% | -0.2632 / -0.4421 |
| A4-D2-FADE-L | 247 | 0.491 | -0.207 | -0.159 | -0.091 | -0.234 | -2.0 | 37% | -0.3321 / -0.0998 |
| B1-LL-L05 | 11345 | 22.555 | -0.085 | -0.027 | +0.021 | -0.090 | -5.0 | 32% | -0.0937 / -0.0803 |
| B2-LL-S05 | 12275 | 24.404 | -0.098 | -0.039 | +0.024 | -0.104 | -5.21 | 29% | -0.1118 / -0.0909 |
| B3-LL-L08 | 2778 | 5.523 | -0.074 | -0.020 | +0.028 | -0.085 | -2.71 | 44% | -0.0087 / -0.0986 |
| B4-LL-S08 | 2891 | 5.748 | -0.084 | -0.028 | +0.032 | -0.094 | -2.66 | 34% | -0.057 / -0.0979 |
| C1-VWB-L05 | 317 | 0.63 | -0.137 | -0.054 | -0.005 | -0.163 | -2.0 | 42% | -0.118 / -0.1839 |
| C2-VWB-S05 | 329 | 0.654 | -0.251 | -0.167 | -0.096 | -0.268 | -3.79 | 40% | -0.1814 / -0.4499 |
| C3-VWB-L08 | 36 | 0.072 | -0.129 | -0.049 | -0.000 | -0.220 | -0.73 | 52% | -0.1299 / -0.1197 |
| C4-VWB-S08 | 55 | 0.109 | -0.163 | -0.082 | -0.015 | -0.193 | -1.25 | 50% | -0.1686 / -0.1423 |
| D1-LHM-L | 1440 | 2.863 | -0.050 | +0.018 | +0.074 | -0.142 | -0.54 | 39% | -0.2258 / 0.128 |
| D2-LHM-S | 1346 | 2.676 | -0.163 | -0.101 | -0.029 | -0.193 | -2.55 | 40% | -0.1816 / -0.1489 |
| D3-FHP-L | 2599 | 5.167 | -0.145 | -0.078 | -0.017 | -0.180 | -3.23 | 33% | -0.2574 / 0.0003 |
| D4-FHP-S | 2571 | 5.111 | -0.163 | -0.098 | -0.020 | -0.203 | -2.24 | 35% | -0.2139 / -0.1246 |
| E1-LETF-L | 743 | 1.477 | +0.101 | +0.165 | +0.228 | +0.061 | 1.03 | 55% | -0.1479 / 0.1293 |
| E1a-LETF-L-spy15 | 272 | 0.541 | +0.160 | +0.221 | +0.283 | +0.049 | 0.74 | 50% | -0.2741 / 0.1852 |
| E1b-LETF-L-lev | 322 | 0.64 | +0.077 | +0.159 | +0.215 | +0.037 | 0.77 | 57% | -0.3563 / 0.142 |
| E2-LETF-S | 691 | 1.374 | -0.134 | -0.067 | +0.019 | -0.166 | -1.33 | 37% | -0.2338 / -0.1166 |
| F1-GAPCAT-L | 6 | 0.012 | -0.818 | -0.756 | -0.694 | -1.123 | -2.08 | 20% | -1.1333 / -0.5022 |
| G1-SHK-FADE-S | 188 | 0.374 | -0.130 | -0.060 | +0.012 | -0.231 | -1.22 | 42% | -0.1847 / -0.0429 |
| G2-SHK-FADE-L | 243 | 0.483 | -0.077 | -0.001 | +0.053 | -0.326 | -0.31 | 45% | -0.1664 / -0.006 |
| G3-SHK-CONT-L | 234 | 0.465 | -0.195 | -0.122 | -0.070 | -0.243 | -1.6 | 44% | -0.213 / -0.174 |
| G4-SHK-CONT-S | 226 | 0.449 | -0.222 | -0.150 | -0.071 | -0.406 | -0.81 | 45% | -0.1827 / -0.2546 |
| H1-NR7-L | 5992 | 11.913 | -0.100 | -0.040 | +0.025 | -0.110 | -3.38 | 33% | -0.1156 / -0.0837 |
| H2-NR7-S | 5455 | 10.845 | -0.119 | -0.061 | +0.018 | -0.145 | -2.56 | 29% | -0.1691 / -0.0797 |
| I1-GFILL-S | 1717 | 3.414 | -0.016 | +0.060 | +0.131 | -0.030 | -0.36 | 45% | -0.0752 / 0.0544 |
| I1a-GFILL-S-gap | 672 | 1.336 | -0.070 | +0.005 | +0.078 | -0.093 | -1.22 | 46% | -0.1599 / 0.0252 |
| I1b-GFILL-S-spy | 1278 | 2.541 | +0.039 | +0.116 | +0.187 | +0.022 | 0.74 | 50% | -0.0083 / 0.0867 |
| I2-GFILL-L | 1674 | 3.328 | -0.228 | -0.159 | -0.102 | -0.239 | -4.61 | 40% | -0.2555 / -0.2094 |
| J1-FPB-L | 177 | 0.352 | -0.084 | -0.008 | +0.041 | -0.101 | -1.07 | 50% | -0.144 / 0.0459 |
| J2-FPB-S | 178 | 0.354 | -0.087 | -0.008 | +0.061 | -0.099 | -1.24 | 51% | -0.1257 / 0.0009 |
| K1-TOW-S | 214 | 0.425 | +0.202 | +0.252 | +0.356 | -0.387 | 0.37 | 32% | -0.3283 / 0.4823 |
| K1a-TOW-S-rv10 | 65 | 0.129 | -0.189 | -0.142 | -0.031 | -0.739 | -0.36 | 23% | -0.3785 / -0.111 |
| K1b-TOW-S-gap15 | 25 | 0.05 | +1.179 | +1.245 | +1.334 | -0.355 | 0.81 | 38% | 0.4835 / 1.3992 |
| K2-TOW-L | 291 | 0.579 | -0.304 | -0.259 | -0.170 | -0.443 | -1.08 | 37% | -0.4791 / -0.1751 |
| N1-REV3-L | 812 | 1.614 | -0.297 | -0.250 | -0.176 | -0.346 | -2.03 | 40% | -0.0058 / -0.4673 |
| N2-REV3-S | 605 | 1.203 | -0.174 | -0.123 | -0.032 | -0.224 | -2.06 | 32% | -0.0732 / -0.3426 |
| O1-IXMOM-L | 260 | 0.517 | -0.188 | -0.065 | +0.005 | -0.208 | -3.43 | 36% | -0.3654 / 0.0213 |
| O2-IXMOM-S | 239 | 0.475 | -0.143 | -0.027 | +0.071 | -0.178 | -1.34 | 44% | -0.2457 / -0.0764 |
| P1-PERSMOM-L | 1232 | 2.449 | -0.156 | -0.096 | -0.031 | -0.182 | -2.15 | 36% | -0.1433 / -0.1739 |
| P2-PERSMOM-S | 1169 | 2.324 | -0.078 | -0.021 | +0.059 | -0.126 | -0.8 | 37% | -0.2619 / 0.1198 |
| P3-PERSREV-S | 1145 | 2.276 | -0.266 | -0.201 | -0.112 | -0.298 | -3.54 | 30% | -0.2913 / -0.2385 |
| P4-PERSREV-L | 1163 | 2.312 | -0.119 | -0.055 | +0.015 | -0.139 | -1.7 | 37% | -0.0397 / -0.1949 |
| Q1-ORC-L | 8157 | 16.217 | -0.108 | -0.055 | +0.013 | -0.120 | -3.45 | 31% | -0.1129 / -0.1031 |
| Q2-ORC-S | 7809 | 15.525 | -0.136 | -0.084 | +0.000 | -0.152 | -3.75 | 30% | -0.1806 / -0.1025 |
| Q3-VWT-L | 9234 | 18.358 | -0.138 | -0.073 | -0.009 | -0.149 | -3.47 | 34% | -0.2116 / -0.069 |
| Q4-VWT-S | 7785 | 15.477 | -0.136 | -0.075 | +0.005 | -0.166 | -2.18 | 27% | -0.2612 / -0.0424 |
| S1-IDIO-S | 735 | 1.461 | -0.237 | -0.171 | -0.079 | -0.249 | -4.29 | 34% | -0.2401 / -0.2314 |
| S2-IDIO-L | 450 | 0.895 | -0.042 | +0.029 | +0.101 | -0.070 | -0.53 | 37% | -0.0916 / 0.0275 |
| T1-TOM-IX | 366 | 0.728 | -0.169 | -0.076 | +0.011 | -0.209 | -1.28 | 38% | -0.2339 / -0.1099 |
| T2-TOM-MEGA | 1981 | 3.938 | -0.199 | -0.142 | -0.079 | -0.236 | -2.31 | 34% | -0.2379 / -0.1572 |
| U1-HI120-L | 2085 | 4.145 | -0.189 | -0.124 | -0.047 | -0.198 | -6.98 | 32% | -0.1762 / -0.224 |
| U2-LO120-S | 1136 | 2.258 | -0.192 | -0.144 | -0.068 | -0.218 | -3.15 | 35% | -0.2115 / -0.1864 |
| V1-FOMC-IX | 60 | 0.119 | -0.281 | -0.180 | -0.100 | -0.340 | -2.33 | 31% | -0.3632 / -0.2089 |
| V2-FOMC-MEGA | 329 | 0.654 | -0.133 | -0.077 | -0.016 | -0.174 | -1.16 | 50% | -0.2112 / -0.049 |
| W1-INPLAY-L | 1606 | 3.193 | -0.131 | -0.085 | -0.000 | -0.152 | -1.47 | 44% | -0.0967 / -0.1611 |
| W2-INPLAY-S | 1550 | 3.082 | -0.135 | -0.091 | +0.012 | -0.153 | -2.05 | 44% | -0.1348 / -0.1359 |
| X1-EXT3-S | 27 | 0.054 | +1.817 | +1.863 | +1.977 | +1.315 | 1.84 | 30% | 1.2683 / 4.2341 |
| X1a-EXT2-S | 150 | 0.298 | +0.227 | +0.282 | +0.387 | +0.092 | 0.87 | 31% | 0.0847 / 0.4724 |
| X1b-EXT25-S-noon | 84 | 0.167 | +0.463 | +0.520 | +0.627 | +0.277 | 1.24 | 26% | 0.3419 / 0.8781 |
| X1c-EXT25-S-r05 | 114 | 0.227 | +0.094 | +0.145 | +0.209 | -0.095 | 0.38 | 36% | 0.0521 / 0.2358 |
| X1d-EXT25-S-r05-adv100 | 92 | 0.183 | -0.030 | +0.024 | +0.086 | -0.268 | -0.11 | 31% | -0.0313 / -0.0243 |
| X2-EXT3-L | 17 | 0.034 | -0.707 | -0.666 | -0.560 | -0.929 | -2.36 | 12% | -0.8377 / -0.2808 |
| Y1-GAPIDIO-L | 101 | 0.201 | -0.203 | -0.159 | -0.074 | -0.233 | -1.92 | 41% | -0.3029 / -0.1125 |
| Y2-GAPIDIO-S | 125 | 0.249 | -0.015 | +0.029 | +0.130 | -0.049 | -0.13 | 45% | 0.1552 / -0.1992 |
| Y2a-GAPIDIO-S-rv3 | 107 | 0.213 | -0.005 | +0.040 | +0.139 | -0.044 | -0.04 | 45% | 0.1484 / -0.1674 |
| Y2b-GAPIDIO-S-gap15 | 68 | 0.135 | -0.079 | -0.039 | +0.068 | -0.136 | -0.53 | 49% | -0.0 / -0.1531 |
| Z1-PREHOL-IX | 67 | 0.133 | -0.193 | -0.098 | -0.015 | -0.328 | -0.68 | 39% | 0.3473 / -0.5581 |
| Z2-PREHOL-MEGA | 367 | 0.73 | -0.116 | -0.060 | +0.003 | -0.234 | -0.56 | 50% | 0.1609 / -0.3948 |

## Families (mechanism -> best T3 result -> fate)
- A day-2 continuation / fade after extreme day-1 (A1-A4, A2a/b): best gross +0.128 (A2) -> no finalist.
- B fast sector lead-lag (B1-B4): gross +0.02..+0.03 on 2,800-12,000 trades, day t -2.7..-5.2 -> none.
- C VWAP-band reversion in mega-caps on flat tapes (C1-C4): gross ~0 -> none.
- D last-hour momentum / first-half-hour predictor (D1-D4): best gross +0.075 -> none.
- E leveraged-ETF rebalance flow at 15:00 (E1, E2, E1a/b): E1 finalist; fails T2 (-0.37) and CHECK (-0.38).
- F catalyst gap continuation (quiet day-1, big gap, rv10 >= 3): 6 trades -> none.
- G 5-minute shock bars (halt/limit proxy), fade and continuation (G1-G4): gross -0.07..+0.05 -> none.
- H NR7 compression breakout (H1-H2): gross +0.02 -> none.
- I mega-cap small gap fill (I1, I2, I1a/b): I1b finalist; fails T2 and 2024-26.
- J first pullback after a post-10:00 volume breakout (J1-J2): gross +0.04..+0.06 -> none.
- K overnight/intraday tug of war (K1, K2, K1a/b): K1 finalist (one-day carried); fails T2. Gross is positive but small
  in every window (+0.36 / +0.05 / +0.03 / +0.10).
- N 3-day reversal (N1-N2), O index intraday momentum (O1-O2), S no-news idiosyncratic reversion (S1-S2),
  T turn of month (T1-T2), U 120-day breakouts (U1-U2), V pre-FOMC drift (V1-V2), W stocks in play at 09:50 (W1-W2),
  Y news gap against the sector (Y1-Y2, Y2a/b), Z pre-holiday (Z1-Z2), P intraday personality (P1-P4),
  Q opening-range compression + trend-day persistence (Q1-Q4): all gross <= +0.14 -> none.
- X morning over-extension short (X1, X1a-d): X1 27 trades (+1.82 LIVE-L, too few); X1a/X1b finalists; fail T2 on
  LIVE-L / one-day share and 2025 (FIT); wider R (X1c/d) lowers gross -> the edge is front-loaded.
- Data gaps (not testable point-in-time): short squeezes on high-borrow names (only 2026 borrow snapshots); ORB filtered
  by pre-market volume (no extended-hours bars; W used 09:30-09:50 relative volume instead); auction imbalance (no feed).

## Universe diagnostic (PREREG_DIAG.md; map only, nothing selected)
All 73 configs on 2024-26 FIT+CHECK (1,182 names), split by names in / outside the T2/T3 list: median gross +0.025
overall, +0.014 inside, +0.002 outside; 9 configs >= +0.15 gross overall. Several LONG calendar / index configs that
failed T3 are positive here (T1 TOM-IX gross +0.295 / LIVE-L +0.085; Z2 PREHOL-MEGA +0.209 / +0.099; T2 TOM-MEGA +0.130 /
+0.014): 2024-26 bull-tape effects that were absent in 2021-22 — not evidence (they failed the mining window) and not
selected. out/diag_universe.json.

## Configs tried and multiple testing
73 configs this round (pre-registered; all reported above). Lineage ~609 configs (round 5: ~536). No new config reached
pooled day t 2.0 on clean data (best pooled: X1b +0.98). With 73 shots, a few T3 "finalists" at gross >= 0.15 are what
noise alone produces; T2 removed all 7.

## Data hygiene
- Locked block 2024-11-01..2025-02-28: frames read by month (locked months skipped), 1-minute walk / rv / personality
  tables through the pyarrow locked filter, daily tables through `r6lib.read_daily` (filter at read).
- Disclosure: once, in a smoke test at ~01:20 ET, the 2024-26 daily table (which contains locked daily rows) was loaded
  whole; the locked rows were dropped before any feature was computed and nothing from them was used or displayed.
- T2 cache stops at 2024-09-14 by construction. Alpaca GET only; no MarcoFlow calls; no secrets written.
- Sector map frozen on T3 daily returns (names absent from T3 mapped on FIT daily returns only).
- Survivorship: the 488-name list and the ETB filter are 2026 snapshots applied to 2021-24 (same convention as rounds 4-5).

## Next steps (backlog, not actions)
1. Universe: the bench is ~470 liquid names. The diagnostic shows the next ~700 lab names carry no more gross edge, so
   only a genuinely small-cap / catalyst universe (3,000+, ~15-20 GB per window) is still an open question.
2. Over-extension short (family X): the only mechanism with positive gross in 3 of 4 clean/check windows. A future clean
   test needs a NEW window (or the wider universe) and a cost-aware entry (it loses ~0.15-0.18R to LIVE-L costs).
3. Data we lack for three of the owner's example mechanisms: point-in-time borrow / short interest, pre-market volume,
   closing-auction imbalance. Without them those mechanisms cannot be tested honestly.
4. Keep the rule: mine one clean window, confirm on the other, check on 2024-26; never call T3-only results evidence.

Files: PREREG*.md (+ errata), r6lib.py, run6.py, mkmods.py, modules/, blocks.json, verdict6.py, summ6.py, diag6.py,
out/census_all.json, out/cards_*.json, out/diag_universe.json, STATUS.md.
