Educational only — not financial advice

# KH-02 analyst C — raw tables (DEV, 2-year history bars; engine: KH-02 bar-return event study with costs)

### 1a. Trade form T1 on the P0 set (R; 1R = 0.25 x ATR14)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| EVENTS T1 net R (LR8-strict) h=60 [PREREG T1] | 1842 | 93 | -0.076 | -0.086 | -0.090 | n/a (total <= 0) | -4.60 |
| EVENTS T1 gross R h=60 (same config, before cost) | 1842 | 93 | +0.017 | +0.007 | +0.003 | 60% | +0.82 |
| matched CONTROLS T1 net R h=60 (reference) | 1842 | 93 | -0.081 | -0.086 | -0.090 | n/a (total <= 0) | -6.18 |
| matched CONTROLS T1 gross R h=60 | 1842 | 93 | +0.010 | +0.004 | +0.001 | 57% | +0.86 |
| EVENT minus CONTROL T1 net R h=60 | 1842 | 93 | +0.006 | +0.001 | -0.004 | 89% | +0.08 |

### 1b. T1 by time exit (exploratory except 60)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| T1 gross R, time exit 5 | 1842 | 93 | -0.017 | -0.019 | -0.020 | n/a (total <= 0) | -1.72 |
| T1 net R, time exit 5 | 1842 | 93 | -0.101 | -0.103 | -0.105 | n/a (total <= 0) | -14.95 |
| T1 gross R, time exit 15 | 1842 | 93 | -0.020 | -0.023 | -0.025 | n/a (total <= 0) | -1.04 |
| T1 net R, time exit 15 | 1842 | 93 | -0.106 | -0.108 | -0.111 | n/a (total <= 0) | -8.74 |
| T1 gross R, time exit 30 | 1842 | 93 | -0.019 | -0.023 | -0.027 | n/a (total <= 0) | -1.34 |
| T1 net R, time exit 30 | 1842 | 93 | -0.108 | -0.112 | -0.116 | n/a (total <= 0) | -8.44 |
| T1 gross R, time exit 60 | 1842 | 93 | +0.017 | +0.007 | +0.003 | 60% | +0.82 |
| T1 net R, time exit 60 | 1842 | 93 | -0.076 | -0.086 | -0.090 | n/a (total <= 0) | -4.60 |
| T1 gross R, time exit close | 1842 | 93 | -0.001 | -0.009 | -0.018 | n/a (total <= 0) | +0.05 |
| T1 net R, time exit close | 1842 | 93 | -0.106 | -0.114 | -0.123 | n/a (total <= 0) | -4.02 |

### 1c. T1 net R h=60 by class / side / batch / size / month (exploratory cuts of the PREREG trade form)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| class ALL | 1842 | 93 | -0.076 | -0.086 | -0.090 | n/a (total <= 0) | -4.60 |
| class HARD | 618 | 91 | -0.049 | -0.057 | -0.065 | n/a (total <= 0) | -1.82 |
| class ANALYST | 456 | 89 | -0.120 | -0.140 | -0.151 | n/a (total <= 0) | -2.63 |
| class EARN | 94 | 58 | -0.050 | -0.068 | -0.087 | n/a (total <= 0) | -0.89 |
| class MNA | 78 | 53 | -0.119 | -0.146 | -0.168 | n/a (total <= 0) | -1.56 |
| class OFFER | 30 | 26 | -0.153 | -0.210 | -0.243 | n/a (total <= 0) | -1.39 |
| class FDA | 55 | 43 | -0.085 | -0.123 | -0.156 | n/a (total <= 0) | -0.43 |
| class LEGAL | 45 | 36 | +0.056 | +0.020 | -0.014 | 65% | +0.88 |
| class DEAL | 316 | 87 | -0.030 | -0.042 | -0.052 | n/a (total <= 0) | -0.61 |
| class OTHER | 768 | 92 | -0.071 | -0.082 | -0.088 | n/a (total <= 0) | -3.15 |
| side long (up move) | 882 | 93 | -0.126 | -0.133 | -0.140 | n/a (total <= 0) | -5.27 |
| side short (down move) | 960 | 93 | -0.030 | -0.052 | -0.062 | n/a (total <= 0) | -1.52 |
| side short, ETB names only | 956 | 93 | -0.030 | -0.053 | -0.062 | n/a (total <= 0) | -1.55 |
| batch 10:00 | 83 | 63 | -0.188 | -0.228 | -0.253 | n/a (total <= 0) | -1.51 |
| batch 10:30 | 63 | 47 | -0.036 | -0.067 | -0.092 | n/a (total <= 0) | -0.23 |
| batch 11:00 | 449 | 92 | -0.058 | -0.068 | -0.077 | n/a (total <= 0) | -1.64 |
| batch 11:30 | 61 | 45 | -0.124 | -0.149 | -0.177 | n/a (total <= 0) | -1.13 |
| batch 12:00 | 42 | 35 | -0.170 | -0.200 | -0.226 | n/a (total <= 0) | -1.90 |
| batch 12:30 | 21 | 18 | -0.222 | -0.274 | -0.309 | n/a (total <= 0) | -2.31 |
| batch 13:00 | 27 | 23 | -0.045 | -0.081 | -0.112 | n/a (total <= 0) | +0.00 |
| batch 14:00 | 1096 | 92 | -0.068 | -0.083 | -0.090 | n/a (total <= 0) | -3.36 |
| size S1 0.10-0.20 | 1344 | 93 | -0.087 | -0.092 | -0.096 | n/a (total <= 0) | -4.51 |
| size S2 >= 0.20 | 498 | 90 | -0.044 | -0.071 | -0.081 | n/a (total <= 0) | -1.42 |
| month 2026-05 | 216 | 10 | -0.162 | -0.200 | -0.210 | n/a (total <= 0) | -3.62 |
| month 2026-06 | 414 | 21 | -0.028 | -0.043 | -0.058 | n/a (total <= 0) | -0.82 |
| month 2026-07 | 410 | 20 | -0.086 | -0.107 | -0.116 | n/a (total <= 0) | -2.63 |
| month 2026-08 | 376 | 21 | -0.095 | -0.109 | -0.122 | n/a (total <= 0) | -2.37 |
| month 2026-09 | 426 | 21 | -0.051 | -0.096 | -0.112 | n/a (total <= 0) | -1.73 |

### 1d. Same cuts, T1 GROSS R h=60 (before cost; not extra configurations)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| class ALL | 1842 | 93 | +0.017 | +0.007 | +0.003 | 60% | +0.82 |
| class HARD | 618 | 91 | +0.044 | +0.037 | +0.029 | 19% | +1.44 |
| class ANALYST | 456 | 89 | -0.029 | -0.048 | -0.060 | n/a (total <= 0) | -0.63 |
| class EARN | 94 | 58 | +0.036 | +0.018 | -0.002 | 53% | +0.28 |
| class MNA | 78 | 53 | -0.004 | -0.030 | -0.050 | n/a (total <= 0) | -0.24 |
| class OFFER | 30 | 26 | -0.055 | -0.113 | -0.144 | n/a (total <= 0) | -0.44 |
| class FDA | 55 | 43 | +0.013 | -0.026 | -0.057 | 299% | +0.41 |
| class LEGAL | 45 | 36 | +0.148 | +0.113 | +0.079 | 25% | +1.90 |
| class DEAL | 316 | 87 | +0.059 | +0.048 | +0.038 | 21% | +1.51 |
| class OTHER | 768 | 92 | +0.023 | +0.012 | +0.006 | 50% | +0.63 |
| side long (up move) | 882 | 93 | -0.034 | -0.042 | -0.048 | n/a (total <= 0) | -1.69 |
| side short (down move) | 960 | 93 | +0.065 | +0.042 | +0.033 | 37% | +1.62 |
| side short, ETB names only | 956 | 93 | +0.064 | +0.041 | +0.031 | 37% | +1.59 |
| batch 10:00 | 83 | 63 | -0.085 | -0.125 | -0.149 | n/a (total <= 0) | -0.65 |
| batch 10:30 | 63 | 47 | +0.071 | +0.041 | +0.015 | 45% | +0.99 |
| batch 11:00 | 449 | 92 | +0.023 | +0.013 | +0.005 | 45% | +0.40 |
| batch 11:30 | 61 | 45 | -0.013 | -0.042 | -0.071 | n/a (total <= 0) | +0.14 |
| batch 12:00 | 42 | 35 | -0.072 | -0.103 | -0.130 | n/a (total <= 0) | -0.92 |
| batch 12:30 | 21 | 18 | -0.040 | -0.114 | -0.144 | n/a (total <= 0) | -0.81 |
| batch 13:00 | 27 | 23 | +0.082 | +0.046 | +0.015 | 46% | +1.36 |
| batch 14:00 | 1096 | 92 | +0.024 | +0.009 | +0.002 | 64% | +0.63 |
| size S1 0.10-0.20 | 1344 | 93 | +0.003 | -0.001 | -0.005 | 132% | -0.23 |
| size S2 >= 0.20 | 498 | 90 | +0.055 | +0.029 | +0.018 | 49% | +0.64 |
| month 2026-05 | 216 | 10 | -0.063 | -0.098 | -0.117 | n/a (total <= 0) | -1.58 |
| month 2026-06 | 414 | 21 | +0.063 | +0.048 | +0.035 | 27% | +2.12 |
| month 2026-07 | 410 | 20 | +0.002 | -0.017 | -0.026 | 755% | -0.12 |
| month 2026-08 | 376 | 21 | -0.008 | -0.022 | -0.036 | n/a (total <= 0) | +0.18 |
| month 2026-09 | 426 | 21 | +0.051 | +0.006 | -0.009 | 89% | +0.62 |

### 1e. Same cuts, EVENT minus matched-CONTROL T1 net R h=60

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| class ALL | 1842 | 93 | +0.006 | +0.001 | -0.004 | 89% | +0.08 |
| class HARD | 618 | 91 | +0.039 | +0.033 | +0.027 | 18% | +1.10 |
| class ANALYST | 456 | 89 | -0.040 | -0.049 | -0.056 | n/a (total <= 0) | -1.24 |
| class EARN | 94 | 58 | +0.100 | +0.082 | +0.067 | 19% | +1.10 |
| class MNA | 78 | 53 | -0.017 | -0.059 | -0.085 | n/a (total <= 0) | -0.68 |
| class OFFER | 30 | 26 | +0.046 | -0.023 | -0.054 | 146% | +0.64 |
| class FDA | 55 | 43 | -0.009 | -0.046 | -0.077 | n/a (total <= 0) | -0.11 |
| class LEGAL | 45 | 36 | +0.105 | +0.060 | +0.022 | 44% | +1.05 |
| class DEAL | 316 | 87 | +0.034 | +0.021 | +0.011 | 38% | +0.99 |
| class OTHER | 768 | 92 | +0.006 | -0.004 | -0.009 | 161% | -0.09 |
| side long (up move) | 882 | 93 | -0.013 | -0.020 | -0.026 | n/a (total <= 0) | -0.56 |
| side short (down move) | 960 | 93 | +0.023 | +0.014 | +0.005 | 42% | +0.66 |
| side short, ETB names only | 956 | 93 | +0.022 | +0.013 | +0.004 | 44% | +0.65 |
| batch 10:00 | 83 | 63 | -0.026 | -0.060 | -0.089 | n/a (total <= 0) | -0.27 |
| batch 10:30 | 63 | 47 | +0.097 | +0.057 | +0.030 | 43% | +1.33 |
| batch 11:00 | 449 | 92 | -0.024 | -0.036 | -0.043 | n/a (total <= 0) | -0.05 |
| batch 11:30 | 61 | 45 | +0.017 | -0.011 | -0.039 | 166% | +0.48 |
| batch 12:00 | 42 | 35 | -0.178 | -0.219 | -0.252 | n/a (total <= 0) | -1.68 |
| batch 12:30 | 21 | 18 | -0.194 | -0.241 | -0.306 | n/a (total <= 0) | -1.49 |
| batch 13:00 | 27 | 23 | +0.043 | +0.004 | -0.033 | 91% | +0.84 |
| batch 14:00 | 1096 | 92 | +0.025 | +0.017 | +0.012 | 33% | +0.77 |
| size S1 0.10-0.20 | 1344 | 93 | -0.008 | -0.011 | -0.015 | n/a (total <= 0) | -0.76 |
| size S2 >= 0.20 | 498 | 90 | +0.042 | +0.028 | +0.016 | 35% | +0.52 |
| month 2026-05 | 216 | 10 | -0.080 | -0.130 | -0.172 | n/a (total <= 0) | -1.82 |
| month 2026-06 | 414 | 21 | +0.037 | +0.018 | +0.007 | 55% | +1.15 |
| month 2026-07 | 410 | 20 | +0.007 | -0.009 | -0.016 | 224% | +0.19 |
| month 2026-08 | 376 | 21 | +0.005 | -0.007 | -0.016 | 227% | +0.49 |
| month 2026-09 | 426 | 21 | +0.019 | -0.004 | -0.023 | 120% | +0.18 |

### 1f. T1 net R h=60, class set x side x batch (18 exploratory cells)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| ALL / long / batch 11:00 | 194 | 72 | -0.145 | -0.162 | -0.180 | n/a (total <= 0) | -1.91 |
| ALL / long / batch 14:00 | 550 | 91 | -0.104 | -0.112 | -0.118 | n/a (total <= 0) | -4.16 |
| ALL / long / batch other | 138 | 73 | -0.186 | -0.201 | -0.217 | n/a (total <= 0) | -2.86 |
| ALL / short / batch 11:00 | 255 | 81 | +0.008 | -0.009 | -0.023 | 203% | -0.20 |
| ALL / short / batch 14:00 | 546 | 90 | -0.033 | -0.071 | -0.087 | n/a (total <= 0) | -2.09 |
| ALL / short / batch other | 159 | 78 | -0.080 | -0.095 | -0.107 | n/a (total <= 0) | -0.67 |
| HARD / long / batch 11:00 | 62 | 42 | -0.195 | -0.238 | -0.269 | n/a (total <= 0) | -1.67 |
| HARD / long / batch 14:00 | 165 | 71 | -0.055 | -0.066 | -0.078 | n/a (total <= 0) | -1.63 |
| HARD / long / batch other | 64 | 48 | -0.122 | -0.154 | -0.177 | n/a (total <= 0) | -2.01 |
| HARD / short / batch 11:00 | 92 | 53 | +0.153 | +0.108 | +0.074 | 32% | +1.36 |
| HARD / short / batch 14:00 | 181 | 74 | -0.068 | -0.082 | -0.093 | n/a (total <= 0) | -0.87 |
| HARD / short / batch other | 54 | 43 | -0.057 | -0.097 | -0.132 | n/a (total <= 0) | -0.58 |
| ANALYST / long / batch 11:00 | 49 | 28 | -0.177 | -0.247 | -0.293 | n/a (total <= 0) | -1.01 |
| ANALYST / long / batch 14:00 | 136 | 53 | -0.161 | -0.180 | -0.189 | n/a (total <= 0) | -3.24 |
| ANALYST / long / batch other | 23 | 20 | -0.267 | -0.315 | -0.364 | n/a (total <= 0) | -2.17 |
| ANALYST / short / batch 11:00 | 73 | 43 | -0.144 | -0.202 | -0.240 | n/a (total <= 0) | -2.10 |
| ANALYST / short / batch 14:00 | 140 | 64 | -0.037 | -0.095 | -0.128 | n/a (total <= 0) | -1.29 |
| ANALYST / short / batch other | 35 | 30 | -0.073 | -0.129 | -0.188 | n/a (total <= 0) | -0.99 |

### 2a. Event's own raw carry (no stop), basis points

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| EVENT raw carry bp, h=5 (before cost) | 1842 | 93 | -1.35 bp | -1.51 bp | -1.62 bp | n/a (total <= 0) | -1.35 |
| ... minus LR8, h=5 | 1842 | 93 | -4.43 bp | -4.60 bp | -4.70 bp | n/a (total <= 0) | -6.42 |
| ... minus LR8-strict, h=5 | 1842 | 93 | -7.86 bp | -8.03 bp | -8.12 bp | n/a (total <= 0) | -11.91 |
| EVENT raw carry bp, h=15 (before cost) | 1842 | 93 | -1.46 bp | -1.74 bp | -2.01 bp | n/a (total <= 0) | -0.63 |
| ... minus LR8, h=15 | 1842 | 93 | -4.55 bp | -4.82 bp | -5.11 bp | n/a (total <= 0) | -3.54 |
| ... minus LR8-strict, h=15 | 1842 | 93 | -7.98 bp | -8.26 bp | -8.55 bp | n/a (total <= 0) | -6.74 |
| EVENT raw carry bp, h=30 (before cost) | 1842 | 93 | -2.32 bp | -2.62 bp | -2.90 bp | n/a (total <= 0) | -1.79 |
| ... minus LR8, h=30 | 1842 | 93 | -5.40 bp | -5.71 bp | -5.97 bp | n/a (total <= 0) | -4.35 |
| ... minus LR8-strict, h=30 | 1842 | 93 | -8.84 bp | -9.14 bp | -9.37 bp | n/a (total <= 0) | -7.18 |
| EVENT raw carry bp, h=60 (before cost) | 1842 | 93 | +2.06 bp | +1.08 bp | +0.60 bp | 48% | +1.01 |
| ... minus LR8, h=60 | 1842 | 93 | -1.02 bp | -1.99 bp | -2.48 bp | n/a (total <= 0) | -0.90 |
| ... minus LR8-strict, h=60 | 1842 | 93 | -4.45 bp | -5.42 bp | -5.92 bp | n/a (total <= 0) | -3.04 |
| EVENT raw carry bp, h=close (before cost) | 1842 | 93 | +1.81 bp | +0.47 bp | -0.39 bp | 74% | +0.92 |
| ... minus LR8, h=close | 1842 | 93 | -1.27 bp | -2.61 bp | -3.46 bp | n/a (total <= 0) | -0.12 |
| ... minus LR8-strict, h=close | 1842 | 93 | -4.71 bp | -6.03 bp | -6.88 bp | n/a (total <= 0) | -1.28 |

### 2b. Controls' raw carry and the raw excess, basis points

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| CONTROL raw carry bp, h=5 (before cost) | 1842 | 93 | -1.33 bp | -1.48 bp | -1.62 bp | n/a (total <= 0) | -1.30 |
| EVENT minus CONTROL raw bp, h=5 | 1842 | 93 | -0.02 bp | -0.19 bp | -0.37 bp | n/a (total <= 0) | -0.13 |
| CONTROL raw carry bp, h=15 (before cost) | 1842 | 93 | -0.87 bp | -1.10 bp | -1.27 bp | n/a (total <= 0) | +0.23 |
| EVENT minus CONTROL raw bp, h=15 | 1842 | 93 | -0.60 bp | -0.84 bp | -1.10 bp | n/a (total <= 0) | -0.93 |
| CONTROL raw carry bp, h=30 (before cost) | 1842 | 93 | -1.89 bp | -2.18 bp | -2.42 bp | n/a (total <= 0) | -1.04 |
| EVENT minus CONTROL raw bp, h=30 | 1842 | 93 | -0.43 bp | -0.75 bp | -1.09 bp | n/a (total <= 0) | -1.06 |
| CONTROL raw carry bp, h=60 (before cost) | 1842 | 93 | +1.40 bp | +0.84 bp | +0.55 bp | 41% | +0.79 |
| EVENT minus CONTROL raw bp, h=60 | 1842 | 93 | +0.67 bp | +0.24 bp | -0.18 bp | 65% | +0.45 |
| CONTROL raw carry bp, h=close (before cost) | 1842 | 93 | +3.95 bp | +2.87 bp | +2.47 bp | 29% | +2.10 |
| EVENT minus CONTROL raw bp, h=close | 1842 | 93 | -2.14 bp | -2.98 bp | -3.49 bp | n/a (total <= 0) | -0.84 |

### 2c. Excess market-adjusted carry in ATR units, trade-weighted (PREREG statistic is `day_mean`, see json)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| excess adj carry, ATR units, h=5 | 1842 | 93 | -0.0004 | -0.0008 | -0.0011 | n/a (total <= 0) | -0.40 |
| excess adj carry, ATR units, h=15 | 1842 | 93 | -0.0029 | -0.0037 | -0.0042 | n/a (total <= 0) | -1.60 |
| excess adj carry, ATR units, h=30 | 1842 | 93 | -0.0021 | -0.0030 | -0.0038 | n/a (total <= 0) | -1.37 |
| excess adj carry, ATR units, h=60 | 1842 | 93 | +0.0003 | -0.0011 | -0.0023 | 425% | -0.08 |
| excess adj carry, ATR units, h=close | 1842 | 93 | -0.0077 | -0.0094 | -0.0112 | n/a (total <= 0) | -0.86 |

### 2d. T1 net R h=60 by price bucket (exploratory)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| price <10 | 20 | 19 | -0.187 | -0.243 | -0.284 | n/a (total <= 0) | -1.11 |
| price 10-20 | 88 | 57 | -0.205 | -0.224 | -0.240 | n/a (total <= 0) | -3.03 |
| price 20-50 | 305 | 90 | -0.050 | -0.067 | -0.082 | n/a (total <= 0) | -1.10 |
| price 50-100 | 440 | 92 | -0.112 | -0.129 | -0.136 | n/a (total <= 0) | -1.99 |
| price >100 | 989 | 93 | -0.054 | -0.063 | -0.069 | n/a (total <= 0) | -2.52 |

### 2e. T1 net R h=60 by dollar-volume tercile of the session (exploratory)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| dv tercile 0 | 434 | 92 | -0.084 | -0.098 | -0.110 | n/a (total <= 0) | -2.63 |
| dv tercile 1 | 566 | 90 | -0.063 | -0.083 | -0.092 | n/a (total <= 0) | -2.65 |
| dv tercile 2 | 842 | 93 | -0.080 | -0.086 | -0.094 | n/a (total <= 0) | -3.43 |

### 3. T1 h=60 under three cost levels (same trades; exploratory re-costing, no new fills)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| gross minus LR8 (no stop surcharge) | 1842 | 93 | -0.022 | -0.033 | -0.037 | n/a (total <= 0) | -1.54 |
| PREREG: LR8-strict + stop surcharge | 1842 | 93 | -0.076 | -0.086 | -0.090 | n/a (total <= 0) | -4.60 |
| gross minus max(LR8-strict, 1-min range proxy) | 1842 | 93 | -0.107 | -0.117 | -0.121 | n/a (total <= 0) | -6.49 |

### 4a. Later entry on the SAME delay-0 events (raw carry segments, no stop), basis points

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| same events, enter at +5 min price, exit at +60: raw bp before cost | 1842 | 93 | +3.41 bp | +2.05 bp | +1.63 bp | 41% | +1.46 |
| ... minus LR8-strict | 1842 | 93 | -3.11 bp | -4.46 bp | -4.88 bp | n/a (total <= 0) | -2.45 |
| same events, enter at +15 min price, exit at +60: raw bp before cost | 1842 | 93 | +3.53 bp | +2.73 bp | +1.93 bp | 24% | +1.63 |
| ... minus LR8-strict | 1842 | 93 | -2.99 bp | -3.77 bp | -4.56 bp | n/a (total <= 0) | -3.00 |
| same events, enter at +30 min price, exit at +60: raw bp before cost | 1842 | 93 | +4.38 bp | +3.67 bp | +3.18 bp | 18% | +3.20 |
| ... minus LR8-strict | 1842 | 93 | -2.14 bp | -2.83 bp | -3.34 bp | n/a (total <= 0) | -2.32 |
| same events, enter at +5 min price, exit at +30: raw bp before cost | 1842 | 93 | -0.97 bp | -1.62 bp | -2.02 bp | n/a (total <= 0) | -1.11 |
| ... minus LR8-strict | 1842 | 93 | -7.49 bp | -8.13 bp | -8.52 bp | n/a (total <= 0) | -6.48 |
| same events, enter at +5 min price, exit at +close: raw bp before cost | 1842 | 93 | +3.16 bp | +1.60 bp | +0.35 bp | 50% | +1.17 |
| ... minus LR8-strict | 1842 | 93 | -3.36 bp | -4.90 bp | -6.14 bp | n/a (total <= 0) | -0.99 |

### 4b. PREREG D16 (5-minute delayed decision), trade form T1

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| D16 build (decision + 5 min, X re-measured, re-matched): T1 gross R h=60 | 1939 | 93 | +0.015 | +0.005 | +0.000 | 65% | +0.35 |
| D16 build: T1 net R h=60 | 1939 | 93 | -0.076 | -0.086 | -0.091 | n/a (total <= 0) | -4.58 |
| D16 build: matched controls T1 net R h=60 | 1939 | 93 | -0.081 | -0.085 | -0.090 | n/a (total <= 0) | -5.49 |
| D16 build: event minus control T1 net R | 1939 | 93 | +0.005 | -0.002 | -0.007 | 132% | +0.11 |

### 4c. D16 excess and raw carry

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| D16 excess adj carry ATR h=60 | 1939 | 93 | +0.0007 | -0.0010 | -0.0021 | 244% | +0.11 |
| D16 event raw bp h=60 before cost | 1939 | 93 | +0.0113 | -0.4733 | -0.8811 | 4241% | -0.48 |
| D16 event raw bp minus LR8-strict | 1939 | 93 | -6.4492 | -6.9509 | -7.3518 | n/a (total <= 0) | -4.32 |

### 4d. T1 net R h=60 by minutes from decision minute to the first tradable bar (exploratory; thin names, not a delay test)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| entry bar = decision minute | 1767 | 93 | -0.079 | -0.090 | -0.095 | n/a (total <= 0) | -4.72 |
| entry bar 1-4 minutes later | 75 | 51 | +0.008 | -0.034 | -0.071 | 506% | -0.78 |

### 4e. T1 net R h=60 by share of |X| made in the last 10 minutes (PREREG D17 split, trade form)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| fresh >= 50% | 473 | 93 | -0.073 | -0.107 | -0.117 | n/a (total <= 0) | -1.81 |
| fresh < 50% | 1369 | 93 | -0.077 | -0.080 | -0.084 | n/a (total <= 0) | -4.51 |
| fresh >= 50%: event minus control | 473 | 93 | +0.019 | +0.001 | -0.007 | 94% | +0.30 |
| fresh < 50%: event minus control | 1369 | 93 | +0.001 | -0.006 | -0.010 | 603% | -0.27 |

### 5. Earnings-season clustering, T1 h=60

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| earnings season 07-14..08-14 | 456 | 23 | -0.125 | -0.146 | -0.154 | n/a (total <= 0) | -3.80 |
| outside | 1386 | 70 | -0.059 | -0.073 | -0.078 | n/a (total <= 0) | -3.23 |
| earnings season 07-14..08-14: event minus control | 456 | 23 | -0.012 | -0.028 | -0.034 | n/a (total <= 0) | -0.38 |
| outside: event minus control | 1386 | 70 | +0.012 | +0.005 | -0.001 | 58% | +0.25 |
| D15 earnings symbol-sessions (not in P0), T1 net R | 10 | 9 | -0.307 | -0.586 | -0.740 | n/a (total <= 0) | -0.73 |
| D15 earnings symbol-sessions, T1 gross R | 10 | 9 | -0.219 | -0.493 | -0.647 | n/a (total <= 0) | -0.52 |

### 6. Short side (down-move events), T1 h=60

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| short, all names, gross R | 960 | 93 | +0.065 | +0.042 | +0.033 | 37% | +1.62 |
| short, all names, net R | 960 | 93 | -0.030 | -0.052 | -0.062 | n/a (total <= 0) | -1.52 |
| short, ETB names only, net R (PREREG D12 in trade form) | 956 | 93 | -0.030 | -0.053 | -0.062 | n/a (total <= 0) | -1.55 |
| short: event minus control net R | 960 | 93 | +0.023 | +0.014 | +0.005 | 42% | +0.66 |
| long, gross R | 882 | 93 | -0.034 | -0.042 | -0.048 | n/a (total <= 0) | -1.69 |
| long: event minus control net R | 882 | 93 | -0.013 | -0.020 | -0.026 | n/a (total <= 0) | -0.56 |

### 7. Capture: trade form on headline-flagged catalogue names (hindsight selection - descriptive only)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| HINDSIGHT: |X|>=0.10 events on a flagged catalogue move, same side: T1 net R | 12 | 11 | +2.066 | +1.277 | +0.961 | 43% | +2.45 |
| HINDSIGHT: ... flagged move was the OTHER side: T1 net R | 7 | 7 | -0.897 | -1.032 | -1.139 | n/a (total <= 0) | -5.48 |
| HINDSIGHT: all |X|>=0.10 events on a flagged catalogue name: T1 net R | 19 | 16 | +0.975 | +0.432 | +0.196 | 58% | +1.57 |

### 8a. Exploratory salvage scan, T1 net R h=60 (post-hoc, NOT counted toward a pass)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| ANALYST short | 248 | 80 | -0.073 | -0.108 | -0.129 | n/a (total <= 0) | -1.73 |
| ANALYST long | 208 | 65 | -0.176 | -0.197 | -0.204 | n/a (total <= 0) | -2.91 |
| HARD short | 327 | 88 | -0.004 | -0.019 | -0.031 | n/a (total <= 0) | +0.75 |
| HARD long | 291 | 85 | -0.099 | -0.110 | -0.120 | n/a (total <= 0) | -3.50 |
| OTHER short | 385 | 90 | -0.023 | -0.055 | -0.068 | n/a (total <= 0) | -1.11 |
| OTHER long | 383 | 87 | -0.118 | -0.128 | -0.135 | n/a (total <= 0) | -2.27 |
| S2 long | 221 | 80 | -0.098 | -0.119 | -0.136 | n/a (total <= 0) | -2.34 |
| S2 short | 277 | 81 | -0.001 | -0.046 | -0.066 | n/a (total <= 0) | -0.86 |
| S2 HARD | 171 | 80 | -0.052 | -0.072 | -0.086 | n/a (total <= 0) | -1.14 |
| S2 fresh>=50% | 115 | 56 | +0.111 | +0.006 | -0.025 | 95% | +0.90 |
| price >= 20 & dv top tercile | 816 | 93 | -0.070 | -0.077 | -0.084 | n/a (total <= 0) | -3.14 |
| cost_strict_R <= 0.05 | 475 | 92 | -0.027 | -0.035 | -0.043 | n/a (total <= 0) | -1.59 |
| cost_strict_R > 0.10 | 497 | 93 | -0.148 | -0.159 | -0.168 | n/a (total <= 0) | -3.56 |

### 8b. Fade lead (post-hoc; needs its own pre-registration; cannot pass here)

| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|
| fade lead (sign-flipped T1 gross minus LR8-strict; indicative only, stop not re-simulated) | 1842 | 93 | -0.102 | -0.107 | -0.112 | n/a (total <= 0) | -5.83 |
| fade lead: minus raw carry h=60 minus LR8-strict, in bp/100 (no stop) | 1842 | 93 | -8.580 | -9.175 | -9.598 | n/a (total <= 0) | -5.03 |
