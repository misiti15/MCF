Educational only — not financial advice
# A10 T2: lost good specs, Track B description, random specs as a whole (Explorer-A, 2026-12-25)
Every number is **2-year screen** engine, R after LR8 costs unless "gross", on 49 clean forward days 2026-10-08..12-23 (H1 27 days, H2 22). No Live number. No p-values. "Excess" = minus the average stock at the same date, minute, side and exit.
"Spec avg" counts each spec once; "trade avg" counts each trade once. Day t is on daily average R, so its sign can differ from the trade avg. Live rule changes in the window (ARENA 12-02, Epochs) do not touch screen numbers.
**(a) Lost good specs: none shown.** 522 dropped random specs looked good in H1. Luck alone gives 844 on average (median 691, 95% range 109-2,371). In H2 they made -0.153R a trade: "looked good, did not last".
Good on H1 = raw R > 0, w/o best day > 0, day t >= 1.5, at least 8 trades on 3 days. 65,995 distinct random specs, 53,869 meet the floor. Stages are recomputed as of 10-07.
| Stage where it died | Specs / meet floor | Good on H1 | By luck: mean (95% range) | H2 raw, good: spec avg | H2 raw gap to same stage and cell | H2 excess, good: spec avg / gap |
|---|---|---|---|---|---|---|
| Not rankable | 22,582 / 12,300 | 28 | 77 (1-440) | under 30: counts only | | |
| Too rare (< 1 a day) | 4,677 / 2,937 | 125 | 95 (25-165) | -0.160 | -0.029 | -0.030 / -0.036 |
| Too busy (> 40) | 10,286 / 10,286 | 45 | 119 (4-513) | -0.209 | -0.088 | -0.003 / -0.006 |
| Train fails | 2,019 / 2,005 | 32 | 74 (7-232) | -0.163 | +0.055 (14 specs) | +0.003 / +0.026 |
| Valid fails | 2,233 / 2,213 | 44 | 45 (7-109) | -0.134 | -0.107 | +0.007 / -0.004 |
| Both fail | 23,914 / 23,851 | 248 | 434 (54-1,100) | -0.137 | +0.001 | +0.015 / +0.017 |
| **All dropped** | 65,711 / 53,592 | **522** | 844 (109-2,371) | **-0.153** | -0.022 | +0.004 / +0.003 |
| Tier 1 (kept) | 284 / 277 | 6 | 8 (1-22) | under 30: counts only | | |
- H2 record of the dropped good ones (474 with enough H2 trades): trade avg -0.190, w/o best day -0.219, w/o top 2 -0.222, best-day share n/a (total negative), day t -2.51; gross -0.094. Only 23% were above 0. The same specs made +0.166 in H1.
- Every stage count is inside its luck range under all four versions of the luck level. The ranges are wide because one market move lifts thousands of specs at once: this cannot rule out a few real ones.
- One corner was positive in H2: the 32 dropped good short specs with no target, +0.14R against +0.02R for the rest. It is small, was not a planned test, and all open-exit shorts gained in H2 (+0.037 trade avg) after losing in H1 (-0.155). Gaps in the table use cells with >= 10 specs on both sides (426 of 474).

**(b) Track B, logged tier-1 specs, each run scored only after its own screen ended** (49 / 29 / 12 days for 9 / 3 / 10 runs; 7 lab seeds dropped). Description only.
| Group (all runs that have both) | Specs (15+ trades, 5+ days) | Raw: trade avg | w/o best / top 2 | Best-day share | Day t | Gross | Excess: trade avg, day t | Raw / excess spec avg |
|---|---|---|---|---|---|---|---|---|
| G2 picked (20 runs) | 124 (94) | -0.141 | -0.164 / -0.174 | n/a | -5.25 | -0.033 | +0.005, -0.10 | -0.125 / +0.025 |
| G2 skipped for overlap | 67 (45) | -0.019 | -0.114 / -0.140 | n/a | -2.53 | +0.077 | +0.096, 1.74 | -0.040 / +0.064 |
| G3 picked (12 runs) | 65 (41) | -0.160 | -0.179 / -0.211 | n/a | -3.74 | -0.048 | +0.010, -1.17 | -0.113 / +0.056 |
| G3 never examined | 86 (54) | -0.122 | -0.159 / -0.172 | n/a | -1.94 | -0.008 | +0.033, 0.94 | -0.072 / +0.046 |
- **No group made money after costs.** The skipped ones lost less, much of it from one day (11-25: raw -0.019 becomes -0.114 without it). In the 9 October runs the 15 skipped made +0.064 raw, but 216% of that total is 11-25; -0.096 without it, day t -1.91.
- Same-cell gaps, picked minus other: G2 raw -0.081, excess -0.029 (long cells only); G3 raw +0.104, excess +0.032 (one cell, 19 picks).
- Caveats. Pooled rows mix runs scored on different days. Overlap partners were live setups, kept partly for their Live results; the grammar was fixed on 10-19, after 8 forward sessions. A skipped spec trades > 60% the same as a kept one, so likeness is built in. 29 of 67 skips came from index setups that buy one ETF, checked on two sample months, so at most about 43 symbol-days each. The exact count, and the "thin match" tag (< 30), was not computed. Those 29: raw -0.027, w/o best day -0.111, w/o top 2 -0.167, share n/a, day t -2.21. Never examined = the batch was full (longs are picked first); they did not pass or fail the overlap rule.

**(c) Do random specs make money? Not after costs.** All 65,995 (215 million overlapping trades): **-0.108R net, +0.008R gross, cost 0.116R.** No day of the 49 was positive net. Excess gross +0.0001: no better than the average stock. Net best-day share is n/a (losses). All 12 side x exit types lose net. Rankable only (43,413): -0.107 net, +0.009 gross. Files: run.py, results.json (per stage, cell, run group, exit type).
| Side, exit | Net | w/o best / top 2 | Day t | Gross | w/o best / top 2 | Best-day share | Day t | Net H1 / H2 |
|---|---|---|---|---|---|---|---|---|
| All | -0.108 | -0.111 / -0.115 | -24.55 | +0.008 | +0.005 / +0.002 | 39% | 1.10 | -0.120 / -0.098 |
| Long, target | -0.137 | -0.150 / -0.157 | -5.54 | -0.036 | -0.048 / -0.054 | n/a | -1.34 | -0.106 / -0.165 |
| Long, no target | -0.167 | -0.206 / -0.222 | -3.47 | -0.039 | -0.078 / -0.095 | n/a | -0.73 | -0.112 / -0.215 |
| Short, target | -0.076 | -0.090 / -0.099 | -3.59 | +0.037 | +0.024 / +0.015 | 38% | 1.25 | -0.119 / -0.038 |
| Short, no target | -0.054 | -0.095 / -0.114 | -1.66 | +0.088 | +0.048 / +0.028 | 47% | 1.15 | -0.155 / +0.037 |
