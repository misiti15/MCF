Educational only — not financial advice

# T4: would correcting a setup's first record for the kind of day have helped? B4 NOT MET (could not tell; any gain is small)

**Live** (paper, LR8 costs in, 57 sessions 10-06..12-24). 144 setups with at least 5 traded days and 15 trades after their clock day.
**Survivors only:** a setup must have stayed in play after its clock to be scored here. Later results cover 41 sessions, 42 families, 29 clock dates.

## Failures first
- **The correction barely moved the error.** Average squared miss: raw record 0.0909, corrected record 0.0905. Difference -0.0004.
- **The bar needs the upper limit below 0. It is +0.0032** (worst of four bootstraps: clock dates). All four limits are above 0: sessions +0.0020, setups +0.0027, families +0.0028.
- **Without the 10-30 cluster (101 setups) the sign flips:** +0.0004, slightly worse than raw; limit +0.0047. This worse reading stands.
- **Early-move-only version (3 kinds of day) is worse than raw:** 0.0945 against 0.0909, limit +0.0119.
- The corrected number was closer for 79 of 144 setups (55%), close to a coin flip.

## How big is the correction?
Average change 0.017R, median 0.011R, largest 0.107R. The typical (median) miss of the raw record is 0.162R, so the correction is small next to the error it should fix.
The registered shrinkage n/(n+5) keeps it small by design. The most hopeful end of the four intervals is a gain of 0.0039, about 4% of the raw error.
So the miss is written "could not tell" for a small gain; a large gain from this exact correction is not what the data show.

## Why it had little to work with
- The first record hardly predicts the later one: correlation 0.05 raw, 0.06 corrected (144 setups that overlap in time, so not 144 separate facts).
- [added] Saying "0R" for every setup had a lower error (0.0598) than its own clock record. Limit +0.0001 (families), so not certain. Context only: later averages were negative
  (-0.123R per setup-day; clock records -0.141R), so 0R is not a good forecast of the level, it is only less noisy.

## D4: did thinly covered setups change more after the clock? (described, no bar)
| Split at the median | below: average size of change | at or above | gap (95%, clock dates) |
|---|---|---|---|
| Coverage (37%) | 0.244R (n 71) | 0.194R (n 73) | 0.050R (-0.041 to 0.135) |
| Traded days (11) | 0.275R (n 70) | 0.165R (n 74) | 0.111R (0.052 to 0.185) |

The number of traded days separates them more clearly than coverage does. The two go together (rank correlation 0.80), so coverage can't be told apart from "few trading days" here.
Direction of the change: +0.050R below and -0.014R above for coverage.

## Checks
- Counts match the amendments: 194 clock setups, 43 on 10-30, 144 eligible, 41 later sessions. A separate plain-loop rewrite gives the same 144 setups and both errors.
- 55 of 47,822 trades removed as doubles (120-second rule). Tags and Calendar weights stop at each setup's clock day, so no look-ahead.
- Without the half days (143 setups, 39 later sessions): -0.0003, limit +0.0032. Same answer. Coverage split gap there: 0.024R (-0.084 to 0.092).
- Without the 10-30 cluster the coverage split gap is 0.039R (-0.041 to 0.119).
- The four bootstraps hold the predictions fixed and resample one thing at a time, so the true uncertainty is probably wider.
- Rule changes in the window: lineup 11-16, 11-20; ARENA 12-02 (0.125% size, -2R per-setup stop), halt scaling 12-03, lineup 12-07, 12-09, 12-10, 12-15, 12-17, 12-21.
  Many records are from before 12-02 and many later results from after it, so part of any change can be the rules.

Configurations: 2 planned (9 tags; early move only) + 1 [added] (0R forecast) = 3. No setup is named and nothing is proposed: no day-type switch, filter, sizing or cap.
Files: `correct.py` (about 7 seconds), `results.json`.
