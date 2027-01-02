Educational only — not financial advice

# GW12 stopscale — do wider stops (same $ risk) lower cost per R enough to help? (BDI green-week wave, 2027-01-02) — verdict: **FAIL**

**Short answer.** On the arena's own December entries, a 1.25x or 1.5x stop (target and trail scaled the same, size cut
so $ risk stays the same) cuts LR8 cost per lot from 0.031R to 0.023R / 0.018R as expected, and average net R rises by
+0.007R / +0.009R per lot. But nearly all of that is the position getting **smaller**, not the trade getting better:
a losing book loses less when it holds fewer shares. The part that comes from the trade itself is +0.003R / +0.002R
(day t 0.56 / 0.04). Setups that were making money got worse (20 of 29 at each multiplier), no pooled number reaches day t 2,
and simulated green days go 12 → 11 of 21. This confirms B17 on our own setups. Nothing to propose.

Source: **Live entries, exits re-walked on 1-minute SIP bars** (Workbench 1216 walk, copied as walk_ss.py with a
per-lot flatten minute); journal run 1, Testing A–H + Setup Generator, 2026-12-02..12-31, 21 sessions, 8,040 lots,
71 setups with ≥ 30 lots. R after LR8 costs (`mcf.costs.lot_costs` on shares / m). Baseline = the m = 1.0 re-walk
(paired). Parity vs Live: exit kind 97.7%, avg gross 0.026R optimistic (exit half-spread; A1 charges it). Rule changes
inside the window: 12-02 ARENA (1R = 0.125%, one rulebook), 12-03 halt scale, GEN seats 12-20..12-29. Locked block
never read. **Configs: 3 multipliers (2 scored) + 1 parity choice; all reported.**

## 1. Pooled (pre-registered numbers; A1 exit-spread sensitivity in brackets)
| | m = 1.0 | m = 1.25 | m = 1.5 |
|---|---|---|---|
| Avg net R per lot | −0.020 [−0.053] | −0.013 [−0.040] | −0.011 [−0.034] |
| … w/o best day | −0.033 [−0.066] | −0.026 [−0.053] | −0.024 [−0.047] |
| Day t | −0.82 [−1.80] | −0.70 [−1.67] | −0.72 [−1.66] |
| Avg w/o top 2 days | −0.043 | −0.034 | −0.031 |
| Paired Δ vs 1.0 (day t) | — | +0.007 (1.11) [+0.013 (1.92)] | +0.009 (0.89) [+0.018 (1.77)] |
| "Just smaller" share: Δ expected from shares / m alone | — | +0.004 [+0.011] | +0.007 [+0.018] |
| Trade-change effect R_m − R_1/m (day t) | — | +0.003 (0.56) [+0.002 (0.33)] | +0.002 (0.04) [+0.001 (−0.21)] |
| LR8 cost per lot / gross per lot | 0.031 / +0.011 | 0.023 / +0.010 | 0.018 / +0.007 |
| Stop / target exit share | 26% / 18% | 18% / 15% | 13% / 13% |
| Best-day share | n/a (totals negative) | n/a | n/a |

- Cost in R falls about as 1/m (0.031 → 0.023 → 0.018), but gross R falls with it (the wider stop turns stop-outs into
  15:55 flattens that drift, and targets get hit less), so gross per lot ends at +0.011 → +0.010 → +0.007.
- Halves: Δ is positive in both (12-02..12-15 +0.004 / +0.006; 12-16..12-31 +0.010 / +0.012), day t ≤ 1.0 in each.

## 2. Per setup (remedy rule; per_setup.csv: base avg, w/o best day, day t, w/o top 2, best-day share, Δ at each m)
| m | improve | worsen | median gain / loss | worst | worse than −0.05R | Δ w/o best day > 0 | day t up |
|---|---|---|---|---|---|---|---|
| 1.25 | 42 of 71 | 29 | +0.030 / −0.027 | −0.092 | 6 | 50 | 37 |
| 1.5 | 44 of 71 | 27 | +0.039 / −0.051 | −0.153 | 15 | 51 | 37 |

- **Who improves is mostly who was losing** (Δ ≈ their loss × (1 − 1/m)); **29 setups net-positive at m = 1.0:** pooled
  Δ −0.020R (1.25) / −0.039R (1.5), 9 of 29 improve. Expected from shrinking alone: −0.026 / −0.044 — so on winners the
  wider stop does slightly better than pure shrinking (+0.016R trade effect) but still loses R. 4-6 setups change sign
  each way.
- Trade-change effect per setup is centred on zero (median +0.001R, spread ±0.06R at 30-200 lots = noise). The largest
  positive ones are gap-down short fades (RW5-…-RQa +0.19, RW3-…-RQa +0.14 at 1.5) and MF3-open-flowsell +0.18; the
  largest negative GEN-261125-05 (−0.09), NM-AR-AM-gapdown-capitulation-long (−0.16). These are 30-200-lot records, and
  exits on gap-down short fades are a STOP2 guardrail item — noted, not proposed. (Prior line: KNOWLEDGE "wider short
  stops beat tight ones, 40 of 64 setups" = PROT-10 — this study adds no same-risk evidence for it.)

## 3. Daily R and green days (SIMULATED: −2R per-setup daily latch on closed net R re-applied per account)
| | total R | green days / 21 | median day | worst day |
|---|---|---|---|---|
| m = 1.0 | −140.9 [−401.5] | 12 [7] | +4.4 [−7.6] | −161.3 [−176.5] |
| m = 1.25 | −77.6 [−292.6] | 11 [7] | +1.4 [−6.2] | −137.4 [−149.9] |
| m = 1.5 | −76.3 [−260.9] | 11 [9] | +1.9 [−5.8] | −115.7 [−126.2] |

Smaller totals and a smaller worst day are the position-size effect (the same as trading less size); green days do not
move in the pre-registered run. Live net for these 8,040 lots was −391.9R (bracketed column is the closer match).

## 4. Pass bar (PREREG) — both multipliers FAIL
| m | 1 Δ > 0, day t ≥ 2 | 2 ≥ 60% improve, none < −0.05 | 3 Δ w/o best day > 0 | 4 not just smaller | 5 both halves | verdict |
|---|---|---|---|---|---|---|
| 1.25 | no (t 1.11) | no (59%, 6 < −0.05) | yes | no (winners −0.020) | yes | FAIL |
| 1.5 | no (t 0.89) | no (62%, 15 < −0.05) | yes | no (winners −0.039) | yes | FAIL |
A1 sensitivity: same verdicts (t 1.92 / 1.77; winners −0.021 / −0.042).

## 5. Leg B — existing Workbench evidence (Session replay, lab frames; 2-year backtest), description only
- FIT screens (WB-TOP30-1204, its Graveyard round, WB-TOP25-1216): "R unit x1.25" on 64 parents: 38 better / 26 worse,
  median Δ +0.013R, mean +0.031R (FIT = short samples, most parents losing, so shrinkage again favours it). "x0.8": 27 / 37,
  median −0.027R — the mirror image.
- The 7 single-part x1.25 copies scored on CHECK + 2-year backtest (wb_top30_1204/RESULTS.md): 2-year avg R parent → copy
  +0.072 → +0.162, +0.042 → −0.063, −0.027 → −0.011, +0.302 → +0.261, −0.010 → −0.009, −0.001 → −0.003, −0.034 → −0.029:
  4 up, 3 down, median +0.001R; 2 passed the Workbench rule, both still losing after costs.
- **2-year backtest leg of this study: INFRA.** The lab frames (research/history2y/data) are not stored in any branch and a
  rebuild needs several GB (≈ 1-3 GB free tonight). Leg B's copy scores are the nearest 2-year evidence and agree: no
  systematic lift.

## What this means (optimistic read, honest numbers)
- GW4's friction is real, but widening the stop at the same $ risk does not convert it into edge: cost per lot falls
  ≈ 1/m and gross per lot falls about as fast. What remains is "trade smaller", which is a sizing question (sizing tilts
  are a rule-26 guardrail), not an exit improvement.
- Where friction per R could still matter: setups with a real edge that sits right at their cost — GW4 found none clearly.
  A stop-width part is already on the Workbench menu (x1.25 / x0.8), so any single setup can get it through the normal
  ODPREP tune when its own FIT sample picks it; no wave-wide change is indicated.
- **Proposals: none.** No owner decision. Nothing here touches config, exits or PROT items.

Green-day impact: none shown (12 → 11 of 21 simulated in the pre-registered run).

Files: PREREG.md, AMENDMENTS.md, load.py (GW4 loader keeping meta), walk_ss.py, rewalk.py, analyze.py, per_setup.csv,
per_setup_xs.csv, results.json, results_xs.json. Bars and lot tables were scratch and are deleted.
