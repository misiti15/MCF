Educational only — not financial advice

# A16 T4: how uncertain is the moment the -2R daily stop acts?
All numbers are **Live** (recorded polls, 12-02..12-24, costs in). No offline estimate, no changed trade list, no setup result. S1-S3 stay frozen.
V = the R the stop reads. "Near the line" = V between -2.5 and -1.5, Testing A-H from 12-03. Rule changes in the window: ARENA 12-02; from 12-03 the stop counts open losses in Testing A-H, not in the Generator.

## Answer
**The planned shifts pass amendment rule 29 on its letter, but only just: the typical one-poll change is 0.03R and the 90th percentile 0.24R (limits 0.10R and 0.25R).**
It passes because a third of those polls (32.5%) hold no open lot, so V cannot move. With a lot open the 90th percentile is 0.31R; before the stop has latched it is also 0.31R [both added].
For setups with many open lots, which make most of the stops, 0.10R and 0.25R are small. Read a PASS as firm for setups with few lots and weaker for busy ones.

## One-poll change of V near the line (polls at most 90 s apart, size only)
| | polls | median | 90th pct | over 0.10R | over 0.25R | over 0.50R |
|---|---|---|---|---|---|---|
| same lots, same closed R | 10,906 | 0.03 | 0.24 | 27.1% | 9.2% | 2.6% |
| the rest (a lot closed, booked or opened) | 224 | 0.50 | 1.29 | 86.6% | 69.2% | 50.0% |
| all | 11,130 | 0.03 | 0.26 | 28.3% | 10.4% | 3.6% |
| [added] same lots, before the stop latched | 2,961 | 0.06 | 0.31 | 34.9% | 12.6% | 4.2% |
| [added] same lots, at least one lot open | 7,363 | 0.08 | 0.31 | 40.1% | 13.6% | 3.9% |

Same lots, by number of open lots:
| lots | polls | median | 90th pct | over 0.10R | over 0.25R | over 0.50R |
|---|---|---|---|---|---|---|
| 0 | 3,543 | 0.00 | 0.00 | 0% | 0% | 0% |
| 1 | 1,668 | 0.04 | 0.12 | 13.8% | 1.1% | 0.2% |
| 2 | 1,676 | 0.06 | 0.17 | 26.4% | 3.6% | 0.2% |
| 3 | 1,086 | 0.08 | 0.23 | 42.4% | 7.5% | 0.7% |
| 4-5 | 1,276 | 0.09 | 0.29 | 47.1% | 13.7% | 2.1% |
| 6-10 | 1,022 | 0.16 | 0.46 | 68.5% | 30.8% | 8.3% |
| 11+ | 635 | 0.28 | 0.79 | 81.7% | 55.0% | 25.0% |

Polls of one setup-day are alike, so the poll counts overstate the evidence: the first row comes from 329 setup-days on 16 dates. Giving each setup-day equal weight, 55%, 29% and 13% of changes exceed 0.10R, 0.25R and 0.50R.
These are real price moves over about a minute, not reading errors. S1 already replays the real move of one poll; S2 and S3 stand for an error in the reading, which Live data cannot measure directly.

## Waits
- Crossed -2 on 337 setup-days, latched on 323, refused a signal on 177. In Testing A-H: 277, 263 and 154; 26 of the 277 never latched, and 12 of the 263 latched on closed R while V stayed above -2.
- The limit is looked at rarely: 11.8% of account polls have a signal that reaches the check.
- Testing A-H, first recorded crossing to the next check: median 112 s (2 polls), 90th percentile 794 s; 23.5% at once; on 30 of 277 days no check was left. On 55 of the other 247, V was back above -2 at that check [added].
- Testing A-H, first crossing to first refused signal: median 148 s (3 polls), 90th percentile 1,471 s, longest 5,821 s. Closed-R stops (Generator and 12-02): median 131 s.
- So one poll (S1) is shorter than the usual wait. That wait is how the stop works and R0 repeats it; it is not an error by itself.

## Quality of the record
- Unmarked lots 0 of 200,139 rows; stale-data verdicts 0 of 43,086 polls. This is what was recorded, not proof of clean marks.
- [added] On 16.6% of near-line polls with open lots, at least one lot had no bar in the last minute (older price used); 0.6% had a price 5 minutes old or more.
- Time between polls: median 60 s, 95th percentile 180 s, longest 1,169 s; 21.7% over 90 s, 4.9% (2,108) over 3 minutes; near the line 4.7% over 3 minutes.
- [added] Closed but not yet booked lots put V off by more than 0.05R on 1.4% of near-line polls, but on 129 of 339 setup-days at least once. Median size 0.35R, 90th percentile 1.17R; in 83% of cases the true R was lower than V. It touched 8 of the 154 Testing A-H fires (at the latch or in the two polls before).

## Where V was when the stop latched (177 days with a refusal)
| | days | median beyond -2 | 90th pct | largest | within 0.10R of -2 | within 0.25R | within 0.50R |
|---|---|---|---|---|---|---|---|
| open fires | 139 | 0.35 | 1.45 | 3.08 | 20.1% | 38.1% | 59.7% |
| closed fires | 38 | 0.30 | 1.22 | 2.26 | 5.3% | 26.3% | 60.5% |
| all | 177 | 0.33 | 1.34 | 3.08 | 16.9% | 35.6% | 59.9% |

- Four closed fires had V above -2 at the latch: closed R was at -2 while open lots were in profit.
- [added] The last one-poll step into the latch was over 0.10R on 81%, over 0.25R on 63% and over 0.50R on 38% of these days (any gap between polls).
- [added] 110 of the 154 Testing A-H fires had 6 or more open lots at the latch; their median last step was 0.36R (6-10 lots) and 0.49R (11 or more).

## Job hand-overs
Every full day has one per account (144 of 153 account-days; the other nine are the half day 12-24), between 14:18 and 15:36 ET, median gap 188 s, longest 395 s, so 176 of 177 fires fall on such a day and that count says nothing.
What matters: 170 of 177 had latched before it and 4 latched within 5 minutes of it. A new job could forget an open-loss latch with no refused signal yet: 17 cases, V back above -2 in 11, and **no entry was taken after it in any of them**.

## Limits
- "Crossing" is the first recorded poll at or under -2; the true crossing can be up to a gap earlier. Marks are last-bar closes, not quotes.
- The two groups of polls and the 90 s cap come from the amendments, written after the critic had seen the booking gap. 16 dates only.
- Configurations: 1 planned, 15 [added] descriptive cuts; none can change a verdict.

Run (PYTHONPATH=/home/user/MCF): `python parse_polls.py <data> <cache>` then `python noise.py <data> <cache>`. Files: `results.json`, `fires_t4.csv` (one row per fire).
