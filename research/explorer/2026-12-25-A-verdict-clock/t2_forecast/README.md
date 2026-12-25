Educational only — not financial advice

# T2: can we forecast when a setup reaches 30 trades? Verdict: FAIL

Live trade counts, FORECAST methods. 94 setups under 30 trades on 12-11, next 9 sessions (12-14 to 12-24), if each stays seated.
Rules: ../PREREG.md + ../AMENDMENTS.md. k = 5 was picked on the two DEV windows (loss 3.57 / 3.74 / 4.20 for k 5 / 10 / 20),
written to k_frozen.json (same content in frozen.json), then the hold-out was scored. 7 configurations tried.

| Bar (F3, k = 5) | Needed | All 9 sessions | Without 12-24 |
|---|---|---|---|
| 1. 80% range covers | 70-90% | 91.5% (8 of 94 outside: 5 below, 3 above) - fail | 90.4% - fail |
| 2. Forecast trades / actual (means) | 0.8-1.2 | 1.71 (actual 700) - fail | 1.66 (actual 639) - fail |
| 3. Brier F3 vs F1; worst 95% upper limit of the gap | below 0 | 0.0873 vs 0.0878; +0.029 - fail | 0.0910 vs 0.0930; +0.022 - fail |

- Crossers: 19 actual (18 without 12-24). Expected by F3 27.0, F1 20.6, F2 20.8, F0b 9.8, F0 94.0.
- Brier: F3 0.0873, F1 0.0878, F2 0.1021, F0b 0.1058, F0 0.7969. F3 is lowest, but its lead over F1 is nil in practice.
- Setups at 15-29 trades (33, 15 crossed): F3 0.171, F1 0.180, F0b 0.180, F2 0.223, F0 0.545.
- Total trades, forecast / actual: F1 0.93, F2 0.92, F0b 0.57, F0 6.32. Sum of F3 medians: 0.91.
- Range: F3 itself expected 87.1% coverage; median width 19 trades. Forecast mean >= 3: 91.1% of 90 setups. Family pool 91.2% (68),
  "all setups" pool 92.3% (26). The top 5 setups made 35% of the trades.
- Without the five setups moved to the Graveyard on 12-21: still FAIL. One bar flips: with 12-24 also out, coverage is 89.9%, so
  bar 1 passes there. Bars 2 and 3 fail in every version.

| F3 chance of reaching 30 | Setups | Forecast | Did (Live) |
|---|---|---|---|
| 0-5% | 9 | 2% | 0 |
| 5-20% | 46 | 11% | 0 |
| 20-50% | 19 | 31% | 5 (26%) |
| 50-80% | 8 | 63% | 4 (50%) |
| 80-100% | 12 | 91% | 10 (83%) |

**What it means.** The order was useful (nobody under 20% crossed), the level was too hopeful: the pool of other setups includes very busy ones and
lifts every forecast. So F3 dates lean early here. The direction is not stable: in the first DEV window F3 forecast only 0.58 of actual trades, in
the second 1.85. A setup's own average (F1) did about as well; that is an observation after the fact, not a passed method.

**Limits.** One 9-session window; all setups share the same days, which the bootstrap does not cover. Only the 30-trade leg is tested. Knowing a
setup stays seated is look-ahead. Rules changed 12-02 (ARENA), 12-07, 12-09, 12-15 and 12-21; nothing was re-weighted.
The critic had seen the 12-24 leg counts, so not fully blind. The scoring step was re-run (chart fix only; identical results.json).
**Data checks.** Eligible 78 / 79 / 94 and 182 / 133 / 81 / 68 reproduce. Days match arena_reps.json; 8 setups differ by 1-6 trades (results.json).
No READY status changes if a symbol counts once per day. Files: forecast.py, chart.py (matplotlib is not installed), holdout.csv, ../charts/calibration.png.
