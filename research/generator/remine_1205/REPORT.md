# GEN RE-MINE 1205 — report (overnight 2026-12-05, 01:00–05:15 ET)

Educational only — not financial advice. Research only: no config, ledger, assignment, account or order change.
Locked block 2024-11-01..2025-02-28 never read. LIVE-L costs decide (LR8 and gross shown beside). Pre-registrations:
PREREG.md, PREREG_ADD1..ADD4.md (each committed and pushed before its scores).

## Bottom line
- **0 BENCH PASS.** Configurations scored on T3: **30,128** (base 8,000 + ADD1 6,000 + ADD2 128 + ADD3 6,000 + ADD4 10,000).
  Deflated-t threshold for that count: **t* = 4.14** (expected max of 30,128 null t's). Best T3 day t of any config: 2.50.
- 89 T3 gate passers → 85 exact-engine finalists (2 dropped for overlap ≥ 0.60 with a higher-ranked pick, 2 for roster overlap ≥ 0.60).
  On the exact engine (LIVE-L book): T3 (mined) mean avg R +0.149, 82/85 positive; **T2 mean −0.114, 14/85 positive;
  2024-26 mean −0.097, 14/85 ≥ 0.** Gross R: T3 +0.263 → T2 +0.008. The same selection effect as round 5, now on a
  window the miner never saw.
- No deploy stubs (nothing passed). Nothing for the Sunday 18:07 seat fill from this run.

## Why nothing can pass from this grammar (diagnostic, random 1,200-spec samples, n ≥ 50)
GROSS T3 day t: mean −0.07 (base) / +0.08 (hold geometries), sd 1.11 / 1.09 — the shape of pure chance.
LIVE-L costs ≈ 0.127R per trade (a fixed ≈ 0.04–0.10R part whatever the stop width), so the after-cost t distribution
sits at mean −3.7 (base) / −2.0 (hold). Searching harder raises t* faster than the best t.

## Runs
| Run | Grammar | Configs | T3 gate | Best T3 t | Engine finalists | Pass |
|---|---|---|---|---|---|---|
| Base | generator grammar, t05s1/t1s1/t1s05, 60/40 short, cost floor | 8,000 | 13 | 1.92 | 13 | 0 |
| ADD1 | same, hold/holdtr | 6,000 | 30 | 2.01 | 30 | 0 |
| ADD2 | market intraday momentum grid | 128 | 2 (→1) | 1.05 | 0 (roster overlap 0.81 with NM-RWN4-ns2-spyup05-notfri-short) | 0 |
| ADD3 | all 5 geometries | 6,000 | 13 | 2.50 | 13 | 0 |
| ADD4 | all 5 geometries | 10,000 | 31 (→30) | 1.97 | 29 (1 roster overlap) | 0 |

ADD2, information only (not eligible): T3 +0.068 (t 1.02), T2 −0.135 (t −2.30), FIT +0.236, CHECK −0.046 — does not hold.

## Near misses (honest: none is a pass)
- **GEN-RM1205B-25** (BullDiv, RVolDay ≤ 0.7, SMA20 slope ≤ −0.53, 09:50–11:00, QQQ > +0.6%, hold, long): T3 +0.162
  (w/o best +0.092, best 44%, t 0.99), T2 +0.281 (62 trades, w/o best +0.220, best 32%, t 1.43), FIT +0.263, CHECK +0.023
  (w/o best day negative in FIT and CHECK). Fails pooled t ≥ 2 (1.32) and T3 t* (0.99 vs 4.14).
- **GEN-RM1205B-05** (capitulation long, PM, QQQ < −0.6%, holdtr): positive in all 4 windows, w/o best day positive in all 4,
  but thin (T2 12 trades, 0.03/session) and best-day share ≥ 50% on T3/T2. Fails 5 conditions.
- 4 finalists are positive on T3, T2 and 2024-26 (B-05, B-06, B-19, B-25; all long, index-up or capitulation days);
  with 14/85 positive on each check window that is about what chance gives (≈ 2.3).

## Top 10 by pooled T3+T2 day t (exact engine; NOTE pooled includes the mined T3 window, so it flatters)
Green % and median day R are information only, never a selection input (rule 26). FIT + CHECK = the 2024-26 window.

| # | setup | window | n | avg LIVE-L | LR8 | gross | w/o best day | best-day share | day t | w/o top-2 | green % | median day R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | GEN-RM1205B-05-RSIslopelem14-VWAPxDn-ATRdge3-SMA20slopelem0p53-PM-QQQltm0p6-holdtr-long | T3 | 59 | +0.632 | +0.660 | +0.703 | +0.318 | +0.57 | +1.47 | +0.130 | 50 | -0.001 |
| 1 |  | T2 | 12 | +0.316 | +0.343 | +0.400 | +0.205 | +0.51 | +1.07 | +0.008 | 67 | +0.188 |
| 1 |  | FIT | 29 | +0.404 | +0.458 | +0.482 | +0.228 | +0.49 | +1.66 | +0.112 | 58 | +0.213 |
| 1 |  | CHECK | 25 | +0.352 | +0.392 | +0.425 | +0.160 | +0.60 | +1.48 | +0.104 | 71 | +0.206 |
| 1 | | POOLED T3+T2 | 71 | +0.579 | | | | | +1.60 | | | |
| 1 | | fails | T3 best<50%; T2 best<50%; pooled t>=2; T3 t>=4.14; T2 tps>=0.1 | | | | | | | | | |
| 2 | GEN-RM1205B-06-NewHOD-ATRdge8p1-OPEN-QQQgt0p3-hold-long | T3 | 370 | +0.248 | +0.266 | +0.317 | +0.124 | +0.52 | +1.51 | +0.083 | 44 | -0.728 |
| 2 |  | T2 | 73 | +0.077 | +0.081 | +0.147 | -0.083 | +2.02 | +0.33 | -0.171 | 31 | -0.863 |
| 2 |  | FIT | 241 | +0.082 | +0.107 | +0.152 | -0.105 | +2.03 | +0.39 | -0.210 | 40 | -0.510 |
| 2 |  | CHECK | 502 | -0.019 | +0.006 | +0.051 | -0.100 | - | -0.17 | -0.134 | 35 | -1.073 |
| 2 | | POOLED T3+T2 | 443 | +0.220 | | | | | +1.54 | | | |
| 2 | | fails | T2 wo_best>0; T3 best<50%; T2 best<50%; pooled t>=2; T3 t>=4.14 | | | | | | | | | |
| 3 | GEN-RM1205B-11-BarRngATRge0p093-NewLOD-ATRdge3-LATE-BRoplt0p35-holdtr-long | T3 | 944 | +0.284 | +0.331 | +0.387 | +0.190 | +0.36 | +1.58 | +0.109 | 54 | +0.080 |
| 3 |  | T2 | 330 | -0.018 | +0.029 | +0.087 | -0.073 | - | -0.22 | -0.101 | 46 | -0.250 |
| 3 |  | FIT | 494 | -0.064 | -0.016 | +0.041 | -0.095 | - | -0.53 | -0.123 | 50 | +0.056 |
| 3 |  | CHECK | 650 | -0.103 | -0.050 | +0.003 | -0.128 | - | -1.50 | -0.146 | 40 | -0.728 |
| 3 | | POOLED T3+T2 | 1274 | +0.206 | | | | | +1.53 | | | |
| 3 | | fails | T2 avg>0; T2 wo_best>0; T2 best<50%; pooled t>=2; T3 t>=4.14; 2024-26 avg>=0 | | | | | | | | | |
| 4 | GEN-RM1205E-28-BearDiv-LowWickge0p45-ATRdge3p9-AM-BRvwlt0p3-holdtr-short | T3 | 61 | +0.249 | +0.285 | +0.359 | +0.134 | +0.49 | +1.27 | +0.056 | 53 | +0.132 |
| 4 |  | T2 | 24 | +0.238 | +0.281 | +0.345 | -0.007 | +1.03 | +0.77 | -0.082 | 52 | +0.070 |
| 4 |  | FIT | 38 | -0.204 | -0.149 | -0.089 | -0.393 | - | -1.08 | -0.442 | 38 | -1.122 |
| 4 |  | CHECK | 103 | -0.132 | -0.083 | -0.019 | -0.200 | - | -0.98 | -0.245 | 40 | -0.744 |
| 4 | | POOLED T3+T2 | 85 | +0.246 | | | | | +1.50 | | | |
| 4 | | fails | T2 wo_best>0; T2 best<50%; pooled t>=2; T3 t>=4.14; 2024-26 avg>=0; T2 tps>=0.1 | | | | | | | | | |
| 5 | GEN-RM1205D-04-EMAdChglem0p1-Ret15mge0p59-ATRdge6p4-LAM-QQQltm0p3-hold-short | T3 | 718 | +0.163 | +0.197 | +0.239 | +0.110 | +0.34 | +1.44 | +0.069 | 48 | -0.296 |
| 5 |  | T2 | 174 | -0.004 | +0.011 | +0.076 | -0.056 | - | -0.03 | -0.101 | 40 | -0.808 |
| 5 |  | FIT | 292 | -0.075 | -0.043 | +0.003 | -0.195 | - | -0.36 | -0.303 | 41 | -0.950 |
| 5 |  | CHECK | 1078 | -0.114 | -0.073 | -0.030 | -0.189 | - | -0.95 | -0.233 | 30 | -1.880 |
| 5 | | POOLED T3+T2 | 892 | +0.130 | | | | | +1.39 | | | |
| 5 | | fails | T2 avg>0; T2 wo_best>0; T2 best<50%; pooled t>=2; T3 t>=4.14; 2024-26 avg>=0 | | | | | | | | | |
| 6 | GEN-RM1205E-04-BarRngATRge0p18-Ret15mge0p39-BarsSinceLODle9-PDLdistle0p11-OPEN-SPYltm0p5-t1s1-long | T3 | 140 | +0.267 | +0.342 | +0.386 | +0.223 | +0.40 | +1.65 | +0.124 | 49 | -0.239 |
| 6 |  | T2 | 27 | -0.214 | -0.155 | -0.091 | -0.257 | - | -1.00 | -0.302 | 50 | +0.291 |
| 6 |  | FIT | 65 | -0.033 | +0.045 | +0.096 | -0.328 | - | -0.12 | -0.510 | 33 | -1.131 |
| 6 |  | CHECK | 47 | -0.143 | -0.071 | -0.026 | -0.251 | - | -0.68 | -0.356 | 40 | -0.244 |
| 6 | | POOLED T3+T2 | 167 | +0.189 | | | | | +1.33 | | | |
| 6 | | fails | T2 avg>0; T2 wo_best>0; T2 best<50%; pooled t>=2; T3 t>=4.14; 2024-26 avg>=0; T2 tps>=0.1 | | | | | | | | | |
| 7 | GEN-RM1205B-25-BullDiv-RVolDayle0p7-SMA20slopelem0p53-AM-QQQgt0p6-hold-long | T3 | 286 | +0.162 | +0.224 | +0.280 | +0.092 | +0.44 | +0.99 | +0.032 | 38 | -1.071 |
| 7 |  | T2 | 62 | +0.281 | +0.350 | +0.406 | +0.220 | +0.32 | +1.43 | +0.147 | 54 | +0.436 |
| 7 |  | FIT | 115 | +0.263 | +0.311 | +0.373 | -0.188 | +1.61 | +0.55 | -0.322 | 42 | -0.947 |
| 7 |  | CHECK | 374 | +0.023 | +0.073 | +0.130 | -0.019 | +1.81 | +0.24 | -0.055 | 50 | +0.017 |
| 7 | | POOLED T3+T2 | 348 | +0.183 | | | | | +1.32 | | | |
| 7 | | fails | pooled t>=2; T3 t>=4.14 | | | | | | | | | |
| 8 | GEN-RM1205E-07-Ret15mge0p22-ADX7le23-SMA20dge0p35-LAM-BRopgt0p65-hold-long | T3 | 3079 | +0.162 | +0.217 | +0.268 | +0.098 | +0.41 | +1.51 | +0.040 | 44 | -0.794 |
| 8 |  | T2 | 1580 | -0.020 | +0.038 | +0.099 | -0.061 | - | -0.26 | -0.084 | 36 | -1.121 |
| 8 |  | FIT | 1672 | +0.050 | +0.106 | +0.156 | -0.136 | +3.61 | +0.24 | -0.176 | 46 | -1.196 |
| 8 |  | CHECK | 2507 | -0.078 | -0.022 | +0.025 | -0.122 | - | -0.90 | -0.152 | 38 | -2.777 |
| 8 | | POOLED T3+T2 | 4659 | +0.100 | | | | | +1.32 | | | |
| 8 | | fails | T2 avg>0; T2 wo_best>0; T2 best<50%; pooled t>=2; T3 t>=4.14; 2024-26 avg>=0 | | | | | | | | | |
| 9 | GEN-RM1205E-03-Flow3lem1-ATRdge2-Gapge1p4-Since950ATRlem0p28-MID-QQQgt0p6-hold-long | T3 | 667 | +0.178 | +0.235 | +0.277 | +0.149 | +0.18 | +1.94 | +0.121 | 42 | -0.731 |
| 9 |  | T2 | 343 | -0.060 | -0.000 | +0.050 | -0.110 | - | -0.46 | -0.156 | 39 | -0.441 |
| 9 |  | FIT | 324 | +0.123 | +0.171 | +0.223 | -0.014 | +1.11 | +0.46 | -0.143 | 39 | -0.457 |
| 9 |  | CHECK | 936 | -0.041 | +0.008 | +0.063 | -0.070 | - | -0.50 | -0.106 | 40 | -1.626 |
| 9 | | POOLED T3+T2 | 1010 | +0.097 | | | | | +1.30 | | | |
| 9 | | fails | T2 avg>0; T2 wo_best>0; T2 best<50%; pooled t>=2; T3 t>=4.14 | | | | | | | | | |
| 10 | GEN-RM1205E-11-BBpctge0p81-Ret15mge0p39-Eff6le0p14-AM-BRvwlt0p4-holdtr-short | T3 | 195 | +0.143 | +0.192 | +0.270 | +0.098 | +0.36 | +1.38 | +0.067 | 58 | +0.168 |
| 10 |  | T2 | 130 | +0.036 | +0.081 | +0.171 | -0.006 | +1.17 | +0.29 | -0.044 | 41 | -0.179 |
| 10 |  | FIT | 152 | -0.298 | -0.246 | -0.168 | -0.395 | - | -2.21 | -0.424 | 35 | -0.817 |
| 10 |  | CHECK | 426 | -0.200 | -0.145 | -0.074 | -0.231 | - | -1.31 | -0.253 | 46 | -0.319 |
| 10 | | POOLED T3+T2 | 325 | +0.100 | | | | | +1.26 | | | |
| 10 | | fails | T2 wo_best>0; T2 best<50%; pooled t>=2; T3 t>=4.14; 2024-26 avg>=0 | | | | | | | | | |


## Engines and data
Screen: frame-label outcomes (r4lib.outcomes, LIVE-L) for t05s1/t1s1/t1s05; generator `sim` (zero cost) + LIVE-L by exit
kind for hold/holdtr (T3 frames + bench_cache/t3/head.parquet tail rows). Verdict: round-5 r5lib / WB-TOP30-1204 exact
engine (own GEN module, raw hits, first-hit chain, 1-minute walk, testing-account book, LIVE-L latch). Data read-only from
bench_cache (built by pyramid-r6) and wbt (2024-26 1-min, locked-block filter).

## Next step (suggestion)
The generator grammar has no gross signal on a clean window; more random draws will not change that. Edge has to be found
gross-first (≥ 0.15R gross on two clean windows, by mechanism) before any cost/exit work — consistent with round 5.

Outputs: out/*_specs.jsonl / *_scores.jsonl (every scored config), out/*_candidates.json, out/*_roster_overlap.json,
out/cards_all.json (85 finalists), out/add2_info_only_cards.json, out/gross_diag_*.json, out/top10.md.
