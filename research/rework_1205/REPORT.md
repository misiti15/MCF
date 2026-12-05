# REWORK-1205 — rule-18 rework round on information beyond bars: REPORT (Sat 2026-12-05)

Educational only — not financial advice. Research only: no config, ledger, assignment, account or order change.
Locked block 2024-11-01..2025-02-28 never requested or read (asserted in both runners; neither window touches it).
Pre-registrations: PREREG.md (26d3f8980c, ER1-ER6) and PREREG_ADD1.md (c1a1fd38de, SQZR2), each pushed before its scores.

## Bottom line
- **10 configs, 0 T3 finalists, 0 BENCH PASS.** No T2 look was spent (nothing reached it). Nothing to seat.
- **Earnings fade (ER, 6 configs; parent EVD1 / FAMC):** first test of the FAMC rule on windows it was not chosen on.
  The fade SIGN holds on clean 2021-22 data, the size does not pay the costs: AMC fade gross +0.045 ATR per trade,
  LIVE-L −0.021 (n 859, day t −0.63). The opposite bet (go with the gap, scout EARNAH1) is clearly wrong:
  LIVE-L −0.098, day t −4.34. So the tug-of-war mechanism is real but about 0.05 ATR, inside the cost wall.
- **SQZR2 crowded day-2 fade (4 configs; FINRA short volume already on research-data, so it did NOT need
  BORROW-FREE):** wrong sign. Heavily-shorted names after a >= 10% jump kept rising in 2021-22: the 20% crowding cell
  had 93 trades at LIVE-L −0.326 (gross −0.228, day t −3.04). The 10% cells are too thin (6-16 trades), also negative.
- Same lesson as the six weekend searches, now with two non-bar inputs: the edges we can measure are a few hundredths
  of an R gross, and LIVE-L takes ~0.05-0.10R a trade.

## Cards, T3 2021-01-04..2022-12-30 (503 sessions). LIVE-L decides; R = 1 ATR14 for ER, 0.25 daily ATR for SQZR2.
"LR8" column = FAMC's production cost for ER, r4lib LR8 for SQZR2. Green % and median day are information only (rule 26).

| config | n | tr/session | gross | LR8 | LIVE-L | w/o best day | w/o top 2 | day t | worst day | green % (info) | median day (info) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ER1 FAMC as frozen (AMC, fade, gap >= 1%) | 859 | 1.71 | +0.045 | −0.007 | −0.021 | −0.029 | −0.036 | −0.63 | −9.5 | 50% | −0.00 |
| ER2 BMO fade | 909 | 1.81 | +0.006 | −0.062 | −0.065 | −0.074 | −0.082 | −2.23 | −5.1 | 44% | −0.30 |
| ER3 AMC fade, gap >= 3% | 615 | 1.22 | +0.027 | −0.022 | −0.038 | −0.050 | −0.059 | −1.02 | −7.4 | 47% | −0.08 |
| ER4 AMC fade, gap held at 09:50 | 707 | 1.41 | +0.052 | −0.000 | −0.014 | −0.024 | −0.033 | −0.39 | −8.4 | 48% | −0.10 |
| ER5 continuation (with the gap, AMC+BMO) | 1768 | 3.52 | −0.029 | −0.089 | −0.098 | −0.105 | −0.109 | −4.34 | −12.2 | 40% | −0.39 |
| ER6 AMC fade, exit 11:29 | 859 | 1.71 | +0.030 | −0.021 | −0.033 | −0.038 | −0.044 | −1.63 | −4.0 | 46% | −0.08 |
| S2-J10-C10 | 16 | 0.03 | −0.364 | −0.391 | −0.449 | −0.539 | −0.642 | −1.78 | −3.1 | 25% | −1.08 |
| S2-J10-C20 | 93 | 0.19 | −0.228 | −0.258 | −0.326 | −0.367 | −0.396 | −3.04 | −5.7 | 31% | −1.08 |
| S2-J15-C10 | 6 | 0.01 | −0.667 | −0.698 | −0.751 | −1.083 | −1.086 | −4.96 | −1.1 | 0% | −1.08 |
| S2-J15-C20 | 29 | 0.06 | −0.103 | −0.132 | −0.201 | −0.241 | −0.284 | −1.10 | −2.2 | 46% | −1.07 |

Best-day share: not defined (every total is negative). Finalists: 0 (gate: n >= 50, LIVE-L > 0, w/o best day > 0, best day < 50%).

## Counts and bars
- Configs this round: 10 (ER 6 + SQZR2 4). Lineages: EVD1 family N = 869 (t* 3.68); SQZR N = 12 (t* 2.23).
- Engines: ER = the frozen FAMC trade function (famc_shadow.fade_trade, 1-minute walk) + r4lib.livel_cost; SQZR2 =
  round-4 r4lib.outcomes on the bench frame labels. No new simulator (ENG1-A). The −2R latch never binds in ER (every
  entry is at 09:51, nothing closes before the others open); SQZR2 has <= 1 trade on most days.
- Data: bench_cache T3 (465 names, read-only copies from the Pyramid R5/R6 runs), research-data earnings_yf.parquet
  (open block) and finra_shvol_2020-2022.parquet. The locked-block files were never downloaded.
- Caveats: earnings timing is Yahoo's report time (AMC/BMO), dates are actual report dates (they are normally announced
  weeks ahead, but this is not a point-in-time calendar); live trading blacks out earnings names +-4 days anyway.

## What would need the open owner picks (NOT built)
- **PREMKT:** pre-market relative volume / pre-market drift (D2PM rework, new backlog PMRV1 'stocks in play ranked
  by pre-market RVOL'). The data survey ranks it first ($0, 1-2 days).
- **BORROW-FREE:** real borrow fee / shares-available history (iBorrowDesk). The FINRA stand-in is already on disk and
  was used tonight; the real fee history is the remaining gap (squeeze longs).
