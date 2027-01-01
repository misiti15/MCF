Educational only — not financial advice

# B26 build counts (Live journals, 2026-10-06 .. 2026-12-31) — counts only, no averages

Source: **Live** (run kind paper), Testing A–H + Setup Generator, Graveyard left out. R after LR8 on every row. One signal copied across accounts within 5 minutes = one lot.
Rule changes inside the window: LR8 booking 11-12 (applied to all rows), burst brake 11-23, ARENA rulebook 12-02, HALT-SCALE 12-03, lineup changes (research/ledger.jsonl).
Nothing below is a result: no R average, no per-setup R was printed or saved here.

## Journals

- Journal snapshots (branch, commit): mcf-data @ 0aa4a63039; mcf-data-testing @ e36820390d; mcf-data-testing2 @ f10bffac99; mcf-data-explore1 @ 7d613e8eb8; mcf-data-livelab @ 53750f9813; mcf-data-testingd @ 07bf6081ca; mcf-data-testinge @ 71334392bf; mcf-data-testingf @ 97d99b69ef; mcf-data-gen @ 8171e3070b
- Account rows read (closed, paper, in window): 32,926; dropped (no R / no risk / entry or exit not on the trade day): 12; kept 32,914
- Sessions: **61** (2026-10-06 .. 2026-12-31); sessions by account: explore1 39, gen 52, livelab 39, mcf-data 61, testing 58, testing2 57, testingd 34, testinge 34, testingf 34
- Lots: **32,838**; with full split: **32,766** (72 without); lots with more than one account copy: 76
- By side (lots / full split): short 16,847 / 16,818; long 15,991 / 15,948
- Lots without a full split, by reason: no 1-minute bars for the stock that day 3; bars but no beta (< 30 daily returns in the 40 prior sessions, or no daily history) 69. Counted, never filled in.
- Of the full-split lots, 808 end after the last SPY 1-minute bar of a truncated pack (flag `cut`: their market part stops at the last bar; kept in, flagged)
- Beta of full-split lots (not R): quartiles 0.45, 1.27, 2.52; below 0: 4,183; above 3: 5,688; leveraged / inverse ETFs are not singled out, they get their beta the same way
- Pool behind 'average liquid stock' (price ≥ $5, ≥ $20M a day, ≥ 60 bars): min 1857, median 2578 stocks a session

## Identity checks

- net = market + rest: max abs error 8.88e-16 R over 32,766 full-split lots (by construction)
- rest_gross = rest + cost: max abs error 6.66e-16 R
- B15's full identity net = market + group + pick + fill − cost: max abs error 1.78e-15 R over the 32,766 lots that also have B15's similar-stock parts (0 full-split lots lack them)

## Setups

- Setups with at least one lot: 316; with at least one full-split lot: 316
- **Qualifying (≥ 15 active days): 84**; of those with ≥ 30 lots: **81**. Full-split lots of qualifying setups (the P1 / P2 pool): **15,883** on 61 sessions
- Qualifying by side: long 34, short 50; setups with lots on both sides: 7 (of them qualifying: 5; side above = the setup's first lot)
- Qualifying setups still in the arena on the last session (2026-12-31; enabled or benched-for-the-day in an arena account's config): 40; removed: 44 (both groups kept)
- Top-30 list (`arena_priority`): 30 names; qualifying 20, traded but not qualifying 10, no lot in the window 0
- Active days per qualifying setup: min 15, quartiles 17, 22, 28, max 56

| index | 15-19 | 20-24 | 25-29 | 30-39 | 40-49 | 50-61 |
|---|---|---|---|---|---|---|
| setups | 32 | 18 | 24 | 6 | 1 | 3 |

- Lots per qualifying setup: min 21, quartiles 49, 107, 258, max 1566

| index | <30 | 30-49 | 50-99 | 100-199 | 200-499 | 500-999 | 1000+ |
|---|---|---|---|---|---|---|---|
| setups | 3 | 18 | 20 | 18 | 18 | 6 | 1 |

## Halves (P4 / P5 floors)

- Median session (early = first floor(61/2) = 30 sessions): early = 30 sessions before 2026-11-17, late = 31 sessions from 2026-11-17. Setups with ≥ 8 active days early: 68; late: 110; **in both: 30** (of them qualifying: 30, qualifying with ≥ 30 lots: 30)
- ARENA rulebook date (described only): early = 40 sessions before 2026-12-02, late = 21 sessions from 2026-12-02. Setups with ≥ 8 active days early: 121; late: 55; **in both: 28** (of them qualifying: 28, qualifying with ≥ 30 lots: 27)

## Sessions

Fault days 2026-12-02, 2026-12-03, 2026-12-15, 2026-12-16; half days 2026-11-27, 2026-12-24. Lots on the 4 fault days: 1,996; on the 2 half days: 633; qualifying setups that keep ≥ 15 active days without those 6 sessions: 70

- 1-minute packs: 61 sessions, all present. **Truncated packs (SPY's last bar before 15:59, not a half day): 2** — 2026-12-02 (last SPY bar 722 min = 12:02, 153 SPY bars, 5197 symbols); 2026-12-15 (last SPY bar 643 min = 10:43, 74 SPY bars, 5182 symbols)
- Half days: 2026-11-27 (last SPY bar 15:59, 388 SPY bars); 2026-12-24 (last SPY bar 15:59, 364 SPY bars)
- SPY bars per full session: min 390 of 390; symbols per pack: min 4698, median 5155
- Daily packs: every session has ≥ 40 prior sessions of daily bars; days where the daily history does not end on the prior session: 0

Lots per session (all lots / full split / cut / long / short / setups trading):

| date | lots | full | cut | long | short | setups | qual_setups |
|---|---|---|---|---|---|---|---|
| 2026-10-06 | 44 | 44 | 0 | 28 | 16 | 4 | 2 |
| 2026-10-07 | 16 | 16 | 0 | 7 | 9 | 4 | 2 |
| 2026-10-08 | 48 | 48 | 0 | 6 | 42 | 10 | 8 |
| 2026-10-09 | 93 | 93 | 0 | 20 | 73 | 20 | 9 |
| 2026-10-12 | 578 | 576 | 0 | 332 | 246 | 50 | 25 |
| 2026-10-13 | 1036 | 1034 | 0 | 622 | 414 | 68 | 37 |
| 2026-10-14 | 690 | 690 | 0 | 392 | 298 | 52 | 29 |
| 2026-10-15 | 806 | 806 | 0 | 377 | 429 | 49 | 21 |
| 2026-10-16 | 732 | 732 | 0 | 432 | 300 | 58 | 30 |
| 2026-10-19 | 797 | 797 | 0 | 415 | 382 | 67 | 36 |
| 2026-10-20 | 459 | 454 | 0 | 147 | 312 | 60 | 32 |
| 2026-10-21 | 349 | 348 | 0 | 142 | 207 | 43 | 28 |
| 2026-10-22 | 381 | 381 | 0 | 146 | 235 | 45 | 32 |
| 2026-10-23 | 361 | 356 | 0 | 266 | 95 | 46 | 31 |
| 2026-10-26 | 318 | 318 | 0 | 158 | 160 | 39 | 25 |
| 2026-10-27 | 576 | 576 | 0 | 420 | 156 | 47 | 32 |
| 2026-10-28 | 471 | 469 | 0 | 319 | 152 | 55 | 40 |
| 2026-10-29 | 619 | 619 | 0 | 359 | 260 | 75 | 48 |
| 2026-10-30 | 452 | 452 | 0 | 296 | 156 | 63 | 38 |
| 2026-11-02 | 443 | 440 | 0 | 285 | 158 | 64 | 41 |
| 2026-11-03 | 315 | 315 | 0 | 183 | 132 | 43 | 26 |
| 2026-11-04 | 472 | 472 | 0 | 210 | 262 | 51 | 30 |
| 2026-11-05 | 932 | 932 | 0 | 506 | 426 | 74 | 44 |
| 2026-11-06 | 708 | 708 | 0 | 385 | 323 | 72 | 39 |
| 2026-11-09 | 454 | 454 | 0 | 280 | 174 | 60 | 29 |
| 2026-11-10 | 665 | 665 | 0 | 314 | 351 | 64 | 38 |
| 2026-11-11 | 367 | 367 | 0 | 206 | 161 | 55 | 28 |
| 2026-11-12 | 883 | 883 | 0 | 413 | 470 | 76 | 40 |
| 2026-11-13 | 683 | 683 | 0 | 333 | 350 | 67 | 45 |
| 2026-11-16 | 754 | 754 | 0 | 341 | 413 | 81 | 51 |
| 2026-11-17 | 1178 | 1178 | 0 | 543 | 635 | 91 | 54 |
| 2026-11-18 | 952 | 952 | 0 | 538 | 414 | 97 | 56 |
| 2026-11-19 | 698 | 698 | 0 | 234 | 464 | 74 | 42 |
| 2026-11-20 | 1089 | 1085 | 0 | 575 | 514 | 82 | 45 |
| 2026-11-23 | 965 | 965 | 0 | 462 | 503 | 82 | 50 |
| 2026-11-24 | 880 | 880 | 0 | 293 | 587 | 81 | 44 |
| 2026-11-25 | 2278 | 2275 | 0 | 523 | 1755 | 89 | 39 |
| 2026-11-27 | 490 | 490 | 0 | 251 | 239 | 53 | 33 |
| 2026-11-30 | 356 | 356 | 0 | 192 | 164 | 59 | 36 |
| 2026-12-01 | 410 | 409 | 0 | 238 | 172 | 70 | 39 |
| 2026-12-02 | 462 | 462 | 403 | 109 | 353 | 61 | 33 |
| 2026-12-03 | 545 | 545 | 0 | 362 | 183 | 68 | 35 |
| 2026-12-04 | 382 | 382 | 0 | 108 | 274 | 71 | 41 |
| 2026-12-07 | 444 | 444 | 0 | 123 | 321 | 71 | 41 |
| 2026-12-08 | 338 | 338 | 0 | 119 | 219 | 68 | 42 |
| 2026-12-09 | 482 | 482 | 0 | 210 | 272 | 66 | 36 |
| 2026-12-10 | 425 | 425 | 0 | 177 | 248 | 52 | 34 |
| 2026-12-11 | 482 | 480 | 0 | 369 | 113 | 63 | 35 |
| 2026-12-14 | 417 | 407 | 0 | 171 | 246 | 74 | 44 |
| 2026-12-15 | 414 | 412 | 405 | 94 | 320 | 60 | 36 |
| 2026-12-16 | 575 | 571 | 0 | 391 | 184 | 82 | 38 |
| 2026-12-17 | 607 | 601 | 0 | 485 | 122 | 79 | 31 |
| 2026-12-18 | 469 | 469 | 0 | 308 | 161 | 73 | 30 |
| 2026-12-21 | 217 | 210 | 0 | 116 | 101 | 55 | 29 |
| 2026-12-22 | 305 | 300 | 0 | 104 | 201 | 52 | 25 |
| 2026-12-23 | 259 | 255 | 0 | 192 | 67 | 52 | 21 |
| 2026-12-24 | 143 | 143 | 0 | 113 | 30 | 35 | 15 |
| 2026-12-28 | 177 | 177 | 0 | 66 | 111 | 36 | 19 |
| 2026-12-29 | 211 | 211 | 0 | 51 | 160 | 24 | 10 |
| 2026-12-30 | 327 | 326 | 0 | 63 | 264 | 48 | 21 |
| 2026-12-31 | 359 | 356 | 0 | 71 | 288 | 50 | 21 |

## Overlap with B15 (2026-10-06 .. 2026-12-24)

- B15 reported 31,764 lots, 31,696 with its full split. This build, same window: **31,764 lots**, 31,696 with B15's split definition (all of market, group, pick, fill, cost present), 31,696 with B26's full split (market + rest only).
- Difference in lots: +0; in B15-definition full splits: +0. The journals are later snapshots of the same branches (B15 used them as of 12-26); the code path for rows, lots, prices and beta is B15's, unchanged.

## Files (scratch, not in git)

- `lots.pkl` one row per lot; `setup_days.pkl` per setup × day sums; `arena_now.csv` names only; `README.txt` columns. Rebuild: `code/build.py` (docstring).
