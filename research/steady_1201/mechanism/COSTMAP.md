# STEADY-1201 (A) COST MAP — where can a small edge survive?

*Educational only — not financial advice.* Descriptive (FIT window only; not counted as configs). Script: costmap.py → breakeven.py. Locked block never read.

## Names and inputs (FIT 2025-03..09 medians)

1132 names (price ≥ $5, median daily dollar volume ≥ $20M). Spreads: median decision-time quote from the live journals (10-06..12-01), 1127 names have one.

| Group | names | median price | ATR5 bps | spread bps |
|---|---|---|---|---|
| A index ETF | 4 | 480 | 11.1 | 0.40 |
| B sector ETF | 14 | 83 | 12.1 | 1.45 |
| C leveraged ETF | 13 | 74 | 38.0 | 2.70 |
| D stock $100+ | 455 | 188 | 18.7 | 16.20 |
| D stock $20-50 | 245 | 35 | 22.3 | 6.40 |
| D stock $5-20 | 100 | 13 | 32.5 | 8.10 |
| D stock $50-100 | 301 | 73 | 18.0 | 9.70 |
| SPY | 1 | 601 | 9.9 | 0.4 |
| QQQ | 1 | 532 | 12.4 | 0.4 |
| IWM | 1 | 212 | 14.6 | 0.4 |
| TQQQ | 1 | 37 | 37.1 | 1.9 |
| SOXL | 1 | 22 | 62.7 | 3.0 |
| XLK | 1 | 121 | 13.7 | 1.2 |
| NVDA | 1 | 144 | 27.3 | 1.1 |
| TSLA | 1 | 319 | 40.5 | 3.3 |

## Round-trip cost as a fraction of 1R, by stop width (group medians)

Cells: LIVE-L time/market exit · LIVE-L stop exit · LR8 market · LR8 + full quoted spread. Width = k × ATR5.

| Group | k=0.5 | k=1.0 | k=1.5 | k=2.0 | k=3.0 |
|---|---|---|---|---|---|
| A index ETF | 1.109 · 0.694 · 0.402 · 0.475 | 0.579 · 0.393 · 0.201 · 0.237 | 0.403 · 0.293 · 0.134 · 0.158 | 0.314 · 0.242 · 0.101 · 0.119 | 0.226 · 0.192 · 0.067 · 0.079 |
| B sector ETF | 1.047 · 0.688 · 0.402 · 0.626 | 0.541 · 0.390 · 0.201 · 0.313 | 0.372 · 0.291 · 0.134 · 0.209 | 0.288 · 0.241 · 0.100 · 0.157 | 0.205 · 0.189 · 0.067 · 0.104 |
| C leveraged ETF | 0.378 · 0.335 · 0.175 · 0.351 | 0.202 · 0.202 · 0.088 · 0.175 | 0.151 · 0.150 · 0.059 · 0.117 | 0.123 · 0.133 · 0.044 · 0.088 | 0.094 · 0.112 · 0.029 · 0.059 |
| D stock $100+ | 0.673 · 0.446 · 0.238 · 1.953 | 0.361 · 0.269 · 0.119 · 0.977 | 0.257 · 0.210 · 0.079 · 0.651 | 0.205 · 0.180 · 0.059 · 0.488 | 0.153 · 0.151 · 0.040 · 0.326 |
| D stock $20-50 | 0.708 · 0.648 · 0.394 · 1.076 | 0.364 · 0.345 · 0.197 · 0.538 | 0.249 · 0.244 · 0.131 · 0.359 | 0.192 · 0.194 · 0.099 · 0.269 | 0.135 · 0.143 · 0.066 · 0.179 |
| D stock $5-20 | 1.098 · 1.093 · 0.596 · 1.152 | 0.556 · 0.559 · 0.298 · 0.576 | 0.375 · 0.378 · 0.199 · 0.384 | 0.285 · 0.289 · 0.149 · 0.288 | 0.194 · 0.201 · 0.099 · 0.192 |
| D stock $50-100 | 0.587 · 0.553 · 0.293 · 1.308 | 0.313 · 0.307 · 0.147 · 0.654 | 0.222 · 0.225 · 0.098 · 0.436 | 0.176 · 0.184 · 0.073 · 0.327 | 0.130 · 0.143 · 0.049 · 0.218 |
| SPY | 1.231 · 0.764 · 0.448 · 0.529 | 0.640 · 0.428 · 0.224 · 0.265 | 0.443 · 0.316 · 0.149 · 0.176 | 0.345 · 0.260 · 0.112 · 0.132 | 0.246 · 0.204 · 0.075 · 0.088 |
| QQQ | 0.987 · 0.625 · 0.356 · 0.420 | 0.518 · 0.358 · 0.178 · 0.210 | 0.362 · 0.270 · 0.119 · 0.140 | 0.284 · 0.225 · 0.089 · 0.105 | 0.206 · 0.181 · 0.059 · 0.070 |
| IWM | 0.849 · 0.546 · 0.305 · 0.359 | 0.449 · 0.319 · 0.152 · 0.180 | 0.316 · 0.243 · 0.102 · 0.120 | 0.249 · 0.205 · 0.076 · 0.090 | 0.183 · 0.168 · 0.051 · 0.060 |
| TQQQ | 0.434 · 0.407 · 0.213 · 0.316 | 0.227 · 0.225 · 0.107 · 0.158 | 0.158 · 0.164 · 0.071 · 0.105 | 0.123 · 0.133 · 0.053 · 0.079 | 0.089 · 0.103 · 0.035 · 0.053 |
| SOXL | 0.265 · 0.258 · 0.189 · 0.285 | 0.142 · 0.150 · 0.095 · 0.142 | 0.102 · 0.114 · 0.063 · 0.095 | 0.081 · 0.096 · 0.047 · 0.071 | 0.061 · 0.078 · 0.032 · 0.048 |

## The low-cost zone (cost ≤ 0.04R): names that qualify at each k

| k × ATR5 | LIVE-L market exit | LIVE-L stop exit | LR8 market | LR8 + spread | stop ≥ 8 spreads |
|---|---|---|---|---|---|
| 0.5 | 0 | 0 | 0 | 0 | 13 |
| 1.0 | 0 | 0 | 12 | 0 | 84 |
| 1.5 | 0 | 0 | 48 | 0 | 200 |
| 2.0 | 0 | 0 | 106 | 1 | 294 |
| 3.0 | 0 | 0 | 397 | 6 | 440 |

LIVE-L ≤ 0.04R at k=3 (market exit): 0 names; by group {}; median ATR5 nan bps, median price $nan.
LIVE-L's b term (volatility-scaled slippage, R units) sets a floor no stop width removes: market exits b = 0.014 ($5-20), 0.020 ($20-50), 0.039 ($50-100), 0.049 ($100+); stop exits 0.016-0.092. So at LIVE-L **no $50+ name, SPY/QQQ/IWM included, can reach 0.04R at any width**; the zone is $5-50 names with ATR5 large enough that a/width falls under ~0.02-0.025R.

Stop width (bps of price) needed for ≤ 0.04R at a time exit: LIVE-L $5-10 ≈ 925, $10-20 ≈ 587, $20-50 ≈ 384 bps; $50+: impossible. LR8 SPY ≈ 65 bps with the spread (≈ 7-8 × SPY ATR5).

## Random entries (FIT, 60-minute time exit): per-trade sigma, stop-out rate, blended cost

| k | draws | gross mean R | sigma R | stop-out | LIVE-L cost (blended) | LR8 cost (blended) |
|---|---|---|---|---|---|---|
| 0.5 | 25674 | +0.023 | 2.539 | 0.78 | 0.524 | 0.492 |
| 1.0 | 25674 | +0.017 | 1.647 | 0.59 | 0.301 | 0.214 |
| 1.5 | 25674 | +0.004 | 1.231 | 0.44 | 0.223 | 0.126 |
| 2.0 | 25674 | +0.003 | 0.988 | 0.31 | 0.181 | 0.084 |
| 3.0 | 25674 | +0.000 | 0.711 | 0.15 | 0.137 | 0.050 |

## Edge needed per trade (net, then gross at the zone's 0.04R cost)

Binding constraint = the largest of: green days ≥ 60% (z 0.253 per day), green weeks ≥ 70% (0.524/√5), positive months ≥ 75% (0.674/√21), t ≥ 2.5 over 270 CHECK days. sigma from the random draws at k=3 (0.71R) and k=1 (1.65R).

| trades/day n | rho | n_eff | net mu needed, sigma k=3 | gross needed at 0.04R cost | net mu needed, sigma k=1 | gross needed at k=1 LIVE-L cost |
|---|---|---|---|---|---|---|
| 10 | 0.0 | 10.0 | 0.057 | **0.097** | 0.132 | 0.432 |
| 10 | 0.1 | 5.3 | 0.079 | **0.119** | 0.182 | 0.482 |
| 10 | 0.3 | 2.7 | 0.110 | **0.150** | 0.254 | 0.554 |
| 20 | 0.0 | 20.0 | 0.040 | **0.080** | 0.093 | 0.394 |
| 20 | 0.1 | 6.9 | 0.069 | **0.109** | 0.159 | 0.459 |
| 20 | 0.3 | 3.0 | 0.104 | **0.144** | 0.241 | 0.542 |
| 40 | 0.0 | 40.0 | 0.028 | **0.068** | 0.066 | 0.367 |
| 40 | 0.1 | 8.2 | 0.063 | **0.103** | 0.146 | 0.447 |
| 40 | 0.3 | 3.1 | 0.102 | **0.142** | 0.235 | 0.536 |

Green days ≥ 60% is the binding rule in every row: it needs a daily Sharpe of 0.253, i.e. an annualised Sharpe ≈ 0.253 × √252 ≈ **4.0**.
