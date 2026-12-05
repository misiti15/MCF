Educational only — not financial advice

# GY-REVIEW 1205 — Workbench results (scored after PREREG.md, commit 874d71a38a)

**How it was tested.** WB-TOP30-1204 pipeline unchanged (each parent's live module + live Graveyard YAML block, lab frames, raw qualifying
bars -> first-hit chain -> 1-minute exit walk -> LR8-basis costs + borrow -> the testing book as live since 12-02). CHECK = replay of the
live sessions after the fit half through 2026-12-03 (the last session on the engine's disk; 12-04 not in the replay); 2Y = 2024-10-01..
2026-10-08, locked block never read. Clean windows (round-5 bench, read-only cache): T3 = 2021-01-04..2022-12-30, T2 = 2023-01-03..
2024-09-13, LIVE-L costs decide (LR8 alongside). Columns: n / avg R / avg R w/o best day / worst day R (T3/T2: n / avg / w/o best / day t).
Rule-change context: CHECK sessions span 11-12 LR8 costs, 11-20 stop rounding / footrace, 12-02 ARENA U2 (-2R latch, 100 lots) and 12-03
halt scale (research/ledger.jsonl); the replay applies the 12-02 book to parent and copy alike, so no rule change separates them.

**Configurations tried: 199 (FIT screen). Copies: 12. Workbench-rule passes: 2. Passing the T3/T2 deploy bar too: 0. Nothing deployed.**

| Parent | role | copy | part changed | CHECK parent | CHECK copy | 2Y parent | 2Y copy | T3 copy (LIVE-L) | T2 copy (LIVE-L) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| `GEN-261019-01-VWAPxUp-ATRdge3p6-FromPCATRlem0p68-OPEN-BRvwgt0p7-t05s05-long` | promise | `WB1` | tighten atr_d_pct >= 3.6 -> 4.32 (20%) | 96 / -0.866 / -0.863 / -59.2 | 74 / -0.927 / -0.924 / -44.8 | 697 / +0.226 / +0.163 / -11.7 | 505 / +0.281 / +0.228 / -10.5 | 198 / -0.359 / -0.417 / t -3.5 (LR8 -0.311) | 72 / +0.149 / +0.106 / t +1.2 (LR8 +0.216) | **FAIL (check: FAIL avgR; 2y: PASS)** |
| `GEN-261019-01-VWAPxUp-ATRdge3p6-FromPCATRlem0p68-OPEN-BRvwgt0p7-t05s05-long` | promise | `WB2` | tighten breadth > 0.7 -> 0.8 (0.10) | 96 / -0.866 / -0.863 / -59.2 | 53 / -0.939 / -0.935 / -47.7 | 697 / +0.226 / +0.163 / -11.7 | 221 / +0.344 / +0.137 / -12.3 | 125 / -0.239 / -0.321 / t -2.0 (LR8 -0.185) | 26 / -0.061 / -0.239 / t -0.3 (LR8 +0.002) | **FAIL (check: FAIL avgR; 2y: FAIL w/o-best)** |
| `MF1-945-flowsell-vwapup` | promise | `WB1` | no Friday entries | 58 / -0.103 / -0.303 / -7.5 | 48 / -0.082 / -0.327 / -7.5 | 616 / +0.023 / +0.005 / -9.2 | 507 / +0.063 / +0.042 / -9.2 | 137 / -0.391 / -0.441 / t -2.8 (LR8 -0.321) | 136 / -0.206 / -0.250 / t -1.6 (LR8 -0.125) | **PASS (Workbench rule) but FAILS the T3/T2 deploy bar** |
| `MF1-945-flowsell-vwapup` | promise | `WB2` | daily ATR >= 2% of price (skip the slow names) | 58 / -0.103 / -0.303 / -7.5 | 57 / -0.138 / -0.346 / -7.5 | 616 / +0.023 / +0.005 / -9.2 | 557 / -0.006 / -0.026 / -9.2 | 150 / -0.338 / -0.382 / t -2.5 (LR8 -0.270) | 130 / -0.210 / -0.249 / t -1.7 (LR8 -0.135) | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |
| `GEN-261020-07-RSIslopege19-LowWickge0p33-ATRdge4p4-AM-BRvwgt0p7-hold-long` | archive | `WB1` | SPY from open on the trade's side by >= 0.3% (long: >= +0.3; short: <= -0.3) | 99 / -0.103 / -0.272 / -12.4 | 55 / -0.381 / -0.486 / -9.6 | 3115 / +0.039 / -0.038 / -103.1 | 2047 / -0.112 / -0.185 / -103.0 | 1449 / -0.140 / -0.299 / t -0.8 (LR8 -0.105) | 528 / -0.024 / -0.072 / t -0.2 (LR8 +0.005) | **FAIL (check: FAIL avgR w/o-best; 2y: FAIL avgR w/o-best)** |
| `GEN-261020-07-RSIslopege19-LowWickge0p33-ATRdge4p4-AM-BRvwgt0p7-hold-long` | archive | `WB2` | QQQ from open on the trade's side | 99 / -0.103 / -0.272 / -12.4 | 77 / -0.079 / -0.289 / -7.0 | 3115 / +0.039 / -0.038 / -103.1 | 2635 / -0.010 / -0.103 / -103.1 | 1713 / -0.134 / -0.267 / t -0.8 (LR8 -0.098) | 716 / -0.024 / -0.059 / t -0.2 (LR8 +0.006) | **FAIL (check: PASS; 2y: FAIL avgR w/o-best)** |
| `CWT14-failbrk-orl-p05-long` | archive | `WB1` | gap on the trade's side (short: gap down; long: gap up) | 2443 / -0.080 / -0.105 / -84.2 | 1342 / -0.060 / -0.107 / -53.2 | 44402 / -0.078 / -0.080 / -102.2 | 26199 / -0.068 / -0.071 / -60.0 | 13921 / -0.162 / -0.167 / t -9.5 (LR8 -0.083) | 11342 / -0.148 / -0.152 / t -9.6 (LR8 -0.068) | **PASS (Workbench rule) but FAILS the T3/T2 deploy bar** |
| `CWT14-failbrk-orl-p05-long` | archive | `WB2` | exit geometry t05s1 -> t1s1 (1R target / 1R stop) | 2443 / -0.080 / -0.105 / -84.2 | 2231 / -0.045 / -0.090 / -102.0 | 44402 / -0.078 / -0.080 / -102.2 | 35298 / -0.091 / -0.094 / -105.5 | 23469 / -0.146 / -0.151 / t -6.6 (LR8 -0.076) | 17563 / -0.125 / -0.130 / t -6.3 (LR8 -0.051) | **FAIL (check: FAIL worst-day; 2y: FAIL avgR)** |
| `heat_fade_short-FD` | archive | `WB1` | liquidity floor (min_adv) -> 250M | 2119 / -0.090 / -0.161 / -90.3 | 1627 / -0.103 / -0.174 / -87.1 | 36070 / -0.048 / -0.052 / -99.5 | 26354 / -0.044 / -0.048 / -101.2 | 15543 / -0.137 / -0.143 / t -6.0 (LR8 -0.054) | 12294 / -0.183 / -0.188 / t -8.5 (LR8 -0.099) | **FAIL (check: FAIL avgR; 2y: PASS)** |
| `heat_fade_short-FD` | archive | `WB2` | gap on the trade's side (short: gap down; long: gap up) | 2119 / -0.090 / -0.161 / -90.3 | 1425 / +0.012 / -0.047 / -103.8 | 36070 / -0.048 / -0.052 / -99.5 | 19074 / -0.040 / -0.045 / -99.0 | 10673 / -0.144 / -0.152 / t -5.0 (LR8 -0.058) | 7118 / -0.203 / -0.208 / t -8.6 (LR8 -0.110) | **FAIL (check: FAIL worst-day; 2y: PASS)** |
| `CWT14-failbrk-pdl-p05-R2A-short` | archive | `WB1` | SPY from open on the trade's side by >= 0.3% (long: >= +0.3; short: <= -0.3) | 328 / -0.069 / -0.116 / -26.7 | 38 / -0.572 / – / -21.7 | 11291 / -0.003 / -0.005 / -44.3 | 2364 / -0.003 / -0.008 / -19.1 | 1283 / -0.087 / -0.093 / t -6.0 (LR8 +0.001) | 549 / -0.096 / -0.103 / t -4.4 (LR8 -0.009) | **FAIL (check: FAIL avgR; 2y: PASS)** |
| `CWT14-failbrk-pdl-p05-R2A-short` | archive | `WB2` | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 328 / -0.069 / -0.116 / -26.7 | 105 / -0.248 / -0.271 / -22.5 | 11291 / -0.003 / -0.005 / -44.3 | 6014 / +0.011 / +0.009 / -30.4 | 2547 / -0.110 / -0.113 / t -7.8 (LR8 -0.023) | 1239 / -0.102 / -0.105 / t -7.2 (LR8 -0.015) | **FAIL (check: FAIL avgR w/o-best; 2y: PASS)** |

## Parents on the clean windows (LIVE-L; LR8 in brackets)

| Parent | T3 | T2 |
|---|---|---|
| `GEN-261019-01-VWAPxUp-ATRdge3p6-FromPCATRlem0p68-OPEN-BRvwgt0p7-t05s05-long` | 291 / -0.317 / -0.360 / t -3.9 (LR8 -0.264) | 111 / +0.035 / -0.040 / t +0.3 (LR8 +0.099) |
| `MF1-945-flowsell-vwapup` | 171 / -0.348 / -0.387 / t -2.8 (LR8 -0.276) | 170 / -0.209 / -0.244 / t -1.8 (LR8 -0.127) |
| `GEN-261020-07-RSIslopege19-LowWickge0p33-ATRdge4p4-AM-BRvwgt0p7-hold-long` | 1931 / -0.156 / -0.274 / t -1.1 (LR8 -0.120) | 796 / +0.001 / -0.029 / t +0.0 (LR8 +0.031) |
| `CWT14-failbrk-orl-p05-long` | 25431 / -0.151 / -0.154 / t -10.9 (LR8 -0.077) | 18652 / -0.152 / -0.154 / t -12.0 (LR8 -0.070) |
| `heat_fade_short-FD` | 19069 / -0.159 / -0.163 / t -7.0 (LR8 -0.077) | 14723 / -0.180 / -0.186 / t -8.5 (LR8 -0.095) |
| `CWT14-failbrk-pdl-p05-R2A-short` | 4485 / -0.102 / -0.103 / t -9.1 (LR8 -0.014) | 2089 / -0.106 / -0.108 / t -8.8 (LR8 -0.020) |

## Teardown — live record (all accounts, identical signals once, LR8), best day vs losing days

| Parent | live n / avg / w/o best | best day (R) | losing days | best day vs losing-day mean: SPY from open 09:50, SPY close, breadth 09:50 | where the losses sit |
|---|---|---|---|---|---|
| `GEN-261019-01-VWAPxUp-ATRdge3p6-FromPCATRlem0p68-OPEN-BRvwgt0p7-t05s05-long` | 76 / -0.632 / -0.843 | 2026-12-03 (+6.7R) | 7 of 10 | +0.17 vs -0.02; +0.60 vs -0.20; +0.60 vs +0.59 | 55 of 76 trades stopped (-64.5R); 11-25 Testing A alone -35.9R; Wednesdays -41.7R |
| `MF1-945-flowsell-vwapup` | 45 / -0.284 / -0.419 | 2026-11-24 (+5.6R) | 16 of 23 | +0.40 vs -0.11; +0.14 vs +0.02; +0.76 vs +0.50 | 10:xx entries -0.57R (09:5x +0.85R); SPY-up days -0.72R; 11 of 18 FIT losers were +0.5R first |
| `GEN-261020-07-RSIslopege19-LowWickge0p33-ATRdge4p4-AM-BRvwgt0p7-hold-long` | 201 / -0.262 / -0.346 | 2026-11-25 (+9.6R) | 7 of 12 | -0.80 vs +0.10; +1.75 vs -0.27; +0.29 vs +0.63 | stops -117R vs held-to-close winners +64.5R; down/flat SPY days -0.51..-1.12R; Thursdays -43.9R |
| `CWT14-failbrk-orl-p05-long` | 1947 / -0.107 / -0.123 | 2026-11-10 (+20.6R) | 24 of 33 | +0.07 vs +0.02; +0.13 vs -0.30; +0.44 vs +0.51 | 549 stops -646R vs 1,216 targets +495R; SPY-down days -0.27R; 11-04 bank cluster |
| `heat_fade_short-FD` | 1033 / -0.211 / -0.250 | 2026-11-16 (+27.2R) | 21 of 32 | -0.17 vs -0.01; -1.19 vs +0.24; +0.49 vs +0.51 | fades of up-tape days (11-18 triage: -0.61R on SPY-up days vs +0.16 down) |
| `CWT14-failbrk-pdl-p05-R2A-short` | 430 / -0.043 / -0.081 | 2026-11-19 (+5.9R) | 10 of 12 | +0.21 vs +0.10; -2.63 vs +0.56; +0.51 vs +0.56 | SPY-up days -0.14R (-23.5R); flattens -28.5R; Wednesdays -19.6R |

5 worst / 5 best live trades per parent (with MFE / MAE from 1-minute bars) and the component tables (exit reason, hour, SPY day,
weekday, nth entry per symbol-day, account) are in diag/<parent>.json. No candle images this round (text evidence only).

## Read

- **New Promise parents.** `GEN-261019-01` (Opening VWAP Cross-Up Buy): both copies lose more than the parent on CHECK (-0.93 / -0.94 vs
  -0.87R); the parent's +6.7R Graveyard session (12-03, three bitcoin ETFs) is one day. `MF1-945-flowsell-vwapup` (Early Sellers Above
  VWAP): WB1 *no Friday entries* meets the Workbench rule (CHECK -0.082 vs -0.103, 2Y +0.063 vs +0.023) but loses on both clean windows
  (T3 -0.391, T2 -0.206 LIVE-L; the parent -0.348 / -0.209) -> not deployable (round-5 finding: the 2-year window is in-sample).
- **Archive candidates.** `CWT14-failbrk-orl-p05-long` WB1 (*gap up only*) meets the Workbench rule (2Y paired t +6.4) but is
  -0.162 / -0.148R on T3 / T2: it loses less, it does not win. heat_fade_short-FD and the PDL short: no copy passes CHECK; every
  parent and copy is negative on T3 and T2 (day t -5 to -12). GEN-261020-07: no copy passes; its parent's 2-year is +0.039R
  (w/o best day -0.038), T3 -0.156, T2 +0.001 (w/o best day -0.030).
- Families (Remedies rule): gates on SPY/QQQ state 4 copies, 0 deployable; liquidity / ATR / breadth / weekday / gap-side 7 copies, 2
  Workbench passes, 0 deployable; exit geometry 1 copy, 0. No copy improved T3 and T2 both above zero.

Educational only — not financial advice
