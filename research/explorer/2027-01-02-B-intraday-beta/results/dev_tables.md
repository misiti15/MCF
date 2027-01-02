Educational only — not financial advice

# B27 DEV tables (frozen before 2026 is read)

Source: **2-year history bars**. Script: `code/dev_fit.py`. Sample: DEV = 191 sessions (2024-09-30..2025-12-31), 288,100 stock-days (common stocks). **Every number here is in-sample** (the constants were fitted on these days). No 2026 outcome was loaded. Locked block never read. Definitions: PREREG.md, ADDENDUM.md A1-A8, B1-B11 and B3'.

## Frozen constants
- **HIST = 0.1947 + 0.8377 x H1** (scored clipped 0.2-3).
- **κ = 96** (inside the grid). Mean weight w on the surprise: 0.025; mean |S| = 0.013.
- LIN = 0.0180 + 0.9477 x HIST + 0.0355 x M1 (described only).
- Q3's HIST (B5's beta as its code returns it, daily fallback, clipped; ADDENDUM B3'): 0.3496 + 0.6990 x beta; 221 sessions, 341,551 stock-days, fallback share 11.2%; E 3.4394 -> 3.4076.
- Q2 cut points, |x| ÷ (SPY ATR ÷ price): thirds at **0.1033** and **0.2389**; D0 days need >= 0.20.
- Q4 cost line (>= 16 bp gross on DEV): K1 no, K2 no, K3 no, K4 no.
- Fitting tries (all in-sample): 4 bases + 14 κ = 18, plus LIN's fit, the Q3 fit twice (the first, B3, was degenerate and is discarded) and 4 clipped-base check fits (B11, not used) = 25.
- B11 check (not used): best clipped-base fit = H1 with E 7.6078, against the frozen HIST's 7.6049.

## HIST: the 4 candidate bases (`results/dev_fit_bases.csv`)
| Base | a | b | E of the raw base (clipped) | E after its fit (scored, clipped) | E after its fit, no clip | B11 check: a | B11 check: b | B11 check: E, base clipped before the fit (not used) |
|---|---|---|---|---|---|---|---|---|
| H1 | 0.1947 | 0.8377 | 7.6100 | 7.6049 | 7.6000 | 0.0823 | 0.9594 | 7.6078 |
| H2 | 0.8130 | 0.2382 | 7.9112 | 7.8047 | 7.8442 | 0.4782 | 0.5400 | 7.7711 |
| H3 | 1.0255 | 0.0437 | 7.7570 | 7.9268 | 7.9441 | 0.3091 | 0.7060 | 7.7137 |
| H4 | 0.1343 | 0.8574 | 7.6306 | 7.6265 | 7.6233 | 0.0386 | 0.9559 | 7.6298 |

## κ grid (`results/dev_fit_kappa.csv`)
| κ | E(BLEND) | E(HIST) − E(BLEND) |
|---|---|---|
| 1.0 | 7.7466 | -0.1418 |
| 1.5 | 7.7098 | -0.1050 |
| 2.0 | 7.6871 | -0.0822 |
| 3.0 | 7.6604 | -0.0556 |
| 4.0 | 7.6454 | -0.0406 |
| 6.0 | 7.6294 | -0.0246 |
| 8.0 | 7.6212 | -0.0164 |
| 12.0 | 7.6133 | -0.0085 |
| 16.0 | 7.6097 | -0.0049 |
| 24.0 | 7.6067 | -0.0018 |
| 32.0 | 7.6054 | -0.0006 |
| 48.0 | 7.6046 | +0.0003 |
| 96.0 | 7.6042 | +0.0006 |
| 192.0 | 7.6044 | +0.0005 |

## Q1 on DEV, in-sample (`results/dev_q1.csv`)
Δ > 0 means the second forecaster is the better beta. 0.01 = a typical beta error of 0.10 removed. Pass line (read on 2026 only): Δ >= 0.010, day t >= 3.2.
| Comparison | Kind | Δ | SE (days) | t | Smallest visible | SE 5-session blocks | Days | Stock-days |
|---|---|---|---|---|---|---|---|---|
| PRIMARY E(HIST) - E(BLEND) | test | +0.0006 | 0.0005 | +1.3 | 0.0014 | 0.0005 | 191 | 288,100 |
| E(H1) - E(H2) | test | -0.3011 | 0.0215 | -14.0 | 0.0601 | 0.0297 | 191 | 288,100 |
| E(H1) - E(H3) | test | -0.1470 | 0.0113 | -13.0 | 0.0316 | 0.0156 | 191 | 288,100 |
| E(H1) - E(H4) | test | -0.0206 | 0.0046 | -4.4 | 0.0130 | 0.0055 | 191 | 288,100 |
| E(H1) - E(HIST) | test | +0.0052 | 0.0029 | +1.8 | 0.0080 | 0.0034 | 191 | 288,100 |
| E(H1) - E(M1) | test | -0.4720 | 0.0273 | -17.3 | 0.0764 | 0.0359 | 191 | 288,100 |
| E(H1) - E(M2) | test | -0.9519 | 0.0545 | -17.5 | 0.1525 | 0.0665 | 191 | 288,100 |
| E(H1) - E(BLEND) | test | +0.0058 | 0.0027 | +2.2 | 0.0075 | 0.0031 | 191 | 288,100 |
| E(HIST) - E(LIN) | test | +0.0015 | 0.0011 | +1.3 | 0.0031 | 0.0011 | 191 | 288,100 |
| ETF row: E(HIST) - E(BLEND), ETFs | test (described) | +0.0013 | 0.0006 | +2.4 | 0.0016 | 0.0006 | 191 | 52,366 |
| primary on 5-minute steps | described repeat | +0.0008 | 0.0004 | +1.8 | 0.0012 | 0.0005 | 191 | 288,100 |
| primary on 5-minute lead-lag steps | described repeat | +0.0007 | 0.0006 | +1.2 | 0.0016 | 0.0005 | 191 | 288,100 |
| E(HIST) - E(BLEND-day) | described repeat | -0.0002 | 0.0003 | -0.8 | 0.0007 | 0.0003 | 191 | 288,100 |
| E(HIST) - E(BLEND-stock) | described repeat | +0.0007 | 0.0004 | +1.8 | 0.0012 | 0.0005 | 191 | 288,100 |
| E(M2) - E(M1) (>= 0.01 against M1 = stale-price handicap) | check | +0.4798 | 0.0441 | +10.9 | 0.1235 | 0.0475 | 191 | 288,100 |
| E(H1) - E(H2 without big daily returns) | check | -0.3034 | 0.0216 | -14.0 | 0.0605 | 0.0297 | 191 | 288,100 |
| E(H1) - E(H3 without big daily returns) | check | -0.1474 | 0.0112 | -13.1 | 0.0314 | 0.0153 | 191 | 288,091 |
| primary, without the 5 days with the largest SPY afternoon sum of squares | robustness | +0.0009 | 0.0006 | +1.6 | 0.0017 | 0.0006 | 186 | 280,353 |
| primary, SPY-up mornings | robustness | +0.0005 | 0.0004 | +1.0 | 0.0012 | 0.0005 | 106 | 158,508 |
| primary, SPY-down mornings | robustness | +0.0008 | 0.0009 | +0.9 | 0.0025 | 0.0010 | 85 | 129,592 |
| primary, lowest third of SPY afternoon sum of squares | robustness | +0.0008 | 0.0005 | +1.7 | 0.0013 | 0.0004 | 63 | 95,218 |
| primary, middle third of SPY afternoon sum of squares | robustness | +0.0012 | 0.0006 | +2.0 | 0.0017 | 0.0005 | 64 | 96,802 |
| primary, highest third of SPY afternoon sum of squares | robustness | +0.0005 | 0.0006 | +0.8 | 0.0017 | 0.0006 | 64 | 96,080 |
| primary, fifth of days with the largest SPY morning move | robustness | +0.0005 | 0.0015 | +0.4 | 0.0043 | 0.0015 | 39 | 59,193 |
| primary, dollar volume $1B+ a day | robustness | +0.0013 | 0.0006 | +2.2 | 0.0017 | 0.0007 | 191 | 15,779 |
| primary, dollar volume $100M-1B | robustness | +0.0007 | 0.0006 | +1.2 | 0.0016 | 0.0006 | 191 | 139,618 |
| primary, dollar volume $50-100M | robustness | +0.0005 | 0.0005 | +1.0 | 0.0013 | 0.0005 | 191 | 71,744 |
| primary, dollar volume under $50M | robustness | +0.0005 | 0.0005 | +1.0 | 0.0014 | 0.0005 | 191 | 60,959 |

E of each scored forecaster: H1 7.6100, H2 7.9112, H3 7.7570, H4 7.6306, M1 8.0821, M2 8.5619, HIST 7.6049, BLEND 7.6042, LIN 7.6034, BLENDday 7.6051, BLENDstock 7.6041.
Share of forecasts sitting on the 0.2 / 3 clip: H1 7.6%, H2 22.6%, H3 14.0%, H4 6.2%, M1 38.2%, M2 55.2%, HIST 3.2%, BLEND 3.3%, LIN 3.2%, BLENDday 3.2%, BLENDstock 3.3%.
Shuffled placebo on DEV (κ = 12, H1; `results/prefit_placebo.csv`): −0.0259.

### Second criterion, DEV (`results/dev_q1_calibration.csv`)
Ten groups by forecast inside each day; realized = pooled afternoon beta of the group. Slope 1, intercept 0 = well calibrated.
| Forecaster | Slope | Intercept |
|---|---|---|
| H1 | 0.961 | +0.083 |
| HIST | 1.098 | -0.091 |
| BLEND | 1.092 | -0.082 |
Pooled regression of step returns on HIST x SPY and (BLEND − HIST) x SPY: 1.030 and 0.919 (near 1 on the second = the morning adds what the blend says).

```
           forecast               realized              
forecaster    BLEND     H1   HIST    BLEND     H1   HIST
g                                                       
1             0.371  0.281  0.381    0.323  0.327  0.324
2             0.561  0.447  0.569    0.547  0.546  0.548
3             0.691  0.598  0.696    0.687  0.689  0.689
4             0.803  0.729  0.805    0.810  0.810  0.810
5             0.907  0.852  0.908    0.911  0.911  0.911
6             1.015  0.979  1.015    1.032  1.031  1.031
7             1.134  1.120  1.133    1.140  1.142  1.142
8             1.288  1.302  1.286    1.289  1.284  1.284
9             1.546  1.609  1.543    1.555  1.556  1.556
10            2.276  2.397  2.273    2.446  2.445  2.445
```

## Q2 on DEV (`results/dev_q2.csv`)
G = slope of (leaders − laggards hedged afternoon return) on SPY's afternoon return. D0 days: 80 of 191; days per third (flat / middle / big): [64, 63, 64]. D3 and D4 are in-sample here. Labels are read on 2026, not here. D9 − D10 = +0.029 (SE 0.119).
| Test | G | SE | t | Smallest visible | Days | G0 same days | ÷ G0 | SE of (G − G0) | Mean gap bp | Gap day t | Gap w/o best day | Best-day share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D0 fixed-clock analogue: G with H1, |x| >= 0.20 ATR | +0.019 | 0.050 | +0.4 | 0.141 | 80 |  |  |  | -1.4 | -0.5 | -2.3 |  |
| D1 same lists, PREVIOUS session's afternoon | +0.163 | 0.078 | +2.1 | 0.219 | 80 | +0.019 | 8.70 | 0.090 | +1.9 | +0.7 | +1.0 | 47% |
| D2 same lists, NEXT session's afternoon | +0.107 | 0.089 | +1.2 | 0.250 | 78 | +0.022 | 4.92 | 0.100 | -0.9 | -0.3 | -1.6 |  |
| D3 sort and hedge with HIST | +0.013 | 0.051 | +0.3 | 0.142 | 80 | +0.019 | 0.68 | 0.006 | -1.7 | -0.6 | -2.7 |  |
| D4 sort with HIST, hedge with BLEND | +0.010 | 0.051 | +0.2 | 0.142 | 80 | +0.019 | 0.53 | 0.006 | -1.7 | -0.6 | -2.7 |  |
| D5 flat third of SPY morning size: G with H1 | -0.012 | 0.084 | -0.1 | 0.234 | 64 |  |  |  | -0.5 | -0.2 | -1.4 |  |
| D6 middle third: G with H1 | -0.177 | 0.069 | -2.6 | 0.193 | 63 |  |  |  | +4.2 | +1.2 | +3.0 | 31% |
| D7 big third: G with H1 | +0.035 | 0.053 | +0.7 | 0.147 | 64 |  |  |  | -2.2 | -0.7 | -3.3 |  |
| D8 movers of either sign (flat third): top fifth of |own move| minus middle fifth | +0.104 | 0.061 | +1.7 | 0.170 | 64 |  |  |  | +2.5 | +1.2 | +1.7 | 34% |
| D9 SPY-up mornings: G with H1 | +0.029 | 0.107 | +0.3 | 0.299 | 41 |  |  |  | +3.9 | +0.9 | +2.3 | 43% |
| D10 SPY-down mornings: G with H1 | -0.000 | 0.053 | -0.0 | 0.147 | 39 |  |  |  | -7.0 | -1.9 | -8.4 |  |

## Q4 on DEV, gross (`results/dev_q4.csv`, per day `results/dev_q4_days.csv`)
K1-K3 in bp a day before costs (hedged with BLEND, 11:05 -> 15:55); K4 in ATR units. Stocks per leg (median): 61; no bar-19 print: 3,249 of 288,100; mean S in the top / bottom S fifth: +0.020 / -0.025. Two-side cost of K1 (B5's table, SPY legs in, shorts easy-to-borrow only: 99% of the short leg): **36.2 bp**. No R figure.
| Config | What | Unit | Mean / day | SE | Day t | Smallest visible | W/o best day | W/o best 2 | Best-day share | Days | Worth a cost line (>= 16 bp)? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| K1 | K1 top S fifth: losers minus winners | bp | +0.221 | 2.046 | +0.11 | 5.728 | -0.196 | -0.532 | 188% | 191 | False |
| K2 | K2 bottom S fifth: losers minus winners | bp | -3.555 | 2.275 | -1.56 | 6.370 | -4.119 | -4.607 |  | 191 | False |
| K3 | K3 = K1 - K2 | bp | +3.776 | 2.313 | +1.63 | 6.477 | +3.288 | +2.816 | 13% | 191 | False |
| K4 | K4 |afternoon move| / ATR, top S fifth minus bottom (not a trade) | ATR | +0.001 | 0.002 | +0.40 | 0.006 | +0.000 | -0.000 | 72% | 191 | False |
