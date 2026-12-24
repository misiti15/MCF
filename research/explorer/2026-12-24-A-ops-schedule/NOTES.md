Educational only — not financial advice

# A6: do our scheduled jobs run when they should? (Explorer-A, 2026-12-24)

**Verdict: PROMISING, by the letter of the pre-registered rule only.** A self-restarting "clock" job (pattern P2) would have started all 17 sessions
on time in the replay, but that is built in: no relay failed in December, so the replay could not fail either. It misses the bars once one known
November failure is counted, and it needs 7 fixes before even a dry run. A parked next-day run (P3) scores the same, so **no winner is shown**.

**The solid findings are about what went wrong:**
- **GitHub's own schedule started trading on 0 of 17 sessions.** Its jobs arrive a median 10 hours late (95% range 6-15) in December.
- **All 10 accounts were polling by 09:31 on 12 of 17 sessions** (44-90%), and in time for the 09:50 bar on 14 of 17. The late days were 12-03, 12-04, 12-17, 12-18 and 12-21.
- **Late days were late because the run was created late**, not because machines were slow. All 12 runs created by 09:21 were on time; all 5 created after 09:30 were not.

![start times](charts/trade_start.png)

Sources: GitHub run and job records 11-01..12-23, Live poll times and Live journals of 10 accounts, 17 sessions 12-01..12-23. 12-24 is not scored.
Rule changes in the window: ARENA 12-02, halt scale 12-03, setup moves 12-03 / 12-09 / 12-15 / 12-21. They affect only the trade figures.

## How GitHub's schedule behaves
![delay](charts/cron_delay.png)
- 6,923 slots were due from 11-02 to 12-23; 938 runs came (13.5%). The delay jumped on 11-04 / 11-05. The cause is unknown; our own workflow edits that week are not ruled out.
- One rule fits 937 of 938 runs: each schedule line holds one waiting start, and later times are dropped until it lands. So **adding more schedule lines or odd minutes gains almost nothing**
  (54 slots a day gave 1.4 runs; 1 slot a day gave 0.98). This rule comes from our data, not from GitHub's documentation.
- All workflows are late together, so a second scheduled job is not an independent backup.

## Job by job, on time
| Job | On time | Note |
|---|---|---|
| Trading start (09:31) | 12 of 17 | 16 starts by Claude task or a person (records cannot tell which), 1 by our guard |
| End-of-day reports | 170 of 170 | our own chain, not the schedule |
| Primary candidates | 16 of 16 | 15 by dispatch |
| Bar packs, tags | 14 of 17 each | **12-02 and 12-15 packs are half days for good** |
| Hunch loop (09:50) | 8 of 17 | 7 of the 9 late ones missed by about 2 min |
| Compass 15-min marks | 54 of 425 | 333 filled in later, 38 lost |
| Borrow record (09:30) | **0 of 17** | 12 late, 5 never: 12-01, 12-02, 12-10, 12-11, 12-15 |
| Session guard checks | **5 of 697** | it is not a working safety net |
| Watchdog, no gap over 20 min | 4 of 17 sessions | 45-a-day cap reached before the close on 14 of 17; about 860 min per account uncovered after it |
| Options watch scans | **0 of 150 saved** | the 29 in-window scans were dry runs (that is the default); 19, on 13 sessions, printed an alert nobody got |

No trade was doubled. On 12-02 nine hand-over starts went out in 4 minutes; eight were cancelled while waiting and one took over. That can still happen in today's code.

## What the late starts cost (Live)
- 50 account-bars, 0.4% of the window: three per account on 12-03, one each on 12-17 and 12-18.
- Pre-registered measure, trades to 30 min after the first poll: 24 fewer than usual in the 9 testing accounts (range 63 fewer to 21 more), worth +1.5R (-30 to +29). **No loss can be shown.**
- [added] About 43 testing trades (17-74) normally open in the minutes missed; 5 of them were still made. This is lost evidence, not proven lost money.
- From run created to every account ready takes a median 5.7 min, at most 6.6. Created by 09:23 is the calculated limit, 09:13 with room for one stall.
- Inbox notes give an earlier start time than GitHub on 12-17 (09:36 vs 09:48) and 12-21 (09:23 vs 09:30). A wait before the run exists is possible and unexplained.

## Which pattern would fix it? (Simulated, except Actual)
| Pattern | Start by 09:31 | Evening jobs | Result |
|---|---|---|---|
| Actual (measured) | 12 / 17 | 14 / 17 | baseline |
| P0 GitHub schedule only | 0 / 17 | 1 / 17 | FAIL |
| P1 more schedule lines, early runs wait | 7 / 17 | 9 / 17 | FAIL, worse than today |
| P2 relay clock | 17 / 17, built in | 17 / 17, built in | PROMISING by the letter |
| P3 parked next-day run | 17 / 17, timer assumed exact | 17 / 17 | PROMISING by the letter, untested |
| P4 outside scheduler | 17 / 17, caller assumed punctual | 17 / 17 | cannot pass: a third party would hold a token |

- **P2 with the known failure counted** (Hunch hand-over, 11-11): start 94.7%, evening about 95% after the skeptic's corrections. Bars were 99% and 98%, so both are missed.
- **Stress run:** start 77.5%, evening about 81% (first model: 78.5% and 96.6%; the skeptic found it too kind to P2).
- **12-07 condition:** 17 of 17 evenings holds only if that afternoon's GitHub fault stayed inside the watchdog queue; otherwise 16 of 17.
- 17 clean sessions still allow a true failure rate of about 16%. Proving 99% needs about 299.
- A long GitHub outage stops the clock, guard, hand-over and Claude's start together. No GitHub-hosted pattern fixes that.

**What the records do support:** send the start early, check it, send again. The clock is one way to do that, a second Claude start is a much smaller one. See PROPOSALS.md.

## Method and honesty log
- PREREG.md was pushed before scoring (624816d9). I had already seen the list of start times, so the catalogue is descriptive. The critic's AMENDMENTS.md (18 fixes) came before scoring but is first committed with these results.
- 12 agents: critic, 4 analyses, 4 independent checks, pattern test, 2 skeptics. Where a check corrected an analysis, this page has the corrected number; the t1-t5 folders keep the original.
- Configurations: 5 planned patterns, each in replay, 5,000 draws and stress. [added]: P1 generous, P1 moved lines (3 delay readings), P2 with an early re-sent successor, other relay records, the skeptic's rebuild, the one-line bar-pack fix.
- [added] P1 with moved hourly lines reached 15-16 of 17 starts. It was fitted after seeing the delays and always misses 12-14, so it is not a result.
- GitHub's documentation could not be opened from here; those claims rest on search extracts. GitHub's terms on a job that waits all day are an open question.
- Not a rule 26 topic: this is about jobs starting at all, not order speed. Nothing was changed, dispatched or messaged.
