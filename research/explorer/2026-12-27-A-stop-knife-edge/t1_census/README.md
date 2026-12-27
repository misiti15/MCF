Educational only — not financial advice

# A16 T1: how many setup-days came close to the -2R daily stop? (Live, 12-02..12-24)

**144 of 1,082 Live setup-days (13.3%, 95% range 11.1-15.5%) had their lowest point within half an R of -2R.** 70 just missed (-1.5 to -2), 74 just went through (-2 to -2.5).
This is a count of close calls. It does not say the day's trade list would have changed; that is T2.

Live paper, LR8 costs in, 17 sessions, 9 accounts, 200 setups, 6,966 trades. V = closed + open R (Testing A-H from 12-03); closed R only on 12-02 and in the Generator.
Ranges treat each session as one observation. No changed trade list was built here.

| Setup-days | Count of 1,082 | Share | 95% range |
|---|---|---|---|
| Within 0.5R of -2 | 144 | 13.3% | 11.1-15.5% |
| Within 0.25R of -2 [added] | 70 | 6.5% | 4.5-8.4% |
| Reached -2 | 337 | 31.1% | 26.7-35.6% |
| Stop refused at least one signal | 177 | 16.4% | 13.0-19.7% |
| Reached -2, nothing refused ("nobody noticed") | 161 | 14.9% | 11.8-18.0% |

Testing A-H from 12-03 alone: 130 of 908 within 0.5R (14.3%, 11.8-16.8%).

- **Nobody noticed (161).** 135 had the stop on, but the setup had no later signal for it to refuse. 26 touched -2 between checks and the stop never came on; 9 of those went on to trade again.
- **A touch is not a stop.** On 28 days the setup took 143 more trades after V was first at -2, because no check had happened yet. First touch to first refusal: median 2.3 minutes, 90th percentile 21.6, longest 97 (176 days).
- **Near misses that kept trading.** 20 of the 70 took another trade after first reaching -1.5.
- **Recovered by the close** (day's final Live R): 136 of 337 (40.4%, 32.2-48.5%) ended above -2, and 80 (23.7%) above 0.
- **Closed versus open losses at the first touch.** Closed: 79 days, 20 ended above -2, 14 above 0. Open: 258 days, 116 above -2 (45.0%, 35.6-54.3%), 66 above 0. Not a fair race: 60 of the 79 closed days are the Generator or 12-02, where only closed losses count. In Testing A-H from 12-03 it is 19 closed (4 above -2) and 258 open. Closed losses cannot come back; open ones can.
- **Refused days by the journal's own reason:** 38 closed, 139 open.
- **Time of first touch (ET):** before 11:00 57, 11:00-12:59 145, 13:00-14:59 99, 15:00 on 36; median 12:14. After 15:00 all 36 went unnoticed.
- **GEN versus other setups:** within 0.5R 65 of 483 (13.5%) versus 79 of 599 (13.2%). Reached -2: 37.7% versus 25.9%.
- **How busy (average trades per traded day):** within 0.5R 10.4% (3 or fewer), 14.5% (3-6), 19.5% (6-10), 12.0% (over 10). Reached -2: 11.6%, 29.0%, 43.8%, 67.2%. Busy setups mostly go well past the line.
- **By account:** 7.7% (Testing F) to 18.1% (Testing E). **By date:** 6.6% (12-02) to 19.7% (12-09). Small counts (4 to 21 days each).
- **Repeat visitors.** The 70 near misses come from 51 setups; 14 setups had two or more (33 of the 70 days). Shuffling the near misses among each session's setups gives 7 to 15 such setups, so this is no more than chance (p = 0.15) [added]. Most often: SR-R9F-inplay-momentum-vote and RW3-gapdn-rsi5pop-flowsell-short-FD, 4 each.

## Lowest V by band
| Lowest V (R) | Setup-days | Share | With a refusal |
|---|---|---|---|
| 0 down to -0.25 | 231 | 21.3% | 0 |
| -0.25 down to -0.5 | 112 | 10.4% | 0 |
| -0.5 down to -0.75 | 85 | 7.9% | 0 |
| -0.75 down to -1 | 61 | 5.6% | 0 |
| -1 down to -1.25 | 147 | 13.6% | 0 |
| -1.25 down to -1.5 | 39 | 3.6% | 0 |
| -1.5 down to -1.75 | 40 | 3.7% | 1 |
| -1.75 down to -2 | 30 | 2.8% | 0 |
| -2 down to -2.25 | 40 | 3.7% | 9 |
| -2.25 down to -2.5 | 34 | 3.1% | 12 |
| -2.5 down to -2.75 | 28 | 2.6% | 16 |
| -2.75 down to -3 | 31 | 2.9% | 14 |
| -3 down to -3.25 | 18 | 1.7% | 7 |
| -3.25 down to -3.5 | 23 | 2.1% | 9 |
| -3.5 down to -3.75 | 21 | 1.9% | 13 |
| -3.75 down to -4 | 10 | 0.9% | 6 |
| -4 or lower | 132 | 12.2% | 90 |

A low exactly on an edge belongs to the band below it. 87 days never went under 0. The bump at -1 to -1.25 (147 days) is one full loss plus costs.

## What to be careful about
- **V alone misses 12 days.** Live also stops a setup when closed R alone is at -2. On 12 days in Testing A-H closed R got there while open gains held V above -2; one of them had refusals (Testing A 12-15) and is counted above as a near miss. Reading the lower of the two [added]: 349 days reached -2, 63 near misses, 78 just through, 141 within 0.5R (13.0%, 10.8-15.2%). The headline barely moves.
- **The lowest point can come after the stop fired,** because open lots keep running. "Just through" is about the day's low, not about V when the stop came on.
- **Polls are about a minute apart,** so short dips are missed. 8 days ended at or under -2 with no poll there: last-minute exits, or open losses that the Generator and 12-02 did not count.
- A closed lot leaves V until its loss is booked (AMENDMENTS rule 26), so some lows are too high.
- Setups in one session move together, and some are copies of each other. Seventeen sessions is a short window.
- Rule changes inside it: ARENA 12-02; open losses count from 12-03 (HALT-SCALE-1202); lineup changes 12-07, 12-09, 12-10, 12-15, 12-17, 12-21.

Leaving out 12-02 and 12-15 gives 13.5%; leaving out the half day 12-24 gives 13.4%.
Configurations: 1 planned, 6 [added] (0.25R edge, A-H from 12-03 only, two leave-outs, lower of V and closed R, chance shuffle).
Run: `PYTHONPATH=/home/user/MCF python census.py <data dir>`. Files: `results.json`, `days.csv` (one row per setup-day; `lowM` = lower of V and closed R).
