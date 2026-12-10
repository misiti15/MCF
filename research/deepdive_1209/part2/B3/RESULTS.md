# P2-B3 per-setup exits / stops / hold - RESULTS

*Built 2026-12-10. Educational only - not financial advice. Research only: no config, no PR, no orders.*

## Bottom line
- **855 configurations** simulated on FIT (57 backtestable setups x 15; orb20_a not backtestable = 0), scored under two
  selection units (R1 own-stop unit, R2 base unit); **42 frozen finalists** simulated on VALIDATE (35 R1 + 7 new in R2).
- **Final: 1 PASS, 1 NEAR, 55 FAIL, 1 n/a** (orb20_a).
  - PASS: `GEN-261021-01-BearDiv...t1s1-short`, target 1R -> 2R (one change). The gain depends on big days: w/o top-2 days
    falls from +0.011 to -0.011 and the best-day share rises from 51% to 63% on VALIDATE. GEN = screen-contaminated backtest.
  - NEAR: `ULT-05-withgap-cont-short` (k=2 stop + 1R target). It met the pre-registered bars but is downgraded here
    (see the table).
- Round 1 had 7 PASS and 2 NEAR. Five of those PASSes (RW3, RW3-WB4, RW5, RW5-WB4, RW7, all "wider stop") were a
  **unit artifact**. Measured at equal notional (base R unit), each one is *worse* (notional_check.csv). Rule 26 already
  warns against such fixes for these gap-down shorts.
- Exit changes chosen from the Live MFE/MAE profile mostly **hurt on unseen data**. Of 31 R2 finalists, 5 improved
  VALIDATE avg R (sum +0.051R per trade across setups) and 26 got worse (sum -0.858R). In VALIDATE total R at base unit
  that is +28.2R improved vs -910.3R worse. Time stops were 2 better / 11 worse, trails 0 / 4, targets 1 / 5, stop scale
  2 / 6. This repeats the giveback programme's lesson ("holding beats cutting") per setup.
- Live (+ 5-min counterfactual exit) disagreed often: 16 of 31 R2 finalists up on Live, 15 down. Live is n = 20-850 lots
  per setup over 10 sessions with rule changes inside (LR8 11-12, C3-NS5 11-19, foot race + burst brake 11-20, ARENA
  12-02, HALT-SCALE 12-03), so it is a contradiction check only.

## Method (pre-registered)
- Lever TYPE per setup chosen by a fixed rule from its own Live profile, all Live dup_first lots 10-06..12-09
  (code/select.py). Inputs: MFE >= 1R share, give-back, winners' MAE, stop / target exit shares, hold-time vs R. The
  VALUES come from a fixed menu. Each setup has <= 2 levers and 3 + 3 + 9 = 15 configurations.
- Each setup's `<id>.md` file in this folder was written before any variant was simulated.
- Gap-down short fades (shorts with >= 90% of signals on a gap-down day; 15 setups) never got TRAIL, TIME or tighter
  STOP, per rule 26 STOP2 (3). **Slip, disclosed:** an added target on a no-target gap-down short is also an earlier exit.
  It was tested on CWT09, ULT-05-short and GEN-261022-10 without a stated mechanism. None of them passes.
- Engine is the **2-year backtest (5-min lab engine)**: the pack's signal rows (bench10 signal stage) and the same path
  simulator `mcf.research.generator.data.sim`. Changes go in only through sim's own inputs: stop scale, target, trail
  trr/tra, and the path cut for time stops. There is no new simulator.
- Base reproduces pack r_lr8 exactly except on t1s05 shorts, off by <= 0.037R. The pack charges short borrow per
  |entry - stop| instead of per R unit; base and variants here use the corrected borrow consistently.
- Costs: LR8 research basis + 1.2 bp borrow. Book-proxy rows only, with the base entry set kept. A wider stop would also
  change the 0.15R cost-filter pass set; that is not modelled. The locked block is never read (asserted).
- FIT = 2024-10 + 2025-03..08. Finalist = highest FIT avg R with avg R >= base + 0.01, avg R w/o best day > base, and
  worst day not more than 10% worse. VALIDATE = 2025-09..2026-10, frozen finalist only.
- PASS = VALIDATE avg R up, w/o best day up, worst day not more than 10% worse, and Live not contradicting
  (d avg R >= -0.02 or n < 20).
- **Live + 5-min counterfactual exit:** on each LIVE_OOS_1102_1208 dup_first lot, sim runs on Alpaca SIP 5-min bars from
  the decision bar, base vs variant. alt R = r_lr8/k + sim_var - sim_base/k. Correlation of actual R with sim base is 0.91.
- R2 (PREREG_R2.md) uses the same sims and rule in the base R unit. It is the headline, because R1 rewards shrinking a
  losing setup.

## Verdict per setup (all 57 + orb20_a)

| setup | levers (Live profile) | R1 finalist | R1 verdict | R2 finalist (headline) | VAL avg R base -> var | VAL w/o best day base -> var | VAL worst day base -> var | Live avg R base -> var (n) | FINAL | note |
|---|---|---|---|---|---|---|---|---|---|---|
| CWT09-gapdn-vwaploss-g10-short | TGT+STOP_WIDE | A2 tgt=['abs', 2.0] | FAIL | A2B1 tgt=['abs', 2.0], k=1.25 | +0.038 -> -0.004 | -0.068 -> -0.066 | -8.2 -> -9.5 | +0.048 -> +0.138 (31) | FAIL | misses: worst day |
| CWT14-failbrk-orl-p10-long-WB5 | TGT+TIME | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A3B3 tgt=['mult', 2.0], tsm=180: avg R +0.0045 vs base -0.0244; w/o best -0.0087 vs -0.0315; worst day -38.23 vs -20.93) |
| GEN-261019-02-BBpctle0p017-SMA20slopege0p46... | TGT+TIME | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT B3 tsm=180: avg R +0.1714 vs base +0.1714; w/o best +0.1569 vs +0.1569; worst day -2.42 vs -2.42) |
| GEN-261019-03-Ret15mATRlem0p12-FromOpenATRl... | TGT+TIME | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A3B1 tgt=['mult', 2.0], tsm=60: avg R +0.3333 vs base +0.1931; w/o best -0.0439 vs -0.0420; worst day -35.50 vs -28.83) |
| GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-B... | TRAIL+TIME | B1 tsm=60 | FAIL | B1 tsm=60 | -0.016 -> -0.046 | -0.030 -> -0.062 | -32.0 -> -32.8 | -0.242 -> -0.176 (265) | FAIL | misses: w/o best day |
| GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-P... | TIME+TGT | A2B1 tsm=120, tgt=['mult', 0.75] | FAIL | A2B1 tsm=120, tgt=['mult', 0.75] | +0.008 -> -0.000 | -0.004 -> -0.010 | -20.1 -> -16.3 | +0.089 -> +0.073 (193) | FAIL | misses: w/o best day |
| GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWA... | TRAIL+STOP_TIGHT | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT B2 k=0.75: avg R +0.1122 vs base +0.1234; w/o best -0.0532 vs -0.0503; worst day -41.57 vs -48.32) |
| GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvw... | TRAIL+STOP_WIDE | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT B1 k=1.25: avg R -0.0402 vs base -0.0376; w/o best -0.1526 vs -0.1517; worst day -33.98 vs -28.93) |
| GEN-261021-01-BearDiv-RVolDayle0p47-BarsSin... | TGT+TIME | A3 tgt=['mult', 2.0] | PASS | A3 tgt=['mult', 2.0] | +0.068 -> +0.091 | +0.035 -> +0.035 | -5.9 -> -5.8 | +0.303 -> +0.436 (40) | PASS | all bars met |
| GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQ... | TRAIL+STOP_WIDE | B3 k=2.0 | NEAR | B3 k=2.0 | -0.043 -> -0.048 | -0.083 -> -0.086 | -45.1 -> -70.0 | +0.231 -> +0.298 (104) | FAIL | misses: w/o best day, worst day; R1 NEAR = unit artifact (fails at equal notional) |
| GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p5... | TRAIL+STOP_WIDE | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT B3 k=2.0: avg R +0.7042 vs base +0.6182; w/o best +0.1983 vs +0.1054; worst day -53.38 vs -27.39) |
| GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX... | TGT+TIME | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT B2 tsm=120: avg R +0.0745 vs base +0.0745; w/o best +0.0325 vs +0.0325; worst day -7.19 vs -7.19) |
| GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-AT... | TGT+TIME | A1B3 tgt=['mult', 0.75], tsm=180 | FAIL | A1B3 tgt=['mult', 0.75], tsm=180 | +0.027 -> +0.007 | -0.023 -> -0.031 | -26.3 -> -27.3 | +0.028 -> +0.015 (65) | FAIL | misses: w/o best day |
| GEN-261022-10-EMAdChgge0p15-ORLdistge0p41-P... | STOP_WIDE+TGT | A2B2 k=1.5, tgt=['abs', 2.0] | NEAR | A3B2 k=2.0, tgt=['abs', 2.0] | -0.075 -> -0.079 | -0.091 -> -0.107 | -14.6 -> -16.0 | +0.164 -> +0.160 (37) | FAIL | misses: w/o best day; R1 NEAR = unit artifact (fails at equal notional) |
| GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p... | TRAIL+TGT | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT B2 tgt=['abs', 2.0]: avg R +0.1849 vs base +0.1808; w/o best +0.0441 vs +0.0538; worst day -5.11 vs -5.11) |
| GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiff... | TRAIL+STOP_WIDE | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT B3 k=2.0: avg R +0.2326 vs base +0.1850; w/o best +0.0977 vs +0.1119; worst day -6.59 vs -4.35) |
| GEN-261023-07-RSIslopege9p1-BarRngATRge0p08... | TIME+TGT | A1 tsm=60 | FAIL | A1 tsm=60 | +0.017 -> -0.007 | -0.113 -> -0.059 | -53.4 -> -32.4 | +0.327 -> +0.193 (174) | FAIL | misses: Live |
| GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8... | TIME+TGT | A2B2 tsm=120, tgt=['mult', 1.5] | FAIL | A2B2 tsm=120, tgt=['mult', 1.5] | +0.207 -> +0.227 | +0.132 -> +0.119 | -12.4 -> -23.9 | -0.252 -> -0.244 (33) | FAIL | misses: w/o best day, worst day |
| GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-B... | TIME+TGT | A2B1 tsm=120, tgt=['abs', 1.0] | FAIL | A2B1 tsm=120, tgt=['abs', 1.0] | +0.103 -> +0.034 | -0.002 -> -0.005 | -110.3 -> -108.3 | +0.087 -> +0.085 (119) | FAIL | misses: w/o best day |
| GEN-261026-02-VolRatioge2-SMA20dlem0p58-Bar... | STOP_TIGHT+TIME | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A2 k=0.75: avg R +0.0591 vs base +0.0575; w/o best +0.0347 vs +0.0202; worst day -19.05 vs -19.76) |
| GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenA... | STOP_WIDE+TGT | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A1 k=1.25: avg R +0.1426 vs base +0.1420; w/o best +0.0729 vs +0.0723; worst day -12.01 vs -9.51) |
| GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE... | TIME+TGT | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A2B1 tsm=120, tgt=['mult', 0.75]: avg R +0.1089 vs base +0.1002; w/o best +0.0628 vs +0.0434; worst day -20.64 vs -20.64) |
| GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7l... | TIME+TGT | A1 tsm=60 | FAIL | A1 tsm=60 | +0.020 -> +0.000 | -0.028 -> -0.044 | -46.3 -> -44.9 | +0.382 -> +0.183 (249) | FAIL | misses: w/o best day, Live |
| GEN-261026-08-RSIslopege19-Ret5mge0p063-Day... | TRAIL+TGT | A1 trail=[0.5, 1.0] | FAIL | A1 trail=[0.5, 1.0] | +0.025 -> -0.004 | -0.025 -> -0.042 | -28.8 -> -28.3 | +0.007 -> +0.037 (56) | FAIL | misses: w/o best day |
| GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069... | TGT+TIME | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT B2 tsm=120: avg R +0.1370 vs base +0.1370; w/o best +0.0326 vs +0.0326; worst day -60.36 vs -60.36) |
| GEN-261027-04-VWAPatrge0-Gaplem2-FromOpenle... | STOP_WIDE+TGT | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A3 k=2.0: avg R +0.2579 vs base +0.1574; w/o best +0.1141 vs +0.0441; worst day -47.56 vs -28.41) |
| GEN-261027-07-RSI14le35-FromOpenge2-AM-BRvw... | TIME+TGT | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A1B3 tsm=60, tgt=['mult', 2.0]: avg R +0.1576 vs base +0.1462; w/o best +0.0790 vs +0.1084; worst day -5.85 vs -5.67) |
| GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LU... | TGT+STOP_WIDE | B3 k=2.0 | FAIL | B3 k=2.0 | -0.049 -> -0.133 | -0.196 -> -0.284 | -25.6 -> -42.3 | -0.198 -> -0.352 (103) | FAIL | misses: w/o best day, worst day, Live |
| GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42... | TRAIL+STOP_WIDE | B1 k=1.25 | FAIL | A3B1 trail=[0.75, 0.75], k=1.25 | +0.100 -> +0.077 | +0.023 -> +0.008 | -15.4 -> -13.0 | +0.206 -> +0.225 (34) | FAIL | misses: w/o best day |
| GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle... | TIME+TGT | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT B3 tgt=['mult', 2.0]: avg R +0.1485 vs base +0.1107; w/o best -0.1596 vs -0.0392; worst day -134.85 vs -76.69) |
| GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p... | TGT+TIME | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A2 tgt=['mult', 1.5]: avg R +0.0512 vs base +0.0480; w/o best -0.1068 vs -0.1117; worst day -8.32 vs -6.79) |
| GEN-261202-02-BarRngATRge0p088-BarsSinceLOD... | TRAIL+STOP_TIGHT | A2B3 trail=[1.0, 1.5], k=0.9 | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A2B3 trail=[1.0, 1.5], k=0.9: avg R +0.1680 vs base +0.1598; w/o best +0.0539 vs +0.0358; worst day -133.65 vs -158.26) |
| GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p... | TIME+TGT | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A3 tsm=180: avg R +0.2370 vs base +0.2533; w/o best +0.0324 vs +0.0272; worst day -85.13 vs -74.34) |
| GEN-POD1022-01-thrasher-breadth-thrust-stoc... | TRAIL+TGT | A1B1 trail=[0.5, 1.0], tgt=['abs', 1.0] | FAIL | A1B1 trail=[0.5, 1.0], tgt=['abs', 1.0] | +0.234 -> +0.166 | +0.130 -> +0.065 | -91.4 -> -86.0 | +0.035 -> -0.022 (60) | FAIL | misses: w/o best day, Live |
| L3-gap-slope-fromopen-FD | STOP_WIDE+TGT | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A3 k=2.0: avg R +0.0393 vs base +0.0300; w/o best -0.1481 vs -0.1359; worst day -191.73 vs -116.59) |
| L3-gap-slope-rsi5hi-FD-WB4 | STOP_WIDE+TGT | A1B1 k=1.25, tgt=['mult', 1.5] | FAIL | A3B2 k=2.0, tgt=['mult', 2.0] | +0.018 -> +0.019 | +0.000 -> -0.012 | -24.1 -> -53.9 | -0.459 -> -0.557 (266) | FAIL | misses: w/o best day, worst day, Live |
| MF4-h40-open-flowsell | TGT+TIME | A1B1 tgt=['mult', 0.75], tsm=60 | FAIL | A1B1 tgt=['mult', 0.75], tsm=60 | -0.014 -> -0.045 | -0.022 -> -0.051 | -11.8 -> -14.8 | -0.088 -> -0.031 (105) | FAIL | misses: w/o best day, worst day |
| NM-ETF-late-dip-di-long | TGT+TIME | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A2 tgt=['mult', 1.5]: avg R +0.2917 vs base +0.2716; w/o best +0.1755 vs +0.2200; worst day -5.91 vs -2.82) |
| NM-MF3-qqqdn-gapdn-FD | STOP_WIDE+TGT | A3 k=2.0 | FAIL | A3 k=2.0 | +0.049 -> +0.022 | +0.038 -> +0.009 | -17.1 -> -25.0 | -0.053 -> -0.025 (73) | FAIL | misses: w/o best day, worst day |
| NM-RWN3-ns3-spyup-early-short | TRAIL+TGT | B3 tgt=['mult', 2.0] | FAIL | B3 tgt=['mult', 2.0] | +0.022 -> -0.006 | -0.004 -> -0.052 | -3.3 -> -3.4 | +0.337 -> +0.341 (23) | FAIL | misses: w/o best day |
| NM-RWN4-ns2-spyup05-notfri-short | STOP_WIDE+TGT | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A3B2 k=2.0, tgt=['mult', 2.0]: avg R +0.4218 vs base +0.1334; w/o best +0.2243 vs +0.0808; worst day -16.90 vs -4.81) |
| NM-RWN5-ns3-mon-weakrs-short | STOP_WIDE+TIME | B2 tsm=120 | FAIL | B2 tsm=120 | +0.172 -> +0.065 | +0.140 -> +0.039 | -3.5 -> -6.3 | +0.139 -> -0.059 (48) | FAIL | misses: w/o best day, worst day, Live |
| NM-RWN5-ns3-mon-weakrs-short-WB3 | STOP_WIDE+TIME | B3 tsm=180 | FAIL | B3 tsm=180 | +0.292 -> +0.261 | +0.290 -> +0.250 | -3.5 -> -3.5 | +0.310 -> +0.107 (33) | FAIL | misses: w/o best day, Live |
| NM-RWR4-ns2-up3-qqqup-slopedn-short | STOP_WIDE+TGT | B2 tgt=['mult', 2.0] | FAIL | B2 tgt=['mult', 2.0] | +0.073 -> -0.001 | +0.020 -> -0.041 | -6.0 -> -6.5 | +0.292 -> +0.479 (38) | FAIL | misses: w/o best day |
| NS1-rsidip-rsi5pop-long | TGT+TIME | -  | FAIL | none | | | | | FAIL | no FIT finalist (best FIT A3 tgt=['mult', 2.0]: avg R +0.0709 vs base -0.0465; w/o best -0.0891 vs -0.1319; worst day -3.25 vs -2.26) |
| NS4-pm-vwap-reclaim-oversold-short-FD | TRAIL+STOP_WIDE | A2B3 trail=[0.25, 0.5], k=2.0 | FAIL | A2 trail=[0.25, 0.5] | +0.011 -> -0.011 | +0.004 -> -0.016 | -4.1 -> -3.2 | -0.193 -> -0.153 (46) | FAIL | misses: w/o best day |
| NS5-sma50-flush-oversold-long | STOP_TIGHT+TIME | B1 tsm=60 | FAIL | B1 tsm=60 | +0.035 -> -0.009 | +0.003 -> -0.019 | -54.7 -> -54.7 | -0.255 -> -0.020 (46) | FAIL | misses: w/o best day |
| RW3-gapdn-rsi5pop-flowsell-short-FD | STOP_WIDE+TGT | A3 k=2.0 | PASS | A2 k=1.5 | -0.034 -> -0.052 | -0.043 -> -0.062 | -25.7 -> -35.1 | -0.043 -> -0.019 (207) | FAIL | misses: w/o best day, worst day; R1 PASS = unit artifact (fails at equal notional) |
| RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 | STOP_WIDE+TGT | A3 k=2.0 | PASS | A2 k=1.5 | -0.029 -> -0.045 | -0.040 -> -0.057 | -24.5 -> -33.4 | -0.121 -> -0.157 (89) | FAIL | misses: w/o best day, worst day, Live; R1 PASS = unit artifact (fails at equal notional) |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD | STOP_WIDE+TGT | A2B2 k=1.5, tgt=['mult', 2.0] | PASS | none | | | | | FAIL | no FIT finalist (best FIT A2B2 k=1.5, tgt=['mult', 2.0]: avg R -0.0154 vs base -0.0388; w/o best -0.0322 vs -0.0507; worst day -20.48 vs -15.41); R1 PASS = unit artifact (fails at equal notional) |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 | STOP_WIDE+TGT | A3 k=2.0 | PASS | none | | | | | FAIL | no FIT finalist (best FIT A1 k=1.25: avg R -0.0294 vs base -0.0382; w/o best -0.0443 vs -0.0527; worst day -17.92 vs -16.35); R1 PASS = unit artifact (fails at equal notional) |
| RW7-gapdn-bounce-early-short-FD | STOP_WIDE+TGT | A3 k=2.0 | PASS | none | | | | | FAIL | no FIT finalist (best FIT A1 k=1.25: avg R -0.0882 vs base -0.0922; w/o best -0.0994 vs -0.1028; worst day -109.08 vs -86.33); R1 PASS = unit artifact (fails at equal notional) |
| ST3-rsi5up-short-pm-t1s1-FD | TIME+TGT | A2B2 tsm=120, tgt=['mult', 1.5] | FAIL | A2B2 tsm=120, tgt=['mult', 1.5] | -0.024 -> -0.020 | -0.035 -> -0.036 | -5.9 -> -4.2 | +0.079 -> -0.048 (37) | FAIL | misses: w/o best day, Live |
| ST5-pdbrkup-short-mid-t05s1-FD | TGT+TIME | B2 tsm=120 | FAIL | B2 tsm=120 | -0.075 -> -0.085 | -0.105 -> -0.109 | -11.9 -> -12.0 | -0.181 -> -0.081 (48) | FAIL | misses: w/o best day |
| ST7-rsi50dn-long-pm-t1s1-FD | TRAIL+TIME | B2 tsm=120 | FAIL | B2 tsm=120 | +0.123 -> +0.102 | +0.111 -> +0.090 | -7.5 -> -7.5 | -0.158 -> -0.178 (49) | FAIL | misses: w/o best day, Live |
| ULT-05-withgap-cont-long | TIME+TGT | A1B2 tsm=30, tgt=['abs', 2.0] | FAIL | A1B2 tsm=30, tgt=['abs', 2.0] | -0.002 -> -0.007 | -0.005 -> -0.009 | -12.3 -> -10.5 | -0.019 -> -0.015 (589) | FAIL | misses: w/o best day |
| ULT-05-withgap-cont-short | STOP_WIDE+TGT | A3B1 k=2.0, tgt=['abs', 1.0] | PASS | A3B1 k=2.0, tgt=['abs', 1.0] | -0.038 -> -0.035 | -0.046 -> -0.043 | -50.4 -> -49.5 | -0.119 -> -0.119 (208) | NEAR | pre-registered bars met (PASS), downgraded here: +0.002R, still negative (VALIDATE -0.035), Live 0.000; adds a 1R target to a gap-down short = STOP2-class earlier exit with no stated mechanism |
| orb20_a | - | - | n/a | not backtestable (1-minute production engine, no lab module) | | | | | n/a | 0 configs |

## Every finalist (R2, base R unit): FIT / VALIDATE / Live, n, avg R, w/o best day, best-day share, w/o top-2 days, day t, worst day

Sources: FIT and VALIDATE = 2-year backtest (5-min lab engine, book-proxy rows). Live = Live + 5-min counterfactual exit (LIVE_OOS_1102_1208, dup_first). They are never pooled.

| setup | change | split | n | avg R base -> var | w/o best base -> var | best-day share base -> var | w/o top-2 base -> var | day t base -> var | worst day base -> var | VAL days better / worse (R) |
|---|---|---|---|---|---|---|---|---|---|---|
| CWT09-gapdn-vwaploss-g10-short | tgt=['abs', 2.0], k=1.25 | FIT | 203 | +0.059 -> +0.089 | +0.018 -> +0.031 | +0.742 -> +0.704 | -0.022 -> -0.001 | +0.63 -> +0.91 | -2.8 -> -2.7 |  |
|  |  | VAL | 411 | +0.038 -> -0.004 | -0.068 -> -0.066 | +2.727 ->  | -0.084 -> -0.091 | -0.65 -> -1.30 | -8.2 -> -9.5 | 42 / 79 (+19.6 / -36.9) |
|  |  | LIVE | 31 | +0.048 -> +0.138 | -0.214 -> -0.184 | +4.569 -> +2.078 | -0.284 -> -0.252 | -0.42 -> -0.19 | -3.1 -> -3.9 |  |
| GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-B... | tsm=60 | FIT | 611 | +0.253 -> +0.277 | +0.065 -> +0.070 | +0.830 -> +0.832 | +0.014 -> +0.010 | -0.13 -> +0.10 | -12.8 -> -13.4 |  |
|  |  | VAL | 1412 | -0.016 -> -0.046 | -0.030 -> -0.062 |  ->  | -0.044 -> -0.077 | +0.23 -> -0.69 | -32.0 -> -32.8 | 72 / 84 (+120.8 / -163.8) |
|  |  | LIVE | 265 | -0.242 -> -0.176 | -0.397 -> -0.301 |  ->  | -0.482 -> -0.375 | -0.67 -> +0.01 | -99.1 -> -75.6 |  |
| GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-P... | tsm=120, tgt=['mult', 0.75] | FIT | 913 | +0.059 -> +0.071 | -0.078 -> -0.032 | +2.134 -> +1.388 | -0.112 -> -0.068 | -0.42 -> -0.25 | -69.0 -> -51.0 |  |
|  |  | VAL | 3438 | +0.008 -> -0.000 | -0.004 -> -0.010 | +1.459 ->  | -0.009 -> -0.014 | +0.21 -> +0.17 | -20.1 -> -16.3 | 74 / 103 (+143.7 / -171.6) |
|  |  | LIVE | 193 | +0.089 -> +0.073 | +0.037 -> +0.025 | +0.604 -> +0.684 | +0.013 -> +0.002 | +0.39 -> +0.10 | -4.2 -> -3.4 |  |
| GEN-261021-01-BearDiv-RVolDayle0p47-BarsSin... | tgt=['mult', 2.0] | FIT | 126 | +0.099 -> +0.139 | +0.023 -> +0.036 | +0.798 -> +0.772 | -0.020 -> -0.029 | +1.01 -> +0.67 | -6.3 -> -6.3 |  |
|  |  | VAL | 274 | +0.068 -> +0.091 | +0.035 -> +0.035 | +0.511 -> +0.629 | +0.011 -> -0.011 | -0.96 -> -0.49 | -5.9 -> -5.8 | 29 / 19 (+37.1 / -30.9) |
|  |  | LIVE | 40 | +0.303 -> +0.436 | +0.249 -> +0.280 | +0.384 -> +0.438 | +0.189 -> +0.136 | -0.30 -> -0.31 | -1.2 -> -1.2 |  |
| GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQ... | k=2.0 | FIT | 201 | +0.141 -> +0.407 | -0.140 -> +0.015 | +1.807 -> +0.970 | -0.250 -> -0.156 | +1.05 -> +1.17 | -49.6 -> -27.8 |  |
|  |  | VAL | 495 | -0.043 -> -0.048 | -0.083 -> -0.086 |  ->  | -0.123 -> -0.128 | +0.08 -> +0.47 | -45.1 -> -70.0 | 27 / 21 (+67.3 / -69.9) |
|  |  | LIVE | 104 | +0.231 -> +0.298 | +0.004 -> +0.042 | +0.985 -> +0.881 | -0.171 -> -0.118 | +1.63 -> +1.71 | -16.3 -> -15.1 |  |
| GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-AT... | tgt=['mult', 0.75], tsm=180 | FIT | 575 | +0.032 -> +0.091 | -0.038 -> -0.005 | +2.003 -> +1.044 | -0.109 -> -0.060 | -0.63 -> -1.08 | -24.7 -> -11.1 |  |
|  |  | VAL | 1672 | +0.027 -> +0.007 | -0.023 -> -0.031 | +1.786 -> +5.214 | -0.045 -> -0.049 | -1.90 -> -2.64 | -26.3 -> -27.3 | 59 / 79 (+116.3 / -150.5) |
|  |  | LIVE | 65 | +0.028 -> +0.015 | -0.345 -> -0.288 | +8.361 -> +12.426 | -0.453 -> -0.388 | -0.82 -> -0.97 | -6.2 -> -5.0 |  |
| GEN-261022-10-EMAdChgge0p15-ORLdistge0p41-P... | k=2.0, tgt=['abs', 2.0] | FIT | 367 | +0.019 -> +0.133 | -0.103 -> -0.073 | +4.848 -> +1.398 | -0.132 -> -0.103 | -0.90 -> -0.42 | -16.8 -> -12.1 |  |
|  |  | VAL | 698 | -0.075 -> -0.079 | -0.091 -> -0.107 |  ->  | -0.106 -> -0.125 | -1.09 -> -1.19 | -14.6 -> -16.0 | 42 / 58 (+59.7 / -62.2) |
|  |  | LIVE | 37 | +0.164 -> +0.160 | +0.052 -> +0.034 | +0.777 -> +0.850 | -0.109 -> -0.131 | +0.17 -> +0.06 | -1.6 -> -1.9 |  |
| GEN-261023-07-RSIslopege9p1-BarRngATRge0p08... | tsm=60 | FIT | 2025 | +0.431 -> +0.516 | -0.047 -> +0.150 | +1.094 -> +0.750 | -0.093 -> -0.018 | -1.58 -> -1.50 | -183.3 -> -20.6 |  |
|  |  | VAL | 2681 | +0.017 -> -0.007 | -0.113 -> -0.059 | +7.031 ->  | -0.179 -> -0.089 | -4.47 -> -4.25 | -53.4 -> -32.4 | 64 / 33 (+353.7 / -417.1) |
|  |  | LIVE | 174 | +0.327 -> +0.193 | -0.269 -> -0.234 | +1.597 -> +1.878 | -0.305 -> -0.239 | -0.32 -> -0.09 | -19.4 -> -10.3 |  |
| GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8... | tsm=120, tgt=['mult', 1.5] | FIT | 289 | -0.009 -> +0.004 | -0.112 -> -0.101 |  -> +23.939 | -0.214 -> -0.215 | +0.60 -> +0.54 | -36.5 -> -36.5 |  |
|  |  | VAL | 522 | +0.207 -> +0.227 | +0.132 -> +0.119 | +0.422 -> +0.525 | +0.106 -> +0.086 | +2.24 -> +2.33 | -12.4 -> -23.9 | 24 / 12 (+38.0 / -27.7) |
|  |  | LIVE | 33 | -0.252 -> -0.244 | -0.334 -> -0.344 |  ->  | -0.388 -> -0.359 | -0.89 -> -0.76 | -6.0 -> -6.0 |  |
| GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-B... | tsm=120, tgt=['abs', 1.0] | FIT | 2201 | -0.043 -> +0.046 | -0.117 -> -0.073 |  -> +2.334 | -0.197 -> -0.155 | -1.15 -> -0.39 | -127.1 -> -85.9 |  |
|  |  | VAL | 2763 | +0.103 -> +0.034 | -0.002 -> -0.005 | +1.019 -> +1.146 | -0.060 -> -0.045 | +0.26 -> +0.20 | -110.3 -> -108.3 | 36 / 24 (+58.4 / -246.9) |
|  |  | LIVE | 119 | +0.087 -> +0.085 | +0.022 -> +0.013 | +0.796 -> +0.876 | -0.011 -> -0.018 | +0.74 -> +0.71 | -1.9 -> -1.9 |  |
| GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7l... | tsm=60 | FIT | 1280 | -0.041 -> +0.044 | -0.081 -> +0.004 |  -> +0.920 | -0.115 -> -0.015 | -1.13 -> -0.46 | -41.7 -> -14.5 |  |
|  |  | VAL | 2258 | +0.020 -> +0.000 | -0.028 -> -0.044 | +2.327 -> +858.460 | -0.055 -> -0.065 | -0.70 -> -1.50 | -46.3 -> -44.9 | 34 / 43 (+134.5 / -180.2) |
|  |  | LIVE | 249 | +0.382 -> +0.183 | +0.004 -> +0.000 | +0.992 -> +1.000 | -0.039 -> -0.039 | +0.68 -> +0.23 | -8.4 -> -4.5 |  |
| GEN-261026-08-RSIslopege19-Ret5mge0p063-Day... | trail=[0.5, 1.0] | FIT | 753 | +0.410 -> +0.494 | -0.220 -> -0.148 | +1.414 -> +1.231 | -0.267 -> -0.189 | -1.35 -> -0.56 | -85.5 -> -51.6 |  |
|  |  | VAL | 1618 | +0.025 -> -0.004 | -0.025 -> -0.042 | +1.932 ->  | -0.039 -> -0.053 | +0.31 -> +0.24 | -28.8 -> -28.3 | 99 / 60 (+99.8 / -147.8) |
|  |  | LIVE | 56 | +0.007 -> +0.037 | -0.255 -> -0.216 | +31.311 -> +5.634 | -0.325 -> -0.299 | -0.81 -> -1.08 | -3.6 -> -2.6 |  |
| GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LU... | k=2.0 | FIT | 634 | +0.135 -> +0.324 | -0.171 -> -0.101 | +1.755 -> +1.186 | -0.311 -> -0.245 | -0.23 -> -0.19 | -66.2 -> -71.8 |  |
|  |  | VAL | 636 | -0.049 -> -0.133 | -0.196 -> -0.284 |  ->  | -0.227 -> -0.307 | +0.13 -> -0.65 | -25.6 -> -42.3 | 21 / 38 (+36.3 / -89.8) |
|  |  | LIVE | 103 | -0.198 -> -0.352 | -0.317 -> -0.500 |  ->  | -0.426 -> -0.548 | -0.07 -> -0.00 | -19.9 -> -37.2 |  |
| GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42... | trail=[0.75, 0.75], k=1.25 | FIT | 182 | +0.085 -> +0.136 | -0.001 -> +0.041 | +1.015 -> +0.721 | -0.081 -> -0.048 | +0.89 -> +1.02 | -9.5 -> -9.4 |  |
|  |  | VAL | 736 | +0.100 -> +0.077 | +0.023 -> +0.008 | +0.792 -> +0.908 | -0.006 -> -0.013 | +0.77 -> +0.37 | -15.4 -> -13.0 | 38 / 38 (+57.0 / -74.1) |
|  |  | LIVE | 34 | +0.206 -> +0.225 | -0.095 -> -0.116 | +1.352 -> +1.392 | -0.261 -> -0.321 | +0.48 -> +0.60 | -5.4 -> -4.7 |  |
| GEN-POD1022-01-thrasher-breadth-thrust-stoc... | trail=[0.5, 1.0], tgt=['abs', 1.0] | FIT | 1209 | +0.157 -> +0.207 | +0.054 -> +0.145 | +0.686 -> +0.358 | -0.022 -> +0.071 | +0.78 -> +1.24 | -80.3 -> -82.0 |  |
|  |  | VAL | 890 | +0.234 -> +0.166 | +0.130 -> +0.065 | +0.513 -> +0.675 | -0.005 -> -0.048 | +0.90 -> +0.73 | -91.4 -> -86.0 | 4 / 4 (+29.4 / -89.3) |
|  |  | LIVE | 60 | +0.035 -> -0.022 | -0.284 -> -0.307 | +5.069 ->  |  ->  |  ->  | -8.5 -> -9.2 |  |
| L3-gap-slope-rsi5hi-FD-WB4 | k=2.0, tgt=['mult', 2.0] | FIT | 592 | +0.116 -> +0.227 | -0.006 -> -0.003 | +1.032 -> +1.008 | -0.057 -> -0.099 | +2.29 -> +1.62 | -36.6 -> -32.6 |  |
|  |  | VAL | 1728 | +0.018 -> +0.019 | +0.000 -> -0.012 | +0.981 -> +1.612 | -0.012 -> -0.040 | +3.70 -> +3.19 | -24.1 -> -53.9 | 112 / 68 (+269.3 / -266.5) |
|  |  | LIVE | 266 | -0.459 -> -0.557 | -0.560 -> -0.713 |  ->  | -0.662 -> -0.822 | -0.76 -> -0.66 | -136.0 -> -169.9 |  |
| MF4-h40-open-flowsell | tgt=['mult', 0.75], tsm=60 | FIT | 614 | -0.238 -> -0.195 | -0.256 -> -0.205 |  ->  | -0.265 -> -0.211 | -3.07 -> -3.09 | -73.1 -> -67.3 |  |
|  |  | VAL | 1537 | -0.014 -> -0.045 | -0.022 -> -0.051 |  ->  | -0.027 -> -0.055 | -1.66 -> -3.29 | -11.8 -> -14.8 | 83 / 184 (+87.5 / -134.8) |
|  |  | LIVE | 105 | -0.088 -> -0.031 | -0.202 -> -0.083 |  ->  | -0.224 -> -0.120 | -2.40 -> -2.26 | -5.3 -> -2.8 |  |
| NM-MF3-qqqdn-gapdn-FD | k=2.0 | FIT | 422 | -0.033 -> +0.012 | -0.047 -> -0.004 |  -> +1.353 | -0.059 -> -0.018 | +0.22 -> +0.28 | -11.1 -> -10.9 |  |
|  |  | VAL | 1168 | +0.049 -> +0.022 | +0.038 -> +0.009 | +0.240 -> +0.615 | +0.027 -> -0.003 | +0.82 -> +0.07 | -17.1 -> -25.0 | 53 / 67 (+65.2 / -96.8) |
|  |  | LIVE | 73 | -0.053 -> -0.025 | -0.139 -> -0.132 |  ->  | -0.206 -> -0.198 | -0.31 -> -0.24 | -4.9 -> -4.8 |  |
| NM-RWN3-ns3-spyup-early-short | tgt=['mult', 2.0] | FIT | 56 | +0.277 -> +0.674 | +0.144 -> +0.387 | +0.609 -> +0.569 | +0.103 -> +0.309 | +0.88 -> +1.67 | -2.2 -> -2.2 |  |
|  |  | VAL | 219 | +0.022 -> -0.006 | -0.004 -> -0.052 | +1.177 ->  | -0.028 -> -0.089 | +0.39 -> -0.40 | -3.3 -> -3.4 | 34 / 29 (+37.2 / -43.3) |
|  |  | LIVE | 23 | +0.337 -> +0.341 | +0.113 -> -0.142 | +0.753 -> +1.308 | -0.107 -> -0.895 | +0.81 -> -0.23 | -2.1 -> -4.2 |  |
| NM-RWN5-ns3-mon-weakrs-short | tsm=120 | FIT | 66 | +0.303 -> +0.361 | +0.020 -> +0.079 | +0.956 -> +0.854 | -0.206 -> -0.045 | -0.31 -> +0.17 | -2.2 -> -2.1 |  |
|  |  | VAL | 152 | +0.172 -> +0.065 | +0.140 -> +0.039 | +0.221 -> +0.432 | +0.114 -> +0.016 | +2.19 -> +1.90 | -3.5 -> -6.3 | 7 / 13 (+4.9 / -21.1) |
|  |  | LIVE | 48 | +0.139 -> -0.059 | +0.399 -> -0.082 | +0.761 ->  | -0.023 -> -0.094 | +0.48 -> -0.13 | -1.0 -> -3.2 |  |
| NM-RWN5-ns3-mon-weakrs-short-WB3 | tsm=180 | FIT | 38 | +0.448 -> +0.461 | +0.168 -> +0.171 | +0.763 -> +0.765 | +0.015 -> +0.020 | +0.08 -> +0.16 | -2.1 -> -1.5 |  |
|  |  | VAL | 114 | +0.292 -> +0.261 | +0.290 -> +0.250 | +0.173 -> +0.201 | +0.245 -> +0.203 | +3.47 -> +3.48 | -3.5 -> -3.5 | 6 / 8 (+1.9 / -5.5) |
|  |  | LIVE | 33 | +0.310 -> +0.107 | -1.035 -> -1.035 | +1.101 -> +1.293 |  ->  |  ->  | -1.0 -> -1.0 |  |
| NM-RWR4-ns2-up3-qqqup-slopedn-short | tgt=['mult', 2.0] | FIT | 269 | +0.158 -> +0.441 | +0.093 -> +0.312 | +0.902 -> +0.882 | -0.064 -> +0.087 | +0.02 -> +0.93 | -3.2 -> -3.2 |  |
|  |  | VAL | 253 | +0.073 -> -0.001 | +0.020 -> -0.041 | +0.766 ->  | +0.005 -> -0.076 | +1.00 -> +1.07 | -6.0 -> -6.5 | 39 / 25 (+31.2 / -49.8) |
|  |  | LIVE | 38 | +0.292 -> +0.479 | +0.424 -> +0.669 | +0.465 -> +0.486 | +0.245 -> +0.438 | +2.61 -> +1.83 | -0.9 -> -1.4 |  |
| NS4-pm-vwap-reclaim-oversold-short-FD | trail=[0.25, 0.5] | FIT | 224 | -0.125 -> -0.049 | -0.150 -> -0.065 |  ->  | -0.165 -> -0.073 | -2.09 -> -1.89 | -18.5 -> -2.8 |  |
|  |  | VAL | 736 | +0.011 -> -0.011 | +0.004 -> -0.016 | +0.657 ->  | -0.002 -> -0.020 | -0.05 -> -0.93 | -4.1 -> -3.2 | 66 / 86 (+45.4 / -61.9) |
|  |  | LIVE | 46 | -0.193 -> -0.153 | -0.242 -> -0.201 |  ->  | -0.281 -> -0.240 | -0.51 -> -0.57 | -3.4 -> -1.9 |  |
| NS5-sma50-flush-oversold-long | tsm=60 | FIT | 377 | -0.216 -> -0.089 | -0.289 -> -0.131 |  ->  | -0.300 -> -0.143 | -0.53 -> +0.54 | -66.3 -> -26.6 |  |
|  |  | VAL | 759 | +0.035 -> -0.009 | +0.003 -> -0.019 | +0.914 ->  | -0.008 -> -0.029 | +3.03 -> +2.41 | -54.7 -> -54.7 | 61 / 76 (+61.5 / -94.6) |
|  |  | LIVE | 46 | -0.255 -> -0.020 | -0.321 -> -0.175 |  ->  | -0.340 -> -0.276 | -1.72 -> -1.71 | -6.5 -> -2.3 |  |
| RW3-gapdn-rsi5pop-flowsell-short-FD | k=1.5 | FIT | 1337 | -0.078 -> -0.059 | -0.092 -> -0.075 |  ->  | -0.099 -> -0.083 | -1.44 -> -0.92 | -28.3 -> -27.1 |  |
|  |  | VAL | 3110 | -0.034 -> -0.052 | -0.043 -> -0.062 |  ->  | -0.051 -> -0.070 | -1.41 -> -1.81 | -25.7 -> -35.1 | 110 / 161 (+136.6 / -190.8) |
|  |  | LIVE | 207 | -0.043 -> -0.019 | -0.129 -> -0.129 |  ->  | -0.168 -> -0.173 | -0.55 -> -0.53 | -10.2 -> -11.8 |  |
| RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 | k=1.5 | FIT | 975 | -0.108 -> -0.084 | -0.120 -> -0.096 |  ->  | -0.132 -> -0.109 | -2.07 -> -1.30 | -28.3 -> -27.3 |  |
|  |  | VAL | 2365 | -0.029 -> -0.045 | -0.040 -> -0.057 |  ->  | -0.050 -> -0.067 | -1.48 -> -1.82 | -24.5 -> -33.4 | 106 / 140 (+111.0 / -146.7) |
|  |  | LIVE | 89 | -0.121 -> -0.157 | -0.164 -> -0.210 |  ->  | -0.210 -> -0.258 | -1.31 -> -1.36 | -4.0 -> -5.5 |  |
| ST3-rsi5up-short-pm-t1s1-FD | tsm=120, tgt=['mult', 1.5] | FIT | 71 | +0.057 -> +0.097 | +0.016 -> +0.036 | +0.727 -> +0.643 | -0.024 -> +0.008 | +0.39 -> +0.75 | -2.1 -> -2.2 |  |
|  |  | VAL | 418 | -0.024 -> -0.020 | -0.035 -> -0.036 |  ->  | -0.046 -> -0.049 | -0.65 -> -0.79 | -5.9 -> -4.2 | 62 / 53 (+41.1 / -39.4) |
|  |  | LIVE | 37 | +0.079 -> -0.048 | +0.021 -> -0.092 | +0.807 ->  | -0.015 -> -0.141 | +0.83 -> -1.11 | -2.1 -> -1.7 |  |
| ST5-pdbrkup-short-mid-t05s1-FD | tsm=120 | FIT | 112 | -0.075 -> -0.062 | -0.102 -> -0.086 |  ->  | -0.133 -> -0.103 | -0.34 -> -0.13 | -10.8 -> -11.1 |  |
|  |  | VAL | 365 | -0.075 -> -0.085 | -0.105 -> -0.109 |  ->  | -0.117 -> -0.120 | -1.87 -> -2.08 | -11.9 -> -12.0 | 9 / 17 (+5.1 / -8.9) |
|  |  | LIVE | 48 | -0.181 -> -0.081 | -0.367 -> -0.173 |  ->  | -0.438 -> -0.231 | +0.10 -> +0.27 | -11.8 -> -6.2 |  |
| ST7-rsi50dn-long-pm-t1s1-FD | tsm=120 | FIT | 179 | -0.143 -> -0.120 | -0.199 -> -0.177 |  ->  | -0.235 -> -0.212 | -0.68 -> -0.50 | -21.3 -> -21.3 |  |
|  |  | VAL | 732 | +0.123 -> +0.102 | +0.111 -> +0.090 | +0.110 -> +0.132 | +0.101 -> +0.079 | +2.11 -> +2.09 | -7.5 -> -7.5 | 69 / 70 (+43.4 / -58.6) |
|  |  | LIVE | 49 | -0.158 -> -0.178 | -0.264 -> -0.288 |  ->  | -0.332 -> -0.336 | -0.55 -> -0.54 | -8.7 -> -8.3 |  |
| ULT-05-withgap-cont-long | tsm=30, tgt=['abs', 2.0] | FIT | 1962 | -0.107 -> -0.080 | -0.114 -> -0.085 |  ->  | -0.120 -> -0.088 | -1.28 -> -2.05 | -171.0 -> -106.8 |  |
|  |  | VAL | 5681 | -0.002 -> -0.007 | -0.005 -> -0.009 |  ->  | -0.007 -> -0.011 | -2.23 -> -2.56 | -12.3 -> -10.5 | 125 / 138 (+122.8 / -147.6) |
|  |  | LIVE | 589 | -0.019 -> -0.015 | -0.040 -> -0.035 |  ->  | -0.058 -> -0.051 | +1.04 -> +1.29 | -20.5 -> -22.0 |  |
| ULT-05-withgap-cont-short | k=2.0, tgt=['abs', 1.0] | FIT | 1586 | -0.050 -> -0.028 | -0.080 -> -0.054 |  ->  | -0.095 -> -0.068 | -2.18 -> -2.22 | -77.4 -> -43.0 |  |
|  |  | VAL | 2949 | -0.038 -> -0.035 | -0.046 -> -0.043 |  ->  | -0.054 -> -0.052 | -2.97 -> -1.76 | -50.4 -> -49.5 | 56 / 40 (+32.5 / -25.4) |
|  |  | LIVE | 208 | -0.119 -> -0.119 | -0.194 -> -0.195 |  ->  | -0.196 -> -0.197 | -1.59 -> -1.58 | -21.4 -> -21.6 |  |

## Round-1 finalists that used a stop scale: equal-notional check (notional_check.csv)

| setup | k | VAL avg R base -> var (base unit) | VAL w/o best | VAL worst day | Live avg R | check |
|---|---|---|---|---|---|---|
| GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQ... | 2.0 | -0.043 -> -0.048 | -0.083 -> -0.086 | -45.1 -> -70.0 | +0.231 -> +0.298 | fails |
| GEN-261022-10-EMAdChgge0p15-ORLdistge0p41-P... | 1.5 | -0.075 -> -0.088 | -0.091 -> -0.117 | -14.6 -> -15.1 | +0.164 -> +0.165 | fails |
| GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LU... | 2.0 | -0.049 -> -0.133 | -0.196 -> -0.284 | -25.6 -> -42.4 | -0.198 -> -0.352 | fails |
| GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42... | 1.25 | +0.100 -> +0.115 | +0.023 -> +0.032 | -15.4 -> -12.2 | +0.206 -> +0.273 | holds |
| GEN-261202-02-BarRngATRge0p088-BarsSinceLOD... | 0.9 | -0.021 -> -0.022 | -0.049 -> -0.051 | -109.6 -> -107.2 | +0.368 -> +0.315 | fails |
| L3-gap-slope-rsi5hi-FD-WB4 | 1.25 | +0.018 -> +0.024 | +0.000 -> +0.000 | -24.1 -> -36.0 | -0.459 -> -0.509 | fails |
| NM-MF3-qqqdn-gapdn-FD | 2.0 | +0.049 -> +0.022 | +0.038 -> +0.009 | -17.1 -> -25.0 | -0.053 -> -0.025 | fails |
| NS4-pm-vwap-reclaim-oversold-short-FD | 2.0 | +0.011 -> +0.023 | +0.004 -> +0.017 | -4.1 -> -4.6 | -0.193 -> -0.110 | fails |
| RW3-gapdn-rsi5pop-flowsell-short-FD | 2.0 | -0.034 -> -0.058 | -0.043 -> -0.069 | -25.7 -> -42.0 | -0.043 -> -0.001 | fails |
| RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 | 2.0 | -0.029 -> -0.050 | -0.040 -> -0.064 | -24.5 -> -39.8 | -0.121 -> -0.159 | fails |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD | 1.5 | -0.039 -> -0.039 | -0.047 -> -0.052 | -22.3 -> -28.4 | -0.109 -> -0.087 | fails |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 | 2.0 | +0.002 -> +0.006 | -0.009 -> -0.004 | -19.1 -> -26.6 | -0.095 -> -0.111 | fails |
| RW7-gapdn-bounce-early-short-FD | 2.0 | -0.024 -> -0.033 | -0.030 -> -0.040 | -89.6 -> -153.1 | -0.085 -> -0.087 | fails |
| ULT-05-withgap-cont-short | 2.0 | -0.037 -> -0.035 | -0.046 -> -0.043 | -50.4 -> -49.5 | -0.119 -> -0.119 | holds |

## Workbench copy spec (PASS only)
- **`GEN-261021-01-BearDiv-RVolDayle0p47-BarsSinceHODle0-LAM-SPYltm0p25-t1s1-short-WB<n>`** (next free n). One change:
  target 1R -> **2R**, i.e. geometry t1s1 -> "t2s1". Stop, entry, window and filters are unchanged.
  - VALIDATE (2-year backtest): avg R +0.068 -> +0.091 (n 274, 71 sessions); w/o best day +0.0346 -> +0.0350; worst day
    -5.91 -> -5.85.
  - Caveats: w/o top-2 days falls +0.011 -> -0.011, best-day share rises 51% -> 63%, and day t is negative in both
    (-0.96 -> -0.49).
  - Live counterfactual: +0.304 -> +0.436 (n 40, 10 sessions).
  - The GEN backtest is screen-contaminated (the generator searched this history).
  - Workbench RULES still require the parent-vs-copy tests (live-session replay + 2-year) and the copy's own live record.
    Promotion hold, rule 26 and the owner's admission rules apply.
  - Under the one-big-day check this is a weak pass: the extra R comes from the right tail, not from better typical days.
- No other setup earns a copy. ULT-05-short (NEAR) is not recommended, because a still-negative setup made 0.002R less
  negative is not progress.

## What this says about Part 2
- The leaders' slide (Part 1: selection / regression to the mean + the 11-20 cluster) is **not fixed by per-setup exit
  tuning**. Profile-chosen exits fit FIT, then lose on VALIDATE in 26 of 31 setups. Same pattern as w4_conditions (0/31)
  and the giveback programme.
- The most consistent harm came from time stops and trails on hold/holdtr GEN shorts. VALIDATE avg R fell on 11 of 13
  time-stop finalists.

## Files
- `<id>.md`: per-setup pre-registration (58 files; orb20_a = n/a).
- `configs.json`: all 855 configs.
- `FROZEN.json` / `FROZEN_SHA256.txt` (R1) and `FROZEN_R2.json` / `FROZEN_R2_SHA256.txt` / `PREREG_R2.md` (R2).
- `fit_all_configs.csv` / `fit_all_configs_R2_notional.csv`: every config scored on FIT.
- `verdicts.csv` / `verdicts_R2.csv`: VALIDATE + Live per finalist. `notional_check.csv`.
- `code/`: select.py, b3_sim.py, b3_fit.py, b3_fit2.py, b3_live.py, b3_verdict.py, b3_verdict2.py, b3_notional.py, report.py.
- `work/`: the sims.

