# ROUND 11 — LIVE-L cost audit (tables)

Educational only — not financial advice.

All slippage in bps of the NBBO mid; s = +1 buy, −1 sell. `exc` = s × (fill − touch at submission) = cost beyond the quoted half-spread. CI = day-clustered bootstrap 95 %. n = fills, d = trading days.

## 1. LIVE-L provenance (research/primshorts_1126: load_live.py → calib_live.py → cells_live.json)

Model: cost_R = a / w + b per (price bucket × exit kind); OLS on winsorised [1, 99] % per-trade realised cost in R; w = |decision ref − stop| in bps. Fit on even days, validated on odd days, refit on all days.

| Cell | a (bps) | b (R) | n trades |
|---|---|---|---|
| *|market | 5.97 | 0.0442 | 9104 |
| *|stop | 4.55 | 0.0746 | 11471 |
| *|target | 2.14 | 0.0886 | 11556 |
| 10-20|market | 15.44 | 0.0137 | 793 |
| 10-20|stop | 15.17 | 0.0156 | 1037 |
| 10-20|target | 4.63 | 0.0528 | 1005 |
| 100+|market | 5.83 | 0.0495 | 3850 |
| 100+|stop | 3.31 | 0.0918 | 4340 |
| 100+|target | 1.93 | 0.1037 | 4430 |
| 20-50|market | 7.67 | 0.0200 | 1892 |
| 20-50|stop | 6.76 | 0.0422 | 2661 |
| 20-50|target | 1.22 | 0.0899 | 2714 |
| 5-10|market | 23.86 | 0.0142 | 451 |
| 5-10|stop | 25.65 | 0.0434 | 494 |
| 5-10|target | 15.02 | 0.0008 | 493 |
| 50-100|market | 4.93 | 0.0392 | 2118 |
| 50-100|stop | 4.43 | 0.0607 | 2939 |
| 50-100|target | 1.91 | 0.0901 | 2914 |

Validation (odd days): n 16165, live cost 0.1216R vs LIVE-L 0.1083R (error -0.0133R); median stop width 108 bps; live cost 13.6 bps per round trip.

| Validation by stop width | n | live R | LIVE-L R | live bps | median w bps |
|---|---|---|---|---|---|
| 100-200 | 5331 | 0.1151 | 0.0974 | 15.7 | 137 |
| 200+ | 3438 | 0.0649 | 0.0762 | 19.0 | 280 |
| 50-100 | 5491 | 0.1447 | 0.1217 | 10.7 | 73 |
| <50 | 1905 | 0.1767 | 0.1584 | 6.5 | 39 |

## 2. Primary paper fills (broker-confirmed submitted_at / filled_at), 2026-10-06..2026-12-01

| Fill type | ToD | measure | n | d | mean bps | 95 % CI |
|---|---|---|---|---|---|---|
| market entry | all | half-spread | 1604 | 40 | +4.91 | [+4.45, +5.40] |
| market entry | all | exc vs touch @submit | 1604 | 40 | +0.02 | [-0.15, +0.19] |
| market entry | all | mid drift submit→fill | 1604 | 40 | +0.00 | [-0.20, +0.17] |
| market entry | all | fill vs touch @fill | 1604 | 40 | -0.05 | [-0.15, +0.06] |
| market entry | all | paper delay (s) | 1604 | 40 | +2.10 | [+1.90, +2.30] |
| market entry | 09:30-10:00 | half-spread | 75 | 21 | +5.10 | [+3.79, +6.53] |
| market entry | 09:30-10:00 | exc vs touch @submit | 75 | 21 | -0.64 | [-1.18, -0.23] |
| market entry | 09:30-10:00 | mid drift submit→fill | 75 | 21 | -0.85 | [-1.58, -0.19] |
| market entry | 09:30-10:00 | fill vs touch @fill | 75 | 21 | +0.10 | [-0.37, +0.52] |
| market entry | 09:30-10:00 | paper delay (s) | 75 | 21 | +1.92 | [+1.71, +2.23] |
| market entry | 10:00-11:30 | half-spread | 740 | 40 | +5.25 | [+4.65, +5.87] |
| market entry | 10:00-11:30 | exc vs touch @submit | 740 | 40 | +0.07 | [-0.19, +0.28] |
| market entry | 10:00-11:30 | mid drift submit→fill | 740 | 40 | +0.02 | [-0.30, +0.27] |
| market entry | 10:00-11:30 | fill vs touch @fill | 740 | 40 | -0.02 | [-0.20, +0.15] |
| market entry | 10:00-11:30 | paper delay (s) | 740 | 40 | +2.21 | [+1.98, +2.44] |
| market entry | 11:30-15:45 | half-spread | 789 | 38 | +4.58 | [+4.15, +5.10] |
| market entry | 11:30-15:45 | exc vs touch @submit | 789 | 38 | +0.04 | [-0.17, +0.31] |
| market entry | 11:30-15:45 | mid drift submit→fill | 789 | 38 | +0.07 | [-0.15, +0.33] |
| market entry | 11:30-15:45 | fill vs touch @fill | 789 | 38 | -0.08 | [-0.23, +0.03] |
| market entry | 11:30-15:45 | paper delay (s) | 789 | 38 | +2.01 | [+1.79, +2.23] |
| market exit | all | half-spread | 465 | 37 | +4.87 | [+3.19, +6.40] |
| market exit | all | exc vs touch @submit | 465 | 37 | +0.12 | [-0.26, +0.52] |
| market exit | all | mid drift submit→fill | 465 | 37 | +0.10 | [-0.45, +0.78] |
| market exit | all | fill vs touch @fill | 465 | 37 | -0.00 | [-0.30, +0.28] |
| market exit | all | paper delay (s) | 465 | 37 | +5.15 | [+3.73, +6.95] |
| market exit | 11:30-15:45 | half-spread | 133 | 2 | +8.30 | [+8.25, +9.19] |
| market exit | 11:30-15:45 | exc vs touch @submit | 133 | 2 | +0.09 | [-0.79, +0.14] |
| market exit | 11:30-15:45 | mid drift submit→fill | 133 | 2 | +0.15 | [+0.14, +0.39] |
| market exit | 11:30-15:45 | fill vs touch @fill | 133 | 2 | -0.01 | [-0.02, +0.24] |
| market exit | 11:30-15:45 | paper delay (s) | 133 | 2 | +2.13 | [+1.96, +5.12] |
| market exit | 15:55-16:00 | half-spread | 332 | 35 | +3.50 | [+2.97, +4.14] |
| market exit | 15:55-16:00 | exc vs touch @submit | 332 | 35 | +0.13 | [-0.39, +0.67] |
| market exit | 15:55-16:00 | mid drift submit→fill | 332 | 35 | +0.09 | [-0.71, +0.86] |
| market exit | 15:55-16:00 | fill vs touch @fill | 332 | 35 | +0.00 | [-0.37, +0.35] |
| market exit | 15:55-16:00 | paper delay (s) | 332 | 35 | +6.36 | [+5.40, +7.13] |
| stop exit | all | half-spread @fill | 544 | 40 | +5.81 | [+4.77, +6.99] |
| stop exit | all | fill vs stop price | 544 | 40 | +5.64 | [+4.16, +7.39] |
| stop exit | all | half-spread @trigger | 533 | 40 | +6.02 | [+4.93, +7.25] |
| stop exit | all | exc vs touch @trigger | 533 | 40 | +4.29 | [+3.12, +5.65] |
| stop exit | all | fill vs touch @fill | 544 | 40 | +0.01 | [-0.17, +0.19] |
| stop exit | all | trigger→fill (s) | 533 | 40 | +18.16 | [+15.54, +20.84] |
| target (limit) | all | fill vs limit (− = better) | 572 | 40 | -1.91 | [-2.75, -1.41] |

Paper fill model: 76% of market fills print exactly at the touch prevailing at the fill time, 12% inside, 13% outside; 63% of orders are split into several partial fills although the median order is $3,201 and fits inside the displayed touch size 96% of the time (median qty / touch size 0.12).

### Market orders (entries + exits) by bucket: exc vs touch @submit

| Split | bucket | n | d | mean bps | 95 % CI | half-spread bps |
|---|---|---|---|---|---|---|
| price $ | 10-20 | 227 | 35 | +0.19 | [-0.28, +0.66] | 6.36 |
| price $ | 100+ | 726 | 41 | +0.08 | [-0.08, +0.28] | 5.18 |
| price $ | 20-50 | 432 | 41 | -0.02 | [-0.31, +0.24] | 3.97 |
| price $ | 5-10 | 179 | 33 | -0.45 | [-1.21, +0.33] | 7.90 |
| price $ | 50-100 | 499 | 40 | +0.15 | [-0.12, +0.45] | 3.49 |
| half-spread bps | 10+ | 245 | 36 | -0.26 | [-0.98, +0.41] | 13.71 |
| half-spread bps | 2-5 | 607 | 41 | +0.15 | [-0.10, +0.37] | 3.38 |
| half-spread bps | 5-10 | 569 | 41 | -0.12 | [-0.38, +0.20] | 7.05 |
| half-spread bps | <2 | 648 | 40 | +0.21 | [+0.08, +0.37] | 1.12 |
| σ30 1-min bps | 15-30 | 540 | 39 | -0.05 | [-0.36, +0.20] | 6.50 |
| σ30 1-min bps | 30+ | 248 | 34 | +0.29 | [-0.52, +0.94] | 7.89 |
| σ30 1-min bps | 8-15 | 480 | 40 | +0.09 | [-0.05, +0.26] | 4.42 |
| σ30 1-min bps | <8 | 669 | 39 | -0.02 | [-0.09, +0.06] | 2.20 |
| pace RVOL | 1-2 | 661 | 40 | +0.14 | [-0.14, +0.41] | 4.53 |
| pace RVOL | 2-4 | 230 | 35 | +0.07 | [-0.65, +0.68] | 4.91 |
| pace RVOL | 4+ | 74 | 20 | +0.21 | [-0.53, +0.79] | 6.09 |
| pace RVOL | <1 | 972 | 39 | -0.05 | [-0.20, +0.11] | 4.61 |
| qty / touch size | 0.25-1 | 485 | 41 | +0.21 | [-0.14, +0.56] | 5.87 |
| qty / touch size | >1 | 74 | 24 | -0.05 | [-1.36, +0.99] | 9.10 |
| qty / touch size | ≤0.25 | 1510 | 41 | -0.00 | [-0.17, +0.15] | 4.39 |
| in-play-like ($5+, RVOL≥2 or |gap|≥3 %) | in-play-like | 718 | 41 | +0.12 | [-0.29, +0.40] | 6.03 |
| in-play-like ($5+, RVOL≥2 or |gap|≥3 %) | other | 1351 | 41 | +0.00 | [-0.11, +0.14] | 4.31 |
| live stop width bps | 100-200 | 570 | 40 | -0.12 | [-0.32, +0.11] | 6.23 |
| live stop width bps | 200+ | 409 | 38 | +0.21 | [-0.40, +0.76] | 7.05 |
| live stop width bps | 50-100 | 646 | 40 | +0.05 | [-0.06, +0.21] | 3.39 |
| live stop width bps | <50 | 315 | 35 | +0.08 | [+0.00, +0.18] | 1.49 |
| time of day | 09:30-10:00 | 75 | 21 | -0.64 | [-1.18, -0.23] | 5.10 |
| time of day | 10:00-11:30 | 740 | 40 | +0.07 | [-0.19, +0.28] | 5.25 |
| time of day | 11:30-15:45 | 922 | 39 | +0.05 | [-0.12, +0.26] | 5.12 |
| time of day | 15:55-16:00 | 332 | 35 | +0.13 | [-0.39, +0.67] | 3.50 |
| role | entry_mkt | 1604 | 40 | +0.02 | [-0.15, +0.19] | 4.91 |
| role | exit_mkt | 465 | 37 | +0.12 | [-0.26, +0.52] | 4.87 |

OLS exc_bps = +0.18 +0.153·(w/100 bps) -0.050·(σ30/10 bps) -0.058·half-spread (n 1934): non-spread slippage does not grow with the stop width or volatility in these fills.

### Where LIVE-L's b comes from: the same a / w + b form fitted to the quoted half-spread alone (Primary)

| Leg | n | a (bps) | b (R) |
|---|---|---|---|
| entry half-spread | 1602 | 0.26 | 0.0396 |
| market-exit half-spread | 338 | 0.34 | 0.0263 |

Spread in bps rises with the stop width across names (wide-stop names are volatile and wide-quoted), so the spread lands almost entirely in b, not in a. Rounds 6-10 dropped a as "the spread part" and kept b × w on top of the real-quote spread: that double-counts the spread and then scales it by w.

## 3. Other 9 paper accounts (journal times = broker times; Testing 1/2, D/E/F, Gen, Graveyard, Explore 1, Live Lab)

| Fill type | subset | measure | n | d | mean bps | 95 % CI |
|---|---|---|---|---|---|---|
| market entry 10:00-11:30 | all | half-spread | 17877 | 37 | +5.11 | [+4.85, +5.34] |
| market entry 10:00-11:30 | all | exc vs touch @submit | 17877 | 37 | +0.06 | [-0.00, +0.12] |
| market entry 10:00-11:30 | all | fill vs touch @fill | 17877 | 37 | -0.04 | [-0.08, -0.01] |
| market entry 10:00-11:30 | in-play-like | half-spread | 5473 | 37 | +5.58 | [+5.21, +5.90] |
| market entry 10:00-11:30 | in-play-like | exc vs touch @submit | 5473 | 37 | +0.13 | [-0.08, +0.31] |
| market entry 10:00-11:30 | in-play-like | fill vs touch @fill | 5473 | 37 | -0.07 | [-0.18, +0.04] |
| market entry 10:00-11:30 | other | half-spread | 12404 | 37 | +4.90 | [+4.62, +5.16] |
| market entry 10:00-11:30 | other | exc vs touch @submit | 12404 | 37 | +0.03 | [-0.00, +0.07] |
| market entry 10:00-11:30 | other | fill vs touch @fill | 12404 | 37 | -0.03 | [-0.06, -0.00] |
| market exit | all | half-spread @fill | 10405 | 37 | +3.82 | [+3.37, +4.33] |
| market exit | all | fill vs touch @fill | 10405 | 37 | -0.03 | [-0.09, +0.03] |
| market exit | 15:55-16:00 | half-spread @fill | 9165 | 36 | +3.40 | [+3.14, +3.76] |
| market exit | 15:55-16:00 | fill vs touch @fill | 9165 | 36 | -0.03 | [-0.10, +0.05] |
| market exit | 15:55 in-play-like | half-spread @fill | 3079 | 36 | +3.59 | [+3.40, +3.86] |
| market exit | 15:55 in-play-like | fill vs touch @fill | 3079 | 36 | -0.14 | [-0.33, +0.05] |
| market exit | 15:55 other | half-spread @fill | 6086 | 36 | +3.31 | [+2.93, +3.80] |
| market exit | 15:55 other | fill vs touch @fill | 6086 | 36 | +0.03 | [-0.04, +0.11] |
| stop exit | all | half-spread @fill | 12252 | 37 | +5.19 | [+4.75, +5.67] |
| stop exit | all | fill vs stop price | 12252 | 37 | -0.37 | [-3.03, +1.50] |
| stop exit | all | fill vs touch @fill | 12252 | 37 | -0.15 | [-0.22, -0.07] |
| stop exit | in-play-like | half-spread @fill | 4495 | 37 | +5.74 | [+5.04, +6.36] |
| stop exit | in-play-like | fill vs stop price | 4495 | 37 | -1.40 | [-7.86, +2.69] |
| stop exit | in-play-like | fill vs touch @fill | 4495 | 37 | -0.22 | [-0.34, -0.09] |
| stop exit | other | half-spread @fill | 7757 | 37 | +4.87 | [+4.54, +5.18] |
| stop exit | other | fill vs stop price | 7757 | 37 | +0.23 | [-0.96, +1.52] |
| stop exit | other | fill vs touch @fill | 7757 | 37 | -0.10 | [-0.17, -0.04] |

## 4. Independent estimate: half-spread + square-root impact (in-play-like fills)

Pool: in-play-like fills ($5+, pace RVOL ≥ 2 or |gap| ≥ 3 %) on names with ADV ≥ $10M (the rounds 9-10 liquid filter). Impact per side = Y × daily ATR % × √(Q / ADV$), Y = 1 (upper end of the published 0.5-1 range). The square-root law is fitted on meta-orders of ~0.1-10 % of ADV; at Q / ADV ~ 1e-4 it is an extrapolation and an upper bound, since an order inside the displayed touch size pays no book walk.

| Order size Q | n | median bps | p90 bps | mean bps |
|---|---|---|---|---|
| $3,000 | 12614 | 1.68 | 5.75 | 2.62 |
| $5,000 | 12614 | 2.17 | 7.42 | 3.38 |
| $25,000 | 12614 | 4.85 | 16.58 | 7.56 |
| $100,000 | 12614 | 9.71 | 33.17 | 15.11 |

Orders of $3,000 that fit inside the displayed touch size (in-play-like Primary market orders, n 718): 92%.

Orders of $25,000 that fit inside the displayed touch size (in-play-like Primary market orders, n 718): 38%.

In-play-like quoted half-spread: median 4.75 bps, mean 5.58 bps (n 12614).

## 5. Proposed non-spread round-trip allowance (PROPOSAL ONLY — needs a ledger entry and owner approval)

- P11-pt: measured exc, entry +0.13 bps (floored at 0) + 15:55 market exit +0.13 bps → 0.26 bps per round trip
- P11-hi: upper CIs (+0.31 + +0.67) + 2 × mean impact at $25k (7.56) → 16.09 bps per round trip
- both keep the LR8 explicit items (1 bp entry cushion, max(1 bp, $0.01) exit, SEC/TAF/CAT, 1.2 bp borrow on shorts) and the full quoted spread at the real NBBO; they replace only LIVE-L's b × w.

## 6. Decision latency (not slippage): live entries are submitted ~75 s after the decision bar closes

Live bar_age at submission: median 1.26 min. Mid move decision-bar close → submission, in the trade's direction (Primary): all 1602 | 40 | -1.06 | [-2.68, +0.21] bps; 10:00-11:30 738 | 40 | -0.80 | [-3.22, +1.44] bps. Rounds 9-10 price entries at the real quote at decision + 2 s, so this gap is not charged there; it is small and not adverse on these fills (≈ 0.001R at the rounds 9-10 widths), but it is strategy-dependent and is NOT measured for the R9/R10 signals.

## 7. LIVE-L vs measured non-spread cost on the R9D / R9F / R10B / R10F trades

| Row | Split | n | median w bps | LIVE-L b×w bps | b×w R | measured exc RT bps [95 % CI] | overstatement R [95 % CI] |
|---|---|---|---|---|---|---|---|
| R9D | CHECK | 1180 | 1117 | 33.2 | 0.0267 | +0.26 [-0.47, +0.98] | +0.0264 [+0.0256, +0.0272] |
| R9F | CHECK | 2347 | 1499 | 46.9 | 0.0267 | +0.26 [-0.47, +0.98] | +0.0265 [+0.0259, +0.0271] |
| R10B | CHECK | 254 | 1321 | 44.3 | 0.0271 | +0.26 [-0.47, +0.98] | +0.0269 [+0.0262, +0.0275] |
| R10F | CHECK | 254 | 1321 | 44.3 | 0.0271 | +0.26 [-0.47, +0.98] | +0.0269 [+0.0262, +0.0275] |
| R9D | T2 | 1876 | 672 | 22.5 | 0.0286 | +0.26 [-0.47, +0.98] | +0.0282 [+0.0270, +0.0294] |
| R9F | T2 | 3463 | 903 | 31.3 | 0.0287 | +0.26 [-0.47, +0.98] | +0.0283 [+0.0273, +0.0293] |
| R10B | T2 | 391 | 927 | 29.0 | 0.0280 | +0.26 [-0.47, +0.98] | +0.0277 [+0.0267, +0.0287] |
| R10F | T2 | 391 | 927 | 29.0 | 0.0280 | +0.26 [-0.47, +0.98] | +0.0277 [+0.0267, +0.0287] |

## 8. Re-scored rows (spread at the real NBBO unchanged; only the non-spread cost changes)

Random-entry p95 shifted by each row's own mean cost change (approximate: its quote cache no longer exists). Strict = 7 criteria, SOLID = 5 (round-10 definition incl. Sharpe ≥ 1.5).

| Row | Split | Cost model | n | cost R (bps) | R/trade | t | Green d / w / m | Up / down / flat R | Sharpe | Avg R w/o best day | Strict | SOLID |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R9D | CHECK | LIVE-L | 1180 | 0.0330 (39.4) | -0.0363 | -2.03 | 41% / 38% / 29% | -0.039 / -0.014 / -0.049 | -1.89 | -0.0405 | fail (1/7) | fail (0/5) |
| R9D | CHECK | P11-pt | 1180 | 0.0066 (6.5) | -0.0099 | -0.55 | 44% / 48% / 36% | -0.013 / +0.012 / -0.022 | -0.51 | -0.0141 | fail (1/7) | fail (0/5) |
| R9D | CHECK | P11-hi | 1180 | 0.0233 (22.4) | -0.0266 | -1.48 | 42% / 46% / 29% | -0.029 / -0.005 / -0.039 | -1.39 | -0.0308 | fail (1/7) | fail (0/5) |
| R9D | CHECK | flat+0 | 1180 | 0.0063 (6.3) | -0.0096 | -0.54 | 44% / 48% / 36% | -0.013 / +0.012 / -0.022 | -0.50 | -0.0138 | fail (1/7) | fail (0/5) |
| R9D | CHECK | flat+5 | 1180 | 0.0116 (11.3) | -0.0149 | -0.83 | 44% / 48% / 29% | -0.018 / +0.007 / -0.027 | -0.78 | -0.0191 | fail (1/7) | fail (0/5) |
| R9D | CHECK | flat+10 | 1180 | 0.0168 (16.3) | -0.0201 | -1.13 | 44% / 48% / 29% | -0.023 / +0.002 / -0.033 | -1.05 | -0.0244 | fail (1/7) | fail (0/5) |
| R9D | CHECK | flat+20 | 1180 | 0.0274 (26.3) | -0.0307 | -1.71 | 41% / 43% / 29% | -0.033 / -0.009 / -0.044 | -1.60 | -0.0350 | fail (1/7) | fail (0/5) |
| R9D | CHECK | flat+40 | 1180 | 0.0485 (46.3) | -0.0518 | -2.89 | 38% / 36% / 29% | -0.054 / -0.030 / -0.065 | -2.69 | -0.0561 | fail (1/7) | fail (0/5) |
| R9F | CHECK | LIVE-L | 2347 | 0.0318 (53.2) | -0.0455 | -2.84 | 37% / 41% / 29% | -0.081 / -0.025 / -0.032 | -2.66 | -0.0514 | fail (1/7) | fail (0/5) |
| R9F | CHECK | P11-pt | 2347 | 0.0053 (6.6) | -0.0190 | -1.19 | 42% / 49% / 43% | -0.055 / +0.001 / -0.006 | -1.11 | -0.0249 | fail (1/7) | fail (0/5) |
| R9F | CHECK | P11-hi | 2347 | 0.0188 (22.4) | -0.0325 | -2.03 | 39% / 43% / 36% | -0.067 / -0.013 / -0.019 | -1.89 | -0.0384 | fail (1/7) | fail (0/5) |
| R9F | CHECK | flat+0 | 2347 | 0.0051 (6.4) | -0.0188 | -1.17 | 42% / 49% / 43% | -0.054 / +0.001 / -0.005 | -1.09 | -0.0247 | fail (1/7) | fail (0/5) |
| R9F | CHECK | flat+5 | 2347 | 0.0094 (11.4) | -0.0231 | -1.44 | 42% / 46% / 43% | -0.058 / -0.003 / -0.010 | -1.34 | -0.0289 | fail (1/7) | fail (0/5) |
| R9F | CHECK | flat+10 | 2347 | 0.0136 (16.4) | -0.0273 | -1.70 | 41% / 44% / 36% | -0.062 / -0.008 / -0.014 | -1.59 | -0.0332 | fail (1/7) | fail (0/5) |
| R9F | CHECK | flat+20 | 2347 | 0.0221 (26.4) | -0.0358 | -2.23 | 38% / 43% / 36% | -0.070 / -0.017 / -0.023 | -2.09 | -0.0417 | fail (1/7) | fail (0/5) |
| R9F | CHECK | flat+40 | 2347 | 0.0391 (46.4) | -0.0528 | -3.30 | 35% / 36% / 29% | -0.087 / -0.034 / -0.040 | -3.08 | -0.0587 | fail (1/7) | fail (0/5) |
| R10B | CHECK | LIVE-L | 254 | 0.0320 (50.0) | -0.0175 | -0.73 | 42% / 41% / 43% | -0.068 / -0.039 / +0.036 | -0.68 | -0.0239 | fail (0/7) | fail (0/5) |
| R10B | CHECK | P11-pt | 254 | 0.0051 (6.0) | +0.0094 | +0.39 | 45% / 51% / 57% | -0.042 / -0.013 / +0.064 | +0.36 | +0.0029 | fail (0/7) | fail (1/5) |
| R10B | CHECK | P11-hi | 254 | 0.0187 (21.8) | -0.0043 | -0.18 | 44% / 46% / 50% | -0.056 / -0.026 / +0.050 | -0.17 | -0.0107 | fail (0/7) | fail (0/5) |
| R10B | CHECK | flat+0 | 254 | 0.0049 (5.7) | +0.0096 | +0.40 | 45% / 51% / 57% | -0.041 / -0.013 / +0.064 | +0.37 | +0.0031 | fail (0/7) | fail (1/5) |
| R10B | CHECK | flat+5 | 254 | 0.0092 (10.7) | +0.0053 | +0.22 | 44% / 48% / 50% | -0.046 / -0.017 / +0.060 | +0.21 | -0.0012 | fail (0/7) | fail (1/5) |
| R10B | CHECK | flat+10 | 254 | 0.0135 (15.7) | +0.0010 | +0.04 | 44% / 46% / 50% | -0.050 / -0.021 / +0.056 | +0.04 | -0.0055 | fail (0/7) | fail (1/5) |
| R10B | CHECK | flat+20 | 254 | 0.0221 (25.7) | -0.0076 | -0.32 | 43% / 46% / 50% | -0.059 / -0.029 / +0.047 | -0.30 | -0.0141 | fail (0/7) | fail (0/5) |
| R10B | CHECK | flat+40 | 254 | 0.0393 (45.7) | -0.0248 | -1.03 | 42% / 41% / 36% | -0.077 / -0.046 / +0.030 | -0.96 | -0.0312 | fail (0/7) | fail (0/5) |
| R10F | CHECK | LIVE-L | 254 | 0.0320 (50.0) | -0.0207 | -0.86 | 41% / 41% / 43% | -0.075 / -0.041 / +0.035 | -0.81 | -0.0272 | fail (0/7) | fail (0/5) |
| R10F | CHECK | P11-pt | 254 | 0.0051 (6.0) | +0.0061 | +0.26 | 44% / 48% / 50% | -0.048 / -0.015 / +0.062 | +0.24 | -0.0004 | fail (0/7) | fail (1/5) |
| R10F | CHECK | P11-hi | 254 | 0.0187 (21.8) | -0.0075 | -0.31 | 43% / 46% / 50% | -0.062 / -0.028 / +0.049 | -0.29 | -0.0140 | fail (0/7) | fail (0/5) |
| R10F | CHECK | flat+0 | 254 | 0.0049 (5.7) | +0.0064 | +0.26 | 44% / 48% / 50% | -0.048 / -0.015 / +0.062 | +0.25 | -0.0002 | fail (0/7) | fail (1/5) |
| R10F | CHECK | flat+5 | 254 | 0.0092 (10.7) | +0.0021 | +0.09 | 44% / 48% / 50% | -0.052 / -0.019 / +0.058 | +0.08 | -0.0045 | fail (0/7) | fail (1/5) |
| R10F | CHECK | flat+10 | 254 | 0.0135 (15.7) | -0.0022 | -0.09 | 44% / 46% / 50% | -0.057 / -0.023 / +0.054 | -0.09 | -0.0088 | fail (0/7) | fail (0/5) |
| R10F | CHECK | flat+20 | 254 | 0.0221 (25.7) | -0.0109 | -0.45 | 42% / 46% / 43% | -0.066 / -0.031 / +0.045 | -0.42 | -0.0174 | fail (0/7) | fail (0/5) |
| R10F | CHECK | flat+40 | 254 | 0.0393 (45.7) | -0.0281 | -1.16 | 40% / 43% / 43% | -0.083 / -0.047 / +0.028 | -1.08 | -0.0345 | fail (0/7) | fail (0/5) |
| R9D | T2 | LIVE-L | 1876 | 0.0383 (28.5) | -0.0424 | -3.65 | 42% / 34% / 24% | -0.046 / -0.023 / -0.051 | -2.78 | -0.0447 | fail (1/7) | fail (0/5) |
| R9D | T2 | P11-pt | 1876 | 0.0101 (6.3) | -0.0142 | -1.23 | 46% / 47% / 38% | -0.018 / +0.006 / -0.024 | -0.93 | -0.0165 | fail (1/7) | fail (0/5) |
| R9D | T2 | P11-hi | 1876 | 0.0372 (22.2) | -0.0413 | -3.55 | 41% / 35% / 24% | -0.044 / -0.020 / -0.051 | -2.71 | -0.0435 | fail (1/7) | fail (0/5) |
| R9D | T2 | flat+0 | 1876 | 0.0096 (6.1) | -0.0138 | -1.19 | 46% / 47% / 38% | -0.017 / +0.007 / -0.023 | -0.90 | -0.0160 | fail (1/7) | fail (0/5) |
| R9D | T2 | flat+5 | 1876 | 0.0182 (11.1) | -0.0224 | -1.92 | 44% / 42% / 33% | -0.026 / -0.002 / -0.032 | -1.46 | -0.0246 | fail (1/7) | fail (0/5) |
| R9D | T2 | flat+10 | 1876 | 0.0268 (16.1) | -0.0309 | -2.66 | 43% / 39% / 29% | -0.034 / -0.010 / -0.041 | -2.02 | -0.0331 | fail (1/7) | fail (0/5) |
| R9D | T2 | flat+20 | 1876 | 0.0439 (26.1) | -0.0480 | -4.13 | 40% / 34% / 24% | -0.051 / -0.027 / -0.058 | -3.14 | -0.0502 | fail (1/7) | fail (0/5) |
| R9D | T2 | flat+40 | 1876 | 0.0781 (46.1) | -0.0822 | -7.03 | 35% / 25% / 14% | -0.085 / -0.061 / -0.093 | -5.35 | -0.0844 | fail (1/7) | fail (0/5) |
| R9F | T2 | LIVE-L | 3463 | 0.0366 (37.3) | -0.0331 | -3.52 | 44% / 38% / 19% | -0.048 / -0.026 / -0.023 | -2.68 | -0.0350 | fail (1/7) | fail (0/5) |
| R9F | T2 | P11-pt | 3463 | 0.0083 (6.3) | -0.0048 | -0.51 | 50% / 55% / 57% | -0.020 / +0.003 / +0.004 | -0.39 | -0.0068 | fail (1/7) | fail (0/5) |
| R9F | T2 | P11-hi | 3463 | 0.0307 (22.1) | -0.0272 | -2.89 | 45% / 41% / 24% | -0.042 / -0.018 / -0.019 | -2.20 | -0.0292 | fail (1/7) | fail (0/5) |
| R9F | T2 | flat+0 | 3463 | 0.0080 (6.0) | -0.0044 | -0.47 | 50% / 55% / 57% | -0.019 / +0.003 / +0.004 | -0.36 | -0.0064 | fail (1/7) | fail (0/5) |
| R9F | T2 | flat+5 | 3463 | 0.0150 (11.0) | -0.0115 | -1.22 | 49% / 49% / 43% | -0.027 / -0.003 / -0.003 | -0.93 | -0.0135 | fail (1/7) | fail (0/5) |
| R9F | T2 | flat+10 | 3463 | 0.0221 (16.0) | -0.0186 | -1.97 | 45% / 45% / 29% | -0.034 / -0.010 / -0.010 | -1.50 | -0.0206 | fail (1/7) | fail (0/5) |
| R9F | T2 | flat+20 | 3463 | 0.0363 (26.0) | -0.0327 | -3.47 | 43% / 36% / 14% | -0.048 / -0.023 / -0.025 | -2.64 | -0.0347 | fail (1/7) | fail (0/5) |
| R9F | T2 | flat+40 | 3463 | 0.0646 (46.0) | -0.0610 | -6.44 | 37% / 24% / 5% | -0.076 / -0.050 / -0.054 | -4.90 | -0.0630 | fail (1/7) | fail (0/5) |
| R10B | T2 | LIVE-L | 391 | 0.0352 (34.8) | -0.0488 | -2.43 | 42% / 41% / 24% | -0.040 / -0.069 / -0.045 | -1.85 | -0.0518 | fail (0/7) | fail (0/5) |
| R10B | T2 | P11-pt | 391 | 0.0075 (6.1) | -0.0212 | -1.06 | 45% / 49% / 38% | -0.013 / -0.041 / -0.017 | -0.81 | -0.0241 | fail (0/7) | fail (0/5) |
| R10B | T2 | P11-hi | 391 | 0.0291 (22.0) | -0.0428 | -2.12 | 44% / 43% / 29% | -0.038 / -0.061 / -0.036 | -1.61 | -0.0458 | fail (0/7) | fail (0/5) |
| R10B | T2 | flat+0 | 391 | 0.0071 (5.9) | -0.0208 | -1.04 | 45% / 49% / 38% | -0.012 / -0.040 / -0.017 | -0.79 | -0.0237 | fail (0/7) | fail (0/5) |
| R10B | T2 | flat+5 | 391 | 0.0140 (10.9) | -0.0277 | -1.38 | 45% / 48% / 29% | -0.020 / -0.047 / -0.023 | -1.05 | -0.0306 | fail (0/7) | fail (0/5) |
| R10B | T2 | flat+10 | 391 | 0.0208 (15.9) | -0.0345 | -1.71 | 44% / 47% / 29% | -0.028 / -0.053 / -0.029 | -1.31 | -0.0374 | fail (0/7) | fail (0/5) |
| R10B | T2 | flat+20 | 391 | 0.0345 (25.9) | -0.0482 | -2.37 | 43% / 43% / 29% | -0.044 / -0.066 / -0.041 | -1.81 | -0.0511 | fail (0/7) | fail (0/5) |
| R10B | T2 | flat+40 | 391 | 0.0618 (45.9) | -0.0755 | -3.65 | 40% / 39% / 24% | -0.076 / -0.093 / -0.065 | -2.78 | -0.0785 | fail (0/7) | fail (0/5) |
| R10F | T2 | LIVE-L | 391 | 0.0352 (34.8) | -0.0527 | -2.62 | 42% / 40% / 29% | -0.043 / -0.072 / -0.051 | -2.00 | -0.0556 | fail (0/7) | fail (0/5) |
| R10F | T2 | P11-pt | 391 | 0.0075 (6.1) | -0.0250 | -1.25 | 44% / 47% / 33% | -0.015 / -0.043 / -0.023 | -0.95 | -0.0279 | fail (0/7) | fail (0/5) |
| R10F | T2 | P11-hi | 391 | 0.0291 (22.0) | -0.0467 | -2.30 | 42% / 41% / 29% | -0.040 / -0.064 / -0.042 | -1.75 | -0.0495 | fail (0/7) | fail (0/5) |
| R10F | T2 | flat+0 | 391 | 0.0071 (5.9) | -0.0247 | -1.23 | 44% / 47% / 33% | -0.015 / -0.043 / -0.023 | -0.94 | -0.0275 | fail (0/7) | fail (0/5) |
| R10F | T2 | flat+5 | 391 | 0.0140 (10.9) | -0.0315 | -1.57 | 44% / 46% / 33% | -0.023 / -0.050 / -0.029 | -1.19 | -0.0344 | fail (0/7) | fail (0/5) |
| R10F | T2 | flat+10 | 391 | 0.0208 (15.9) | -0.0383 | -1.90 | 43% / 45% / 29% | -0.031 / -0.056 / -0.035 | -1.45 | -0.0412 | fail (0/7) | fail (0/5) |
| R10F | T2 | flat+20 | 391 | 0.0345 (25.9) | -0.0520 | -2.56 | 42% / 40% / 29% | -0.046 / -0.069 / -0.047 | -1.95 | -0.0549 | fail (0/7) | fail (0/5) |
| R10F | T2 | flat+40 | 391 | 0.0618 (45.9) | -0.0794 | -3.83 | 38% / 38% / 24% | -0.078 / -0.095 / -0.071 | -2.91 | -0.0823 | fail (0/7) | fail (0/5) |

Rule-change context: LR8 fee rates live 2026-11-12 (inside CHECK and inside the audited fill window 2026-10-06..2026-12-01; fees are charged identically in every model above). Execution rules effective inside the fill window: Primary position size ~$5k then ~$4k (2026-10-28), Testing cost filter CF (2026-10-30), LR1 half-day flatten + LR7 flatten retries (2026-11-12), TSZ1 half-size testing lots (2026-11-17), recorded live quotes (2026-11-18), U9-TGT quote check (2026-11-19), stop-price rounding (2026-11-20), BRAKE-BURST (2026-11-23); ARENA-U2 sizing (2026-12-02) is after it. None changes how a market order is filled against the NBBO.

