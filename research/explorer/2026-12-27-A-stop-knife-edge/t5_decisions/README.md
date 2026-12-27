Educational only — not financial advice

# A16 T5: did the exact second of the -2R stop decide any setup move, 12-04 to 12-24?

**1. Moves made on a Live-record line: 46 (43 setups). 3 of them (2 setups) would have missed their line at the high end of the knife days.** None is recommended for undoing; this is a report only.

| Move | Rule and line | As decided (Live) | Knife day at its other end | Source | Random draws that miss the line |
|---|---|---|---|---|---|
| NM-AR-AM-gapdown-capitulation-long, 12-14, Testing A -> Graveyard | floor: shrunk <= -0.10 and last-5 < 0 | shrunk -0.168, last-5 -0.545, 147 trades | shrunk -0.078, last-5 +0.041, 126 trades | Live only | 17% |
| Same setup, 12-18, Graveyard -> retired | RETIRE-R3: >= 150 trades | 157 trades, w/o best day -0.317, last-10 -23.0R | 136 trades (too few); w/o best day -0.232 and last-10 -3.6R still meet the line | Live only | 17% |
| NM-HL-T75-pm-long, 12-18, Testing G -> Graveyard | floor: shrunk <= -0.10 | shrunk -0.107, w/o best day -0.164, 106 trades | shrunk -0.095, w/o best day -0.147, 110 trades | part offline | 15% |

- All three hang on one session, 12-10, and one version (S1, one poll). NM-AR-AM: its 21 trades (-16.7R) came at a poll 348 s before the stop. NM-HL-T75: a stop one poll later (165 s) adds 4 trades with an offline R; all 4 have an unknown mask, and without such signals nothing crosses.
- Both setups stay negative in total and without their best day at either end. Best-day share does not apply (negative totals). Day t: NM-AR-AM -0.93 (12-14) and -1.12 (12-18); NM-HL-T75 -0.49.

| Rule | Moves | With a knife day | Would have crossed |
|---|---|---|---|
| FOOTRACE-EXIT (12-04, 12-11, 12-18) | 14 | 4 | 0 |
| RETIRE-R3 (same dates) | 12 | 4 | 1 |
| Graveyard floor GYH (12-08, 12-14, 12-18, 12-24) | 20 | 12 | 2 |

**2. Where things stand on 12-24: no setup is on the wrong or right side of an exit line only because of knife days.** (Recorded Live, versions part offline.)

| Line | Setups checked | With a knife day | Meet it now | Only met, or only missed, because of knife days |
|---|---|---|---|---|
| FOOTRACE-EXIT | 103 | 30 | 3 | 0 |
| RETIRE-R3 | 218 | 54 | 2 | 0 |
| Graveyard floor [added] | 129 | 31 | 5 | 0 |

- The 3 and the 2 are the same names as `docs/live/footrace.json` of 12-24.
- The one soft spot: L3-gap-slope-fromopen-FD (Testing H; 637 trades, avg +0.019, w/o best day -0.035, best-day share 267%, day t -1.85). Its avg R is the only FOOTRACE-EXIT condition it does not meet, and it has versions without any R. It stays clear in every version that has an R (highest and lowest ends included); if each trade without an R is set to -1R [added stress], avg becomes -0.007 and it meets the line (2% of draws).

**3. Listed but not moved.** RW7-gapdn-bounce-early-short-FD (kept for an owner decision) was on the 12-11 list with day t -1.57 (line -1.5); at the high end it reads -1.41 (part offline, 14% of draws). It was on the list on 12-04 and 12-18 at both ends.

**4. Reverse check on past dates [added].** Three setups not on a line would have been on it at the low end: CWT14-failbrk-orl-p10-long-WB5 on 12-18 (exit; day t -1.46 to -1.53, avg -0.004, w/o best day -0.029; 29% of draws),
CWT14-failbrk-pdl-p10-lowvol-long-WB3 on 12-08 (floor; shrunk -0.084 to -0.101; it left on the exit rule on 12-11 anyway) and RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 on 12-18 (floor; shrunk -0.092 to -0.104; it left on the exit rule that evening).

## Could the ledger figures be repeated?
- **All 46 moves, the 3 owner-decided L3 copies, the 8 "kept" rows and the 3 Generator graduates: every quoted figure matches within rounding** (trades, total, avg, w/o best day, day t, last-5, last-10, shrunk). The figures also match `setup_stats` in `mcf/report/footrace.py`.
- Two of 7 parent records quoted when a copy was admitted do not match exactly, both on 12-16: GEN-261022-05 avg +0.405 here vs +0.409, w/o best day +0.013 vs +0.018; RW6-ns2-up3-short-FD avg +0.093 vs +0.100. Same trade counts; cause not found. Both are far from the 0 line.
- Active days come from `arena_reps.json` (to 12-18), adjusted by seated days. They repeat the lists of 12-11, 12-14, 12-18 and 12-24. For 12-04 and 12-08 they run a little high, so a few young copies that the review left out show up in the past-date scan. The moves themselves do not depend on this.

## No line to cross
- L3-COPIES 12-04 (3 setups): owner call without a number. With knife days at either end their avg stays at -0.61 to -0.76.
- 3 Generator graduates (>= 20 trades, total and w/o best day > 0): no knife day in their records. 7 parents of admitted copies (avg > 0): one has knife days (GEN-261022-05, +0.403 to +0.409); none crosses.
- GY-ARCHIVE-1206 (owner; Graveyard records), GENMOVE-1214 (a stop replay, not a Live figure; not repeated here), ST1-REVIVE (owner), SEATFILL-1204-FIX, WBDEPLOY-1216, ORIGVAR-1218 and the generator batches (backtests or screens), seat balance (0 moves).

## Limits
- "Ends" = every knife day at its highest or lowest covered version at once: an outer bound, not a likely value. "Any mix of versions" [added] was also tried in full: no further crossings.
- 6 of the 46 moves include a knife day with a version that has no R. With those trades at -1R / +1R [added stress], two more floor moves could miss the line: ULT-05-withgap-cont-short (12-14, shrunk -0.111) and CWT09-gapdn-bounce-g10-lowerhalf-short (12-18, shrunk -0.102). For these two the answer is "could not tell".
- Graveyard sessions and sessions before 12-02 are held as recorded; their stops were not shifted.
- Yardstick R less 0.05R: the same 3 crossings. Without unknown-mask signals: only the two NM-AR-AM ones.
- A move is one step in a path: had the first NM-AR-AM move not happened, its later record would have differed. Not modelled.

Files: `decide.py` (about 25 s), `verify.py` (rebuilds the 3 crossings from the lots), `decisions.csv` (one row per decision: Live / low / high), `results.json`.
Readings: 1 planned (ends plus draws) + Yardstick less 0.05R + no-unknown mask + 3 [added] (any mix, stress, past dates) = 6. Rule changes in the window: ARENA 12-02, HALT-SCALE-1202 12-03; line-up changes 12-07, 12-09, 12-10, 12-15, 12-17, 12-21.
