# P2-A1 results: cross-setup day-type / market-state conditions

*2026-12-10. Educational only - not financial advice. Research only: no config, no PR, no orders.*

Pre-registration: `PREREG.md` (written before scoring; thresholds frozen on FIT in `FROZEN.json` before VALIDATE / Live were read). Code: `code/`. Full config grid: `fit_all_configs.csv`.

## Reading (plain words)
- **1 pass out of 10 finalists (165 configs).** The pass is R9: skip a LONG entry when that stock's 09:30-09:50 range is more than 1.0 x its 14-day ATR (the morning already used up the day's normal range). It passes the pre-registered bar, but the effect is **small**. On VALIDATE, avg R moves from -0.0004 to +0.0013 and avg R w/o best day from -0.0050 to -0.0038. 9 of 12 setups improve and none gets worse by more than 0.05R. The skipped rows averaged -0.009R and the kept rows +0.019R. Live is not contradicted: avg R goes from +0.102 to +0.124, 7 of 9 setups improve, and the interval is -0.015..+0.050. Even so, the affected group's avg R w/o best day stays below 0 on VALIDATE. This is a light remedy, not a new edge. Sensitivity (information only): at 1.5 or 2.0 ATR the rule touches only 4 or 1 setups.
- **Market day-type rules (R1 day-type tag, R2 gap tag, R3/R4 index trend after 09:50, R8 breadth, R10 QQQ-vs-SPY, R11 big-move day) all FAIL.** Each looked good on FIT (April-2025 crash months) and reversed on VALIDATE. For example, R1 went from +0.064 on FIT to -0.011 on VALIDATE, with 10/21 improved. A single market-state switch does not carry across regimes. This matches the C3 guardrail evidence (rule 26, w4_conditions 0/31).
- **Near misses (FAIL, reported, not re-fit):** R5 skips longs when SPY's 09:30-09:50 range is below 0.4%, and R7 skips longs when SPY rv20 is below 14 (quiet regimes).
  - R5 on VALIDATE: avg R +0.013 to +0.078, avg R w/o best day +0.000 to +0.039, 13/21 improved but 4 worse by more than 0.05R.
  - R7 on VALIDATE: avg R +0.017 to +0.071, avg R w/o best day +0.002 to +0.019, 12/22 improved, 3 worse by more than 0.05R.
  - Both keep only about 30% of VALIDATE rows (the regime moved), and Live w/o best day does not improve.
  - Together they say long setups earn their R on active, high-volatility tapes. That fits a family-level Market Compass on/off study, but it is not a per-setup gate. Any re-test needs a new pre-registration on fresh data.
- **Short side:** no market-state rule improved shorts on FIT strongly enough to be selected. On FIT, only R1 AGAINST and R8 breadth-WITH were eligible for shorts, and each lost to its long-scope version.

## Workbench copy specs for the passer (R9), proposals only
One change each, the entry gate `skip if side == long and or_range_atr > 1.0` (or_range_atr = (09:30-09:50 high - low) / 14-prior-day ATR, known at the decision bar >= 09:50). Copies are new setups with their own record (owner 11-18).
- Proposed are the affected parents that improved on VALIDATE and are allowed under C3-WB, which bars copies of a losing parent with 100+ live trades:
  - `GEN-261020-09-...-holdtr-long-WB<next>`: VALIDATE +0.0070, Live +0.031
  - `GEN-261023-02-...-hold-long-WB<next>`: VALIDATE +0.016, no Live lots affected
  - `GEN-261027-01-...-t05s1-long-WB<next>`: VALIDATE +0.0022, Live +0.0025
  - `GEN-261028-05-...-holdtr-long-WB<next>`: VALIDATE +0.011, Live +0.106
  - `GEN-261019-03-...-t05s1-long-WB<next>`: VALIDATE +0.0078, Live -0.110 (flag)
  - `NS1-rsidip-rsi5pop-long-WB<next>`: VALIDATE +0.020, Live -0.029 (flag)
  - `ST7-rsi50dn-long-pm-t1s1-FD-WB<next>`: VALIDATE +0.0082
- The GEN copies are screen-contaminated on the backtest.
- Not proposed:
  - GEN-261019-04 and ULT-05-withgap-cont-long: losing parents with 100+ live trades (C3-WB).
  - CWT14-...-WB5 (-0.0001), GEN-261022-02 (-0.0068) and NS5 (-0.0088): slightly worse on VALIDATE.
- Each copy's verdict comes only from its own unseen live record: >= 15 active days and >= 30 trades.
- Before any build, check the Workbench hold (rule 36), the copy-collision / twins rule and arena room.
- Most per-setup gains are at most 0.02R, which is inside noise. The case for these copies is consistency across setups, not size.

## Sources (never mixed)
- FIT / VALIDATE = **2-year backtest (5-min lab engine)**, book-proxy rows, LR8 costs (+1.2 bp short borrow). Locked block never read.
- LIVE = **Live**, LIVE_OOS 11-02..12-08, dedup lots, LR8. Rule changes inside: LR8 11-12, C3-NS5 11-19, foot race + burst brake 11-20, ARENA 12-02, HALT-SCALE 12-03 (ROT-B5 12-09 outside).
- GEN setups are screen-contaminated on the backtest.

## Configurations tried
**165** = 55 rule variants x 3 scopes (ALL / LONG / SHORT), all on FIT. 10 of 12 rules had an eligible FIT config (R6 abs SPY gap, R12 SPY-from-open vs side: none). All 10 FIT picks are LONG-scope (no short-side rule beat its long version on FIT; FIT holds the April-2025 crash). No re-fit after VALIDATE. 3 post-hoc R9 threshold-sensitivity reads (1.5 / 2.0 ATR) are information only.

## Verdicts
| rule | c1_pooled | c2_breadth | c3_live_ok | verdict | rule_text |
|---|---|---|---|---|---|
| R1 | False | False | True | FAIL | skip LONG when SPY 09:50 tag = 0950 down |
| R2 | False | False | True | FAIL | skip LONG on SPY gap-up days |
| R3 | False | False | True | FAIL | skip LONG when SPY from 09:50 > +0.6% |
| R4 | False | False | True | FAIL | skip LONG when QQQ from 09:50 > +0.8% |
| R8 | False | False | True | FAIL | skip LONG when breadth > 0.8 |
| R10 | False | False | True | FAIL | skip LONG when QQQ-SPY from open > +0.4pp |
| R5 | True | False | True | FAIL | skip LONG when SPY 09:30-09:50 range < 0.4% |
| R7 | True | False | True | FAIL | skip LONG when SPY rv20 < 14 |
| R9 | True | True | True | PASS | skip LONG when stock 09:30-09:50 range > 1.0 ATR |
| R11 | False | False |  | FAIL (no affected setup on VALIDATE) | skip LONG when abs(SPY from open) > 2% |


## Every finalist: FIT / VALIDATE / Live (affected setups pooled, base -> gated)
| rule | split | source | n_aff | kept_share | base_n | gate_n | base_avg_r | gate_avg_r | base_avg_r_wo_best_day | gate_avg_r_wo_best_day | base_best_day_share | gate_best_day_share | base_avg_r_wo_top2 | gate_avg_r_wo_top2 | base_day_t | gate_day_t | improved | worse | worse_gt005 | sum_d_improved | sum_d_worse | ew_d_avg | live_ci_lo | live_ci_hi | nongen_n_aff | nongen_base_avg | nongen_gate_avg | nongen_improved |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | FIT | 2-year backtest (5-min lab engine, book proxy) | 22 | 0.724 | 21905 | 15853 | 0.1351 | 0.1987 | 0.0498 | 0.0832 | 0.65 | 0.611 | 0.0357 | 0.065 | 0.39 | 0.3 | 16 | 6 | 3 | 689.2 | -498.6 | 0.0536 |  |  | 6.0 | -0.0538 | -0.0067 | 5.0 |
| R1 | VALIDATE | 2-year backtest (5-min lab engine, book proxy) | 21 | 0.846 | 45299 | 38326 | 0.0156 | 0.0051 | 0.0007 | -0.0128 | 0.954 | 3.415 | -0.0084 | -0.0239 | -0.94 | -1.5 | 10 | 11 | 0 | 117.6 | -626.4 | -0.0055 |  |  | 6.0 | -0.0065 | -0.0124 | 2.0 |
| R1 | LIVE | Live | 21 | 0.481 | 2754 | 1324 | -0.012 | -0.1784 | -0.0945 | -0.222 |  |  | -0.1338 | -0.2508 | -0.0 | -0.81 | 5 | 16 | 10 | 52.5 | -255.7 | -0.0481 | -0.3928 | 0.0563 | 7.0 | -0.0246 | -0.022 | 3.0 |
| R2 | FIT | 2-year backtest (5-min lab engine, book proxy) | 22 | 0.762 | 21905 | 16681 | 0.1351 | 0.2081 | 0.0498 | 0.0994 | 0.65 | 0.554 | 0.0357 | 0.0817 | 0.39 | 0.91 | 19 | 3 | 0 | 639.7 | -127.8 | 0.0747 |  |  | 6.0 | -0.0538 | -0.0147 | 5.0 |
| R2 | VALIDATE | 2-year backtest (5-min lab engine, book proxy) | 22 | 0.661 | 46035 | 30449 | 0.0169 | -0.0066 | 0.0024 | -0.0185 | 0.864 |  | -0.0067 | -0.0265 | -0.86 | -1.26 | 9 | 13 | 5 | 149.3 | -1130.3 | -0.0242 |  |  | 6.0 | -0.0065 | -0.0187 | 2.0 |
| R2 | LIVE | Live | 20 | 0.554 | 2699 | 1495 | -0.0162 | -0.0418 | -0.0995 | -0.2044 |  |  | -0.1396 | -0.2354 | -0.11 | -0.18 | 6 | 14 | 7 | 71.5 | -90.2 | -0.4719 | -0.2288 | 0.2129 | 7.0 | -0.0246 | -0.022 | 3.0 |
| R3 | FIT | 2-year backtest (5-min lab engine, book proxy) | 10 | 0.679 | 11905 | 8088 | 0.1756 | 0.219 | 0.0377 | 0.0783 | 0.804 | 0.655 | 0.0139 | 0.0484 | -2.16 | -0.77 | 5 | 5 | 3 | 172.6 | -492.3 | 0.0183 |  |  | 3.0 | -0.0679 | -0.0067 | 2.0 |
| R3 | VALIDATE | 2-year backtest (5-min lab engine, book proxy) | 7 | 0.736 | 13368 | 9838 | 0.0327 | 0.0307 | -0.0016 | -0.0006 | 1.045 | 1.021 | -0.0241 | -0.0277 | -2.57 | -1.84 | 3 | 4 | 0 | 145.4 | -280.9 | 0.0012 |  |  | 1.0 | 0.068 | 0.0682 | 1.0 |
| R3 | LIVE | Live | 10 | 0.737 | 1352 | 997 | 0.0414 | 0.054 | -0.0297 | -0.0235 | 1.646 | 1.405 | -0.0486 | -0.0446 | -0.05 | 0.27 | 6 | 4 | 3 | 18.6 | -20.8 | 0.1044 | -0.0176 | 0.0533 | 4.0 | -0.0146 | -0.0014 | 2.0 |
| R4 | FIT | 2-year backtest (5-min lab engine, book proxy) | 10 | 0.685 | 11905 | 8155 | 0.1756 | 0.2123 | 0.0377 | 0.0726 | 0.804 | 0.67 | 0.0139 | 0.0424 | -2.16 | -0.79 | 5 | 5 | 3 | 168.4 | -527.9 | 0.0162 |  |  | 3.0 | -0.0679 | -0.007 | 2.0 |
| R4 | VALIDATE | 2-year backtest (5-min lab engine, book proxy) | 10 | 0.749 | 15346 | 11493 | 0.0448 | -0.0113 | 0.0086 | -0.0387 | 0.819 |  | -0.0142 | -0.0507 | -1.51 | -0.83 | 2 | 8 | 3 | 1.2 | -818.1 | -0.0511 |  |  | 3.0 | 0.0438 | 0.0457 | 2.0 |
| R4 | LIVE | Live | 13 | 0.716 | 1490 | 1067 | 0.0312 | 0.0415 | -0.0337 | -0.0316 | 1.986 | 1.71 | -0.0507 | -0.0473 | -0.77 | -0.57 | 6 | 7 | 5 | 24.2 | -26.3 | -0.6775 | -0.0334 | 0.0599 | 6.0 | -0.0244 | -0.0167 | 3.0 |
| R8 | FIT | 2-year backtest (5-min lab engine, book proxy) | 8 | 0.659 | 8734 | 5759 | 0.2418 | 0.288 | 0.0447 | 0.0646 | 0.835 | 0.783 | 0.0084 | 0.0142 | -0.86 | 0.69 | 5 | 3 | 2 | 16.3 | -469.1 | -0.0009 |  |  | 2.0 | 0.1934 | 0.162 | 1.0 |
| R8 | VALIDATE | 2-year backtest (5-min lab engine, book proxy) | 8 | 0.854 | 13697 | 11691 | 0.033 | 0.0214 | -0.0004 | -0.0052 | 1.011 | 1.238 | -0.0222 | -0.0235 | -2.24 | -1.38 | 3 | 5 | 1 | 23.8 | -226.1 | -0.0176 |  |  | 2.0 | 0.0553 | 0.0587 | 1.0 |
| R8 | LIVE | Live | 4 | 0.664 | 304 | 202 | 0.1957 | -0.1244 | -0.1473 | -0.1697 | 1.535 |  | -0.1913 | -0.2127 | 0.27 | 0.05 | 1 | 3 | 1 | 1.8 | -86.4 | -0.1379 | -0.7151 | 0.0445 |  |  |  |  |
| R10 | FIT | 2-year backtest (5-min lab engine, book proxy) | 14 | 0.783 | 13822 | 10826 | 0.1766 | 0.2121 | 0.0408 | 0.081 | 0.787 | 0.633 | 0.0066 | 0.0436 | -1.19 | -0.17 | 9 | 5 | 3 | 337.5 | -481.8 | 0.0276 |  |  | 5.0 | -0.0926 | -0.0039 | 3.0 |
| R10 | VALIDATE | 2-year backtest (5-min lab engine, book proxy) | 15 | 0.853 | 37496 | 31978 | 0.0144 | -0.0012 | -0.0005 | -0.0119 | 1.036 |  | -0.0103 | -0.0223 | -2.77 | -2.52 | 3 | 12 | 4 | 10.1 | -590.8 | -0.0284 |  |  | 6.0 | -0.0065 | -0.0107 | 1.0 |
| R10 | LIVE | Live | 13 | 0.849 | 1446 | 1228 | 0.0302 | 0.0309 | -0.0369 | -0.0545 | 2.108 | 2.614 | -0.0555 | -0.0616 | -0.92 | -0.25 | 4 | 9 | 3 | 14.9 | -20.6 | -0.6822 | -0.0484 | 0.0678 | 7.0 | -0.0246 | -0.033 | 1.0 |
| R5 | FIT | 2-year backtest (5-min lab engine, book proxy) | 22 | 0.606 | 21905 | 13281 | 0.1351 | 0.2548 | 0.0498 | 0.12 | 0.65 | 0.569 | 0.0357 | 0.0978 | 0.39 | 2.32 | 16 | 6 | 3 | 513.9 | -89.0 | 0.0861 |  |  | 6.0 | -0.0538 | -0.0913 | 2.0 |
| R5 | VALIDATE | 2-year backtest (5-min lab engine, book proxy) | 21 | 0.308 | 45145 | 13925 | 0.0127 | 0.0777 | 0.0001 | 0.0394 | 0.995 | 0.526 | -0.0081 | 0.0125 | -0.77 | 0.4 | 13 | 8 | 4 | 1060.7 | -550.0 | 0.0144 |  |  | 6.0 | -0.0065 | 0.0257 | 4.0 |
| R5 | LIVE | Live | 18 | 0.865 | 2035 | 1760 | -0.0121 | 0.0054 | -0.1252 | -0.1255 |  | 22.099 | -0.1812 | -0.1918 | -0.06 | 0.45 | 11 | 7 | 5 | 58.0 | -23.9 | -0.4959 | -0.0405 | 0.103 | 5.0 | -0.0179 | -0.0285 | 2.0 |
| R7 | FIT | 2-year backtest (5-min lab engine, book proxy) | 22 | 0.721 | 21905 | 15795 | 0.1351 | 0.203 | 0.0498 | 0.0874 | 0.65 | 0.6 | 0.0357 | 0.0683 | 0.39 | 1.96 | 16 | 6 | 0 | 371.3 | -123.7 | 0.06 |  |  | 6.0 | -0.0538 | -0.0551 | 2.0 |
| R7 | VALIDATE | 2-year backtest (5-min lab engine, book proxy) | 22 | 0.274 | 46035 | 12612 | 0.0169 | 0.0708 | 0.0024 | 0.019 | 0.864 | 0.754 | -0.0067 | -0.0167 | -0.86 | 0.1 | 12 | 10 | 3 | 912.3 | -799.0 | 0.043 |  |  | 6.0 | -0.0065 | -0.001 | 2.0 |
| R7 | LIVE | Live | 11 | 0.823 | 983 | 809 | -0.0624 | -0.0731 | -0.1673 | -0.2054 |  |  | -0.2164 | -0.2691 | 0.59 | 0.95 | 6 | 5 | 2 | 22.0 | -19.9 | 0.0088 | -0.1173 | 0.1012 | 5.0 | -0.1335 | -0.1519 | 3.0 |
| R9 | FIT | 2-year backtest (5-min lab engine, book proxy) | 16 | 0.899 | 16359 | 14702 | 0.1045 | 0.1159 | 0.0419 | 0.0479 | 0.62 | 0.609 | 0.0225 | 0.0285 | 0.16 | 0.39 | 10 | 6 | 0 | 70.2 | -75.2 | 0.0089 |  |  | 4.0 | -0.0558 | -0.0591 | 2.0 |
| R9 | VALIDATE | 2-year backtest (5-min lab engine, book proxy) | 12 | 0.904 | 30327 | 27427 | -0.0004 | 0.0013 | -0.005 | -0.0038 |  | 3.851 | -0.0082 | -0.0071 | -1.17 | -1.04 | 9 | 3 | 0 | 75.4 | -27.9 | 0.0052 |  |  | 5.0 | -0.0074 | -0.0065 | 3.0 |
| R9 | LIVE | Live | 9 | 0.892 | 601 | 536 | 0.1017 | 0.1241 | -0.0234 | -0.014 | 1.199 | 1.096 | -0.0693 | -0.0684 | -0.52 | -0.34 | 7 | 2 | 1 | 9.8 | -4.4 | 0.0151 | -0.0146 | 0.0502 | 3.0 | -0.1307 | -0.1324 | 2.0 |
| R11 | FIT | 2-year backtest (5-min lab engine, book proxy) | 11 | 0.723 | 10509 | 7602 | 0.197 | 0.2227 | 0.1093 | 0.1528 | 0.495 | 0.33 | 0.0912 | 0.1435 | 1.23 | 1.11 | 6 | 5 | 3 | 165.0 | -542.6 | -0.0016 |  |  | 1.0 | 0.2716 | 0.2288 | 0.0 |
| R11 | LIVE | Live | 12 | 0.771 | 1095 | 844 | -0.0962 | -0.0585 | -0.1948 | -0.1853 |  |  | -0.2504 | -0.2585 | 0.01 | -0.16 | 6 | 6 | 2 | 71.1 | -15.1 | 0.0214 | -0.0799 | 0.1047 | 2.0 | -0.1361 | -0.1485 | 1.0 |

best_day_share is blank when total R <= 0. ew_d_avg = setup-equal-weight mean change in avg R. live_ci = session-bootstrap 95% interval of gated-minus-base pooled avg R.

## Per-setup tables (affected setups only; d_avg = gated - base avg R; d_total = R removed/added)
### R1: skip LONG when SPY 09:50 tag = 0950 down
| split | setup | family | n | removed_share | base_avg | gate_avg | d_avg | d_total |
|---|---|---|---|---|---|---|---|---|
| FIT | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 3708 | 0.234 | -0.0244 | -0.0114 | 0.013 | 58.09 |
| FIT | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | GEN | 109 | 0.459 | 0.1714 | 0.2375 | 0.066 | -4.68 |
| FIT | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 904 | 0.243 | 0.1931 | 0.2295 | 0.0365 | -17.53 |
| FIT | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 611 | 0.195 | 0.2526 | 0.3621 | 0.1095 | 23.79 |
| FIT | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 898 | 0.403 | 0.1234 | 0.0558 | -0.0676 | -80.92 |
| FIT | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | GEN | 457 | 0.221 | 0.6182 | 0.8906 | 0.2724 | 34.54 |
| FIT | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 599 | 0.204 | 0.0745 | 0.0732 | -0.0013 | -9.73 |
| FIT | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 439 | 0.1 | 0.1808 | 0.2101 | 0.0293 | 3.61 |
| FIT | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2025 | 0.305 | 0.4314 | 0.7354 | 0.3039 | 161.74 |
| FIT | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 289 | 0.45 | -0.0088 | 0.2219 | 0.2307 | 37.83 |
| FIT | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 357 | 0.199 | 0.0575 | 0.1064 | 0.0489 | 9.89 |
| FIT | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 510 | 0.308 | 0.1002 | 0.1459 | 0.0458 | 0.43 |
| FIT | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2352 | 0.294 | 0.137 | 0.2395 | 0.1025 | 75.64 |
| FIT | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 182 | 0.11 | 0.085 | 0.0249 | -0.0601 | -11.44 |
| FIT | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | GEN | 1601 | 0.422 | 0.1598 | 0.11 | -0.0497 | -153.92 |
| FIT | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 2840 | 0.055 | 0.2533 | 0.2677 | 0.0145 | -1.0 |
| FIT | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 1209 | 0.395 | 0.1573 | -0.0114 | -0.1688 | -198.59 |
| FIT | NM-ETF-late-dip-di-long | NM-ETF | 224 | 0.326 | 0.2716 | 0.2764 | 0.0048 | -19.1 |
| FIT | NS1-rsidip-rsi5pop-long | NS1 | 73 | 0.274 | -0.0465 | -0.0951 | -0.0487 | -1.65 |
| FIT | NS5-sma50-flush-oversold-long | NS5 | 377 | 0.485 | -0.2165 | -0.1809 | 0.0356 | 46.51 |
| FIT | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 179 | 0.413 | -0.1432 | 0.0111 | 0.1543 | 26.79 |
| FIT | ULT-05-withgap-cont-long | ULT-05 | 1962 | 0.419 | -0.1074 | -0.0004 | 0.1071 | 210.34 |
| LIVE | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 305 | 0.626 | 0.0332 | 0.0989 | 0.0658 | 1.16 |
| LIVE | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | GEN | 31 | 0.484 | -0.0075 | -0.0529 | -0.0453 | -0.61 |
| LIVE | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 70 | 0.343 | -0.1673 | -0.2974 | -0.1301 | -1.97 |
| LIVE | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 265 | 0.366 | -0.2425 | -0.646 | -0.4034 | -44.25 |
| LIVE | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 286 | 0.668 | 0.3 | 0.064 | -0.236 | -79.73 |
| LIVE | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | GEN | 394 | 0.33 | 0.0271 | -0.1457 | -0.1727 | -49.12 |
| LIVE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 32 | 0.312 | 0.1069 | 0.1004 | -0.0065 | -1.21 |
| LIVE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 46 | 0.5 | 0.043 | 0.0344 | -0.0086 | -1.19 |
| LIVE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 174 | 0.586 | 0.327 | -0.15 | -0.4769 | -67.69 |
| LIVE | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 33 | 0.273 | -0.2524 | -0.3993 | -0.1469 | -1.25 |
| LIVE | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 79 | 0.19 | -0.6539 | -0.7066 | -0.0527 | 6.43 |
| LIVE | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 101 | 0.277 | -0.4346 | -0.5243 | -0.0897 | 5.62 |
| LIVE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 52 | 0.462 | -0.0538 | -0.2156 | -0.1618 | -3.24 |
| LIVE | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | GEN | 43 | 0.372 | 0.3676 | 0.8773 | 0.5097 | 7.88 |
| LIVE | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 60 | 0.5 | 0.0349 | 0.354 | 0.3191 | 8.52 |
| LIVE | NM-ETF-late-dip-di-long | NM-ETF | 51 | 0.314 | -0.1153 | -0.3088 | -0.1935 | -4.93 |
| LIVE | NS1-rsidip-rsi5pop-long | NS1 | 32 | 0.062 | 0.0009 | -0.0159 | -0.0168 | -0.51 |
| LIVE | NS5-sma50-flush-oversold-long | NS5 | 46 | 0.217 | -0.2547 | -0.2861 | -0.0314 | 1.42 |
| LIVE | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 49 | 0.408 | -0.1578 | -0.1934 | -0.0356 | 2.12 |
| LIVE | ULT-05-withgap-cont-long | ULT-05 | 589 | 0.801 | -0.0187 | 0.0473 | 0.066 | 16.53 |
| LIVE | orb20_a | orb20 | 16 | 0.312 | -0.0376 | 0.2003 | 0.2378 | 2.8 |
| VALIDATE | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 13149 | 0.165 | -0.0207 | -0.0266 | -0.0059 | -19.57 |
| VALIDATE | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | GEN | 445 | 0.222 | 0.0284 | 0.0196 | -0.0088 | -5.87 |
| VALIDATE | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 1176 | 0.195 | 0.0613 | 0.0659 | 0.0045 | -9.75 |
| VALIDATE | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 1412 | 0.144 | -0.0159 | -0.0013 | 0.0146 | 20.85 |
| VALIDATE | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 2161 | 0.195 | -0.0376 | -0.0249 | 0.0128 | 38.04 |
| VALIDATE | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | GEN | 1178 | 0.183 | 0.1127 | 0.082 | -0.0307 | -53.75 |
| VALIDATE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 817 | 0.231 | 0.0142 | 0.0116 | -0.0026 | -4.32 |
| VALIDATE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 692 | 0.052 | 0.1065 | 0.1089 | 0.0023 | -2.29 |
| VALIDATE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2681 | 0.182 | 0.017 | 0.0408 | 0.0238 | 43.88 |
| VALIDATE | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 522 | 0.134 | 0.2072 | 0.2468 | 0.0395 | 3.37 |
| VALIDATE | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 667 | 0.099 | 0.0724 | 0.0829 | 0.0105 | 1.53 |
| VALIDATE | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 850 | 0.142 | 0.0871 | 0.1101 | 0.023 | 6.25 |
| VALIDATE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2683 | 0.111 | 0.0053 | -0.0023 | -0.0076 | -19.82 |
| VALIDATE | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | GEN | 2716 | 0.126 | -0.0207 | -0.0612 | -0.0404 | -88.93 |
| VALIDATE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 5501 | 0.087 | 0.0366 | -0.0125 | -0.0491 | -263.92 |
| VALIDATE | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 890 | 0.352 | 0.2335 | 0.1991 | -0.0344 | -92.92 |
| VALIDATE | NM-ETF-late-dip-di-long | NM-ETF | 258 | 0.136 | 0.068 | 0.0644 | -0.0036 | -3.19 |
| VALIDATE | NS1-rsidip-rsi5pop-long | NS1 | 329 | 0.097 | 0.0453 | 0.0532 | 0.0079 | 0.88 |
| VALIDATE | NS5-sma50-flush-oversold-long | NS5 | 759 | 0.115 | 0.0349 | 0.0035 | -0.0314 | -24.15 |
| VALIDATE | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 732 | 0.148 | 0.1226 | 0.083 | -0.0396 | -37.96 |
| VALIDATE | ULT-05-withgap-cont-long | ULT-05 | 5681 | 0.171 | -0.0022 | -0.0021 | 0.0001 | 2.76 |

### R2: skip LONG on SPY gap-up days
| split | setup | family | n | removed_share | base_avg | gate_avg | d_avg | d_total |
|---|---|---|---|---|---|---|---|---|
| FIT | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 3708 | 0.235 | -0.0244 | -0.0269 | -0.0024 | 14.4 |
| FIT | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | GEN | 109 | 0.284 | 0.1714 | 0.1494 | -0.0221 | -7.03 |
| FIT | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 904 | 0.085 | 0.1931 | 0.221 | 0.0279 | 8.2 |
| FIT | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 611 | 0.121 | 0.2526 | 0.3159 | 0.0633 | 15.29 |
| FIT | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 898 | 0.112 | 0.1234 | 0.1813 | 0.0579 | 33.69 |
| FIT | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | GEN | 457 | 0.241 | 0.6182 | 0.9312 | 0.313 | 40.61 |
| FIT | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 599 | 0.152 | 0.0745 | 0.0671 | -0.0074 | -10.53 |
| FIT | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 439 | 0.18 | 0.1808 | 0.2172 | 0.0364 | -1.2 |
| FIT | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2025 | 0.123 | 0.4314 | 0.5069 | 0.0755 | 26.62 |
| FIT | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 289 | 0.336 | -0.0088 | 0.255 | 0.2638 | 51.51 |
| FIT | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 357 | 0.179 | 0.0575 | 0.1255 | 0.068 | 16.24 |
| FIT | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 510 | 0.227 | 0.1002 | 0.2055 | 0.1053 | 29.87 |
| FIT | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2352 | 0.054 | 0.137 | 0.1422 | 0.0052 | -5.89 |
| FIT | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 182 | 0.302 | 0.085 | 0.1069 | 0.0219 | -1.89 |
| FIT | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | GEN | 1601 | 0.177 | 0.1598 | 0.2839 | 0.1241 | 118.32 |
| FIT | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 2840 | 0.289 | 0.2533 | 0.3205 | 0.0672 | -71.34 |
| FIT | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 1209 | 0.236 | 0.1573 | 0.1805 | 0.0231 | -23.47 |
| FIT | NM-ETF-late-dip-di-long | NM-ETF | 224 | 0.161 | 0.2716 | 0.2893 | 0.0178 | -6.43 |
| FIT | NS1-rsidip-rsi5pop-long | NS1 | 73 | 0.192 | -0.0465 | 0.0173 | 0.0638 | 4.41 |
| FIT | NS5-sma50-flush-oversold-long | NS5 | 377 | 0.594 | -0.2165 | -0.1366 | 0.0799 | 60.71 |
| FIT | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 179 | 0.525 | -0.1432 | 0.0422 | 0.1853 | 29.21 |
| FIT | ULT-05-withgap-cont-long | ULT-05 | 1962 | 0.675 | -0.1074 | -0.0315 | 0.0759 | 190.65 |
| LIVE | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 305 | 0.41 | 0.0332 | 0.0123 | -0.0208 | -7.89 |
| LIVE | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | GEN | 31 | 0.129 | -0.0075 | -0.0654 | -0.0579 | -1.53 |
| LIVE | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 70 | 0.286 | -0.1673 | -0.2006 | -0.0333 | 1.68 |
| LIVE | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 265 | 0.128 | -0.2425 | -0.2719 | -0.0293 | 1.47 |
| LIVE | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 286 | 0.339 | 0.3 | 0.1286 | -0.1715 | -61.51 |
| LIVE | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | GEN | 394 | 0.269 | 0.0271 | 0.044 | 0.0169 | 2.01 |
| LIVE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 32 | 0.094 | 0.1069 | 0.0695 | -0.0375 | -1.41 |
| LIVE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 174 | 0.356 | 0.327 | 0.625 | 0.2981 | 13.11 |
| LIVE | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 33 | 0.515 | -0.2524 | 0.0079 | 0.2603 | 8.46 |
| LIVE | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 79 | 0.051 | -0.6539 | -0.7031 | -0.0492 | -1.08 |
| LIVE | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 101 | 0.396 | -0.4346 | -0.4748 | -0.0402 | 14.93 |
| LIVE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 52 | 0.442 | -0.0538 | -0.1621 | -0.1083 | -1.9 |
| LIVE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 34 | 0.618 | 0.2057 | -0.1853 | -0.3911 | -9.4 |
| LIVE | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 60 | 1.0 | 0.0349 |  | -9.0 | -2.1 |
| LIVE | NM-ETF-late-dip-di-long | NM-ETF | 51 | 0.353 | -0.1153 | -0.2459 | -0.1306 | -2.23 |
| LIVE | NS1-rsidip-rsi5pop-long | NS1 | 32 | 0.344 | 0.0009 | -0.054 | -0.055 | -1.16 |
| LIVE | NS5-sma50-flush-oversold-long | NS5 | 46 | 0.565 | -0.2547 | -0.2525 | 0.0022 | 6.67 |
| LIVE | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 49 | 0.612 | -0.1578 | -0.2051 | -0.0473 | 3.84 |
| LIVE | ULT-05-withgap-cont-long | ULT-05 | 589 | 0.849 | -0.0187 | 0.0848 | 0.1034 | 18.54 |
| LIVE | orb20_a | orb20 | 16 | 0.188 | -0.0376 | 0.015 | 0.0526 | 0.8 |
| VALIDATE | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 13149 | 0.308 | -0.0207 | -0.0348 | -0.0141 | -44.64 |
| VALIDATE | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | GEN | 445 | 0.274 | 0.0284 | 0.0508 | 0.0224 | 3.77 |
| VALIDATE | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 1176 | 0.224 | 0.0613 | 0.0718 | 0.0104 | -6.71 |
| VALIDATE | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 1412 | 0.244 | -0.0159 | -0.077 | -0.0611 | -59.7 |
| VALIDATE | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 2161 | 0.24 | -0.0376 | -0.0594 | -0.0217 | -16.25 |
| VALIDATE | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | GEN | 1178 | 0.299 | 0.1127 | -0.0602 | -0.1729 | -182.49 |
| VALIDATE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 817 | 0.316 | 0.0142 | -0.0129 | -0.0272 | -18.85 |
| VALIDATE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 692 | 0.334 | 0.1065 | 0.0155 | -0.091 | -66.57 |
| VALIDATE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2681 | 0.34 | 0.017 | -0.2101 | -0.2271 | -417.55 |
| VALIDATE | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 522 | 0.084 | 0.2072 | 0.2352 | 0.028 | 4.24 |
| VALIDATE | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 667 | 0.067 | 0.0724 | 0.0735 | 0.0011 | -2.57 |
| VALIDATE | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 850 | 0.111 | 0.0871 | 0.1037 | 0.0166 | 4.37 |
| VALIDATE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2683 | 0.365 | 0.0053 | -0.0271 | -0.0324 | -60.32 |
| VALIDATE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 736 | 0.394 | 0.1001 | 0.0053 | -0.0948 | -71.3 |
| VALIDATE | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | GEN | 2716 | 0.299 | -0.0207 | 0.0402 | 0.0609 | 132.85 |
| VALIDATE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 5501 | 0.283 | 0.0366 | 0.0335 | -0.003 | -68.87 |
| VALIDATE | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 890 | 0.412 | 0.2335 | 0.288 | 0.0545 | -57.19 |
| VALIDATE | NM-ETF-late-dip-di-long | NM-ETF | 258 | 0.225 | 0.068 | 0.064 | -0.004 | -4.75 |
| VALIDATE | NS1-rsidip-rsi5pop-long | NS1 | 329 | 0.267 | 0.0453 | 0.0659 | 0.0206 | 0.97 |
| VALIDATE | NS5-sma50-flush-oversold-long | NS5 | 759 | 0.493 | 0.0349 | 0.0549 | 0.0199 | -5.39 |
| VALIDATE | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 732 | 0.458 | 0.1226 | 0.1074 | -0.0152 | -47.12 |
| VALIDATE | ULT-05-withgap-cont-long | ULT-05 | 5681 | 0.614 | -0.0022 | -0.0044 | -0.0022 | 3.08 |

### R3: skip LONG when SPY from 09:50 > +0.6%
| split | setup | family | n | removed_share | base_avg | gate_avg | d_avg | d_total |
|---|---|---|---|---|---|---|---|---|
| FIT | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 599 | 0.521 | 0.0745 | 0.0622 | -0.0123 | -26.79 |
| FIT | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 439 | 0.579 | 0.1808 | 0.0934 | -0.0874 | -62.1 |
| FIT | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2025 | 0.505 | 0.4314 | 0.675 | 0.2435 | -197.35 |
| FIT | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2352 | 0.496 | 0.137 | 0.1886 | 0.0516 | -98.53 |
| FIT | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 182 | 0.242 | 0.085 | 0.0604 | -0.0246 | -7.13 |
| FIT | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 2840 | 0.178 | 0.2533 | 0.3115 | 0.0583 | 8.01 |
| FIT | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 1209 | 0.076 | 0.1573 | 0.1014 | -0.0559 | -76.9 |
| FIT | NM-ETF-late-dip-di-long | NM-ETF | 224 | 0.348 | 0.2716 | 0.2829 | 0.0113 | -19.53 |
| FIT | NS1-rsidip-rsi5pop-long | NS1 | 73 | 0.205 | -0.0465 | -0.1269 | -0.0804 | -3.97 |
| FIT | ULT-05-withgap-cont-long | ULT-05 | 1962 | 0.167 | -0.1074 | -0.0283 | 0.0792 | 164.57 |
| LIVE | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 305 | 0.062 | 0.0332 | 0.0427 | 0.0095 | 2.09 |
| LIVE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 32 | 0.406 | 0.1069 | 0.0422 | -0.0647 | -2.62 |
| LIVE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 46 | 0.522 | 0.043 | 0.0834 | 0.0404 | -0.14 |
| LIVE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 174 | 0.356 | 0.327 | 0.3957 | 0.0687 | -12.57 |
| LIVE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 52 | 0.385 | -0.0538 | -0.1172 | -0.0634 | -0.95 |
| LIVE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 34 | 0.059 | 0.2057 | 0.2875 | 0.0817 | 2.2 |
| LIVE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 20 | 0.9 | 0.2006 | 1.2412 | 1.0405 | -1.53 |
| LIVE | NM-ETF-late-dip-di-long | NM-ETF | 51 | 0.137 | -0.1153 | -0.2011 | -0.0858 | -2.97 |
| LIVE | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 49 | 0.082 | -0.1578 | -0.1675 | -0.0097 | 0.19 |
| LIVE | ULT-05-withgap-cont-long | ULT-05 | 589 | 0.316 | -0.0187 | 0.0078 | 0.0264 | 14.12 |
| VALIDATE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 817 | 0.39 | 0.0142 | 0.0352 | 0.021 | 5.91 |
| VALIDATE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 692 | 0.484 | 0.1065 | 0.0819 | -0.0246 | -44.48 |
| VALIDATE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2681 | 0.258 | 0.017 | 0.093 | 0.076 | 139.49 |
| VALIDATE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2683 | 0.31 | 0.0053 | -0.0034 | -0.0087 | -20.47 |
| VALIDATE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 736 | 0.096 | 0.1001 | 0.079 | -0.0211 | -21.13 |
| VALIDATE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 5501 | 0.228 | 0.0366 | 0.0019 | -0.0346 | -192.87 |
| VALIDATE | NM-ETF-late-dip-di-long | NM-ETF | 258 | 0.112 | 0.068 | 0.0682 | 0.0001 | -1.94 |

### R4: skip LONG when QQQ from 09:50 > +0.8%
| split | setup | family | n | removed_share | base_avg | gate_avg | d_avg | d_total |
|---|---|---|---|---|---|---|---|---|
| FIT | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 599 | 0.471 | 0.0745 | 0.0459 | -0.0287 | -30.1 |
| FIT | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 439 | 0.528 | 0.1808 | 0.1195 | -0.0613 | -54.64 |
| FIT | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2025 | 0.504 | 0.4314 | 0.6326 | 0.2012 | -237.87 |
| FIT | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2352 | 0.496 | 0.137 | 0.1861 | 0.0492 | -101.41 |
| FIT | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 182 | 0.275 | 0.085 | 0.0767 | -0.0082 | -5.34 |
| FIT | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 2840 | 0.173 | 0.2533 | 0.3091 | 0.0558 | 6.34 |
| FIT | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 1209 | 0.076 | 0.1573 | 0.1014 | -0.0559 | -76.9 |
| FIT | NM-ETF-late-dip-di-long | NM-ETF | 224 | 0.326 | 0.2716 | 0.2897 | 0.0181 | -17.09 |
| FIT | NS1-rsidip-rsi5pop-long | NS1 | 73 | 0.178 | -0.0465 | -0.1319 | -0.0854 | -4.52 |
| FIT | ULT-05-withgap-cont-long | ULT-05 | 1962 | 0.168 | -0.1074 | -0.0298 | 0.0776 | 162.05 |
| LIVE | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 305 | 0.079 | 0.0332 | 0.0434 | 0.0103 | 2.09 |
| LIVE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 32 | 0.375 | 0.1069 | 0.0562 | -0.0507 | -2.3 |
| LIVE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 46 | 0.609 | 0.043 | 0.0131 | -0.0299 | -1.74 |
| LIVE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 174 | 0.391 | 0.327 | 0.44 | 0.113 | -10.25 |
| LIVE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 52 | 0.385 | -0.0538 | -0.1172 | -0.0634 | -0.95 |
| LIVE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 34 | 0.5 | 0.2057 | 0.2105 | 0.0048 | -3.42 |
| LIVE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 20 | 1.0 | 0.2006 |  | -9.0 | -4.01 |
| LIVE | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 60 | 0.5 | 0.0349 | 0.354 | 0.3191 | 8.52 |
| LIVE | NM-ETF-late-dip-di-long | NM-ETF | 51 | 0.118 | -0.1153 | -0.1941 | -0.0788 | -2.85 |
| LIVE | NS1-rsidip-rsi5pop-long | NS1 | 32 | 0.062 | 0.0009 | 0.0301 | 0.0292 | 0.87 |
| LIVE | NS5-sma50-flush-oversold-long | NS5 | 46 | 0.152 | -0.2547 | -0.3209 | -0.0662 | -0.8 |
| LIVE | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 49 | 0.102 | -0.1578 | -0.1756 | -0.0178 | 0.01 |
| LIVE | ULT-05-withgap-cont-long | ULT-05 | 589 | 0.312 | -0.0187 | 0.0043 | 0.0229 | 12.73 |
| VALIDATE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 817 | 0.361 | 0.0142 | 0.0059 | -0.0083 | -8.52 |
| VALIDATE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 692 | 0.382 | 0.1065 | 0.0017 | -0.1048 | -72.99 |
| VALIDATE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2681 | 0.281 | 0.017 | -0.1033 | -0.1203 | -244.81 |
| VALIDATE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2683 | 0.287 | 0.0053 | -0.0064 | -0.0117 | -26.43 |
| VALIDATE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 736 | 0.174 | 0.1001 | 0.0699 | -0.0302 | -31.18 |
| VALIDATE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 5501 | 0.238 | 0.0366 | -0.0116 | -0.0481 | -249.55 |
| VALIDATE | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 890 | 0.278 | 0.2335 | 0.04 | -0.1935 | -182.1 |
| VALIDATE | NM-ETF-late-dip-di-long | NM-ETF | 258 | 0.105 | 0.068 | 0.0656 | -0.0025 | -2.41 |
| VALIDATE | NS1-rsidip-rsi5pop-long | NS1 | 329 | 0.067 | 0.0453 | 0.0523 | 0.007 | 1.15 |
| VALIDATE | NS5-sma50-flush-oversold-long | NS5 | 759 | 0.05 | 0.0349 | 0.0366 | 0.0016 | -0.14 |

### R8: skip LONG when breadth > 0.8
| split | setup | family | n | removed_share | base_avg | gate_avg | d_avg | d_total |
|---|---|---|---|---|---|---|---|---|
| FIT | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 599 | 0.481 | 0.0745 | 0.0339 | -0.0406 | -34.08 |
| FIT | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 439 | 0.556 | 0.1808 | 0.1059 | -0.075 | -58.74 |
| FIT | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2025 | 0.384 | 0.4314 | 0.4948 | 0.0633 | -256.21 |
| FIT | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2352 | 0.516 | 0.137 | 0.1976 | 0.0606 | -97.13 |
| FIT | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 182 | 0.231 | 0.085 | 0.143 | 0.058 | 4.55 |
| FIT | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 2840 | 0.115 | 0.2533 | 0.2909 | 0.0376 | 11.72 |
| FIT | NM-ETF-late-dip-di-long | NM-ETF | 224 | 0.295 | 0.2716 | 0.2741 | 0.0025 | -17.52 |
| FIT | NS1-rsidip-rsi5pop-long | NS1 | 73 | 0.247 | -0.0465 | -0.1598 | -0.1134 | -5.4 |
| LIVE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 32 | 0.312 | 0.1069 | 0.1004 | -0.0065 | -1.21 |
| LIVE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 46 | 0.5 | 0.043 | 0.0344 | -0.0086 | -1.19 |
| LIVE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 174 | 0.351 | 0.327 | -0.2396 | -0.5666 | -83.97 |
| LIVE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 52 | 0.154 | -0.0538 | -0.0238 | 0.03 | 1.75 |
| VALIDATE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 817 | 0.267 | 0.0142 | 0.0351 | 0.0208 | 9.38 |
| VALIDATE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 692 | 0.28 | 0.1065 | -0.0011 | -0.1076 | -74.26 |
| VALIDATE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2681 | 0.233 | 0.017 | -0.0252 | -0.0422 | -97.38 |
| VALIDATE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2683 | 0.199 | 0.0053 | -0.015 | -0.0203 | -46.38 |
| VALIDATE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 736 | 0.067 | 0.1001 | 0.0997 | -0.0004 | -5.17 |
| VALIDATE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 5501 | 0.064 | 0.0366 | 0.0413 | 0.0047 | 11.56 |
| VALIDATE | NM-ETF-late-dip-di-long | NM-ETF | 258 | 0.066 | 0.068 | 0.0609 | -0.0071 | -2.87 |
| VALIDATE | NS1-rsidip-rsi5pop-long | NS1 | 329 | 0.052 | 0.0453 | 0.0569 | 0.0116 | 2.85 |

### R10: skip LONG when QQQ-SPY from open > +0.4pp
| split | setup | family | n | removed_share | base_avg | gate_avg | d_avg | d_total |
|---|---|---|---|---|---|---|---|---|
| FIT | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 904 | 0.083 | 0.1931 | 0.1751 | -0.018 | -29.39 |
| FIT | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | GEN | 457 | 0.057 | 0.6182 | 0.719 | 0.1008 | 27.39 |
| FIT | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 599 | 0.225 | 0.0745 | 0.0865 | 0.012 | -4.48 |
| FIT | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 439 | 0.214 | 0.1808 | 0.0996 | -0.0812 | -45.03 |
| FIT | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2025 | 0.317 | 0.4314 | 0.5357 | 0.1043 | -132.21 |
| FIT | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2352 | 0.432 | 0.137 | 0.1718 | 0.0349 | -92.76 |
| FIT | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 182 | 0.291 | 0.085 | 0.1347 | 0.0497 | 1.91 |
| FIT | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 2840 | 0.093 | 0.2533 | 0.2938 | 0.0405 | 37.72 |
| FIT | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 1209 | 0.142 | 0.1573 | 0.0299 | -0.1274 | -159.2 |
| FIT | NM-ETF-late-dip-di-long | NM-ETF | 224 | 0.237 | 0.2716 | 0.2686 | -0.003 | -14.9 |
| FIT | NS1-rsidip-rsi5pop-long | NS1 | 73 | 0.205 | -0.0465 | -0.1255 | -0.079 | -3.88 |
| FIT | NS5-sma50-flush-oversold-long | NS5 | 377 | 0.257 | -0.2165 | -0.0548 | 0.1616 | 66.26 |
| FIT | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 179 | 0.151 | -0.1432 | -0.0435 | 0.0997 | 19.01 |
| FIT | ULT-05-withgap-cont-long | ULT-05 | 1962 | 0.167 | -0.1074 | -0.0156 | 0.0918 | 185.23 |
| LIVE | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 305 | 0.082 | 0.0332 | 0.0316 | -0.0016 | -1.28 |
| LIVE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 32 | 0.375 | 0.1069 | 0.0715 | -0.0355 | -1.99 |
| LIVE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 46 | 0.304 | 0.043 | 0.2165 | 0.1735 | 4.95 |
| LIVE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 174 | 0.195 | 0.327 | 0.4269 | 0.1 | 2.88 |
| LIVE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 52 | 0.288 | -0.0538 | 0.0642 | 0.118 | 5.17 |
| LIVE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 34 | 0.912 | 0.2057 | 0.1094 | -0.0963 | -6.67 |
| LIVE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 20 | 1.0 | 0.2006 |  | -9.0 | -4.01 |
| LIVE | NM-ETF-late-dip-di-long | NM-ETF | 51 | 0.078 | -0.1153 | -0.1533 | -0.038 | -1.33 |
| LIVE | NS1-rsidip-rsi5pop-long | NS1 | 32 | 0.156 | 0.0009 | 0.0304 | 0.0294 | 0.79 |
| LIVE | NS5-sma50-flush-oversold-long | NS5 | 46 | 0.109 | -0.2547 | -0.259 | -0.0043 | 1.1 |
| LIVE | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 49 | 0.204 | -0.1578 | -0.243 | -0.0852 | -1.74 |
| LIVE | ULT-05-withgap-cont-long | ULT-05 | 589 | 0.07 | -0.0187 | -0.0263 | -0.0076 | -3.42 |
| LIVE | orb20_a | orb20 | 16 | 0.125 | -0.0376 | -0.0581 | -0.0206 | -0.21 |
| VALIDATE | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 13149 | 0.082 | -0.0207 | -0.0259 | -0.0052 | -40.72 |
| VALIDATE | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 1176 | 0.066 | 0.0613 | 0.0681 | 0.0068 | 2.66 |
| VALIDATE | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 1412 | 0.064 | -0.0159 | -0.0371 | -0.0212 | -26.5 |
| VALIDATE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 817 | 0.22 | 0.0142 | -0.0274 | -0.0416 | -29.09 |
| VALIDATE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 692 | 0.308 | 0.1065 | 0.0429 | -0.0636 | -53.17 |
| VALIDATE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2681 | 0.249 | 0.017 | -0.0754 | -0.0925 | -197.55 |
| VALIDATE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2683 | 0.274 | 0.0053 | -0.0177 | -0.023 | -48.66 |
| VALIDATE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 736 | 0.45 | 0.1001 | 0.0495 | -0.0506 | -53.61 |
| VALIDATE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 5501 | 0.214 | 0.0366 | 0.0458 | 0.0093 | -2.94 |
| VALIDATE | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 890 | 0.166 | 0.2335 | 0.1394 | -0.0941 | -104.36 |
| VALIDATE | NM-ETF-late-dip-di-long | NM-ETF | 258 | 0.147 | 0.068 | 0.05 | -0.0181 | -6.56 |
| VALIDATE | NS1-rsidip-rsi5pop-long | NS1 | 329 | 0.106 | 0.0453 | 0.0314 | -0.0139 | -5.68 |
| VALIDATE | NS5-sma50-flush-oversold-long | NS5 | 759 | 0.066 | 0.0349 | 0.0297 | -0.0052 | -5.43 |
| VALIDATE | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 732 | 0.074 | 0.1226 | 0.108 | -0.0146 | -16.5 |
| VALIDATE | ULT-05-withgap-cont-long | ULT-05 | 5681 | 0.113 | -0.0022 | -0.0011 | 0.0012 | 7.46 |

### R5: skip LONG when SPY 09:30-09:50 range < 0.4%
| split | setup | family | n | removed_share | base_avg | gate_avg | d_avg | d_total |
|---|---|---|---|---|---|---|---|---|
| FIT | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 3708 | 0.695 | -0.0244 | -0.022 | 0.0024 | 65.68 |
| FIT | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | GEN | 109 | 0.505 | 0.1714 | 0.1221 | -0.0493 | -12.09 |
| FIT | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 904 | 0.18 | 0.1931 | 0.2449 | 0.0519 | 6.96 |
| FIT | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 611 | 0.273 | 0.2526 | 0.3508 | 0.0982 | 1.4 |
| FIT | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 898 | 0.327 | 0.1234 | 0.3273 | 0.2039 | 86.86 |
| FIT | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | GEN | 457 | 0.3 | 0.6182 | 0.7976 | 0.1794 | -27.27 |
| FIT | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 599 | 0.351 | 0.0745 | 0.0886 | 0.0141 | -10.16 |
| FIT | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 439 | 0.303 | 0.1808 | 0.2459 | 0.0651 | -4.14 |
| FIT | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2025 | 0.304 | 0.4314 | 0.7005 | 0.2691 | 113.33 |
| FIT | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 289 | 0.27 | -0.0088 | -0.0947 | -0.0859 | -17.44 |
| FIT | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 357 | 0.524 | 0.0575 | 0.103 | 0.0455 | -3.02 |
| FIT | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 510 | 0.329 | 0.1002 | 0.14 | 0.0398 | -3.22 |
| FIT | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2352 | 0.129 | 0.137 | 0.155 | 0.018 | -4.72 |
| FIT | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 182 | 0.758 | 0.085 | 0.6775 | 0.5925 | 14.34 |
| FIT | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | GEN | 1601 | 0.25 | 0.1598 | 0.2462 | 0.0864 | 39.84 |
| FIT | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 2840 | 0.582 | 0.2533 | 0.7088 | 0.4556 | 121.95 |
| FIT | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 1209 | 0.29 | 0.1573 | 0.2694 | 0.1121 | 40.93 |
| FIT | NM-ETF-late-dip-di-long | NM-ETF | 224 | 0.147 | 0.2716 | 0.2831 | 0.0115 | -6.77 |
| FIT | NS1-rsidip-rsi5pop-long | NS1 | 73 | 0.37 | -0.0465 | -0.0782 | -0.0317 | -0.2 |
| FIT | NS5-sma50-flush-oversold-long | NS5 | 377 | 0.281 | -0.2165 | -0.2431 | -0.0267 | 15.71 |
| FIT | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 179 | 0.492 | -0.1432 | -0.2377 | -0.0945 | 4.0 |
| FIT | ULT-05-withgap-cont-long | ULT-05 | 1962 | 0.377 | -0.1074 | -0.17 | -0.0625 | 2.9 |
| LIVE | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 305 | 0.095 | 0.0332 | 0.022 | -0.0112 | -4.04 |
| LIVE | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | GEN | 31 | 0.065 | -0.0075 | 0.0146 | 0.0222 | 0.66 |
| LIVE | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 70 | 0.129 | -0.1673 | -0.1197 | 0.0476 | 4.41 |
| LIVE | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 265 | 0.106 | -0.2425 | -0.3028 | -0.0603 | -7.49 |
| LIVE | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 286 | 0.066 | 0.3 | 0.3243 | 0.0243 | 0.79 |
| LIVE | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | GEN | 394 | 0.15 | 0.0271 | 0.0873 | 0.0602 | 18.58 |
| LIVE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 46 | 0.196 | 0.043 | 0.0511 | 0.0081 | -0.09 |
| LIVE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 174 | 0.075 | 0.327 | 0.3435 | 0.0166 | -1.58 |
| LIVE | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 33 | 0.303 | -0.2524 | -0.0674 | 0.185 | 6.78 |
| LIVE | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 79 | 0.139 | -0.6539 | -0.6752 | -0.0213 | 5.74 |
| LIVE | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 101 | 0.287 | -0.4346 | -0.4028 | 0.0318 | 14.89 |
| LIVE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 52 | 0.135 | -0.0538 | -0.0255 | 0.0283 | 1.65 |
| LIVE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 34 | 0.147 | 0.2057 | 0.1373 | -0.0684 | -3.01 |
| LIVE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 20 | 1.0 | 0.2006 |  | -9.0 | -4.01 |
| LIVE | NM-ETF-late-dip-di-long | NM-ETF | 51 | 0.137 | -0.1153 | -0.1788 | -0.0635 | -1.99 |
| LIVE | NS1-rsidip-rsi5pop-long | NS1 | 32 | 0.125 | 0.0009 | 0.0122 | 0.0113 | 0.31 |
| LIVE | NS5-sma50-flush-oversold-long | NS5 | 46 | 0.174 | -0.2547 | -0.1982 | 0.0565 | 4.19 |
| LIVE | orb20_a | orb20 | 16 | 0.375 | -0.0376 | -0.2303 | -0.1927 | -1.7 |
| VALIDATE | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 13149 | 0.743 | -0.0207 | 0.0214 | 0.0421 | 344.28 |
| VALIDATE | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | GEN | 445 | 0.728 | 0.0284 | 0.0756 | 0.0472 | -3.5 |
| VALIDATE | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 1176 | 0.776 | 0.0613 | 0.0244 | -0.037 | -65.71 |
| VALIDATE | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 1412 | 0.71 | -0.0159 | -0.0709 | -0.055 | -6.53 |
| VALIDATE | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 2161 | 0.733 | -0.0376 | -0.0099 | 0.0277 | 75.58 |
| VALIDATE | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | GEN | 1178 | 0.591 | 0.1127 | 0.2956 | 0.1829 | 9.71 |
| VALIDATE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 817 | 0.491 | 0.0142 | -0.0101 | -0.0243 | -15.83 |
| VALIDATE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 692 | 0.464 | 0.1065 | 0.1239 | 0.0174 | -27.73 |
| VALIDATE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2681 | 0.445 | 0.017 | 0.1705 | 0.1535 | 208.28 |
| VALIDATE | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 522 | 0.747 | 0.2072 | 0.0565 | -0.1507 | -100.71 |
| VALIDATE | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 667 | 0.775 | 0.0724 | -0.2073 | -0.2798 | -79.42 |
| VALIDATE | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 850 | 0.622 | 0.0871 | -0.0741 | -0.1612 | -97.84 |
| VALIDATE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2683 | 0.666 | 0.0053 | 0.0903 | 0.085 | 66.76 |
| VALIDATE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 736 | 0.787 | 0.1001 | 0.1202 | 0.0201 | -54.8 |
| VALIDATE | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | GEN | 2716 | 0.729 | -0.0207 | 0.2066 | 0.2274 | 208.64 |
| VALIDATE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 5501 | 0.661 | 0.0366 | 0.1697 | 0.1331 | 115.68 |
| VALIDATE | NM-ETF-late-dip-di-long | NM-ETF | 258 | 0.667 | 0.068 | 0.0506 | -0.0175 | -13.2 |
| VALIDATE | NS1-rsidip-rsi5pop-long | NS1 | 329 | 0.745 | 0.0453 | 0.0023 | -0.0431 | -14.72 |
| VALIDATE | NS5-sma50-flush-oversold-long | NS5 | 759 | 0.765 | 0.0349 | 0.1202 | 0.0853 | -5.12 |
| VALIDATE | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 732 | 0.784 | 0.1226 | 0.1571 | 0.0345 | -64.93 |
| VALIDATE | ULT-05-withgap-cont-long | ULT-05 | 5681 | 0.71 | -0.0022 | 0.0115 | 0.0138 | 31.77 |

### R7: skip LONG when SPY rv20 < 14
| split | setup | family | n | removed_share | base_avg | gate_avg | d_avg | d_total |
|---|---|---|---|---|---|---|---|---|
| FIT | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 3708 | 0.549 | -0.0244 | 0.0056 | 0.03 | 99.9 |
| FIT | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | GEN | 109 | 0.505 | 0.1714 | 0.3033 | 0.1319 | -2.31 |
| FIT | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 904 | 0.169 | 0.1931 | 0.2545 | 0.0615 | 16.62 |
| FIT | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 611 | 0.201 | 0.2526 | 0.3266 | 0.074 | 5.02 |
| FIT | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 898 | 0.259 | 0.1234 | 0.2395 | 0.1161 | 48.46 |
| FIT | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | GEN | 457 | 0.225 | 0.6182 | 0.745 | 0.1269 | -18.77 |
| FIT | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 599 | 0.204 | 0.0745 | 0.1042 | 0.0297 | 5.09 |
| FIT | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 439 | 0.221 | 0.1808 | 0.2307 | 0.0499 | -0.47 |
| FIT | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2025 | 0.187 | 0.4314 | 0.5423 | 0.1109 | 19.02 |
| FIT | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 289 | 0.325 | -0.0088 | 0.0958 | 0.1046 | 21.22 |
| FIT | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 357 | 0.462 | 0.0575 | 0.2046 | 0.1471 | 18.74 |
| FIT | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 510 | 0.276 | 0.1002 | 0.1443 | 0.0442 | 2.17 |
| FIT | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2352 | 0.103 | 0.137 | 0.1461 | 0.0092 | -13.97 |
| FIT | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 182 | 0.473 | 0.085 | 0.1695 | 0.0845 | 0.8 |
| FIT | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | GEN | 1601 | 0.189 | 0.1598 | 0.1572 | -0.0026 | -51.77 |
| FIT | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 2840 | 0.345 | 0.2533 | 0.4315 | 0.1782 | 83.37 |
| FIT | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 1209 | 0.06 | 0.1573 | 0.1416 | -0.0158 | -29.39 |
| FIT | NM-ETF-late-dip-di-long | NM-ETF | 224 | 0.089 | 0.2716 | 0.2638 | -0.0078 | -7.02 |
| FIT | NS1-rsidip-rsi5pop-long | NS1 | 73 | 0.356 | -0.0465 | 0.0552 | 0.1017 | 5.99 |
| FIT | NS5-sma50-flush-oversold-long | NS5 | 377 | 0.249 | -0.2165 | -0.2298 | -0.0133 | 16.58 |
| FIT | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 179 | 0.402 | -0.1432 | -0.16 | -0.0168 | 8.51 |
| FIT | ULT-05-withgap-cont-long | ULT-05 | 1962 | 0.261 | -0.1074 | -0.1318 | -0.0243 | 19.85 |
| LIVE | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 70 | 0.229 | -0.1673 | -0.3219 | -0.1546 | -5.67 |
| LIVE | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 265 | 0.102 | -0.2425 | -0.2849 | -0.0423 | -3.52 |
| LIVE | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 286 | 0.227 | 0.3 | 0.362 | 0.0619 | -5.81 |
| LIVE | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 33 | 0.212 | -0.2524 | -0.0879 | 0.1645 | 6.04 |
| LIVE | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 101 | 0.218 | -0.4346 | -0.4382 | -0.0037 | 9.27 |
| LIVE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 34 | 0.176 | 0.2057 | 0.2753 | 0.0695 | 0.71 |
| LIVE | NM-ETF-late-dip-di-long | NM-ETF | 51 | 0.118 | -0.1153 | -0.1553 | -0.04 | -1.11 |
| LIVE | NS1-rsidip-rsi5pop-long | NS1 | 32 | 0.062 | 0.0009 | 0.0245 | 0.0235 | 0.7 |
| LIVE | NS5-sma50-flush-oversold-long | NS5 | 46 | 0.196 | -0.2547 | -0.2312 | 0.0235 | 3.16 |
| LIVE | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 49 | 0.245 | -0.1578 | -0.3107 | -0.1528 | -3.76 |
| LIVE | orb20_a | orb20 | 16 | 0.125 | -0.0376 | 0.1098 | 0.1473 | 2.14 |
| VALIDATE | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 13149 | 0.732 | -0.0207 | -0.0112 | 0.0095 | 232.49 |
| VALIDATE | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | GEN | 445 | 0.8 | 0.0284 | -0.0902 | -0.1186 | -20.67 |
| VALIDATE | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 1176 | 0.848 | 0.0613 | 0.0521 | -0.0092 | -62.82 |
| VALIDATE | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 1412 | 0.805 | -0.0159 | -0.009 | 0.0069 | 20.01 |
| VALIDATE | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 2161 | 0.825 | -0.0376 | 0.2399 | 0.2775 | 171.97 |
| VALIDATE | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | GEN | 1178 | 0.598 | 0.1127 | 0.251 | 0.1383 | -13.76 |
| VALIDATE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 817 | 0.715 | 0.0142 | 0.0766 | 0.0623 | 6.22 |
| VALIDATE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 692 | 0.54 | 0.1065 | 0.2584 | 0.1519 | 8.48 |
| VALIDATE | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2681 | 0.612 | 0.017 | 0.3418 | 0.3248 | 309.51 |
| VALIDATE | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 522 | 0.751 | 0.2072 | 0.2703 | 0.0631 | -73.02 |
| VALIDATE | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 667 | 0.645 | 0.0724 | 0.1984 | 0.1259 | -1.3 |
| VALIDATE | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 850 | 0.789 | 0.0871 | 0.0475 | -0.0396 | -65.53 |
| VALIDATE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2683 | 0.748 | 0.0053 | 0.0889 | 0.0836 | 45.78 |
| VALIDATE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 736 | 0.77 | 0.1001 | 0.0656 | -0.0345 | -62.58 |
| VALIDATE | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | GEN | 2716 | 0.855 | -0.0207 | 0.1556 | 0.1763 | 117.81 |
| VALIDATE | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | GEN | 5501 | 0.732 | 0.0366 | -0.0049 | -0.0414 | -208.32 |
| VALIDATE | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 890 | 0.454 | 0.2335 | 0.0395 | -0.1939 | -188.58 |
| VALIDATE | NM-ETF-late-dip-di-long | NM-ETF | 258 | 0.663 | 0.068 | 0.0084 | -0.0597 | -16.82 |
| VALIDATE | NS1-rsidip-rsi5pop-long | NS1 | 329 | 0.739 | 0.0453 | 0.021 | -0.0243 | -13.1 |
| VALIDATE | NS5-sma50-flush-oversold-long | NS5 | 759 | 0.769 | 0.0349 | 0.0298 | -0.0052 | -21.31 |
| VALIDATE | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 732 | 0.691 | 0.1226 | 0.1821 | 0.0595 | -48.6 |
| VALIDATE | ULT-05-withgap-cont-long | ULT-05 | 5681 | 0.686 | -0.0022 | -0.0086 | -0.0064 | -2.58 |

### R9: skip LONG when stock 09:30-09:50 range > 1.0 ATR
| split | setup | family | n | removed_share | base_avg | gate_avg | d_avg | d_total |
|---|---|---|---|---|---|---|---|---|
| FIT | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 3708 | 0.065 | -0.0244 | -0.0231 | 0.0014 | 10.6 |
| FIT | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | GEN | 109 | 0.11 | 0.1714 | 0.1691 | -0.0023 | -2.28 |
| FIT | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 904 | 0.198 | 0.1931 | 0.2462 | 0.0531 | 3.95 |
| FIT | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 611 | 0.17 | 0.2526 | 0.2532 | 0.0005 | -26.0 |
| FIT | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 898 | 0.131 | 0.1234 | 0.1117 | -0.0117 | -23.67 |
| FIT | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 599 | 0.057 | 0.0745 | 0.0872 | 0.0127 | 4.63 |
| FIT | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2025 | 0.081 | 0.4314 | 0.4868 | 0.0553 | 31.75 |
| FIT | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 289 | 0.08 | -0.0088 | -0.0159 | -0.0071 | -1.68 |
| FIT | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 357 | 0.05 | 0.0575 | 0.0622 | 0.0047 | 0.57 |
| FIT | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 510 | 0.059 | 0.1002 | 0.0947 | -0.0055 | -5.63 |
| FIT | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2352 | 0.107 | 0.137 | 0.1578 | 0.0208 | 9.34 |
| FIT | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 182 | 0.247 | 0.085 | 0.133 | 0.048 | 2.76 |
| FIT | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | GEN | 1601 | 0.073 | 0.1598 | 0.164 | 0.0042 | -12.51 |
| FIT | NS1-rsidip-rsi5pop-long | NS1 | 73 | 0.137 | -0.0465 | -0.0316 | 0.0149 | 1.4 |
| FIT | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 179 | 0.067 | -0.1432 | -0.1742 | -0.031 | -3.47 |
| FIT | ULT-05-withgap-cont-long | ULT-05 | 1962 | 0.152 | -0.1074 | -0.1235 | -0.0161 | 5.25 |
| LIVE | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 70 | 0.214 | -0.1673 | -0.2776 | -0.1103 | -3.56 |
| LIVE | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 286 | 0.063 | 0.3 | 0.3312 | 0.0311 | 2.94 |
| LIVE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 32 | 0.094 | 0.1069 | 0.1313 | 0.0244 | 0.39 |
| LIVE | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 33 | 0.061 | -0.2524 | -0.198 | 0.0544 | 2.19 |
| LIVE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 52 | 0.135 | -0.0538 | -0.0513 | 0.0025 | 0.49 |
| LIVE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 34 | 0.206 | 0.2057 | 0.3115 | 0.1058 | 1.42 |
| LIVE | NS1-rsidip-rsi5pop-long | NS1 | 32 | 0.094 | 0.0009 | -0.0285 | -0.0294 | -0.86 |
| LIVE | NS5-sma50-flush-oversold-long | NS5 | 46 | 0.087 | -0.2547 | -0.2361 | 0.0186 | 1.8 |
| LIVE | orb20_a | orb20 | 16 | 0.375 | -0.0376 | 0.0016 | 0.0391 | 0.62 |
| VALIDATE | CWT14-failbrk-orl-p10-long-WB5 | CWT14 | 13149 | 0.059 | -0.0207 | -0.0208 | -0.0001 | 14.83 |
| VALIDATE | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 1176 | 0.214 | 0.0613 | 0.0692 | 0.0078 | -8.21 |
| VALIDATE | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 1412 | 0.118 | -0.0159 | -0.0141 | 0.0018 | 4.91 |
| VALIDATE | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 2161 | 0.112 | -0.0376 | -0.0306 | 0.007 | 22.54 |
| VALIDATE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 817 | 0.051 | 0.0142 | 0.0074 | -0.0068 | -5.85 |
| VALIDATE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 692 | 0.072 | 0.1065 | 0.1223 | 0.0158 | 4.83 |
| VALIDATE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2683 | 0.119 | 0.0053 | 0.0075 | 0.0022 | 3.51 |
| VALIDATE | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | GEN | 736 | 0.168 | 0.1001 | 0.1115 | 0.0114 | -5.46 |
| VALIDATE | NS1-rsidip-rsi5pop-long | NS1 | 329 | 0.228 | 0.0453 | 0.0651 | 0.0197 | 1.62 |
| VALIDATE | NS5-sma50-flush-oversold-long | NS5 | 759 | 0.072 | 0.0349 | 0.0261 | -0.0088 | -8.14 |
| VALIDATE | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 732 | 0.066 | 0.1226 | 0.1308 | 0.0082 | -0.25 |
| VALIDATE | ULT-05-withgap-cont-long | ULT-05 | 5681 | 0.133 | -0.0022 | 0.0021 | 0.0044 | 23.14 |

### R11: skip LONG when abs(SPY from open) > 2%
| split | setup | family | n | removed_share | base_avg | gate_avg | d_avg | d_total |
|---|---|---|---|---|---|---|---|---|
| FIT | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 904 | 0.418 | 0.1931 | 0.0507 | -0.1424 | -147.86 |
| FIT | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 599 | 0.12 | 0.0745 | 0.084 | 0.0095 | -0.35 |
| FIT | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 439 | 0.289 | 0.1808 | 0.0778 | -0.103 | -55.1 |
| FIT | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | GEN | 2025 | 0.316 | 0.4314 | 0.5339 | 0.1024 | -133.7 |
| FIT | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 289 | 0.194 | -0.0088 | 0.0064 | 0.0152 | 4.03 |
| FIT | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 357 | 0.078 | 0.0575 | 0.0594 | 0.0018 | -1.0 |
| FIT | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 510 | 0.196 | 0.1002 | 0.0949 | -0.0053 | -12.19 |
| FIT | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 2352 | 0.427 | 0.137 | 0.1787 | 0.0417 | -81.49 |
| FIT | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | GEN | 1601 | 0.189 | 0.1598 | 0.3211 | 0.1613 | 160.92 |
| FIT | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | GEN-POD | 1209 | 0.076 | 0.1573 | 0.1014 | -0.0559 | -76.9 |
| FIT | NM-ETF-late-dip-di-long | NM-ETF | 224 | 0.478 | 0.2716 | 0.2288 | -0.0428 | -34.06 |
| LIVE | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | GEN | 31 | 0.097 | -0.0075 | 0.0518 | 0.0594 | 1.69 |
| LIVE | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | GEN | 70 | 0.514 | -0.1673 | -0.2287 | -0.0614 | 3.93 |
| LIVE | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | GEN | 265 | 0.102 | -0.2425 | -0.2849 | -0.0423 | -3.52 |
| LIVE | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | GEN | 286 | 0.224 | 0.3 | 0.3552 | 0.0551 | -6.96 |
| LIVE | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | GEN | 32 | 0.125 | 0.1069 | 0.0847 | -0.0222 | -1.05 |
| LIVE | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | GEN | 46 | 0.152 | 0.043 | 0.1722 | 0.1292 | 4.74 |
| LIVE | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | GEN | 33 | 0.364 | -0.2524 | -0.2999 | -0.0475 | 2.03 |
| LIVE | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | GEN | 79 | 0.62 | -0.6539 | -0.4812 | 0.1727 | 37.22 |
| LIVE | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | GEN | 101 | 0.327 | -0.4346 | -0.3712 | 0.0634 | 18.65 |
| LIVE | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | GEN | 52 | 0.077 | -0.0538 | -0.0858 | -0.032 | -1.32 |
| LIVE | NM-ETF-late-dip-di-long | NM-ETF | 51 | 0.176 | -0.1153 | -0.0726 | 0.0427 | 2.83 |
| LIVE | ST7-rsi50dn-long-pm-t1s1-FD | ST7 | 49 | 0.061 | -0.1578 | -0.2178 | -0.0599 | -2.28 |
