# Replay calibration scorecard — HELD-OUT 2026-11-17..2026-12-16 (17 sessions x 9 accounts; 12-02 / 12-15 partial packs left out), scored once

*Educational only — not financial advice. Calibrated session replay (mcf/replay/livecal.py, params_v2) vs the live paper journals; targets pre-registered in TARGETS.md; R after LR8 costs on each side's own fills.*

| account | sessions | live trades | replay trades | match (exact bar) | match ±1 min | extra | R bias (95% CI, session-clustered) | not optimistic | daily R corr | sign agree | skip-reason match | worst day | all targets |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| primary | 19 | 764 | 896 | 88.6% FAIL | 88.7% | 28.7% FAIL | 0.0141 [0.0025, 0.0257] FAIL | FAIL | 0.902 | 68% FAIL | 89.3% FAIL | PASS | **FAIL** |
| testing | 19 | 1322 | 1402 | 94.6% FAIL | 94.6% | 11.5% FAIL | 0.0420 [0.0315, 0.0526] FAIL | FAIL | 0.998 | 79% FAIL | 90.9% FAIL | PASS | **FAIL** |
| testing2 | 19 | 2159 | 2293 | 93.3% FAIL | 93.3% | 12.9% FAIL | 0.0216 [0.0061, 0.0371] FAIL | FAIL | 0.995 | 89% FAIL | 87.1% FAIL | PASS | **FAIL** |
| gen | 19 | 1861 | 1840 | 92.4% FAIL | 92.4% | 6.5% FAIL | -0.0079 [-0.0304, 0.0145] PASS | PASS | 0.964 | 95% PASS | 92.1% FAIL | PASS | **FAIL** |
| livelab | 19 | 1188 | 1253 | 93.7% FAIL | 93.7% | 11.8% FAIL | 0.0264 [0.0079, 0.0449] FAIL | FAIL | 0.998 | 95% PASS | 87.5% FAIL | PASS | **FAIL** |
| explore1 | 19 | 1169 | 1216 | 97.1% FAIL | 97.1% | 6.9% FAIL | 0.0279 [0.0136, 0.0421] FAIL | FAIL | 0.995 | 95% PASS | 92.8% FAIL | PASS | **FAIL** |
| testingd | 19 | 1472 | 1527 | 96.0% FAIL | 96.0% | 7.7% FAIL | 0.0336 [0.0218, 0.0455] FAIL | FAIL | 0.981 | 95% PASS | 91.6% FAIL | FAIL | **FAIL** |
| testinge | 19 | 1747 | 1783 | 96.6% FAIL | 96.6% | 5.5% FAIL | 0.0195 [0.0095, 0.0295] FAIL | FAIL | 0.974 | 79% FAIL | 94.3% FAIL | PASS | **FAIL** |
| testingf | 19 | 1704 | 1824 | 94.0% FAIL | 94.0% | 13.0% FAIL | 0.0324 [0.0164, 0.0484] FAIL | FAIL | 0.994 | 84% FAIL | 89.1% FAIL | PASS | **FAIL** |
| pooled | 19 | 13386 | 14034 | 94.2% FAIL | 94.2% | 10.6% FAIL | 0.0226 [0.0165, 0.0287] FAIL | FAIL | 0.991 | 87% FAIL | 90.2% FAIL | FAIL | **FAIL** |

Live R vs replay R (sum, after LR8 costs): primary -82.7 vs -63.8; testing -448.0 vs -414.9; testing2 -219.4 vs -183.3; gen -330.6 vs -390.2; livelab -335.8 vs -300.2; explore1 -158.3 vs -147.6; testingd -89.3 vs -27.5; testinge -124.4 vs -75.0; testingf -274.8 vs -203.5; pooled -2063.3 vs -1806.0

## Biggest status mismatches (matched signals, live -> replay)

- **primary**: skipped:setup daily loss limit (open) -> skipped:setup daily loss limit ×129; skipped:setup daily loss limit (open) -> submitted:ok ×79; skipped:not shortable/ETB -> submitted:ok ×34; skipped:setup daily loss limit (open) -> skipped:cost filter ×23; skipped:not shortable/ETB -> skipped:setup daily loss limit ×22; skipped:not shortable/ETB -> skipped:halted ×20
- **testing**: skipped:not shortable/ETB -> submitted:ok ×77; skipped:not shortable/ETB -> skipped:cost filter ×35; skipped:setup daily loss limit -> skipped:setup daily loss limit (open) ×35; skipped:not shortable/ETB -> skipped:spread #bps > max ×33; submitted:ok -> skipped:not shortable/ETB ×28; skipped:not shortable/ETB -> skipped:price below minimum ×28
- **testing2**: skipped:burst brake -> skipped:max positions for this setup ×151; skipped:spread #bps > max -> submitted:ok ×101; skipped:setup daily loss limit -> skipped:setup daily loss limit (open) ×50; skipped:not shortable/ETB -> submitted:ok ×38; skipped:setup daily loss limit (open) -> submitted:ok ×35; skipped:not shortable/ETB -> skipped:cost filter ×30
- **gen**: submitted:ok -> skipped:setup daily loss limit ×56; skipped:cost filter -> skipped:setup daily loss limit ×31; skipped:spread #bps > max -> submitted:ok ×28; skipped:not shortable/ETB -> submitted:ok ×21; submitted:ok -> skipped:halted ×14; skipped:halted -> submitted:ok ×13
- **livelab**: skipped:not shortable/ETB -> submitted:ok ×46; skipped:not shortable/ETB -> skipped:cost filter ×39; skipped:spread #bps > max -> submitted:ok ×24; submitted:ok -> skipped:not shortable/ETB ×21; skipped:burst brake -> submitted:ok ×20; skipped:burst brake -> skipped:max positions for this setup ×20
- **explore1**: skipped:setup daily loss limit -> skipped:setup daily loss limit (open) ×53; skipped:setup daily loss limit (open) -> submitted:ok ×22; skipped:not shortable/ETB -> submitted:ok ×20; skipped:spread #bps > max -> submitted:ok ×16; skipped:not shortable/ETB -> skipped:cost filter ×10; submitted:ok -> skipped:not shortable/ETB ×9
- **testingd**: skipped:setup daily loss limit (open) -> skipped:setup daily loss limit ×37; skipped:spread #bps > max -> submitted:ok ×36; skipped:not shortable/ETB -> submitted:ok ×31; skipped:not shortable/ETB -> skipped:cost filter ×23; submitted:ok -> skipped:not shortable/ETB ×11; submitted:ok -> skipped:spread is #% of stop distance ×6
- **testinge**: skipped:setup daily loss limit (open) -> submitted:ok ×36; skipped:not shortable/ETB -> submitted:ok ×24; skipped:setup daily loss limit -> skipped:setup daily loss limit (open) ×19; skipped:not shortable/ETB -> skipped:cost filter ×13; submitted:ok -> skipped:not shortable/ETB ×11; skipped:spread #bps > max -> submitted:ok ×10
- **testingf**: skipped:not shortable/ETB -> submitted:ok ×59; skipped:setup daily loss limit (open) -> submitted:ok ×58; skipped:not shortable/ETB -> skipped:cost filter ×41; submitted:ok -> skipped:not shortable/ETB ×30; skipped:setup daily loss limit -> submitted:ok ×30; skipped:spread #bps > max -> submitted:ok ×22

## Per setup (≥ 10 live trades: 201 setups, all listed)

| account | setup | live | replay | match | extra | live avg R | replay avg R | bias (matched) |
|---|---|---|---|---|---|---|---|---|
| explore1 | L3-gap-slope-rsi5hi-FD-WB4 | 260 | 256 | 95% | 4% | -0.452 | -0.386 | 0.069 |
| explore1 | GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistlem0p38-PM-BRoplt0p35-holdtr-short | 214 | 214 | 99% | 1% | 0.684 | 0.688 | -0.003 |
| explore1 | GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long-WB1 | 64 | 68 | 100% | 6% | -0.642 | -0.658 | 0.011 |
| explore1 | RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1230 | 55 | 56 | 87% | 15% | -0.081 | -0.041 | 0.016 |
| explore1 | GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LUNCH-QQQltm0p6-hold-short | 52 | 56 | 98% | 10% | -0.568 | -0.549 | -0.003 |
| explore1 | GEN-261020-03-MACDhge0p079-BarsSinceLODle5-MID-BRvwlt0p3-t05s05-long | 49 | 57 | 98% | 18% | -0.028 | -0.301 | 0.059 |
| explore1 | CWT13-vwapstretch-z075-long | 42 | 42 | 100% | 0% | -0.781 | -0.765 | 0.016 |
| explore1 | GEN-261023-04-EMAdChglem0p028-PDHdistle0p074-EMAdifflem0p46-PM-QQQltm0p6-t1s1-long | 39 | 39 | 100% | 0% | -0.434 | -0.393 | 0.042 |
| explore1 | GEN-261028-08-Ret5mge0p21-SMA20dlem0p16-Compress6le0p11-LUNCH-BRoplt0p35-holdtr-long | 33 | 33 | 94% | 6% | -0.121 | -0.139 | -0.006 |
| explore1 | GEN-261026-08-RSIslopege19-Ret5mge0p063-DayRngVsPrevge1p2-OPEN-SPYup-holdtr-short | 30 | 30 | 93% | 7% | 0.273 | 0.344 | 0.134 |
| explore1 | GEN-261029-02-RSI2le0-VWAPcrossesge9-DayRngVsPrevle0p52-MID-BRvwlt0p4-hold-long | 30 | 30 | 100% | 0% | -0.638 | -0.652 | -0.014 |
| explore1 | ST4-emadn-long-am-t1s05-FD | 29 | 31 | 100% | 7% | -0.323 | -0.165 | 0.066 |
| explore1 | GEN-261029-03-MACDhlem0p12-Ret5mlem0p062-Gapge2-PM-QQQup-hold-long | 27 | 27 | 100% | 0% | -0.926 | -0.947 | -0.021 |
| explore1 | GEN-261205-24-RangeExpge1p1-EMAdChgge0p15-EMAdiffge0p29-LAM-QQQgt0p6-t05s1-short | 26 | 38 | 100% | 46% | 0.056 | -0.073 | 0.070 |
| explore1 | GEN-261205-21-RSI7le30-SMA50dge0p6-LATE-BRopgt0p65-t05s1-long | 25 | 30 | 100% | 20% | -0.363 | -0.275 | 0.031 |
| explore1 | ST7Q-rsi50dn-qqqbelowvwap-long-t1s1-FD | 24 | 25 | 92% | 12% | -0.564 | -0.282 | 0.162 |
| explore1 | ST8-volspikedn-long-pm-t1s1-FD | 23 | 23 | 100% | 0% | -0.190 | -0.147 | 0.042 |
| explore1 | BEG-GNG-gap-and-go-long | 17 | 17 | 100% | 0% | 0.056 | 0.068 | 0.012 |
| explore1 | NM-RWN3-ns3-spyup-early-short | 16 | 16 | 100% | 0% | 0.260 | 0.205 | -0.055 |
| explore1 | NM-ETF-late-dip-di-long-WB1 | 14 | 14 | 100% | 0% | 0.184 | 0.249 | 0.066 |
| explore1 | GEN-261019-08-NewHOD-Slope6ge0p03-DayRngVsPrevge1p5-AM-SPYdn-hold-short | 13 | 13 | 100% | 0% | -0.346 | -0.396 | -0.050 |
| explore1 | LD3-st2-idxturn-t05s1-long | 11 | 12 | 100% | 9% | 0.031 | 0.086 | 0.028 |
| explore1 | MF2-open-rsimidhi-flowsell | 11 | 12 | 91% | 18% | -0.073 | 0.044 | -0.030 |
| gen | GEN-261125-04-Ret15mATRlem0p16-Flow3lem1-PDLdistle0p14-LUNCH-QQQgt0p3-hold-long | 189 | 189 | 99% | 1% | -0.365 | -0.374 | -0.004 |
| gen | GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long | 155 | 154 | 98% | 1% | -0.514 | -0.524 | -0.026 |
| gen | GEN-261125-05-RSI2ge100-PDLdistlem0p043-SMA20slopelem0p45-LAM-SPYgt0p5-holdtr-long | 148 | 88 | 56% | 3% | 0.127 | -0.195 | -0.028 |
| gen | GEN-261022-09-Ret15mATRlem0p16-BarRngATRge0p11-ADX7ge64-AM-BRvwlt0p3-hold-short | 144 | 153 | 91% | 15% | -0.935 | -0.875 | 0.049 |
| gen | GEN-261021-02-BarRngATRge0p14-PDLdistlem0p045-OPEN-SPYgt0p5-t1s1-long | 143 | 143 | 99% | 1% | -0.751 | -0.703 | 0.036 |
| gen | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | 138 | 138 | 99% | 1% | 0.104 | 0.116 | 0.004 |
| gen | GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short | 112 | 127 | 96% | 18% | 0.382 | 0.278 | -0.057 |
| gen | GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long | 111 | 110 | 99% | 0% | -0.371 | -0.372 | -0.001 |
| gen | GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short | 101 | 103 | 97% | 5% | 0.171 | 0.108 | -0.057 |
| gen | GEN-261125-10-ORBfailUp-VWAPatrge0p25-PM-QQQgt0p3-holdtr-long | 72 | 68 | 93% | 1% | -0.032 | -0.099 | 0.011 |
| gen | GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long | 71 | 95 | 96% | 38% | 0.350 | 0.301 | 0.051 |
| gen | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long | 60 | 57 | 93% | 2% | 0.035 | 0.136 | 0.084 |
| gen | GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long | 49 | 56 | 98% | 16% | -0.404 | -0.355 | -0.013 |
| gen | GEN-261020-01-MACDhge0p12-RSI5le25-PM-BRvwgt0p6-t1s05-long | 48 | 49 | 100% | 2% | -0.218 | -0.284 | -0.051 |
| gen | GEN-261202-01-MACDhlem0p12-ATRdge4p4-ORHdistge0p26-PM-BRopgt0p65-t1s1-long | 41 | 37 | 63% | 27% | -0.332 | -0.471 | -0.028 |
| gen | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | 32 | 28 | 84% | 3% | 0.040 | 0.126 | 0.029 |
| gen | GEN-261204-05-ORBfailUp-VWAPxUp-SMA20slopelem0p081-MID-SPYgt0p25-hold-long | 26 | 24 | 92% | 0% | -0.378 | -0.431 | 0.017 |
| gen | GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short | 25 | 29 | 100% | 16% | 1.049 | 0.450 | -0.408 |
| gen | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | 23 | 23 | 100% | 0% | 0.267 | 0.268 | 0.002 |
| gen | GEN-261020-02-RSIslopelem19-BarRngATRge0p14-BuyPressge0p17-LATE-BRvwgt0p7-t05s1-short | 19 | 19 | 100% | 0% | 0.043 | -0.075 | -0.118 |
| gen | GEN-261021-06-ORBfailUp-Gapge1p2-MID-BRopgt0p5-hold-long | 19 | 18 | 95% | 0% | 0.115 | 0.236 | 0.047 |
| gen | GEN-261204-02-VWAPxUp-FromPCATRlem0p96-LAM-BRopgt0p5-holdtr-long | 17 | 17 | 100% | 0% | -0.142 | -0.306 | -0.164 |
| gen | GEN-261020-04-MACDhge0p12-BullDiv-MID-SPYgt0p25-t05s1-short | 15 | 20 | 100% | 33% | -0.330 | -0.205 | -0.015 |
| gen | GEN-261125-09-NewLOD-Gaplem2-FromOpenlem2-MID-SPYdn-t1s1-short | 15 | 15 | 100% | 0% | -0.268 | -0.243 | 0.024 |
| gen | GEN-261021-09-RSIslopelem19-ORHdistlem0p73-AM-BRvwgt0p7-t1s1-long | 14 | 13 | 93% | 0% | -0.208 | -0.434 | -0.056 |
| gen | GEN-261125-08-MACDhlem0p12-BarRngATRge0p18-ADX7ge57-LAM-BRvwlt0p3-holdtr-short | 11 | 11 | 100% | 0% | -0.043 | 0.080 | 0.123 |
| gen | GEN-261204-01-UpWickge0p44-PDHdistlem0p11-ORLdistlem0p065-LAM-BRoplt0p35-hold-long | 11 | 11 | 100% | 0% | 1.990 | 1.946 | -0.043 |
| gen | GEN-261125-07-Flow3ge1-MACDhlem0p078-Since950ATRlem0p25-LUNCH-QQQltm0p6-holdtr-short | 10 | 10 | 100% | 0% | -0.382 | -0.329 | 0.053 |
| livelab | L3-gap-slope-rsi5hi-FD-WB5 | 266 | 281 | 87% | 19% | -0.622 | -0.560 | 0.028 |
| livelab | GEN-261027-06-ORBfailUp-BarsSinceLODle5-MID-BRoplt0p35-holdtr-long | 140 | 149 | 97% | 9% | -0.900 | -0.884 | -0.004 |
| livelab | RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 | 116 | 110 | 90% | 5% | -0.090 | 0.009 | 0.054 |
| livelab | RW6-ns2-up3-short-FD | 96 | 123 | 92% | 36% | 0.129 | 0.134 | 0.045 |
| livelab | GEN-261027-04-VWAPatrge0-Gaplem2-FromOpenlem2-PM-SPYdn-t1s1-short | 68 | 72 | 96% | 10% | 0.077 | 0.113 | 0.048 |
| livelab | ULT-22-wb4-wide-etf-long | 68 | 66 | 97% | 0% | -0.081 | -0.058 | 0.027 |
| livelab | GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long | 50 | 51 | 100% | 2% | -0.490 | -0.512 | -0.012 |
| livelab | MF3-open-flowsell-rsi5hi | 48 | 50 | 96% | 8% | 0.122 | 0.085 | -0.006 |
| livelab | ST5-pdbrkup-short-mid-t05s1-FD | 47 | 50 | 100% | 6% | -0.193 | -0.266 | -0.109 |
| livelab | GEN-261027-05-VolRatioge1p5-ORLdistge0p41-ATRdge6-MID-BRvwgt0p7-t05s1-long | 31 | 31 | 100% | 0% | -0.116 | -0.076 | 0.040 |
| livelab | NM-PM-gapdn-above-pdh-rvol-short | 26 | 25 | 92% | 4% | -0.164 | -0.133 | 0.016 |
| livelab | GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short | 25 | 24 | 96% | 0% | 0.253 | 0.319 | 0.074 |
| livelab | GEN-261022-02-ORBfailUp-EMAdChglem0p094-ADX7ge57-LATE-BRvwgt0p7-t05s1-long | 21 | 20 | 95% | 0% | -0.160 | -0.059 | 0.055 |
| livelab | GEN-261022-04-RSI2le0-Eff6ge0p83-SMA20dge0p59-OPEN-BRvwlt0p5-t1s1-short | 21 | 22 | 100% | 5% | -0.341 | -0.197 | 0.090 |
| livelab | GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long | 18 | 18 | 100% | 0% | 0.103 | 0.117 | 0.014 |
| livelab | ST3-rsi5up-short-pm-t1s1-FD | 16 | 18 | 100% | 12% | 0.168 | 0.206 | 0.049 |
| livelab | CWT12-flag-s1-long | 15 | 15 | 100% | 0% | 0.199 | 0.199 | -0.000 |
| livelab | GEN-261027-09-ORBfailDn-Gapge2-Slope6ge0p03-LAM-BRvwlt0p5-t05s05-short | 15 | 23 | 93% | 60% | 0.216 | 0.501 | 0.194 |
| livelab | SR-R9D-inplay-sectorstrength-1130 | 14 | 15 | 100% | 7% | -0.060 | -0.134 | -0.002 |
| livelab | ST6-volspikeup-short-mid-t1s1-FD | 14 | 13 | 93% | 0% | -0.153 | -0.216 | -0.059 |
| livelab | ST7-rsi50dn-long-pm-t1s1-FD-WB1 | 11 | 11 | 91% | 9% | -0.693 | -0.316 | 0.216 |
| livelab | GEN-261023-03-RSI5le13-VWAPatrlem0p34-OPEN-BRvwgt0p6-holdtr-short | 10 | 10 | 90% | 10% | 0.002 | 0.101 | 0.104 |
| livelab | LD2-qqq-dip015-breadthturn-tqqq-t05s1-long | 10 | 10 | 100% | 0% | -0.079 | -0.014 | 0.065 |
| primary | L3-gap-slope-fromopen-FD | 177 | 234 | 84% | 49% | -0.256 | -0.139 | 0.008 |
| primary | RW3-gapdn-rsi5pop-flowsell-short-FD | 155 | 160 | 92% | 12% | -0.003 | 0.108 | 0.033 |
| primary | RW5-heat30-flowsell-rsi5pop-gapdn-short-FD | 138 | 158 | 94% | 20% | 0.058 | 0.121 | -0.008 |
| primary | ULT-05-withgap-cont-long | 87 | 98 | 79% | 33% | -0.044 | -0.098 | 0.016 |
| primary | CWT14-failbrk-pdl-p10-lowvol-long-WB3 | 59 | 95 | 86% | 75% | -0.257 | -0.376 | 0.003 |
| primary | NM-ETF-late-dip-di-long | 41 | 40 | 98% | 0% | -0.189 | -0.192 | -0.006 |
| primary | GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short | 36 | 31 | 81% | 6% | -0.047 | 0.025 | 0.029 |
| primary | GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | 20 | 20 | 85% | 15% | -0.229 | -0.545 | -0.073 |
| primary | CWT05-flush-m05-v5-long | 12 | 17 | 100% | 42% | -0.009 | 0.299 | 0.158 |
| primary | ST3-rsi5up-short-pm-t1s1-FD | 12 | 12 | 100% | 0% | 0.286 | 0.255 | -0.030 |
| primary | ST7-rsi50dn-long-pm-t1s1-FD | 11 | 12 | 100% | 9% | -0.919 | -0.598 | 0.192 |
| testing | L3-gap-slope-rsi5hi-FD | 385 | 405 | 91% | 14% | -0.564 | -0.488 | 0.041 |
| testing | L3-gap-slope-lowdist-FD | 208 | 210 | 94% | 7% | -0.705 | -0.638 | 0.055 |
| testing | RW1-gapdn-bounce-flowsell-short-FD | 178 | 179 | 95% | 6% | -0.184 | -0.121 | 0.036 |
| testing | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | 92 | 92 | 100% | 0% | 0.322 | 0.331 | 0.009 |
| testing | GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short | 76 | 83 | 100% | 9% | 0.092 | 0.124 | 0.073 |
| testing | MF3-open-flowsell-rsi5hi | 46 | 46 | 100% | 0% | 0.111 | 0.127 | 0.016 |
| testing | MF4-h40-open-flowsell-FD | 44 | 53 | 91% | 30% | -0.264 | -0.325 | 0.004 |
| testing | NM-HL-T75-pm-long | 42 | 40 | 95% | 0% | -0.275 | -0.198 | 0.047 |
| testing | ULT-13-st7-sharp-long | 41 | 42 | 100% | 2% | -0.150 | -0.102 | 0.045 |
| testing | MF2-open-rsimidhi-flowsell-FD | 39 | 54 | 100% | 38% | -0.768 | -0.843 | 0.027 |
| testing | NS5-sma50-flush-oversold-long | 26 | 24 | 92% | 0% | -0.400 | -0.419 | 0.002 |
| testing | CWT09-gapdn-vwaploss-g10-short | 21 | 38 | 90% | 90% | 0.007 | -0.180 | -0.020 |
| testing | orb20_a | 16 | 16 | 94% | 6% | -0.488 | -0.405 | 0.074 |
| testing | NS1-rsidip-rsi5pop-long | 15 | 14 | 93% | 0% | -0.199 | -0.220 | 0.035 |
| testing | ST6-volspikeup-short-mid-t1s1-FD | 15 | 17 | 100% | 13% | -0.124 | -0.106 | 0.016 |
| testing | GEN-261020-08-FlowShiftlem0p41-Compress6le0p077-OPEN-QQQup-t05s05-long | 13 | 13 | 100% | 0% | -0.244 | -0.137 | 0.108 |
| testing | ULT-HV1-etf-late-pop-fade-short-X | 11 | 15 | 100% | 36% | 0.255 | 0.486 | 0.221 |
| testing | GEN-261026-05-Ret15mATRge0p042-FromPCATRge0p28-ORHdistlem0p38-OPEN-BRopgt0p5-hold-short | 10 | 10 | 100% | 0% | -0.277 | -0.185 | 0.091 |
| testing | GEN-261026-08-RSIslopege19-Ret5mge0p063-DayRngVsPrevge1p2-OPEN-SPYup-holdtr-short | 10 | 10 | 90% | 10% | 0.002 | 0.121 | 0.123 |
| testing | ST7-rsi50dn-long-pm-t1s1-FD-WB1 | 10 | 11 | 90% | 20% | -0.570 | -0.416 | 0.032 |
| testing2 | CWT14-failbrk-pdl-p05-R2A-long | 231 | 281 | 98% | 23% | -0.195 | -0.141 | 0.028 |
| testing2 | GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short | 217 | 250 | 97% | 18% | 0.405 | 0.414 | 0.015 |
| testing2 | NS3V1-am-widestop-short | 210 | 208 | 90% | 9% | -0.050 | -0.081 | -0.036 |
| testing2 | L3-gap-slope-fromopen-FD-WB4 | 202 | 246 | 86% | 36% | -0.818 | -0.716 | 0.005 |
| testing2 | GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long | 149 | 140 | 94% | 0% | 0.384 | 0.426 | 0.010 |
| testing2 | CWT14-failbrk-pdl-p10-long | 144 | 174 | 93% | 28% | -0.306 | -0.254 | 0.058 |
| testing2 | CWT14-failbrk-pdl-p05-R2A-short | 129 | 130 | 98% | 2% | 0.046 | 0.067 | 0.020 |
| testing2 | MF4-h40-open-flowsell | 79 | 81 | 97% | 5% | -0.004 | 0.035 | 0.041 |
| testing2 | NM-AR-AM-gapdown-capitulation-long | 76 | 74 | 97% | 0% | -0.013 | -0.008 | 0.035 |
| testing2 | RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230 | 73 | 65 | 82% | 7% | -0.158 | -0.052 | 0.048 |
| testing2 | NM-MF3-qqqdn-gapdn-FD | 71 | 69 | 89% | 8% | 0.011 | -0.004 | -0.015 |
| testing2 | CWT13-vwapstretch-z05-long | 57 | 60 | 93% | 12% | 0.117 | 0.170 | 0.048 |
| testing2 | ULT-07-pm-volatile-dip-long | 49 | 49 | 100% | 0% | -0.180 | -0.085 | 0.095 |
| testing2 | MF2-open-rsimidhi-flowsell-FD-WB3 | 42 | 43 | 93% | 10% | -0.817 | -0.737 | 0.034 |
| testing2 | exhaustion_short-FD | 41 | 45 | 95% | 15% | -0.144 | -0.143 | 0.088 |
| testing2 | GEN-261019-01-VWAPxUp-ATRdge3p6-FromPCATRlem0p68-OPEN-BRvwgt0p7-t05s05-long | 40 | 40 | 100% | 0% | -1.175 | -1.189 | -0.015 |
| testing2 | GEN-261023-08-RSIslopelem5p5-VWAPcrossesge8-SMA50dlem1p7-LATE-SPYltm0p5-t1s1-long | 39 | 38 | 97% | 0% | 0.097 | 0.090 | 0.001 |
| testing2 | GEN-261028-01-MACDhge0p12-Since950ATRlem0p25-LATE-SPYgt0p5-holdtr-long | 33 | 32 | 94% | 3% | -0.102 | -0.082 | -0.004 |
| testing2 | GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short | 32 | 33 | 100% | 3% | 1.516 | 1.491 | 0.056 |
| testing2 | ULT-13-st7-sharp-long | 30 | 29 | 97% | 0% | -0.116 | -0.071 | 0.051 |
| testing2 | GEN-261028-04-ORBfailUp-RSI14le22-Gaplem1p2-LATE-BRvwgt0p5-holdtr-long | 28 | 28 | 100% | 0% | -0.031 | -0.025 | 0.006 |
| testing2 | GEN-261028-07-Z12ge1p6-Eff6le0p034-MID-SPYltm0p25-hold-short | 28 | 27 | 96% | 0% | -0.562 | -0.566 | -0.002 |
| testing2 | GEN-261029-04-Ret15mge0p54-RVolDayle0p59-VWAPcrossesle1-LUNCH-SPYgt0p25-hold-long | 27 | 17 | 63% | 0% | -0.339 | -0.261 | 0.131 |
| testing2 | GEN-261026-04-ORBfailDn-Ret15mlem0p55-SMA50dlem0p3-OPEN-BRvwgt0p5-holdtr-short | 21 | 17 | 81% | 0% | -0.053 | -0.005 | 0.034 |
| testing2 | RW6G1-ns2-up3-vwap2sd-short-FD-WB3 | 19 | 21 | 95% | 16% | -0.035 | 0.008 | 0.015 |
| testing2 | GEN-261205-19-Ret15mATRge0p07-RSI7le30-SMA20slopelem0p29-MID-SPYltm0p25-t1s1-short | 12 | 17 | 83% | 58% | -0.925 | -1.004 | -0.004 |
| testing2 | MF5-flowsell-vwapup-rsi5hi | 12 | 10 | 75% | 8% | 0.401 | 0.375 | -0.007 |
| testing2 | ST7-rsi50dn-long-pm-t1s1-FD | 12 | 13 | 92% | 17% | -0.552 | -0.317 | 0.145 |
| testing2 | ULT-HV1-etf-late-pop-fade-short-X | 11 | 10 | 91% | 0% | 0.160 | 0.381 | 0.100 |
| testing2 | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | 10 | 10 | 100% | 0% | -0.550 | -0.540 | 0.010 |
| testingd | CWT14-failbrk-orl-p10-long-WB5 | 362 | 361 | 99% | 1% | -0.029 | 0.022 | 0.048 |
| testingd | GEN-261027-10-FlowShiftlem1p2-MACDhge0p079-SMA20dge0p59-LUNCH-BRopgt0p65-holdtr-long | 211 | 211 | 98% | 2% | 0.145 | 0.177 | 0.035 |
| testingd | GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short | 160 | 172 | 96% | 11% | 0.229 | 0.232 | 0.053 |
| testingd | CWT14-failbrk-pdl-p10-lowvol-long | 96 | 120 | 98% | 27% | -0.331 | -0.241 | 0.043 |
| testingd | RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 | 96 | 94 | 94% | 4% | 0.097 | 0.135 | 0.017 |
| testingd | RW1-gapdn-bounce-flowsell-short-FD-WB3 | 87 | 83 | 91% | 5% | -0.194 | -0.143 | 0.005 |
| testingd | GEN-261026-02-VolRatioge2-SMA20dlem0p58-BarsSinceLODle1-LATE-BRoplt0p35-t1s1-long | 60 | 55 | 92% | 0% | -0.716 | -0.707 | 0.020 |
| testingd | NM-RWR1-exh150-gapdn-spyup-pm-short | 60 | 59 | 98% | 0% | -0.525 | -0.484 | 0.037 |
| testingd | GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | 48 | 61 | 92% | 35% | -0.005 | 0.091 | -0.024 |
| testingd | NM-RWN5-ns3-mon-weakrs-short | 45 | 46 | 100% | 2% | 0.090 | 0.088 | 0.001 |
| testingd | SR-R9F-inplay-momentum-vote | 30 | 34 | 100% | 13% | -0.056 | -0.054 | 0.006 |
| testingd | NS4-pm-vwap-reclaim-oversold-short | 29 | 29 | 100% | 0% | -0.050 | 0.039 | 0.089 |
| testingd | GEN-261019-07-VolRatioge2-UpWickge0p59-DayRngVsPrevge1p5-LATE-SPYgt0p5-t05s1-long | 27 | 27 | 100% | 0% | -0.005 | 0.032 | 0.037 |
| testingd | GEN-261027-02-NewLOD-RSI14le35-Gapge2-PM-SPYup-holdtr-long | 25 | 25 | 100% | 0% | -0.584 | -0.577 | 0.007 |
| testingd | GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long | 21 | 22 | 100% | 5% | -0.464 | -0.379 | 0.075 |
| testingd | NM-RWN4-ns2-spyup05-notfri-short | 16 | 16 | 31% | 69% | -0.072 | -0.042 | 0.028 |
| testingd | GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short | 14 | 14 | 100% | 0% | 0.083 | 0.050 | -0.032 |
| testingd | GEN-261019-09-EMAdChgge0p15-Since950ATRge0p6-PM-SPYltm0p5-t05s1-short | 13 | 20 | 69% | 85% | -0.305 | 0.210 | 0.322 |
| testingd | L3-gap-slope-fromopen-FD-RQa-1230 | 12 | 15 | 83% | 42% | 0.050 | -0.035 | -0.019 |
| testingd | GEN-261028-06-RSI5le13-VWAPatrlem0p15-DayRngVsPrevle0p34-MID-BRoplt0p35-hold-short | 11 | 12 | 100% | 9% | -0.153 | -0.232 | 0.002 |
| testingd | ETFDISP-late-dip-hidisp-long | 10 | 10 | 100% | 0% | 0.134 | 0.107 | -0.028 |
| testingd | ULT-HV2-shock-snap-etf-long-K | 10 | 10 | 100% | 0% | -0.412 | -0.629 | -0.217 |
| testinge | ULT-05-withgap-cont-long | 538 | 524 | 97% | 1% | -0.033 | -0.012 | 0.021 |
| testinge | ULT-05-withgap-cont-short | 212 | 256 | 98% | 23% | -0.124 | -0.107 | 0.004 |
| testinge | RW7-gapdn-bounce-early-short-FD-WB3 | 197 | 196 | 94% | 5% | -0.105 | -0.071 | 0.030 |
| testinge | GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-BRvwgt0p7-holdtr-short | 114 | 115 | 100% | 1% | -0.071 | -0.042 | 0.030 |
| testinge | NS3-failed-vwap-reclaim-short | 93 | 91 | 95% | 3% | -0.132 | -0.186 | -0.064 |
| testinge | GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | 70 | 78 | 96% | 16% | 0.053 | 0.109 | 0.033 |
| testinge | GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short | 52 | 52 | 98% | 2% | 0.161 | 0.154 | -0.001 |
| testinge | NM-ETF-late-dip-di-long-WB4 | 51 | 50 | 98% | 0% | -0.266 | -0.264 | 0.012 |
| testinge | NM-RWN5-ns3-mon-weakrs-short-WB3 | 33 | 32 | 97% | 0% | 0.310 | 0.315 | -0.037 |
| testinge | GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long | 32 | 32 | 100% | 0% | -0.029 | 0.006 | 0.035 |
| testinge | GEN-261026-05-Ret15mATRge0p042-FromPCATRge0p28-ORHdistlem0p38-OPEN-BRopgt0p5-hold-short | 28 | 28 | 100% | 0% | 0.604 | 0.551 | -0.052 |
| testinge | GEN-261023-05-NewLOD-SMA20dlem0p94-ORLdistlem0p24-PM-BRopgt0p65-hold-long | 27 | 27 | 100% | 0% | -0.667 | -0.648 | 0.019 |
| testinge | GEN-261028-09-FlowShiftlem0p65-ADX7le23-AM-BRoplt0p35-t05s1-long | 27 | 32 | 85% | 33% | -0.111 | 0.229 | 0.262 |
| testinge | GEN-261205-17-Ret5mge0p21-FromPCATRlem0p96-LAM-SPYgt0p25-hold-long | 27 | 27 | 100% | 0% | -0.553 | -0.521 | 0.033 |
| testinge | GEN-261021-01-BearDiv-RVolDayle0p47-BarsSinceHODle0-LAM-SPYltm0p25-t1s1-short | 24 | 17 | 71% | 0% | 0.065 | 0.308 | 0.098 |
| testinge | GEN-261205-16-VWAPxDn-Ret15mlem0p19-SMA50dlem1p7-LATE-BRvwlt0p5-t1s1-long | 24 | 23 | 96% | 0% | 0.198 | 0.190 | -0.001 |
| testinge | GEN-261028-10-BarRngATRge0p18-Flow3lem0p54-FromPCATRge0p28-PM-SPYgt0p5-hold-long | 19 | 19 | 100% | 0% | -0.504 | -0.441 | 0.063 |
| testinge | GEN-261019-06-VWAPxUp-EMAdiffge0p29-PM-SPYgt0p5-holdtr-long | 18 | 19 | 100% | 6% | -0.293 | -0.281 | 0.028 |
| testinge | GEN-261205-23-RSI5ge88-BarRngATRge0p14-DayRngVsPrevge1p2-PM-BRoplt0p35-t1s1-short | 18 | 18 | 100% | 0% | 0.140 | 0.139 | -0.001 |
| testinge | GEN-261027-07-RSI14le35-FromOpenge2-AM-BRvwlt0p5-t1s1-short | 17 | 18 | 94% | 12% | -0.405 | -0.149 | 0.100 |
| testinge | GEN-261028-01-MACDhge0p12-Since950ATRlem0p25-LATE-SPYgt0p5-holdtr-long | 17 | 17 | 100% | 0% | -0.213 | -0.204 | 0.008 |
| testinge | GEN-261026-09-BBpctle0p3-SMA20slopege0p46-FromPCATRge0p45-LATE-BRvwgt0p6-t05s05-long | 16 | 16 | 100% | 0% | 0.633 | 0.704 | 0.071 |
| testinge | GEN-261205-20-ORBfailUp-Eff6le0p068-Gaplem2-LAM-BRopgt0p5-holdtr-long | 15 | 16 | 100% | 7% | -0.436 | -0.375 | 0.040 |
| testinge | GEN-261205-03-BearDiv-Ret15mge0p54-OPEN-BRvwlt0p3-hold-short | 12 | 12 | 83% | 17% | -0.311 | -0.483 | -0.065 |
| testinge | GEN-261028-04-ORBfailUp-RSI14le22-Gaplem1p2-LATE-BRvwgt0p5-holdtr-long | 10 | 10 | 100% | 0% | -0.363 | -0.330 | 0.033 |
| testingf | RW7-gapdn-bounce-early-short-FD | 655 | 729 | 93% | 19% | -0.016 | 0.069 | 0.038 |
| testingf | L3-gap-slope-lowdist-FD-WB4 | 209 | 205 | 93% | 5% | -0.616 | -0.606 | 0.014 |
| testingf | CWT14-failbrk-pdl-p10-lowvol-long-WB3 | 192 | 196 | 99% | 3% | -0.108 | -0.078 | 0.024 |
| testingf | GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRoplt0p5-t1s1-short | 156 | 178 | 96% | 19% | 0.076 | 0.122 | 0.044 |
| testingf | L3-gap-slope-fromopen-FD-RQa-1230 | 114 | 127 | 91% | 20% | -0.929 | -0.913 | 0.009 |
| testingf | CWT05-flush-m05-v3-long | 39 | 40 | 95% | 8% | -0.173 | -0.099 | 0.089 |
| testingf | GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short | 34 | 32 | 94% | 0% | -0.284 | -0.291 | -0.006 |
| testingf | exhaustion_short | 32 | 35 | 91% | 19% | 0.245 | 0.183 | 0.032 |
| testingf | GEN-261022-06-NewLOD-ORBfailUp-BuyPresslem0p49-PM-SPYltm0p5-t1s1-long | 30 | 26 | 87% | 0% | -0.660 | -0.665 | 0.067 |
| testingf | NS4-pm-vwap-reclaim-oversold-short-FD | 28 | 28 | 100% | 0% | 0.059 | 0.177 | 0.117 |
| testingf | GEN-261022-10-EMAdChgge0p15-ORLdistge0p41-PDLdistle0p14-PM-BRoplt0p5-holdtr-short | 27 | 24 | 89% | 0% | 0.244 | 0.344 | 0.149 |
| testingf | GEN-261022-03-NewHOD-Ret15mATRge0p12-SMA20dge0p59-LATE-QQQdn-t05s1-short | 24 | 23 | 96% | 0% | -0.104 | -0.136 | 0.049 |
| testingf | GEN-261020-06-VWAPxDn-Slope6lem0p011-BarsSinceHODge35-MID-BRoplt0p5-holdtr-long | 23 | 26 | 100% | 13% | -0.443 | -0.483 | -0.010 |
| testingf | CWT09-gapdn-vwaploss-g10-short-WB4 | 18 | 26 | 89% | 56% | -0.234 | -0.223 | 0.015 |
| testingf | GEN-261023-10-MACDhge0p12-VWAPcrossesle0-EMAdiffge0p16-LUNCH-BRvwlt0p4-hold-long | 18 | 17 | 94% | 0% | -0.312 | -0.396 | -0.003 |
| testingf | ULT-14-snap-short | 17 | 17 | 100% | 0% | 0.062 | 0.199 | 0.137 |
| testingf | GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short | 16 | 16 | 100% | 0% | 0.857 | 0.882 | 0.025 |
| testingf | BEG-ORB-orb15-inplay-stopOR | 12 | 12 | 100% | 0% | 0.003 | -0.062 | -0.065 |
| testingf | NM-AMS-N1-quiet-morning-short | 12 | 18 | 92% | 58% | 0.267 | -0.041 | 0.032 |

## Daily R (account-session)

| account | day | live trades | replay trades | live R | replay R |
|---|---|---|---|---|---|
| primary | 2026-11-17 | 22 | 32 | -2.46 | +5.27 |
| primary | 2026-11-18 | 49 | 55 | -5.52 | -6.39 |
| primary | 2026-11-19 | 32 | 46 | -16.21 | -16.13 |
| primary | 2026-11-20 | 33 | 34 | +3.00 | +4.21 |
| primary | 2026-11-23 | 24 | 23 | +0.49 | -0.30 |
| primary | 2026-11-24 | 25 | 24 | -11.71 | -13.62 |
| primary | 2026-11-25 | 41 | 42 | -42.30 | -38.33 |
| primary | 2026-11-27 | 15 | 18 | -5.65 | +3.72 |
| primary | 2026-11-30 | 37 | 41 | +2.08 | -1.08 |
| primary | 2026-12-01 | 32 | 32 | -8.17 | -5.31 |
| primary | 2026-12-03 | 77 | 76 | +11.23 | +1.16 |
| primary | 2026-12-04 | 50 | 59 | -12.99 | -15.66 |
| primary | 2026-12-07 | 34 | 46 | -5.90 | -0.93 |
| primary | 2026-12-08 | 37 | 38 | -0.75 | +0.41 |
| primary | 2026-12-09 | 60 | 82 | +9.08 | +20.12 |
| primary | 2026-12-10 | 45 | 74 | +2.33 | -6.00 |
| primary | 2026-12-11 | 45 | 48 | +1.62 | +3.56 |
| primary | 2026-12-14 | 53 | 65 | +6.87 | +10.94 |
| primary | 2026-12-16 | 53 | 61 | -7.70 | -9.45 |
| testing | 2026-11-17 | 120 | 146 | -39.80 | -56.67 |
| testing | 2026-11-18 | 62 | 65 | -7.59 | -7.15 |
| testing | 2026-11-19 | 41 | 47 | -13.00 | -10.11 |
| testing | 2026-11-20 | 23 | 24 | +10.22 | +11.60 |
| testing | 2026-11-23 | 50 | 68 | -2.99 | -10.12 |
| testing | 2026-11-24 | 98 | 102 | -5.24 | +0.84 |
| testing | 2026-11-25 | 545 | 549 | -390.81 | -368.62 |
| testing | 2026-11-27 | 18 | 15 | -4.68 | +0.16 |
| testing | 2026-11-30 | 16 | 19 | -1.26 | -1.14 |
| testing | 2026-12-01 | 22 | 26 | -1.60 | -1.23 |
| testing | 2026-12-03 | 32 | 31 | +2.88 | +6.17 |
| testing | 2026-12-04 | 38 | 42 | -4.68 | -2.04 |
| testing | 2026-12-07 | 44 | 46 | -1.75 | -1.28 |
| testing | 2026-12-08 | 20 | 20 | -1.25 | +0.03 |
| testing | 2026-12-09 | 22 | 25 | -1.33 | +2.22 |
| testing | 2026-12-10 | 38 | 41 | -6.12 | -1.35 |
| testing | 2026-12-11 | 16 | 17 | -6.88 | -5.85 |
| testing | 2026-12-14 | 38 | 40 | -2.32 | -1.55 |
| testing | 2026-12-16 | 79 | 79 | +30.21 | +31.21 |
| testing2 | 2026-11-17 | 308 | 398 | -51.94 | -52.19 |
| testing2 | 2026-11-18 | 266 | 272 | -56.85 | -48.09 |
| testing2 | 2026-11-19 | 197 | 217 | -5.30 | -6.55 |
| testing2 | 2026-11-20 | 232 | 226 | +67.88 | +73.22 |
| testing2 | 2026-11-23 | 120 | 137 | +26.38 | +24.56 |
| testing2 | 2026-11-24 | 99 | 97 | -1.90 | +0.17 |
| testing2 | 2026-11-25 | 272 | 271 | -134.77 | -129.98 |
| testing2 | 2026-11-27 | 133 | 101 | -36.64 | -42.26 |
| testing2 | 2026-11-30 | 50 | 58 | -7.76 | -5.35 |
| testing2 | 2026-12-01 | 52 | 53 | -22.06 | -18.58 |
| testing2 | 2026-12-03 | 50 | 39 | -2.50 | -0.26 |
| testing2 | 2026-12-04 | 39 | 41 | -11.34 | -11.10 |
| testing2 | 2026-12-07 | 47 | 60 | -2.73 | +4.17 |
| testing2 | 2026-12-08 | 15 | 16 | -2.15 | -0.69 |
| testing2 | 2026-12-09 | 58 | 66 | +15.74 | +21.95 |
| testing2 | 2026-12-10 | 102 | 102 | +27.33 | +27.31 |
| testing2 | 2026-12-11 | 18 | 18 | +1.79 | +1.22 |
| testing2 | 2026-12-14 | 48 | 65 | +2.55 | +9.95 |
| testing2 | 2026-12-16 | 53 | 56 | -25.13 | -30.83 |
| gen | 2026-11-17 | 200 | 224 | -128.69 | -132.47 |
| gen | 2026-11-18 | 135 | 135 | -8.25 | -26.11 |
| gen | 2026-11-19 | 69 | 70 | -16.38 | -19.59 |
| gen | 2026-11-20 | 132 | 134 | -75.39 | -81.02 |
| gen | 2026-11-23 | 22 | 23 | +10.37 | +11.36 |
| gen | 2026-11-24 | 145 | 147 | -12.50 | -13.06 |
| gen | 2026-11-25 | 106 | 108 | +30.23 | +27.86 |
| gen | 2026-11-27 | 46 | 36 | -15.41 | -10.61 |
| gen | 2026-11-30 | 35 | 35 | -7.71 | -7.51 |
| gen | 2026-12-01 | 115 | 115 | -6.46 | -7.96 |
| gen | 2026-12-03 | 180 | 108 | +28.52 | -15.43 |
| gen | 2026-12-04 | 26 | 27 | +17.19 | +14.68 |
| gen | 2026-12-07 | 79 | 79 | +7.48 | +11.72 |
| gen | 2026-12-08 | 84 | 88 | +26.92 | +32.73 |
| gen | 2026-12-09 | 55 | 56 | -29.82 | -28.86 |
| gen | 2026-12-10 | 55 | 55 | -52.58 | -50.15 |
| gen | 2026-12-11 | 194 | 192 | -82.13 | -89.27 |
| gen | 2026-12-14 | 75 | 88 | -32.33 | -31.43 |
| gen | 2026-12-16 | 108 | 120 | +16.30 | +24.93 |
| livelab | 2026-11-17 | 62 | 81 | -5.47 | -0.65 |
| livelab | 2026-11-18 | 78 | 79 | -12.43 | -9.46 |
| livelab | 2026-11-19 | 62 | 61 | -11.79 | -5.56 |
| livelab | 2026-11-20 | 192 | 194 | -120.26 | -118.69 |
| livelab | 2026-11-23 | 53 | 59 | +4.92 | +1.96 |
| livelab | 2026-11-24 | 57 | 55 | +0.09 | +4.99 |
| livelab | 2026-11-25 | 237 | 238 | -186.92 | -183.00 |
| livelab | 2026-11-27 | 36 | 36 | -15.52 | -21.41 |
| livelab | 2026-11-30 | 21 | 23 | -4.38 | -3.60 |
| livelab | 2026-12-01 | 41 | 42 | -9.58 | -7.59 |
| livelab | 2026-12-03 | 36 | 41 | +3.98 | +5.96 |
| livelab | 2026-12-04 | 35 | 36 | +3.61 | +9.57 |
| livelab | 2026-12-07 | 32 | 34 | +4.12 | +5.33 |
| livelab | 2026-12-08 | 26 | 28 | -1.27 | -1.38 |
| livelab | 2026-12-09 | 51 | 57 | +15.34 | +19.80 |
| livelab | 2026-12-10 | 33 | 36 | +8.77 | +9.33 |
| livelab | 2026-12-11 | 22 | 23 | -1.79 | -2.14 |
| livelab | 2026-12-14 | 36 | 38 | -0.18 | +1.38 |
| livelab | 2026-12-16 | 78 | 92 | -7.03 | -5.05 |
| explore1 | 2026-11-17 | 91 | 103 | -3.65 | -16.73 |
| explore1 | 2026-11-18 | 47 | 46 | -6.64 | -6.14 |
| explore1 | 2026-11-19 | 104 | 105 | -31.38 | -28.42 |
| explore1 | 2026-11-20 | 189 | 189 | +90.35 | +95.05 |
| explore1 | 2026-11-23 | 53 | 58 | -6.39 | -7.80 |
| explore1 | 2026-11-24 | 48 | 51 | +3.42 | +8.61 |
| explore1 | 2026-11-25 | 258 | 254 | -184.05 | -170.26 |
| explore1 | 2026-11-27 | 19 | 18 | -0.08 | +0.38 |
| explore1 | 2026-11-30 | 15 | 16 | +0.91 | +1.31 |
| explore1 | 2026-12-01 | 16 | 18 | -1.30 | -1.05 |
| explore1 | 2026-12-03 | 17 | 16 | -0.90 | -0.44 |
| explore1 | 2026-12-04 | 43 | 46 | +12.00 | +13.85 |
| explore1 | 2026-12-07 | 33 | 33 | -2.35 | -2.40 |
| explore1 | 2026-12-08 | 15 | 16 | +0.64 | +1.27 |
| explore1 | 2026-12-09 | 47 | 52 | -4.39 | -5.07 |
| explore1 | 2026-12-10 | 24 | 23 | +4.63 | +4.92 |
| explore1 | 2026-12-11 | 55 | 66 | -12.84 | -18.96 |
| explore1 | 2026-12-14 | 54 | 57 | -5.94 | -9.79 |
| explore1 | 2026-12-16 | 41 | 49 | -10.31 | -5.89 |
| testingd | 2026-11-17 | 110 | 141 | -33.11 | -28.52 |
| testingd | 2026-11-18 | 153 | 154 | -0.58 | +3.02 |
| testingd | 2026-11-19 | 49 | 53 | +1.62 | +7.77 |
| testingd | 2026-11-20 | 101 | 102 | -9.43 | -2.77 |
| testingd | 2026-11-23 | 136 | 138 | +7.11 | +7.13 |
| testingd | 2026-11-24 | 106 | 106 | -23.55 | -22.43 |
| testingd | 2026-11-25 | 235 | 234 | +13.90 | +24.85 |
| testingd | 2026-11-27 | 29 | 23 | +3.74 | +6.24 |
| testingd | 2026-11-30 | 65 | 65 | +2.27 | +4.16 |
| testingd | 2026-12-01 | 45 | 46 | -5.22 | -1.84 |
| testingd | 2026-12-03 | 90 | 88 | +3.51 | +10.10 |
| testingd | 2026-12-04 | 48 | 49 | -6.98 | -4.36 |
| testingd | 2026-12-07 | 33 | 33 | -10.28 | -9.33 |
| testingd | 2026-12-08 | 18 | 18 | -11.61 | -11.45 |
| testingd | 2026-12-09 | 58 | 60 | -19.29 | -18.62 |
| testingd | 2026-12-10 | 49 | 57 | -15.52 | -14.82 |
| testingd | 2026-12-11 | 68 | 70 | -9.54 | -8.70 |
| testingd | 2026-12-14 | 30 | 33 | +5.46 | +5.59 |
| testingd | 2026-12-16 | 49 | 57 | +18.16 | +26.53 |
| testinge | 2026-11-17 | 78 | 85 | -5.01 | +9.31 |
| testinge | 2026-11-18 | 48 | 50 | -10.44 | -8.24 |
| testinge | 2026-11-19 | 30 | 30 | -0.25 | +0.97 |
| testinge | 2026-11-20 | 81 | 79 | +8.61 | +9.04 |
| testinge | 2026-11-23 | 432 | 431 | +23.11 | +33.28 |
| testinge | 2026-11-24 | 160 | 160 | -35.67 | -34.57 |
| testinge | 2026-11-25 | 180 | 180 | -46.30 | -43.07 |
| testinge | 2026-11-27 | 157 | 140 | -9.20 | -6.71 |
| testinge | 2026-11-30 | 49 | 49 | -8.73 | -7.46 |
| testinge | 2026-12-01 | 46 | 50 | -2.88 | +0.07 |
| testinge | 2026-12-03 | 15 | 21 | -6.89 | -6.28 |
| testinge | 2026-12-04 | 57 | 59 | -9.94 | -8.10 |
| testinge | 2026-12-07 | 96 | 134 | -5.20 | -2.59 |
| testinge | 2026-12-08 | 67 | 68 | -9.05 | -8.57 |
| testinge | 2026-12-09 | 37 | 37 | +2.84 | +4.38 |
| testinge | 2026-12-10 | 55 | 57 | +22.06 | +17.41 |
| testinge | 2026-12-11 | 43 | 44 | -29.27 | -28.08 |
| testinge | 2026-12-14 | 23 | 22 | +0.72 | +1.46 |
| testinge | 2026-12-16 | 93 | 87 | -2.86 | +2.80 |
| testingf | 2026-11-17 | 187 | 203 | -10.51 | -11.36 |
| testingf | 2026-11-18 | 114 | 116 | -2.48 | -1.03 |
| testingf | 2026-11-19 | 114 | 117 | -3.95 | +7.59 |
| testingf | 2026-11-20 | 106 | 105 | +12.99 | +22.04 |
| testingf | 2026-11-23 | 75 | 85 | +2.14 | -7.21 |
| testingf | 2026-11-24 | 142 | 143 | -38.19 | -37.94 |
| testingf | 2026-11-25 | 404 | 402 | -261.38 | -259.68 |
| testingf | 2026-11-27 | 37 | 25 | -5.64 | -2.40 |
| testingf | 2026-11-30 | 68 | 73 | -10.87 | -7.86 |
| testingf | 2026-12-01 | 41 | 44 | -8.32 | -5.54 |
| testingf | 2026-12-03 | 48 | 51 | -16.48 | -1.90 |
| testingf | 2026-12-04 | 46 | 51 | -1.68 | +3.56 |
| testingf | 2026-12-07 | 46 | 57 | +6.60 | +4.78 |
| testingf | 2026-12-08 | 56 | 57 | -6.05 | -2.63 |
| testingf | 2026-12-09 | 94 | 98 | +39.54 | +46.66 |
| testingf | 2026-12-10 | 24 | 88 | +6.18 | +26.41 |
| testingf | 2026-12-11 | 21 | 21 | +13.57 | +14.54 |
| testingf | 2026-12-14 | 60 | 63 | +15.73 | +16.85 |
| testingf | 2026-12-16 | 21 | 25 | -6.04 | -8.44 |

Educational only — not financial advice.
