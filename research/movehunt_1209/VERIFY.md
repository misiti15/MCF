# Move Hunt swarm: adversarial verification (skeptic), 2026-12-10

*Educational only - not financial advice.* Source: **2-year screen** (E2 lab frames, `lab_trades`), recomputed from each agent's trade files. Scripts and outputs: `verify/recompute.py`, `verify/recost.py`, `verify/ssr.py`, `verify/recompute.json`, `verify/recost.json`. No commit, config, PR or worktree. Locked block: 0 rows in every finalist trade file. Duplicate symbol-days: 0. Entries before 09:50: 0.

## Swarm-wide findings (apply to every setup)
1. **Costs are not LR8.** The harness (`mcf.research.gates.prod_r`) charges a flat 2c stop extra (`STOP_EXTRA = 0.02`). LR8 charges max(2c, 4 bps × price) on stops. Re-costed per trade with the pack's price and ATR, that is -0.002 to -0.017R per trade (median about -0.013 on t1s1 geometry). Every "LR8 costs" label in the 5 reports is overstated. Corrected numbers are below as "LR8".
2. **Fast-move stop stress:** an extra 0.10R on every stop fill (earnings and gap names). No positive FIT+VAL result survives this stress except OD-D-short-earn (+0.002) and SX4-V2.5 (+0.038, not a pre-registered finalist).
3. **Pooled vs day-weighted.** Several "positive" results are positive only when pooled. Their per-session mean is negative: S4L (-0.029 FIT+VAL), SX3-A (-0.062), OD-B short (VAL -0.037), LD2 (-0.135), LD4 (-0.051), SX4-V2.5 (VAL -0.014). The R comes from a few multi-trade days.
4. **Short-sale restriction (SSR, Rule 201) is not modelled anywhere.** There is no SSR handling in the harness or in the live code. Proxy used here: the 09:50 low is 10% or more below the prior close, or the prior day closed down 10% or more. Under SSR, a bar-close marketable short is not executable.
   - Share of trades flagged: OD-D-short-earn 51%, S4S 71%, S1S 42%.
   - The edge sits in the SSR leg: OD-D-short-earn is +0.109 with SSR vs +0.008 without (FIT+VAL, LR8).
5. **Borrow:** the ETB flag is today's, not point-in-time (median etb_rate 1.0 on all shorts). It is optimistic for earnings-day gap-down names.
6. **Config count:** 314 scored configs across the swarm (40 + 96 + 60 + 70 + 48), plus controls. The try-count t bar is sqrt(2 ln 314) = 3.39. The best day-clustered t of any finalist on FIT+VAL is 1.45 (OD-D-short-earn).
7. **Earnings blackout:** `earnings_blackout_days: 4` in config/default.yaml on the code branch. Every EARN setup and OD-D-earn needs that rule changed (C3-EARN is approved but not built), so they cannot run as-is. Live overlap is therefore 0. The non-earnings shorts sit beside live CWT09 gap-down shorts and GEN "Gaplem2-FromOpenlem2-SPYdn" shorts (same concept: same-side gap-down breakdowns).
8. **Random baselines:** the agents' warnings are confirmed. The same-symbol-day RANDOM is hindsight-biased for late triggers, so the post-trigger and population controls are the fair benchmarks.

## Per setup (FIT+VAL = combined; avg / avg w/o best day / per-day mean / day t; LR8 = re-costed)
| setup | agent verdict | FIT LR8 | VAL LR8 | FIT+VAL LR8 (w/o best, day-mean) | LIVE_OOS | skeptic verdict | decisive reason |
|---|---|---|---|---|---|---|---|
| EARN S1-long | DEB | -0.011 | -0.141 | -0.099 (-0.107, -0.068) | +0.202 n41, 93% one day | REFUTED | VAL clearly negative (pooled t -2.56) |
| EARN S1-short | MET T1 | +0.033 | -0.032 | -0.010 (-0.021, -0.027) | -0.064 n16 | REFUTED | below 0 after LR8; 42% SSR; LIVE negative |
| EARN S2-long | DEB | +0.131 | -0.105 | -0.039 | -0.213 n10 | REFUTED | FIT only; VAL and LIVE negative |
| EARN S2-short | DEB | -0.009 | -0.102 | -0.074 | n5 | REFUTED | negative everywhere |
| EARN S3-long | MET T1 | +0.058 | -0.040 | -0.010 (-0.023, -0.020) | +0.127 n35, 79% one day | REFUTED | VAL negative; combined below 0 after LR8 |
| EARN S3-short | DEB | -0.020 | -0.142 | -0.102 | +0.095 | REFUTED | VAL pooled t -3.91 |
| EARN S4-long | MET T1 | +0.046 | +0.016 | +0.025 (+0.011, **-0.038**) | +0.067 n15, 89% one day | REFUTED | day-weighted negative; stress -0.018; shrunk -0.011; blackout; 75-78% best-day share in FIT and VAL |
| EARN S4-short | MET T1 | +0.071 | -0.051 | -0.010 | +0.216 n28 | REFUTED | VAL negative; 71% of trades under SSR (prior-day drop) |
| OD-B short | DEB | -0.033 | +0.005 | -0.004 (day-mean -0.081, day t -2.30) | -0.117 | REFUTED | FIT day t -2.41; VAL carried by one day; LIVE negative |
| OD-C long | DEB | -0.009 | -0.096 | -0.075 | +0.033 | REFUTED | VAL pooled t -2.37 |
| **OD-D short earn** | DEB / near-miss | **0.000** | +0.092 | +0.059 (+0.041, +0.062; day t 1.45) | +0.636 n18 (11-05 = 10 trades) | **REFUTED (best lead)** | non-SSR leg +0.008 (w/o best -0.004, t 0.31); edge only in SSR names where bar-close shorts are not fillable; stress +0.002; FIT below same-day random (+0.087); blackout conflict |
| SX1 short | DEB | +0.089 | -0.092 | -0.041 | -0.132 | REFUTED | FIT only |
| SX2 short | MET T1 | -0.026 | -0.031 | -0.030 | -0.265 | REFUTED | negative in all 3 windows; no selection (forward lift 0.9-1.4x) |
| SX3-B long | DEB | +0.043 | -0.087 | -0.052 | +0.101 (191% one day) | REFUTED | VAL negative |
| SX3-A long (runner-up) | MET T1 | +0.043 | +0.048 | +0.046 (+0.035, **-0.065**) | +0.236 (day-mean -0.011) | REFUTED | per-session mean negative in FIT, VAL and LIVE; R = stacked same-underlying inverse funds on 4+ fund days (one bet counted 4x); the day split is post-hoc |
| SX4-V1.5 short | DEB | +0.008 | -0.064 | -0.045 | +0.112 (217% one day) | REFUTED | VAL negative |
| SX4-V2.5 short (non-finalist) | MET T1 | +0.126 | +0.057 | +0.079 (+0.066, +0.022) | +0.034 n9 | REFUTED (lead) | picked after VAL was seen, against the pre-registered FIT n >= 100 rule; VAL day-mean -0.014, day t -0.15; 0.5 trades per session; shrunk VAL -0.018 |
| LD2 short | DEB (letter) | +0.559 | -0.195 | +0.027 (-0.022, -0.141) | -0.150 | REFUTED | VAL day t -4.56; FIT carried by Apr-2025 crash days |
| LD3 long | DEB (letter) | +0.956 | -0.081 | +0.774 (-0.313) | n2 | REFUTED | 490 of 537 FIT trades on 2025-04-09 |
| LD4 short | DEB (letter) | +0.246 | -0.081 | +0.030 (-0.017, -0.053) | -0.234 | REFUTED | VAL and LIVE negative; FIT 54% one day |
| SE-2 DIST2 short | DEB | -0.102 | -0.032 | -0.051 | +0.280 n66 | REFUTED | FIT and VAL below 0 after LR8; precision only 1.8-2.1x |
| SE-4 VOLSHOCK short | DEB | +0.021 | -0.118 | -0.066 | +0.095 | REFUTED | VAL day t -2.08; capped baskets on few days |

Already REALLY BAD per the agents and not re-litigated: OD-A long and short, OD-B long, OD-C short, OD-D long tradgap, LD1, SE-1, SE-3.

## Survivors: none.

**Leads worth a NEW pre-registration (not admissions):**
1. **OD-D earnings gap-down opening-range-break short.** All 3 geometries are positive on VAL (t1s1 +0.205, t05s1 +0.088, t1s05 +0.105). The trigger beats the 09:55 population entry by about 0.13R in both FIT and VAL (population FIT -0.114, VAL -0.030).
   - Test it on the 1-minute bench engine with SSR-aware fills (passive at the offer once SSR is active), the LR8 stop cost, point-in-time borrow, and the 4-day blackout lift as an owner decision.
   - Exclude or separately score names under SSR.
2. **SX4 lone-mover short, V2.5:** forward-only tracking.

Educational only - not financial advice.
