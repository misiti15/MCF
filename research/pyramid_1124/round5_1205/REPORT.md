# Pyramid Round 5 (overnight 2026-12-04/05) — PM report

Educational only — not financial advice. Research only: no config, ledger, account, order or assignment changes. Locked block 2024-11-01..2025-02-28 never read. Written by the main session from the PM's hand-back.

## Bottom line
- 76 pre-registered configs (PREREG c0a3f549f8: 24; ADD1 4914a360e3: 2; ADD2 89d6ff2963: 50). **0 TIER A, 0 usable TIER B. Nothing to deploy.**
- New clean window **T3 = 2021-01-04..2022-12-30** (503 sessions, 465 names, read-only Alpaca bars), never seen by any round, generator, swarm or Workbench run.
- Round-4 W2 lead is dead: T3 −0.265R (LIVE-L; LR8 −0.197), t −2.77, w/o best day −0.304. Pulled from Testing B before its first session (PR #303, SEATFILL-1204-FIX).
- **All 58 WB-TOP30 setups, as-is, on T2 + T3: 0 positive on both.** Positive: 5/58 on T2, 8/58 on T3 (LR8: 14 / 17). Average R per trade after LIVE-L: T2 −0.133, T3 −0.091. Best pooled GEN-261026-02 +0.017 (t 0.18).
- Gross edge out of sample ≈ +0.00..+0.04R in every price bucket and stop-width group (in-sample 2-year: +0.09..+0.19R). It is a selection effect, not a cost problem.
- Long-side direction source still missing: 0/6 cross-asset signals, 0/2 washout-day gates.

## Engine and windows
WB-TOP30-1204 pipeline unchanged (own live module + settings, 1-min exits, testing-account rules; reproduces consultant 2-year LR8 exactly). LIVE-L costs decide.

| Window | Dates | Sessions | Status |
|---|---|---|---|
| T3 | 2021-01..2022-12 | 503 | clean, new |
| T2 | 2023-01..2024-09-13 | 427 | clean |
| FIT | 2024-10 + 2025-03..09 | 170 | generator-mined |
| CHECK | 2025-10..2026-10-08 | 256 | generator-mined |

## Lanes
| Lane | Configs | Result |
|---|---|---|
| T: as-is T2 test of 5 best 2-year setups | 5 | 0/5 hold — GEN-261023-06 −0.463; GEN-261023-02 +0.038 (−0.035 w/o best day, best day 188%); GEN-261019-02 −0.160 (t −2.32); NM-ETF-late-dip-di-long −0.103; NM-RWN5-WB3 −0.128 (18 trades) |
| 1: BearDiv on 1-min exits; W2-R regime filter | 1 new + 5 re-checks | verdicts unchanged; T3: B1 −0.300, B3 −0.240, W1 −0.232, W2 −0.265; W2-R T3 −0.285 |
| 2: cost wall — 12 parents, 2× stop, no target, hold to 15:55 | 12 | NM-RWN4 restructured T2 +0.153 but 2-year −0.239, T3 −0.142 → FAIL; other 11 FAIL. Cost/R −35%, gross R −50% (front-loaded edges) |
| 3: cross-asset 09:50 → SPY 10:15–15:55 | 6 | 0 pass |
| 4: WASH1 washout gate | 2 | 0 pass (pooled t 1.50 / 1.34) |
| 6: all 58 WB-TOP30 parents on T2 + T3 | 50 new | 0 pass on both; worst families RW7, RW3, RW5, L3, CWT14 (≈ −0.10..−0.16, T3 day t −3..−6) |

Lineage ~536 configs; global trial count ~3,135,376. No new config reached t 1.8 (lineage bar ≈ 4.3).

## Honest read
Two clean windows (~930 sessions, bull, bear and mixed) agree: nothing in the current top-30 roster or generator/Workbench output has a positive after-cost edge on data it wasn't selected on. Positive side: a fast, exact bench over T3, T2 and 2024-26 (~1,400 sessions) can now judge any new idea overnight before it takes a seat.

## Next steps (backlog)
1. Path to live step 4: require positive LIVE-L on both T2 and T3.
2. Generator/Workbench: mine one window (e.g. T3), check on T2, then 2024-26; a 2-year-only bench is in-sample.
3. Find gross edge (≥ 0.15R on both clean windows, census by mechanism family) before any exit/cost engineering.
4. T2/T3 rebuild scripts kept (~25 min, ~4 GB peak).

Outputs: out/round5_cards.json, laneT_cards.json, lane1_cards.json, lane3_crossasset.json, lane4_wash1.json, lane6_roster.json, cardx_t2.json, costwall_bucket_diag.txt. Consultant review: research/consultant_p4_1204/RESULTS.md (Addendum, Addendum 2).
