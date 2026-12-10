# P2-A2 results: cross-setup trade management (pile-ups, crowding, index turns, give-back)
*2026-12-10. Educational only - not financial advice. Paper research; no config, no PR, no orders. Pre-registration:
`PREREG.md` (written before any rule number); frozen finalists: `FROZEN.json` (written after FIT only).*

## Bottom line
- **Configurations tried: 47** (7 rules). **Finalists: 2. Passed: 0.** Nothing to propose as a Workbench copy.
- Entry gates (G1 crowding, G2 no shorts into an SPY turn-up, G3 no longs into an SPY roll-over, G4 midday long crowd):
  **0 of 27 configs eligible on FIT.** On the 2-year backtest crowded / index-turn entries are *better* than average, not
  worse (FIT shorts in the top crowding quintile +0.179R vs -0.085R in the bottom one). A cross-setup entry cap is not
  supported - consistent with guardrail STOP2 and research/crunch/w4_conditions.
- X3 crowd-only give-back lock (trail only for trades entered inside a same-side crowd): **0 of 4 eligible on FIT**
  (every config cut avg R by 0.04-0.14R). Joins the giveback programme (~22,000 configs, 0 pass): holding still wins,
  even when the lock is limited to correlated, crowded entries.
- **X1 index-turn short cover (SPY +1.0% off its 09:50+ low at/after 13:00 -> close open shorts at that bar): FAIL
  (near miss).** VALIDATE pooled avg R +0.0089 -> +0.0129 and w/o best day -0.0114 -> -0.0062 (bar 1 met), but only 2 of
  6 affected setups improved (bar 2 needs >= 60%); worst setup -0.0139R. Live (+5-min counterfactual): 2 affected setups,
  both better (+37.2R, mostly L3-gap-slope-rsi5hi-FD-WB4 +0.134R/trade on 10 sessions) - small sample, not a verdict.
  Same mechanism family as swing1118-L15 / swing1130-L20 (both failed): the late index squeeze is real on some days but
  does not help most short setups on unseen data.
- **X2 index roll-over long exit (SPY -0.4% off its high at/after 11:00 -> close open longs): FAIL.** VALIDATE avg R
  +0.0110 -> +0.0015, w/o best day -0.0039 -> -0.0116, 4 of 15 setups better, worst -0.087R (GEN-261022-01);
  Live 4 of 13 better, -47.1R net (w/o best day better only because the base best day is removed). The 12-09 11:00-12:00
  long pile-up is not fixed by an index-roll-over exit: on unseen data longs recover more often than not.
- Untested: crowd-aware entry ORDERING (the 5-min engine has no slot / book model); setup-level open-R peak give-back
  (needs a book with exit times). Both would need the production replay engine.

## Engines / sources (never mixed)
- 2-year backtest (5-min lab engine): pack signals (bench10 signal stage, 6d1a20cb) + the existing `generator.data.sim`;
  exits expressed only via its own `dend` / `trr`/`tra` inputs (no new simulator); base re-sim matched the pack r_lr8
  exactly (max diff 4e-16). Book-proxy rows. LR8 + 1.2bp short borrow. FIT 2024-10 + 2025-03..08; VALIDATE
  2025-09..2026-10. Locked block never read. GEN setups are screen-contaminated (non-GEN view shown).
- Live = LIVE_OOS_1102_1208 dup_first lots; exit rules scored as "Live + 5-min counterfactual exit" (actual fill and exit,
  alternative exit marked on Alpaca 5-min SIP closes, extra exit cost charged). Rule changes inside the window: LR8 11-12,
  C3-NS5 11-19, foot race + burst brake 11-20, ARENA 12-02, HALT-SCALE 12-03 (ROT-B5 12-09 is outside it).
- Caveat: Live crowding percentiles come from the short pre_1102 window (long side coarse: p80 = p90 = 14 lots); moot
  because every crowd rule dropped on FIT.

## Configs and selection
| rule | configs | FIT eligible | finalist (FROZEN) |
|---|---|---|---|
| X1 index-turn short cover | 8 | 6 | X1_1.0_1300 (largest FIT gain +0.025R) |
| X2 index roll-over long exit | 8 | 1 | X2_0.4_1100 (+0.0018R) |
| X3 crowd-only give-back lock | 4 | 0 | dropped |
| G1 crowding entry gate | 9 | 0 | dropped |
| G2 no shorts into SPY turn-up | 8 | 0 | dropped |
| G3 no longs into SPY roll-over | 8 | 0 | dropped |
| G4 midday long crowd window | 2 | 0 | dropped |
| **total** | **47** | 7 | 2 finalists, 0 PASS |

## Files
`fit_gates.csv`, `fit_exits.csv` (all 47 configs on FIT), `verdict_exits.csv`, `verdict_exits_persetup.csv`;
scripts `a2_feat.py`, `a2_bt.py`, `a2_gates.py`, `a2_exits.py`, `a2_score.py`; sims in `work/fit`, `work/val`.

## Tables
### Entry gates G1-G4 on FIT (2-year backtest, book rows; 27 configs; none eligible)
| id | eligible | affected | improved | worse | kept_share | base_n | base_avg_r | rule_avg_r | base_wo_best | rule_wo_best | d_avg | worst_d | rule_day_t |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G1_p80_all | False | 34 | 10 | 24 | 0.733 | 37529 | 0.0714 | 0.0151 | 0.0268 | -0.0125 | -0.0563 | -0.4242 | -1.73 |
| G1_p80_long | False | 18 | 5 | 13 | 0.744 | 16520 | 0.1707 | 0.1303 | 0.0527 | 0.0477 | -0.0404 | -0.4242 | 0.63 |
| G1_p80_short | False | 16 | 5 | 11 | 0.725 | 21009 | -0.0067 | -0.0779 | -0.0295 | -0.1011 | -0.0712 | -0.2874 | -3.24 |
| G1_p90_all | False | 19 | 4 | 15 | 0.711 | 16287 | 0.0718 | -0.0112 | 0.0283 | -0.0279 | -0.083 | -0.2159 | -2.81 |
| G1_p90_long | False | 8 | 2 | 6 | 0.678 | 6404 | 0.1351 | 0.0741 | 0.0859 | 0.0364 | -0.061 | -0.2159 | -1.68 |
| G1_p90_short | False | 11 | 2 | 9 | 0.732 | 9883 | 0.0308 | -0.0623 | -0.0152 | -0.0796 | -0.0931 | -0.1635 | -1.74 |
| G1_p95_all | False | 12 | 1 | 11 | 0.8 | 12645 | 0.0755 | 0.0102 | 0.0099 | -0.0246 | -0.0653 | -0.4515 | -0.25 |
| G1_p95_long | False | 4 | 1 | 3 | 0.741 | 4079 | 0.1476 | 0.1193 | 0.0401 | 0.0404 | -0.0283 | -0.0477 | -0.34 |
| G1_p95_short | False | 8 | 0 | 8 | 0.828 | 8566 | 0.0412 | -0.0363 | -0.0218 | -0.0728 | -0.0775 | -0.4515 | -0.15 |
| G2_0.4_1100 | False | 24 | 12 | 12 | 0.552 | 26319 | -0.0114 | -0.0578 | -0.0292 | -0.0674 | -0.0464 | -0.3417 | -4.35 |
| G2_0.4_1300 | False | 21 | 4 | 17 | 0.689 | 25167 | -0.014 | -0.0621 | -0.0312 | -0.0718 | -0.0481 | -0.2981 | -3.66 |
| G2_0.6_1100 | False | 23 | 10 | 13 | 0.634 | 25712 | -0.0108 | -0.0537 | -0.029 | -0.0639 | -0.0429 | -0.3211 | -3.96 |
| G2_0.6_1300 | False | 17 | 3 | 14 | 0.695 | 21311 | -0.0107 | -0.0628 | -0.031 | -0.0718 | -0.0521 | -0.2167 | -3.39 |
| G2_0.8_1100 | False | 23 | 9 | 14 | 0.71 | 25712 | -0.0108 | -0.0578 | -0.029 | -0.067 | -0.047 | -0.3125 | -3.33 |
| G2_0.8_1300 | False | 13 | 2 | 11 | 0.623 | 13650 | 0.0316 | -0.055 | -0.0013 | -0.0688 | -0.0866 | -0.2263 | -2.45 |
| G2_1.0_1100 | False | 19 | 9 | 10 | 0.759 | 23183 | -0.011 | -0.0319 | -0.0295 | -0.0534 | -0.0209 | -0.1879 | -2.65 |
| G2_1.0_1300 | False | 10 | 2 | 8 | 0.622 | 10891 | 0.0454 | -0.0007 | 0.004 | -0.0562 | -0.0461 | -0.1613 | -1.44 |
| G3_0.4_1100 | False | 21 | 4 | 17 | 0.561 | 18195 | 0.1676 | 0.1137 | 0.0659 | 0.0204 | -0.0539 | -0.5072 | -2.5 |
| G3_0.4_1300 | False | 13 | 4 | 9 | 0.622 | 12034 | 0.2099 | 0.2647 | 0.0779 | 0.057 | 0.0548 | -0.2371 | -1.99 |
| G3_0.6_1100 | False | 20 | 4 | 16 | 0.596 | 16233 | 0.2008 | 0.136 | 0.0882 | 0.0381 | -0.0648 | -0.5099 | -2.12 |
| G3_0.6_1300 | False | 13 | 2 | 11 | 0.678 | 12034 | 0.2099 | 0.2434 | 0.0779 | 0.0513 | 0.0335 | -0.2683 | -1.86 |
| G3_0.8_1100 | False | 19 | 5 | 14 | 0.647 | 16160 | 0.202 | 0.1539 | 0.0888 | 0.0599 | -0.0481 | -0.5063 | -1.25 |
| G3_0.8_1300 | False | 11 | 4 | 7 | 0.625 | 9017 | 0.2033 | 0.2575 | 0.1001 | 0.0884 | 0.0542 | -0.2156 | -0.66 |
| G3_1.0_1100 | False | 19 | 8 | 11 | 0.705 | 16160 | 0.202 | 0.1936 | 0.0888 | 0.0964 | -0.0084 | -0.51 | -0.46 |
| G3_1.0_1300 | False | 11 | 4 | 7 | 0.656 | 9017 | 0.2033 | 0.2436 | 0.1001 | 0.0858 | 0.0403 | -0.2449 | -0.64 |
| G4_p80 | False | 6 | 2 | 4 | 0.806 | 4126 | 0.1787 | 0.1516 | 0.1057 | 0.0857 | -0.0271 | -0.5126 | 0.3 |
| G4_p90 | False | 3 | 1 | 2 | 0.859 | 1886 | 0.0973 | 0.0564 | -0.06 | -0.0318 | -0.0409 | -0.0886 | -1.41 |

### Exit rules X1-X3 on FIT (2-year backtest re-simulated, book rows; 20 configs)
| id | eligible | affected | improved | worse | base_n | base_avg_r | rule_avg_r | base_wo_best | rule_wo_best | d_avg | worst_d | base_day_t | rule_day_t |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| X1_0.4_1100 | True | 29 | 17 | 12 | 22340 | -0.0154 | -0.008 | -0.0528 | -0.0446 | 0.0074 | -0.2298 | -2.86 | -2.9 |
| X1_0.4_1300 | True | 30 | 20 | 10 | 24137 | -0.0087 | 0.014 | -0.0419 | -0.0196 | 0.0227 | -0.0828 | -2.95 | -2.55 |
| X1_0.6_1100 | True | 26 | 14 | 12 | 23826 | -0.004 | 0.0052 | -0.0378 | -0.0277 | 0.0092 | -0.1273 | -3.37 | -3.1 |
| X1_0.6_1300 | True | 29 | 21 | 8 | 25530 | 0.0072 | 0.0288 | -0.0259 | -0.0049 | 0.0216 | -0.0891 | -2.78 | -2.35 |
| X1_0.8_1100 | False | 24 | 10 | 12 | 19764 | -0.0181 | -0.0241 | -0.0613 | -0.0679 | -0.006 | -0.1582 | -2.13 | -2.15 |
| X1_0.8_1300 | True | 25 | 15 | 10 | 24520 | -0.0064 | 0.006 | -0.0223 | -0.0117 | 0.0124 | -0.2356 | -2.79 | -2.55 |
| X1_1.0_1100 | False | 22 | 10 | 12 | 21142 | -0.0127 | -0.0164 | -0.0368 | -0.0407 | -0.0037 | -0.1729 | -2.4 | -2.35 |
| X1_1.0_1300 | True | 16 | 11 | 5 | 18508 | -0.0199 | 0.0051 | -0.0433 | -0.0188 | 0.025 | -0.0249 | -2.2 | -2.0 |
| X2_0.4_1100 | True | 11 | 6 | 5 | 13908 | 0.1279 | 0.1297 | 0.0004 | 0.0037 | 0.0018 | -0.0803 | -0.63 | -0.55 |
| X2_0.4_1300 | False | 14 | 1 | 13 | 14706 | 0.1699 | 0.0405 | 0.047 | 0.0157 | -0.1294 | -0.5763 | 0.06 | -1.15 |
| X2_0.6_1100 | False | 11 | 5 | 6 | 11992 | 0.0771 | 0.0751 | 0.009 | 0.0087 | -0.002 | -0.1115 | -0.05 | -0.14 |
| X2_0.6_1300 | False | 16 | 4 | 12 | 16209 | 0.1677 | 0.0549 | 0.0567 | 0.0353 | -0.1128 | -0.5533 | -0.03 | -1.2 |
| X2_0.8_1100 | False | 10 | 3 | 7 | 12300 | 0.076 | 0.0581 | 0.0111 | -0.0054 | -0.0179 | -0.0639 | -0.37 | -0.61 |
| X2_0.8_1300 | False | 10 | 0 | 10 | 10794 | 0.2338 | 0.1286 | 0.0744 | 0.0354 | -0.1052 | -0.2575 | 0.12 | -0.46 |
| X2_1.0_1100 | False | 11 | 5 | 6 | 10804 | 0.1329 | 0.1108 | 0.0602 | 0.0385 | -0.0221 | -0.1095 | 0.64 | 0.27 |
| X2_1.0_1300 | False | 9 | 2 | 7 | 9585 | 0.2434 | 0.1384 | 0.054 | 0.0324 | -0.105 | -0.2551 | 0.19 | -0.27 |
| X3_1.0_0.5 | False | 9 | 3 | 6 | 8804 | 0.1834 | 0.1415 | 0.0578 | 0.0649 | -0.0419 | -0.4365 | -1.24 | -1.4 |
| X3_1.0_1.0 | False | 4 | 0 | 4 | 3555 | 0.3717 | 0.2334 | 0.0217 | 0.0007 | -0.1383 | -0.4004 | 0.69 | 0.59 |
| X3_1.5_0.5 | False | 9 | 3 | 6 | 8804 | 0.1834 | 0.1465 | 0.0578 | 0.0646 | -0.0369 | -0.3756 | -1.24 | -1.42 |
| X3_1.5_1.0 | False | 4 | 0 | 4 | 3555 | 0.3717 | 0.2432 | 0.0217 | -0.0014 | -0.1285 | -0.3478 | 0.69 | 0.58 |

### Finalists: FIT / VALIDATE / Live (affected setups pooled)
| id | split | source | affected | improved | worse | worst_d | base_n | base_sessions | base_avg_r | rule_avg_r | base_wo_best | rule_wo_best | base_best_share | rule_best_share | base_wo_top2 | rule_wo_top2 | base_day_t | rule_day_t | d_avg | d_wo_best | boot_lo | boot_hi | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| X1_1.0_1300 | FIT | 2-year backtest (5-min lab engine) | 16 | 11 | 5 | -0.0249 | 18508 | 149 | -0.0199 | 0.0051 | -0.0433 | -0.0188 |  | 4.381 | -0.066 | -0.0408 | -2.2 | -2.0 | 0.025 | 0.0245 |  |  |  |
| X1_1.0_1300 | VALIDATE | 2-year backtest (5-min lab engine) | 6 | 2 | 3 | -0.0139 | 14539 | 290 | 0.0089 | 0.0129 | -0.0114 | -0.0062 | 2.245 | 1.473 | -0.0211 | -0.016 | 1.69 | 1.72 | 0.004 | 0.0052 |  |  |  |
| X1_1.0_1300 | VALIDATE_nonGEN | 2-year backtest (5-min lab engine) | 4 | 1 | 2 | -0.0139 | 8338 | 268 | -0.0217 | -0.02 | -0.0392 | -0.0295 |  |  | -0.0469 | -0.037 | 1.71 | 1.63 | 0.0017 | 0.0097 |  |  |  |
| X1_1.0_1300 | LIVE | Live + 5-min counterfactual exit | 2 | 2 | 0 | 0.0144 | 370 | 10 | -0.2652 | -0.1646 | -0.3713 | -0.2596 |  |  | -0.4634 | -0.3464 | 1.18 | 1.27 | 0.1006 | 0.1117 | 0.0 | 0.1617 | {"c1": true, "c2": false, "live_not_contradicted": true, "PASS": false} |
| X2_0.4_1100 | FIT | 2-year backtest (5-min lab engine) | 11 | 6 | 5 | -0.0803 | 13908 | 149 | 0.1279 | 0.1297 | 0.0004 | 0.0037 | 0.997 | 0.972 | -0.0156 | -0.0123 | -0.63 | -0.55 | 0.0018 | 0.0033 |  |  |  |
| X2_0.4_1100 | VALIDATE | 2-year backtest (5-min lab engine) | 15 | 4 | 11 | -0.087 | 39432 | 294 | 0.011 | 0.0015 | -0.0039 | -0.0116 | 1.348 | 8.488 | -0.0147 | -0.0202 | -1.59 | -2.08 | -0.0095 | -0.0077 |  |  |  |
| X2_0.4_1100 | VALIDATE_nonGEN | 2-year backtest (5-min lab engine) | 5 | 3 | 2 | -0.0476 | 20650 | 294 | -0.0074 | -0.0118 | -0.009 | -0.0134 |  |  | -0.0103 | -0.0149 | -0.96 | -1.34 | -0.0044 | -0.0044 |  |  |  |
| X2_0.4_1100 | LIVE | Live + 5-min counterfactual exit | 13 | 4 | 9 | -0.2181 | 2019 | 26 | 0.0051 | -0.0183 | -0.1048 | -0.0842 | 19.858 |  | -0.1252 | -0.1002 | -0.63 | -0.15 | -0.0234 | 0.0206 | -0.1354 | 0.0753 | {"c1": false, "c2": false, "live_not_contradicted": true, "PASS": false} |

### Finalists per affected setup (Remedies view)
| id | split | setup | n | changed_share | base_avg | rule_avg | d_avg | d_total |
|---|---|---|---|---|---|---|---|---|
| X1_1.0_1300 | FIT | CWT09-gapdn-vwaploss-g10-short | 203 | 0.123 | 0.0593 | 0.0784 | 0.0191 | 3.87 |
| X1_1.0_1300 | FIT | GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short | 607 | 0.096 | -0.0376 | -0.0387 | -0.001 | -0.63 |
| X1_1.0_1300 | FIT | GEN-261021-01-BearDiv-RVolDayle0p47-BarsSinceHODle0-LAM-SPYltm0p25-t1s1-short | 126 | 0.071 | 0.0994 | 0.0794 | -0.02 | -2.52 |
| X1_1.0_1300 | FIT | GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short | 575 | 0.078 | 0.0323 | 0.0774 | 0.0451 | 25.95 |
| X1_1.0_1300 | FIT | GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short | 2408 | 0.053 | 0.1107 | 0.1164 | 0.0057 | 13.63 |
| X1_1.0_1300 | FIT | GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short | 401 | 0.065 | 0.048 | 0.0419 | -0.0061 | -2.45 |
| X1_1.0_1300 | FIT | L3-gap-slope-fromopen-FD | 3009 | 0.083 | 0.03 | 0.0606 | 0.0306 | 92.06 |
| X1_1.0_1300 | FIT | L3-gap-slope-rsi5hi-FD-WB4 | 592 | 0.086 | 0.1156 | 0.1409 | 0.0253 | 14.98 |
| X1_1.0_1300 | FIT | NM-MF3-qqqdn-gapdn-FD | 422 | 0.083 | -0.033 | 0.0064 | 0.0394 | 16.64 |
| X1_1.0_1300 | FIT | RW3-gapdn-rsi5pop-flowsell-short-FD | 1337 | 0.087 | -0.0776 | -0.0432 | 0.0344 | 46.01 |
| X1_1.0_1300 | FIT | RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 | 975 | 0.102 | -0.1077 | -0.0687 | 0.039 | 37.99 |
| X1_1.0_1300 | FIT | RW5-heat30-flowsell-rsi5pop-gapdn-short-FD | 1219 | 0.081 | -0.0388 | -0.0079 | 0.0309 | 37.68 |
| X1_1.0_1300 | FIT | RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 | 661 | 0.057 | -0.0382 | -0.0075 | 0.0307 | 20.31 |
| X1_1.0_1300 | FIT | RW7-gapdn-bounce-early-short-FD | 5790 | 0.064 | -0.0922 | -0.0641 | 0.0281 | 162.63 |
| X1_1.0_1300 | FIT | ST3-rsi5up-short-pm-t1s1-FD | 71 | 0.07 | 0.0565 | 0.0316 | -0.0249 | -1.77 |
| X1_1.0_1300 | FIT | ST5-pdbrkup-short-mid-t05s1-FD | 112 | 0.071 | -0.0749 | -0.0827 | -0.0078 | -0.87 |
| X1_1.0_1300 | VALIDATE | CWT09-gapdn-vwaploss-g10-short | 411 | 0.056 | 0.0382 | 0.0352 | -0.003 | -1.22 |
| X1_1.0_1300 | VALIDATE | GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRoplt0p5-t1s1-short | 3438 | 0.052 | 0.0078 | 0.0071 | -0.0007 | -2.47 |
| X1_1.0_1300 | VALIDATE | GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-BRvwgt0p7-holdtr-short | 2763 | 0.069 | 0.1027 | 0.1193 | 0.0166 | 45.86 |
| X1_1.0_1300 | VALIDATE | L3-gap-slope-fromopen-FD | 5834 | 0.113 | -0.0342 | -0.0343 | -0.0 | -0.26 |
| X1_1.0_1300 | VALIDATE | L3-gap-slope-rsi5hi-FD-WB4 | 1728 | 0.078 | 0.0176 | 0.0296 | 0.012 | 20.79 |
| X1_1.0_1300 | VALIDATE | ST5-pdbrkup-short-mid-t05s1-FD | 365 | 0.068 | -0.0749 | -0.0888 | -0.0139 | -5.07 |
| X1_1.0_1300 | LIVE | GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short | 104 | 0.067 | 0.2314 | 0.2458 | 0.0144 | 1.5 |
| X1_1.0_1300 | LIVE | L3-gap-slope-rsi5hi-FD-WB4 | 266 | 0.158 | -0.4593 | -0.3251 | 0.1342 | 35.7 |
| X2_0.4_1100 | FIT | CWT14-failbrk-orl-p10-long-WB5 | 3708 | 0.204 | -0.0244 | -0.0335 | -0.0091 | -33.7 |
| X2_0.4_1100 | FIT | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | 898 | 0.079 | 0.1234 | 0.1392 | 0.0158 | 14.17 |
| X2_0.4_1100 | FIT | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | 457 | 0.744 | 0.6182 | 0.5379 | -0.0803 | -36.69 |
| X2_0.4_1100 | FIT | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | 2025 | 0.071 | 0.4314 | 0.4302 | -0.0012 | -2.51 |
| X2_0.4_1100 | FIT | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | 182 | 0.077 | 0.085 | 0.0862 | 0.0012 | 0.22 |
| X2_0.4_1100 | FIT | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | 2840 | 0.179 | 0.2533 | 0.2644 | 0.0111 | 31.56 |
| X2_0.4_1100 | FIT | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | 1209 | 0.261 | 0.1573 | 0.1501 | -0.0072 | -8.71 |
| X2_0.4_1100 | FIT | NS1-rsidip-rsi5pop-long | 73 | 0.192 | -0.0465 | -0.0543 | -0.0078 | -0.57 |
| X2_0.4_1100 | FIT | NS5-sma50-flush-oversold-long | 377 | 0.22 | -0.2165 | -0.132 | 0.0845 | 31.85 |
| X2_0.4_1100 | FIT | ST7-rsi50dn-long-pm-t1s1-FD | 179 | 0.335 | -0.1432 | -0.1307 | 0.0125 | 2.24 |
| X2_0.4_1100 | FIT | ULT-05-withgap-cont-long | 1962 | 0.215 | -0.1074 | -0.0942 | 0.0132 | 25.97 |
| X2_0.4_1100 | VALIDATE | CWT14-failbrk-orl-p10-long-WB5 | 13149 | 0.181 | -0.0207 | -0.0255 | -0.0048 | -63.45 |
| X2_0.4_1100 | VALIDATE | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | 1412 | 0.078 | -0.0159 | -0.0281 | -0.0122 | -17.18 |
| X2_0.4_1100 | VALIDATE | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | 2161 | 0.143 | -0.0376 | -0.0095 | 0.0281 | 60.79 |
| X2_0.4_1100 | VALIDATE | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | 1178 | 0.568 | 0.1127 | 0.0257 | -0.087 | -102.49 |
| X2_0.4_1100 | VALIDATE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | 817 | 0.053 | 0.0142 | 0.0017 | -0.0125 | -10.24 |
| X2_0.4_1100 | VALIDATE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | 692 | 0.066 | 0.1065 | 0.1056 | -0.0009 | -0.65 |
| X2_0.4_1100 | VALIDATE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | 2681 | 0.127 | 0.017 | 0.0109 | -0.0061 | -16.44 |
| X2_0.4_1100 | VALIDATE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | 736 | 0.192 | 0.1001 | 0.0311 | -0.069 | -50.81 |
| X2_0.4_1100 | VALIDATE | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | 2716 | 0.095 | -0.0207 | -0.0334 | -0.0126 | -34.25 |
| X2_0.4_1100 | VALIDATE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | 5501 | 0.147 | 0.0366 | 0.0224 | -0.0142 | -77.91 |
| X2_0.4_1100 | VALIDATE | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | 890 | 0.242 | 0.2335 | 0.1962 | -0.0372 | -33.14 |
| X2_0.4_1100 | VALIDATE | NS1-rsidip-rsi5pop-long | 329 | 0.103 | 0.0453 | 0.0527 | 0.0074 | 2.45 |
| X2_0.4_1100 | VALIDATE | NS5-sma50-flush-oversold-long | 759 | 0.199 | 0.0349 | 0.0403 | 0.0054 | 4.08 |
| X2_0.4_1100 | VALIDATE | ST7-rsi50dn-long-pm-t1s1-FD | 732 | 0.24 | 0.1226 | 0.075 | -0.0476 | -34.83 |
| X2_0.4_1100 | VALIDATE | ULT-05-withgap-cont-long | 5681 | 0.068 | -0.0022 | -0.002 | 0.0003 | 1.58 |
| X2_0.4_1100 | LIVE | CWT14-failbrk-orl-p10-long-WB5 | 305 | 0.292 | 0.0332 | 0.0228 | -0.0104 | -3.17 |
| X2_0.4_1100 | LIVE | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | 265 | 0.068 | -0.2425 | -0.2254 | 0.0172 | 4.55 |
| X2_0.4_1100 | LIVE | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | 394 | 0.721 | 0.0271 | -0.1189 | -0.146 | -57.52 |
| X2_0.4_1100 | LIVE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | 46 | 0.152 | 0.043 | -0.0063 | -0.0493 | -2.27 |
| X2_0.4_1100 | LIVE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | 174 | 0.069 | 0.327 | 0.318 | -0.009 | -1.56 |
| X2_0.4_1100 | LIVE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | 34 | 0.265 | 0.2057 | 0.1542 | -0.0515 | -1.75 |
| X2_0.4_1100 | LIVE | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | 43 | 0.233 | 0.3676 | 0.4282 | 0.0607 | 2.61 |
| X2_0.4_1100 | LIVE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | 20 | 0.8 | 0.2006 | -0.0175 | -0.2181 | -4.36 |
| X2_0.4_1100 | LIVE | NS1-rsidip-rsi5pop-long | 32 | 0.062 | 0.0009 | -0.0194 | -0.0204 | -0.65 |
| X2_0.4_1100 | LIVE | NS5-sma50-flush-oversold-long | 46 | 0.435 | -0.2547 | -0.0431 | 0.2116 | 9.73 |
| X2_0.4_1100 | LIVE | ST7-rsi50dn-long-pm-t1s1-FD | 49 | 0.408 | -0.1578 | 0.1289 | 0.2867 | 14.05 |
| X2_0.4_1100 | LIVE | ULT-05-withgap-cont-long | 589 | 0.138 | -0.0187 | -0.0242 | -0.0055 | -3.25 |
| X2_0.4_1100 | LIVE | orb20_a | 22 | 0.409 | -0.0706 | -0.2302 | -0.1596 | -3.51 |
