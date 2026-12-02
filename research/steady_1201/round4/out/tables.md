| Config | Split | n | Trades/day | R/trade (LIVE) | t | Gross | Cost | R LR8+spr | Green days | Green weeks | Months + | Sharpe | Up / Down / Flat | Best-day share | R w/o best | Long share | R long / short | Random mean / p95 | Strict | SOLID |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R4A_hgb_all_10x5_P | CHECK | 2648 | 9.2 | -0.039 | -4.04 | -0.003 | 0.036 | -0.026 | 38% | 25% | 7% | -3.78 | -0.032 / -0.040 / -0.043 | n/a (total<0) | -0.041 | 50% | -0.036 / -0.041 | -0.051 / -0.041 | 6/7 missed | 5/5 missed |
| R4B_hgb_all_1030_P | CHECK | 2700 | 9.3 | -0.029 | -2.75 | 0.007 | 0.037 | -0.017 | 40% | 31% | 14% | -2.57 | -0.018 / -0.044 / -0.028 | n/a (total<0) | -0.032 | 50% | -0.034 / -0.025 | -0.052 / -0.042 | 6/7 missed | 5/5 missed |
| R4C_net_all_20x5_P | CHECK | 5254 | 18.2 | -0.045 | -6.98 | -0.017 | 0.028 | -0.037 | 34% | 25% | 14% | -6.52 | -0.030 / -0.047 / -0.055 | n/a (total<0) | -0.047 | 50% | -0.052 / -0.038 | -0.050 / -0.044 | 7/7 missed | 5/5 missed |
| R4D_ridge_cons_1130_P | CHECK | 2639 | 9.1 | -0.056 | -6.25 | -0.019 | 0.038 | -0.043 | 33% | 16% | 14% | -5.83 | -0.051 / -0.064 / -0.054 | n/a (total<0) | -0.058 | 50% | -0.063 / -0.049 | -0.050 / -0.042 | 7/7 missed | 5/5 missed |
| R4E_hgb_stock_10x5_M | CHECK | 2890 | 10.0 | -0.031 | -4.53 | 0.007 | 0.038 | -0.019 | 40% | 25% | 21% | -4.23 | -0.028 / -0.020 / -0.041 | n/a (total<0) | -0.033 | 50% | -0.038 / -0.025 | -0.041 / -0.033 | 6/7 missed | 5/5 missed |
| R4A_hgb_all_10x5_P | T2 | 3769 | 8.9 | -0.039 | -5.19 | -0.006 | 0.034 | -0.036 | 38% | 26% | 10% | -4.00 | -0.054 / -0.029 / -0.033 | n/a (total<0) | -0.041 | 50% | -0.033 / -0.046 | -0.050 / -0.041 | 6/7 missed | 5/5 missed |
| R4B_hgb_all_1030_P | T2 | 3854 | 9.1 | -0.040 | -4.79 | -0.007 | 0.034 | -0.037 | 41% | 33% | 5% | -3.69 | -0.049 / -0.040 / -0.032 | n/a (total<0) | -0.042 | 50% | -0.029 / -0.051 | -0.049 / -0.040 | 7/7 missed | 5/5 missed |
| R4C_net_all_20x5_P | T2 | 7515 | 17.7 | -0.044 | -9.26 | -0.016 | 0.029 | -0.042 | 27% | 17% | 0% | -7.14 | -0.051 / -0.035 / -0.045 | n/a (total<0) | -0.046 | 50% | -0.033 / -0.056 | -0.050 / -0.045 | 6/7 missed | 5/5 missed |
| R4D_ridge_cons_1130_P | T2 | 3781 | 8.9 | -0.033 | -4.96 | 0.002 | 0.034 | -0.029 | 39% | 25% | 0% | -3.83 | -0.040 / -0.035 / -0.024 | n/a (total<0) | -0.034 | 50% | -0.021 / -0.044 | -0.049 / -0.041 | 6/7 missed | 5/5 missed |
| R4E_hgb_stock_10x5_M | T2 | 4240 | 10.0 | -0.036 | -6.06 | 0.002 | 0.038 | -0.031 | 35% | 21% | 0% | -4.67 | -0.030 / -0.038 / -0.041 | n/a (total<0) | -0.037 | 50% | -0.031 / -0.041 | -0.041 / -0.034 | 7/7 missed | 5/5 missed |

### Per-criterion misses (X = missed)

| Config | Split | t>=2.5 (R>0) | green days>=60% | green weeks>=70% | months>=75% | up/down/flat>0 | best day<20% | beats random p95 | SOLID: R>0 | t>=2 | green days>=55% | green weeks>=60% | Sharpe>=1.5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R4A_hgb_all_10x5_P | CHECK | X | X | X | X | X | X | ok | X | X | X | X | X |
| R4B_hgb_all_1030_P | CHECK | X | X | X | X | X | X | ok | X | X | X | X | X |
| R4C_net_all_20x5_P | CHECK | X | X | X | X | X | X | X | X | X | X | X | X |
| R4D_ridge_cons_1130_P | CHECK | X | X | X | X | X | X | X | X | X | X | X | X |
| R4E_hgb_stock_10x5_M | CHECK | X | X | X | X | X | X | ok | X | X | X | X | X |
| R4A_hgb_all_10x5_P | T2 | X | X | X | X | X | X | ok | X | X | X | X | X |
| R4B_hgb_all_1030_P | T2 | X | X | X | X | X | X | X | X | X | X | X | X |
| R4C_net_all_20x5_P | T2 | X | X | X | X | X | X | ok | X | X | X | X | X |
| R4D_ridge_cons_1130_P | T2 | X | X | X | X | X | X | ok | X | X | X | X | X |
| R4E_hgb_stock_10x5_M | T2 | X | X | X | X | X | X | X | X | X | X | X | X |

Deflated-Sharpe note: with about 3,068,981 cumulative configurations, the expected maximum of N null t-stats is about 5.5; a registered config would need t well above that before trial count is ignored. Here the registered set is 5, chosen from 754 FIT cells this round; Bonferroni over 5 x 2 splits needs t >= 2.58.
