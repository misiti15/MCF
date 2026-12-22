Educational only — not financial advice

# GEN-POOL-1222 — research-only Setup Generator pool (2-year screen)

**Pool: 14 tier-1 candidates** from **6,000 configurations scored** in 2 batches of 3,000 random specs (seeds 2026122201..2026122202). Nothing seated, nothing enabled; no config / assignments / ledger / registry writes.

Source: **2-year screen** (generator quick screen: first qualifying 5-min bar per symbol-day, production-cost R after costs, day-clustered t), panel 31,054,757 rows / 478 sessions 2024-10-01..2026-12-21; train ≤ 2025-12, valid 2026-01..2026-12-21; locked block 2024-11..2025-02 never read. Not live, not a tested edge; weight 0 toward any On Deck / Primary minimum (SRCV1).

## Counts

- Side: **6 short / 8 long**
- Up days (SPY 09:50→close > +0.3%), 2-year-screen avg R with ≥ 30 up-day trades: positive 7 (shorts 1 / longs 6), negative 6 (shorts 5 / longs 1), thin < 30 trades 1
- Trades concentrated on down days (≥ 60% of screen trades on SPY-down days): 4
- **Down-day-only** (positive on down days; up and flat days negative or thin): **2** (2 short / 0 long)
- Positive on all three day types: 2
- Mechanism quality: coherent 10 / weak 4 (weak = layers point opposite ways; kept but flagged)
- One-big-day check (screen): best-day share ≥ 50% in 11; avg R w/o best day ≤ 0 in 7; avg R w/o top 2 days ≤ 0 in 10
- Max overlap with existing setups / GEN / other pool picks: median 0.41, max 0.60 (rule: > 0.60 skipped)

### Mechanism classes

| class | n | short | long | median all avg R |
|---|---:|---:|---:|---:|
| continuation | 2 | 0 | 2 | +0.077 |
| fade of an extended day | 1 | 1 | 0 | +0.086 |
| pullback in trend | 3 | 1 | 2 | +0.040 |
| snap-back / mean reversion | 4 | 2 | 2 | +0.072 |
| volatility/flow event | 4 | 2 | 2 | +0.027 |

### Windows / exits

| window | n |   | exit | n |
|---|---:|---|---|---:|
| PM | 5 | | t1s1 | 4 |
| LATE | 3 | | holdtr | 4 |
| AM | 3 | | t05s1 | 3 |
| MID | 1 | | hold | 2 |
| LUNCH | 1 | | t1s05 | 1 |
| OPEN | 1 | |  |  |

### Day-type split (pool medians, avg R per trade after costs)

| side | n | up | flat | down | valid-up | valid-down |
|---|---:|---:|---:|---:|---:|---:|
| long | 8 | +0.170 | -0.068 | -0.250 | +0.149 | -0.282 |
| short | 6 | -0.185 | +0.096 | +0.434 | -0.075 | +0.357 |

## Batches

| batch | seed | scored | rankable | tier 1 | new-family tier 1 | overlap-skipped | picked | pool |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2026122201 | 3000 | 1966 | 10 | 10 | 5 | 5 | 5 |
| 2 | 2026122202 | 3000 | 1937 | 16 | 16 | 7 | 9 | 14 |

## Top 25 by generator score (all finalists are in pool.csv)

| id | side | window | exit | trades/day | train avg R (t) | valid avg R (t) | up / flat / down avg R | w/o best day | best-day share | mech | flag |
|---|---|---|---|---:|---|---|---|---:|---:|---|---|
| POOL1222-001 | long | PM | t05s1 | 3.1 | +0.048 (0.9) | +0.067 (1.16) | +0.412 / +0.176 / +0.021 | +0.041 | 0.31 | snap-back / mean reversion (coherent) | up thin |
| POOL1222-002 | long | PM | t1s1 | 1.4 | +0.119 (1.57) | +0.065 (0.68) | +0.147 / -0.039 / +0.076 | +0.056 | 0.47 | pullback in trend (coherent) |  |
| POOL1222-006 | short | AM | holdtr | 1.7 | +0.007 (0.15) | +0.136 (2.33) | +0.073 / +0.175 / +0.445 | +0.069 | 0.51 | fade of an extended day (coherent) |  |
| POOL1222-003 | short | LATE | holdtr | 2.2 | +0.091 (0.38) | +0.159 (0.73) | -0.110 / +0.477 / +1.007 | +0.012 | 0.91 | snap-back / mean reversion (coherent) | up < 0 |
| POOL1222-008 | short | MID | t1s1 | 2.1 | +0.044 (0.35) | +0.037 (0.51) | -0.148 / +0.228 / +0.719 | +0.002 | 0.96 | pullback in trend (coherent) | up < 0 |
| POOL1222-007 | long | PM | t1s05 | 6.8 | +0.200 (1.73) | +0.040 (0.6) | +0.208 / -0.134 / -0.164 | +0.039 | 0.77 | continuation (coherent) |  |
| POOL1222-009 | long | PM | holdtr | 10.3 | +0.114 (0.33) | +0.056 (0.54) | +0.139 / -0.324 / -0.686 | -0.105 | 2.02 | snap-back / mean reversion (coherent) |  |
| POOL1222-004 | short | LATE | t05s1 | 20.7 | +0.093 (1.8) | +0.010 (0.26) | -0.222 / +0.017 / +0.067 | +0.033 | 0.32 | snap-back / mean reversion (coherent) | up < 0 |
| POOL1222-010 | long | AM | t1s1 | 5.0 | +0.025 (0.55) | +0.014 (0.21) | +0.180 / -0.097 / -0.336 | -0.006 | 1.32 | continuation (coherent) |  |
| POOL1222-011 | long | LUNCH | holdtr | 7.6 | +0.059 (0.43) | +0.016 (0.2) | +0.160 / -0.157 / -0.416 | -0.026 | 1.71 | volatility/flow event (weak) |  |
| POOL1222-012 | short | LATE | hold | 17.3 | +0.008 (0.09) | +0.039 (0.47) | -0.362 / -0.224 / +0.150 | -0.013 | 1.60 | volatility/flow event (weak) | down-day-only |
| POOL1222-013 | long | PM | t05s1 | 7.5 | +0.030 (0.26) | +0.001 (0.03) | -0.010 / +0.044 / +0.007 | -0.061 | 3.80 | pullback in trend (coherent) | up < 0 |
| POOL1222-005 | long | AM | hold | 3.0 | +0.665 (0.83) | +0.002 (0.02) | +2.427 / -0.036 / -0.381 | -0.067 | 1.26 | volatility/flow event (weak) |  |
| POOL1222-014 | short | OPEN | t1s1 | 2.1 | +0.032 (0.36) | +0.002 (0.01) | -0.417 / -0.157 / +0.422 | -0.063 | 4.55 | volatility/flow event (weak) | down-day-only |

## Honest reading

- Tier 1 is a low bar: train AND valid avg R > 0 after costs at 1-40 trades/day. With 6,000 configurations scored, some tier-1 picks are luck; the day-clustered t's and the valid-period numbers are the better guide, and the screen ignores live frictions (fills, slots, borrow, the −2R per-setup stop).
- Day-type split uses SPY 09:50 → close (up > +0.3%, down < −0.3%, else flat) over all open sessions; flat days are the most common (≈ 47%), so a setup that only works on down days earns on roughly 1 day in 4.
- Mechanisms are a rule-based reading of each spec's own conditions (code/mechanism.py), not proof of cause.
- Overlap was checked against the 60 enabled non-GEN lab setups (sample months 2025-06 / 2026-03), all GEN setups in config/account_gen.yaml (143) and earlier pool picks; 13 non-lab setups cannot be evaluated this way (same as the real batches).

