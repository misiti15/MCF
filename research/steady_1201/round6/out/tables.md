# ROUND 6 tables (generated)

Educational only — not financial advice.

| Config | Split | n | trades/day | R/trade | t | gross bps | spread bps | non-spread bps | net bps | net bps (spread+LR8) | green days | green weeks | pos months | up / down / flat R | best-day share | ctrl p95 | DSR | strict | SOLID |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R6A | FIT_in_sample | 289 | 7.2 | -0.082 | -2.35 | 2.21 | 2.28 | 7.80 | -7.87 | -3.06 | 40 % | 33 % | 25 % | -0.116 / -0.083 / -0.062 | — | -0.069 | 0.000 | fail | fail |
| R6A | CHECK | 312 | 7.8 | -0.154 | -4.72 | -4.12 | 4.51 | 10.91 | -19.53 | -11.60 | 22 % | 17 % | 8 % | -0.130 / -0.217 / -0.138 | — | -0.064 | 0.000 | fail | fail |
| R6A | T2 | 354 | 8.8 | -0.157 | -4.29 | -1.12 | 2.40 | 7.91 | -11.43 | -6.51 | 25 % | 28 % | 26 % | -0.218 / -0.100 / -0.155 | — | -0.078 | 0.000 | fail | fail |
| R6B | FIT_in_sample | 1347 | 33.7 | -0.070 | -2.29 | 2.65 | 2.42 | 9.25 | -9.01 | -2.84 | 45 % | 38 % | 12 % | -0.069 / -0.045 / -0.102 | — | -0.076 | 0.000 | fail | fail |
| R6B | CHECK | 1319 | 33.0 | -0.089 | -4.78 | -1.32 | 3.82 | 12.18 | -17.31 | -7.90 | 25 % | 27 % | 15 % | -0.062 / -0.136 / -0.079 | — | -0.072 | 0.000 | fail | fail |
| R6B | T2 | 1560 | 39.0 | -0.044 | -1.19 | 5.89 | 1.96 | 8.72 | -4.79 | 1.01 | 32 % | 28 % | 26 % | -0.021 / -0.129 / 0.033 | — | -0.078 | 0.000 | fail | fail |
| R6C | FIT_in_sample | 258 | 6.5 | -0.076 | -3.11 | 1.67 | 0.40 | 7.03 | -5.75 | -1.51 | 32 % | 29 % | 12 % | -0.101 / -0.042 / -0.102 | — | -0.059 | 0.000 | fail | fail |
| R6C | CHECK | 304 | 7.6 | -0.140 | -3.64 | -3.17 | 0.29 | 5.65 | -9.11 | -6.08 | 18 % | 20 % | 0 % | 0.014 / -0.232 / -0.196 | — | -0.074 | 0.000 | fail | fail |
| R6C | T2 | 324 | 8.1 | -0.138 | -3.90 | -1.42 | 0.34 | 5.61 | -7.37 | -4.40 | 35 % | 31 % | 16 % | -0.098 / -0.274 / -0.044 | — | -0.060 | 0.000 | fail | fail |
| R6D | FIT_in_sample | 2858 | 71.5 | -0.100 | -10.63 | 0.86 | 2.28 | 8.39 | -9.80 | -4.46 | 5 % | 0 % | 0 % | -0.132 / -0.083 / -0.095 | — | -0.085 | 0.000 | fail | fail |
| R6D | CHECK | 2879 | 72.0 | -0.098 | -10.92 | -0.57 | 3.65 | 10.36 | -14.57 | -7.15 | 2 % | 3 % | 0 % | -0.106 / -0.104 / -0.090 | — | -0.088 | 0.000 | fail | fail |
| R6D | T2 | 2811 | 70.3 | -0.109 | -14.85 | -0.68 | 1.81 | 7.99 | -10.47 | -5.43 | 2 % | 0 % | 0 % | -0.117 / -0.113 / -0.101 | — | -0.092 | 0.000 | fail | fail |
| R6E | FIT_in_sample | 34317 | 857.9 | -0.259 | -29.25 | 0.12 | 2.22 | 4.45 | -6.55 | -5.29 | 0 % | 0 % | 0 % | -0.257 / -0.235 / -0.280 | — | -0.263 | 0.000 | fail | fail |
| R6E | CHECK | 34030 | 850.8 | -0.248 | -51.08 | 0.02 | 3.18 | 4.78 | -7.94 | -6.14 | 0 % | 0 % | 0 % | -0.248 / -0.246 / -0.248 | — | -0.245 | 0.000 | fail | fail |
| R6E | T2 | 34388 | 859.7 | -0.257 | -47.02 | 0.17 | 1.71 | 4.29 | -5.83 | -4.62 | 0 % | 0 % | 0 % | -0.260 / -0.250 / -0.261 | — | -0.263 | 0.000 | fail | fail |

## Misses per config

- R6A CHECK: strict misses ['t>=2.5 (R>0)', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%', 'beats random p95']; SOLID misses ['R>0', 't>=2', 'green days>=55%', 'green weeks>=60%']
- R6A T2: strict misses ['t>=2.5 (R>0)', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%', 'beats random p95']; SOLID misses ['R>0', 't>=2', 'green days>=55%', 'green weeks>=60%']
- R6B CHECK: strict misses ['t>=2.5 (R>0)', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%', 'beats random p95']; SOLID misses ['R>0', 't>=2', 'green days>=55%', 'green weeks>=60%']
- R6B T2: strict misses ['t>=2.5 (R>0)', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%']; SOLID misses ['R>0', 't>=2', 'green days>=55%', 'green weeks>=60%']
- R6C CHECK: strict misses ['t>=2.5 (R>0)', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%', 'beats random p95']; SOLID misses ['R>0', 't>=2', 'green days>=55%', 'green weeks>=60%']
- R6C T2: strict misses ['t>=2.5 (R>0)', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%', 'beats random p95']; SOLID misses ['R>0', 't>=2', 'green days>=55%', 'green weeks>=60%']
- R6D CHECK: strict misses ['t>=2.5 (R>0)', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%', 'beats random p95']; SOLID misses ['R>0', 't>=2', 'green days>=55%', 'green weeks>=60%']
- R6D T2: strict misses ['t>=2.5 (R>0)', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%', 'beats random p95']; SOLID misses ['R>0', 't>=2', 'green days>=55%', 'green weeks>=60%']
- R6E CHECK: strict misses ['t>=2.5 (R>0)', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%', 'beats random p95']; SOLID misses ['R>0', 't>=2', 'green days>=55%', 'green weeks>=60%']
- R6E T2: strict misses ['t>=2.5 (R>0)', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%']; SOLID misses ['R>0', 't>=2', 'green days>=55%', 'green weeks>=60%']

## Diagnostic: gross edge vs cost by hold (bps, sign-aligned)

### FIT_in_sample

| signal      |   h |      n |   gross_bps |   gross_t_days |   spread_paid_bps |   nonspread_bps |   net_bps |
|:------------|----:|-------:|------------:|---------------:|------------------:|----------------:|----------:|
| qimb_decile |   1 | 105341 |       0.267 |          7.239 |             2.266 |           3.788 |    -5.787 |
| R6A_top2pct |   1 |   7464 |       0.49  |          3.078 |             2.474 |           3.848 |    -5.831 |
| qimb_decile |   2 | 105341 |       0.231 |          5.307 |             2.262 |           3.991 |    -6.022 |
| R6A_top2pct |   2 |   7464 |       0.531 |          2.128 |             2.473 |           4.203 |    -6.145 |
| qimb_decile |   5 | 105341 |       0.223 |          3.209 |             2.253 |           4.447 |    -6.477 |
| R6A_top2pct |   5 |   7464 |       1.011 |          2.153 |             2.46  |           4.941 |    -6.39  |
| qimb_decile |  15 | 105341 |       0.117 |          0.971 |             2.229 |           5.382 |    -7.494 |
| R6A_top2pct |  15 |   7464 |      -0.598 |          0.615 |             2.412 |           6.426 |    -9.435 |
| qimb_decile |  30 | 105341 |      -0.051 |         -0.184 |             2.201 |           6.299 |    -8.551 |
| R6A_top2pct |  30 |   7464 |       0.692 |          0.923 |             2.346 |           7.881 |    -9.535 |
| qimb_decile |  60 | 105341 |       0.023 |          0.174 |             2.161 |           7.596 |    -9.734 |
| R6A_top2pct |  60 |   7464 |       1.264 |          1.682 |             2.288 |           9.94  |   -10.963 |

### CHECK

| signal      |   h |      n |   gross_bps |   gross_t_days |   spread_paid_bps |   nonspread_bps |   net_bps |
|:------------|----:|-------:|------------:|---------------:|------------------:|----------------:|----------:|
| qimb_decile |   1 | 105423 |       0.051 |          1.421 |             3.216 |           3.799 |    -6.965 |
| R6A_top2pct |   1 |   8734 |      -0.135 |         -0.097 |             4.681 |           4.288 |    -9.103 |
| qimb_decile |   2 | 105423 |       0.05  |          0.768 |             3.211 |           4.1   |    -7.261 |
| R6A_top2pct |   2 |   8734 |      -0.334 |         -0.247 |             4.679 |           4.836 |    -9.849 |
| qimb_decile |   5 | 105423 |       0.057 |          0.553 |             3.201 |           4.744 |    -7.888 |
| R6A_top2pct |   5 |   8734 |      -0.301 |          0.281 |             4.649 |           5.934 |   -10.885 |
| qimb_decile |  15 | 105423 |      -0.107 |         -0.851 |             3.162 |           6.047 |    -9.316 |
| R6A_top2pct |  15 |   8734 |      -1.364 |          0.33  |             4.601 |           8.127 |   -14.092 |
| qimb_decile |  30 | 105423 |       0.026 |          0.009 |             3.11  |           7.325 |   -10.408 |
| R6A_top2pct |  30 |   8734 |      -2.828 |         -0.027 |             4.472 |          10.276 |   -17.576 |
| qimb_decile |  60 | 105423 |       0.229 |          0.417 |             3.034 |           9.132 |   -11.937 |
| R6A_top2pct |  60 |   8734 |     -11.645 |         -1.855 |             4.317 |          13.315 |   -29.277 |

### T2

| signal      |   h |     n |   gross_bps |   gross_t_days |   spread_paid_bps |   nonspread_bps |   net_bps |
|:------------|----:|------:|------------:|---------------:|------------------:|----------------:|----------:|
| qimb_decile |   1 | 87494 |       0.212 |          9.12  |             1.693 |           3.813 |    -5.294 |
| R6A_top2pct |   1 |  9316 |      -0.002 |          0.168 |             2.333 |           3.78  |    -6.115 |
| qimb_decile |   2 | 87494 |       0.175 |          6.166 |             1.693 |           3.991 |    -5.509 |
| R6A_top2pct |   2 |  9316 |       0.001 |         -0.096 |             2.329 |           4.084 |    -6.413 |
| qimb_decile |   5 | 87494 |       0.078 |          1.334 |             1.689 |           4.408 |    -6.019 |
| R6A_top2pct |   5 |  9316 |      -0.329 |         -0.705 |             2.311 |           4.732 |    -7.372 |
| qimb_decile |  15 | 87494 |       0.151 |          1.176 |             1.677 |           5.275 |    -6.801 |
| R6A_top2pct |  15 |  9316 |      -1.991 |         -0.584 |             2.279 |           6.046 |   -10.316 |
| qimb_decile |  30 | 87494 |       0.218 |          1.044 |             1.661 |           6.126 |    -7.568 |
| R6A_top2pct |  30 |  9316 |      -2.434 |         -0.566 |             2.217 |           7.334 |   -11.984 |
| qimb_decile |  60 | 87494 |       0.171 |          0.625 |             1.638 |           7.33  |    -8.797 |
| R6A_top2pct |  60 |  9316 |       1.161 |          0.112 |             2.138 |           9.156 |   -10.132 |

Configurations: this round 254; cumulative 3,069,235.
