| Config | Split | n | Trades/day | Net R/trade | t | Gross | Cost | Green days | Green weeks | Months + | Up | Down | Flat | Best-day share | Avg w/o best | Random p95 | Bars missed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BA_HGB_q0.005 | CHECK | 3844 | 13.3 | -0.176 | -7.0 | -0.001 | 0.176 | 33% | 16% | 0% | -0.144 | -0.199 | -0.185 | n/a (total<0) | -0.181 | -0.204 | 6/7 |
| BA_HGB_q0.005 | T2 | 5336 | 12.6 | -0.190 | -8.5 | 0.021 | 0.210 | 34% | 20% | 10% | -0.136 | -0.234 | -0.203 | n/a (total<0) | -0.193 | -0.269 | 6/7 |
| BA_HGB_q0.001 | CHECK | 1928 | 6.7 | -0.182 | -4.9 | 0.003 | 0.184 | 39% | 27% | 14% | -0.196 | -0.163 | -0.186 | n/a (total<0) | -0.190 | -0.190 | 6/7 |
| BA_HGB_q0.001 | T2 | 2611 | 6.2 | -0.240 | -7.2 | -0.013 | 0.227 | 33% | 25% | 10% | -0.199 | -0.294 | -0.238 | n/a (total<0) | -0.249 | -0.298 | 6/7 |
| BA_LR_q0.005 | CHECK | 5495 | 19.0 | -0.129 | -6.2 | -0.016 | 0.114 | 35% | 21% | 7% | -0.099 | -0.196 | -0.106 | n/a (total<0) | -0.133 | -0.161 | 6/7 |
| BA_LR_q0.005 | T2 | 7701 | 18.2 | -0.118 | -7.8 | 0.015 | 0.134 | 31% | 21% | 5% | -0.084 | -0.197 | -0.097 | n/a (total<0) | -0.121 | -0.186 | 6/7 |
| BA_LR_q0.001 | CHECK | 2886 | 10.0 | -0.125 | -4.4 | -0.016 | 0.110 | 38% | 25% | 14% | -0.140 | -0.175 | -0.076 | n/a (total<0) | -0.133 | -0.160 | 6/7 |
| BA_LR_q0.001 | T2 | 3121 | 7.4 | -0.097 | -4.3 | 0.027 | 0.124 | 40% | 36% | 24% | -0.092 | -0.116 | -0.087 | n/a (total<0) | -0.103 | -0.170 | 6/7 |
| BB_HGB_q0.005 | CHECK | 3277 | 11.3 | -0.119 | -5.5 | -0.001 | 0.118 | 36% | 23% | 7% | -0.140 | -0.109 | -0.105 | n/a (total<0) | -0.123 | -0.112 | 7/7 |
| BB_HGB_q0.005 | T2 | 4534 | 10.7 | -0.151 | -8.8 | -0.017 | 0.134 | 36% | 17% | 5% | -0.110 | -0.231 | -0.116 | n/a (total<0) | -0.153 | -0.163 | 6/7 |
| BB_HGB_q0.001 | CHECK | 1719 | 5.9 | -0.117 | -4.1 | 0.006 | 0.122 | 36% | 29% | 14% | -0.116 | -0.143 | -0.066 | n/a (total<0) | -0.123 | -0.110 | 7/7 |
| BB_HGB_q0.001 | T2 | 2168 | 5.1 | -0.141 | -5.1 | -0.002 | 0.139 | 41% | 35% | 10% | -0.122 | -0.232 | -0.014 | n/a (total<0) | -0.148 | -0.153 | 6/7 |
| BB_LR_q0.005 | CHECK | 4501 | 15.6 | -0.117 | -5.9 | -0.036 | 0.081 | 37% | 25% | 7% | 0.005 | -0.269 | -0.096 | n/a (total<0) | -0.121 | -0.124 | 6/7 |
| BB_LR_q0.005 | T2 | 5978 | 14.1 | -0.065 | -4.4 | 0.021 | 0.087 | 42% | 34% | 10% | 0.027 | -0.212 | -0.048 | n/a (total<0) | -0.068 | -0.125 | 6/7 |
| BB_LR_q0.001 | CHECK | 2199 | 7.6 | -0.133 | -4.4 | -0.050 | 0.083 | 41% | 34% | 7% | 0.027 | -0.310 | -0.086 | n/a (total<0) | -0.138 | -0.124 | 7/7 |
| BB_LR_q0.001 | T2 | 2505 | 5.9 | -0.039 | -1.7 | 0.046 | 0.085 | 45% | 46% | 38% | 0.092 | -0.241 | -0.004 | n/a (total<0) | -0.043 | -0.108 | 6/7 |

NEAR-MISS ORDER (avg of CHECK and T2 net R/trade): ['BB_LR_q0.001', 'BB_LR_q0.005', 'BA_LR_q0.001', 'BA_LR_q0.005', 'BB_HGB_q0.001']

BB_LR_q0.001
CHECK {'R/trade': -0.133, 't short of 2.5': 6.923, 'green days short of 60%': 0.188, 'green weeks short of 70%': 0.356, 'months short of 75%': 0.679, 'worst day-type mean': -0.31, 'vs random p95': -0.009} missed: ['mean>0 & t>=2.5', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%', 'beats random']
T2 {'R/trade': -0.039, 't short of 2.5': 4.165, 'green days short of 60%': 0.145, 'green weeks short of 70%': 0.239, 'months short of 75%': 0.369, 'worst day-type mean': -0.241, 'vs random p95': 0.068} missed: ['mean>0 & t>=2.5', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%']

BB_LR_q0.005
CHECK {'R/trade': -0.117, 't short of 2.5': 8.432, 'green days short of 60%': 0.23, 'green weeks short of 70%': 0.454, 'months short of 75%': 0.679, 'worst day-type mean': -0.269, 'vs random p95': 0.007} missed: ['mean>0 & t>=2.5', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%']
T2 {'R/trade': -0.065, 't short of 2.5': 6.918, 'green days short of 60%': 0.185, 'green weeks short of 70%': 0.363, 'months short of 75%': 0.655, 'worst day-type mean': -0.212, 'vs random p95': 0.059} missed: ['mean>0 & t>=2.5', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%']

BA_LR_q0.001
CHECK {'R/trade': -0.125, 't short of 2.5': 6.868, 'green days short of 60%': 0.223, 'green weeks short of 70%': 0.454, 'months short of 75%': 0.607, 'worst day-type mean': -0.175, 'vs random p95': 0.035} missed: ['mean>0 & t>=2.5', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%']
T2 {'R/trade': -0.097, 't short of 2.5': 6.814, 'green days short of 60%': 0.202, 'green weeks short of 70%': 0.34, 'months short of 75%': 0.512, 'worst day-type mean': -0.116, 'vs random p95': 0.073} missed: ['mean>0 & t>=2.5', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%']

BA_LR_q0.005
CHECK {'R/trade': -0.129, 't short of 2.5': 8.711, 'green days short of 60%': 0.251, 'green weeks short of 70%': 0.487, 'months short of 75%': 0.679, 'worst day-type mean': -0.196, 'vs random p95': 0.031} missed: ['mean>0 & t>=2.5', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%']
T2 {'R/trade': -0.118, 't short of 2.5': 10.347, 'green days short of 60%': 0.291, 'green weeks short of 70%': 0.487, 'months short of 75%': 0.702, 'worst day-type mean': -0.197, 'vs random p95': 0.068} missed: ['mean>0 & t>=2.5', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%']

BB_HGB_q0.001
CHECK {'R/trade': -0.117, 't short of 2.5': 6.566, 'green days short of 60%': 0.238, 'green weeks short of 70%': 0.412, 'months short of 75%': 0.607, 'worst day-type mean': -0.143, 'vs random p95': -0.007} missed: ['mean>0 & t>=2.5', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%', 'beats random']
T2 {'R/trade': -0.141, 't short of 2.5': 7.641, 'green days short of 60%': 0.191, 'green weeks short of 70%': 0.347, 'months short of 75%': 0.655, 'worst day-type mean': -0.232, 'vs random p95': 0.012} missed: ['mean>0 & t>=2.5', 'green days>=60%', 'green weeks>=70%', 'months>=75%', 'up/down/flat>0', 'best day<20%']
