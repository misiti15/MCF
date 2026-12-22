Educational only — not financial advice

# GEN-POOL-1222 — research-only Setup Generator pool (2-year screen)

**Pool: 200 tier-1 candidates** from **66,000 configurations scored** in 22 batches of 3,000 random specs (seeds 2026122201..2026122222). Nothing seated, nothing enabled; no config / assignments / ledger / registry writes.

Source: **2-year screen** (generator quick screen: first qualifying 5-min bar per symbol-day, production-cost R after costs, day-clustered t), panel 31,054,757 rows / 478 sessions 2024-10-01..2026-12-21; train ≤ 2025-12, valid 2026-01..2026-12-21; locked block 2024-11..2025-02 never read. Not live, not a tested edge; weight 0 toward any On Deck / Primary minimum (SRCV1).

## Counts

- Side: **111 short / 89 long**
- Up days (SPY 09:50→close > +0.3%), 2-year-screen avg R with ≥ 30 up-day trades: positive 90 (shorts 6 / longs 84), negative 93 (shorts 91 / longs 2), thin < 30 trades 17
- Trades concentrated on down days (≥ 60% of screen trades on SPY-down days): 55
- **Down-day-only** (positive on down days; up and flat days negative or thin): **84** (83 short / 1 long)
- Positive on all three day types: 10
- Mechanism quality: coherent 145 / weak 55 (weak = layers point opposite ways; kept but flagged)
- One-big-day check (screen): best-day share ≥ 50% in 179; avg R w/o best day ≤ 0 in 111; avg R w/o top 2 days ≤ 0 in 168
- Max overlap with existing setups / GEN / other pool picks: median 0.42, max 0.60 (rule: > 0.60 skipped)

### Mechanism classes

| class | n | short | long | median all avg R |
|---|---:|---:|---:|---:|
| continuation | 37 | 22 | 15 | +0.056 |
| drift with the day | 20 | 14 | 6 | +0.048 |
| fade of an extended day | 11 | 5 | 6 | +0.065 |
| pullback in trend | 34 | 21 | 13 | +0.062 |
| snap-back / mean reversion | 56 | 32 | 24 | +0.049 |
| turn / reversal | 24 | 8 | 16 | +0.083 |
| volatility/flow event | 18 | 9 | 9 | +0.035 |

### Windows / exits

| window | n |   | exit | n |
|---|---:|---|---|---:|
| LATE | 33 | | hold | 74 |
| AM | 33 | | t1s1 | 52 |
| MID | 33 | | holdtr | 31 |
| LUNCH | 32 | | t05s1 | 27 |
| LAM | 25 | | t1s05 | 11 |
| PM | 24 | | t05s05 | 5 |
| OPEN | 20 | |  |  |

### Day-type split (pool medians, avg R per trade after costs)

| side | n | up | flat | down | valid-up | valid-down |
|---|---:|---:|---:|---:|---:|---:|
| long | 89 | +0.247 | -0.110 | -0.360 | +0.177 | -0.321 |
| short | 111 | -0.301 | -0.141 | +0.261 | -0.215 | +0.232 |

## Batches

| batch | seed | scored | rankable | tier 1 | new-family tier 1 | overlap-skipped | picked | pool |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2026122201 | 3000 | 1966 | 10 | 10 | 5 | 5 | 5 |
| 2 | 2026122202 | 3000 | 1937 | 16 | 16 | 7 | 9 | 14 |
| 3 | 2026122203 | 3000 | 2013 | 15 | 15 | 5 | 10 | 24 |
| 4 | 2026122204 | 3000 | 1911 | 12 | 12 | 2 | 10 | 34 |
| 5 | 2026122205 | 3000 | 1898 | 14 | 14 | 2 | 12 | 46 |
| 6 | 2026122206 | 3000 | 1992 | 13 | 13 | 3 | 10 | 56 |
| 7 | 2026122207 | 3000 | 1990 | 13 | 13 | 6 | 7 | 63 |
| 8 | 2026122208 | 3000 | 1953 | 20 | 20 | 3 | 17 | 80 |
| 9 | 2026122209 | 3000 | 2013 | 16 | 16 | 1 | 15 | 95 |
| 10 | 2026122210 | 3000 | 1971 | 17 | 17 | 8 | 9 | 104 |
| 11 | 2026122211 | 3000 | 1979 | 16 | 16 | 6 | 10 | 114 |
| 12 | 2026122212 | 3000 | 1955 | 18 | 18 | 6 | 12 | 126 |
| 13 | 2026122213 | 3000 | 1979 | 14 | 14 | 4 | 10 | 136 |
| 14 | 2026122214 | 3000 | 1977 | 7 | 7 | 1 | 6 | 142 |
| 15 | 2026122215 | 3000 | 1951 | 14 | 14 | 6 | 8 | 150 |
| 16 | 2026122216 | 3000 | 1968 | 12 | 12 | 6 | 6 | 156 |
| 17 | 2026122217 | 3000 | 1966 | 16 | 16 | 7 | 9 | 165 |
| 18 | 2026122218 | 3000 | 1962 | 18 | 18 | 6 | 12 | 177 |
| 19 | 2026122219 | 3000 | 2007 | 13 | 13 | 10 | 3 | 180 |
| 20 | 2026122220 | 3000 | 1973 | 12 | 12 | 6 | 6 | 186 |
| 21 | 2026122221 | 3000 | 1983 | 15 | 15 | 4 | 11 | 197 |
| 22 | 2026122222 | 3000 | 1956 | 18 | 18 | 9 | 3 | 200 |

## Top 25 by generator score (all finalists are in pool.csv)

| id | side | window | exit | trades/day | train avg R (t) | valid avg R (t) | up / flat / down avg R | w/o best day | best-day share | mech | flag |
|---|---|---|---|---:|---|---|---|---:|---:|---|---|
| POOL1222-081 | long | OPEN | t1s1 | 1.1 | +0.203 (1.49) | +0.146 (1.28) | +0.234 / +0.061 / -0.190 | +0.117 | 0.39 | pullback in trend (coherent) |  |
| POOL1222-057 | long | PM | t05s1 | 2.6 | +0.141 (0.9) | +0.100 (2.09) | +0.170 / +0.081 / +0.134 | +0.014 | 0.92 | pullback in trend (coherent) |  |
| POOL1222-143 | long | LAM | t1s1 | 3.2 | +0.111 (0.82) | +0.121 (0.74) | +0.408 / +0.216 / +0.057 | +0.052 | 0.61 | turn / reversal (coherent) |  |
| POOL1222-198 | short | LAM | hold | 1.2 | +0.644 (1.39) | +0.225 (1.08) | +0.144 / -0.145 / +0.736 | +0.244 | 0.44 | snap-back / mean reversion (weak) | down-day-only |
| POOL1222-025 | long | AM | holdtr | 12.0 | +0.164 (0.58) | +0.043 (0.55) | +0.412 / +0.003 / +0.141 | -0.066 | 1.53 | turn / reversal (coherent) |  |
| POOL1222-144 | short | OPEN | t05s1 | 1.4 | +0.046 (1.02) | +0.079 (0.99) | +0.063 / -0.036 / +0.136 | +0.028 | 0.66 | snap-back / mean reversion (coherent) |  |
| POOL1222-105 | short | LATE | t1s1 | 1.4 | +0.181 (0.94) | +0.062 (1.13) | -0.459 / +0.015 / +0.175 | +0.011 | 0.92 | snap-back / mean reversion (coherent) | up thin |
| POOL1222-064 | short | PM | t05s1 | 16.0 | +0.038 (0.91) | +0.070 (1.32) | -0.655 / -0.183 / +0.134 | +0.042 | 0.27 | pullback in trend (coherent) | down-day-only |
| POOL1222-166 | short | LATE | t1s05 | 8.5 | +0.062 (0.41) | +0.021 (0.42) | +0.017 / +0.067 / +0.147 | -0.035 | 1.79 | volatility/flow event (weak) |  |
| POOL1222-001 | long | PM | t05s1 | 3.1 | +0.048 (0.9) | +0.067 (1.16) | +0.412 / +0.176 / +0.021 | +0.041 | 0.31 | snap-back / mean reversion (coherent) | up thin |
| POOL1222-065 | short | MID | hold | 1.8 | +0.819 (1.1) | +0.130 (0.86) | -0.004 / -0.500 / +0.967 | -0.041 | 1.05 | snap-back / mean reversion (coherent) | down-day-only |
| POOL1222-015 | long | PM | t05s1 | 6.2 | +0.052 (0.6) | +0.015 (0.35) | +0.067 / -0.084 / +0.182 | -0.026 | 1.52 | snap-back / mean reversion (weak) |  |
| POOL1222-199 | long | MID | hold | 1.9 | +0.710 (1.33) | +0.086 (0.83) | +1.002 / -0.036 / -0.523 | +0.107 | 0.71 | turn / reversal (coherent) |  |
| POOL1222-178 | long | LATE | t05s1 | 3.8 | +0.047 (0.88) | +0.018 (0.32) | +0.156 / +0.116 / -0.036 | +0.016 | 0.54 | snap-back / mean reversion (coherent) |  |
| POOL1222-167 | long | LATE | t1s1 | 5.9 | +0.054 (0.3) | +0.052 (0.77) | +0.192 / -0.073 / +0.100 | -0.053 | 1.79 | pullback in trend (coherent) | down-day-only |
| POOL1222-066 | long | LATE | t05s1 | 1.7 | +0.050 (0.9) | +0.050 (0.78) | +0.067 / +0.067 / -0.150 | +0.022 | 0.59 | drift with the day (weak) |  |
| POOL1222-096 | short | LATE | t1s05 | 1.6 | +0.061 (0.77) | +0.070 (1.72) | -0.114 / -0.013 / +0.185 | +0.048 | 0.30 | continuation (coherent) | down-day-only |
| POOL1222-151 | long | MID | t1s1 | 1.3 | +0.099 (0.75) | +0.080 (0.74) | +0.631 / +0.243 / -0.171 | +0.034 | 0.65 | snap-back / mean reversion (weak) |  |
| POOL1222-115 | long | AM | t1s1 | 1.7 | +0.109 (1.3) | +0.059 (0.74) | +0.215 / -0.143 / -0.643 | +0.060 | 0.28 | continuation (coherent) |  |
| POOL1222-106 | long | LAM | holdtr | 2.0 | +0.231 (1.36) | +0.092 (0.73) | +0.698 / -0.019 / -0.127 | +0.061 | 0.72 | snap-back / mean reversion (weak) |  |
| POOL1222-157 | long | LATE | t05s1 | 1.3 | +0.046 (0.59) | +0.012 (0.23) | +0.128 / -0.114 / +0.089 | +0.002 | 0.94 | fade of an extended day (weak) |  |
| POOL1222-181 | long | PM | hold | 3.0 | +0.044 (0.47) | +0.018 (0.22) | +0.005 / +0.028 / +0.207 | -0.002 | 1.06 | snap-back / mean reversion (coherent) |  |
| POOL1222-082 | short | LATE | holdtr | 18.9 | +0.020 (0.21) | +0.070 (1.32) | -0.156 / -0.130 / +0.119 | +0.010 | 0.79 | pullback in trend (coherent) | down-day-only |
| POOL1222-067 | short | LATE | t05s1 | 1.6 | +0.051 (0.71) | +0.138 (1.53) | – / -0.229 / +0.110 | +0.067 | 0.44 | pullback in trend (coherent) | down-day-only |
| POOL1222-168 | short | LUNCH | holdtr | 3.4 | +0.093 (0.69) | +0.145 (1.91) | -0.584 / -0.065 / +0.296 | +0.092 | 0.29 | snap-back / mean reversion (weak) | down-day-only |

## Honest reading

- Tier 1 is a low bar: train AND valid avg R > 0 after costs at 1-40 trades/day. With 66,000 configurations scored, some tier-1 picks are luck; the day-clustered t's and the valid-period numbers are the better guide, and the screen ignores live frictions (fills, slots, borrow, the −2R per-setup stop).
- Day-type split uses SPY 09:50 → close (up > +0.3%, down < −0.3%, else flat) over all open sessions; flat days are the most common (≈ 47%), so a setup that only works on down days earns on roughly 1 day in 4.
- Mechanisms are a rule-based reading of each spec's own conditions (code/mechanism.py), not proof of cause.
- Overlap was checked against the 60 enabled non-GEN lab setups (sample months 2025-06 / 2026-03), all GEN setups in config/account_gen.yaml (143) and earlier pool picks; 13 non-lab setups cannot be evaluated this way (same as the real batches).

