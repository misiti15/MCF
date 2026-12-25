Educational only — not financial advice

# A10 T3: does the 2-year screen price trades like Live does? (rule 23)
**PASS.** 96 seated GEN setups (62 long, 34 short) have >= 15 symbol-days traded in both sources. After removing the side average, their average R correlates **0.891 (95% range 0.819 to 0.958)**; needed >= 0.5, low end > 0, >= 20 setups.
It shows only that both price the *same trades* alike (same stock, same day, 98% within -1 to +6 minutes of the bar). It does not show that rejected specs would trade the same Live, nor that the screen can pick winners.
**Sources.** Screen = **2-year screen** engine on forward days; Live = **Live** run 1, all accounts incl. Graveyard, identical signals once (2 removed), 13 copies / other GEN setups excluded. Both LR8 after costs. 42 clean days, 2026-10-19 (first seat) to 12-23; flagged days dropped.

| Same 8,625 trades (130 setups) | Avg R | w/o best day | w/o top 2 days | Best-day share | Day t |
|---|---|---|---|---|---|
| Live | -0.1025 | -0.1199 | -0.1319 | n/a (negative) | -2.31 |
| 2-year screen | -0.0753 | -0.0963 | -0.1106 | n/a (negative) | -1.44 |

**Bias: Live is 0.027R per trade worse than the screen** (day-clustered t -3.52; median trade -0.012R; setup average -0.040R; Live lower in 71 of 96 setups). Capped-target setups -0.058R, open-exit setups -0.009R; longs -0.038R, shorts -0.008R. So screen R is too kind, mostly for capped exits.
**Trade by trade:** correlation 0.929 (0.928 side average removed, 0.928 inside setups); same sign 94.0%.

**How much of each list is in the other**

| | All | Before 12-02 | From 12-02 |
|---|---|---|---|
| Screen signals Live never took (from first seat) | 62.8% of 23,186 | 59.9% | 67.5% |
| Same, only days the setup was seated | 58.7% of 20,882 | 59.0% | 58.1% |
| Live trades the screen does not have | 30.9% of 12,490 | 30.1% | 32.6% |

- Of those 3,865 Live trades, 2,746 (71%) are stock-days outside the screen's panel. Of screen signals not traded from 12-02 on seated days (3,989), Live logged 3,226 (81%) and skipped them (spread, cost filter, not shortable, limits).
- Screen R of signals Live took: -0.0753 (w/o best day -0.0963, w/o top 2 -0.1106, day t -1.44); not taken, seated days: -0.0453 (-0.1304, -0.1414, -2.72).
- All screen signals v all Live trades, seated days, not matched (104 setups, >= 15 each side): correlation 0.675 (0.540 to 0.796). This is the fairer number for how T2 scores carry over.

**Rule change: ARENA rulebook from 12-02** (-2R per-setup stop, 0.125% size)

| | Trades / days | Live avg R (w/o best, top 2; day t) | Screen avg R (w/o best, top 2; day t) | Bias | Setup correlation |
|---|---|---|---|---|---|
| Before | 5,743 / 30 | -0.134 (-0.164, -0.185; -2.38) | -0.099 (-0.134, -0.158; -1.56) | -0.035 | 0.918 (0.855 to 0.975), 71 setups |
| From | 2,882 / 12 | -0.040 (-0.063, -0.085; -0.29) | -0.028 (-0.050, -0.074; 0.08) | -0.012 | 0.972 (0.949 to 0.986), 54 setups |

Best-day share n/a (negative totals). The 38 setups with >= 15 in both periods: 0.971 before, 0.964 after.

**Description only: did a pick's validation score at screen time say anything about Live? No link seen.** 110 picks with >= 15 Live trades (all days to 12-24): correlation **0.010 (-0.266 to +0.268)**; with >= 30 trades (95 picks) 0.057 (-0.306 to +0.342). Average +0.048R in validation (2-year screen) v -0.088R Live; 32 of 110 positive Live.
Live, better half on validation: -0.085 (w/o best -0.108, top 2 -0.124, day t -2.28); other half -0.094 (-0.105, -0.116, -2.63). Picks were chosen on this score, so its range is narrow, and the 95% range still allows a modest link.
**Check this Live trade:** MP short 2026-11-18, GEN-261023-06, +16.63R on a 1R target (screen +0.97R). Not explained here. Without it: correlation 0.919 (0.868 to 0.961), bias -0.029R; the verdict is unchanged.
Files: run.py, results.json, per_setup.csv (143 seated setups). Screen counts and R sums were checked against forward.npz for all 160 picks.
