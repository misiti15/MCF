Educational only — not financial advice

# Check of A15 T1 (breadth, B1): the bar miss stands, the explanation needs changing

Source: Live trade counts, 57 sessions 10-06..12-24, all accounts; Calendar = 490 SPY-tagged sessions. No trade results used. My code (`v.py`) was written before I opened the track's code.

## What does not hold up
1. **"Why it misses" puts the causes in the wrong order.**
   - Part (a) compares each setup with itself at other dates, with the same number of days. So few traded days cannot by themselves explain that miss.
   - In part (b), the same patterns placed at other dates reach the half-way bar in 77% of starts. An average 55% of setups would reach 50% coverage, against 39.7% here. The dates tip this miss too.
   - Few traded days do lower coverage (rank correlation 0.83), but they are not enough to cause the miss.
2. **A flag does not mean a setup saw few kinds of day.** Flagged setups traded on MORE kinds: median 7 of 9, against 4 for unflagged ones. October setups saw 4, December setups 7.
   - One kind drives the score. "Flat open, no early move" is 37% of the Calendar but came on only 3 of the 38 sessions from 10-31 to 12-24. No setup without two such days reached 50%.
3. **Part (b) leans on one group.** 84 of the 194 setups are generated (GEN) ones: 8 of 84 (9.5%) reach 50%. The other 110 reach it in 62.7% of cases, which would meet (b). With one vote per family (46), it is 67%.
   - Part (a) is steadier: the non-GEN setups still miss it at 29.4%. With one vote per family it is 20.9%, only just over the 20% bar.

## What does hold up
| Item | Mine | Track |
|---|---|---|
| Flagged: all / testable / distinct date sets | 54/194, 54/170 = 31.8%, 51/164 | same |
| Reach 50% coverage | 77/194 = 39.7% | same |
| 1+ day version | 14.9 / 14.9 / 17.7%; 148/194 | same |
| Without half days; without 10-30; dividend flips | 32.4%, 42.5%, 31.2% worst flagged | same |
| Seated days | 14.9% worst; 165/194 | same |
| Panel slide, 401 starts | above 20% in 6.0%; as high as ours in 2.7% | same |
| D1, D2, D3 | every headline number | same |

- All 194 rows of `coverage.csv` match mine on coverage, null position, null median and flag (rounding only).
- **One date:** leaving out any one traded date keeps the worst flagged share at 29.0-34.1% and the 50% count at 35.6-39.9%. Leaving out any one clock date keeps the flagged share at 26.6-42.5%.
- **Copies:** merging setups whose traded dates overlap 70% or more leaves 113. Flagged is 37.2% (testable) and 27.4% reach 50%, so both parts are still missed.
- **Look-ahead:** none found. Records stop at the clock day and tags are known at 09:50. The Calendar includes later sessions, as registered.
- **Doubles across accounts:** a setup-day counts once. Trade totals add accounts, as registered.

## Small points
- The track's slow recount lacks an absolute value on its null-median check, so it is one-sided. My full match covers that.
- The registered 2-day cut decides: with 1+ day, B1 would be met. The track says so.
- Configurations: the track's 6 repeated, plus 5 [added] here: leave out a date, leave out a clock date, GEN split, one vote per family, near-duplicate dates. All came after seeing B1 and cannot change it.
- Files: `v.py`, `attack.py`, `results.json`, `attack.json`, `rows.csv`.
