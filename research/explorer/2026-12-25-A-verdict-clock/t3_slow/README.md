Educational only — not financial advice
# T3: why are the slow setups slow? (A8, Live counts 12-02 to 12-24; description, no pass mark)
Run `python3 run.py`. Files: results.json, slow_setups.csv (the 55 names), all_classes.csv (all 182). The classes match the T1 table exactly (0 differences).
**Short answer.** They rarely get a signal. On 77% of their seated days there was none; on 11% every signal was blocked; on 12% they traded.
Room and account limits play almost no part. FORECAST ceiling: had every blocked signal traded, 12 of the 55 would leave SLOW + STUCK, 43 would stay.

SLOW and STUCK are FORECASTS (T2's method, k = 5), untested at this range, if the setup stays seated. **T2's verdict is FAIL** and its dates leaned early.

| Seated days since 12-02 (Live) | Setups | Days | No signal | All blocked | Traded | Distinct signals per day | Trades per day |
|---|---|---|---|---|---|---|---|
| SLOW + STUCK | 55 | 797 | 77.3% | 11.0% | 11.7% | 0.74 | 0.19 |
| SLOW | 38 | 508 | 71.7% | 11.8% | 16.5% | 1.05 | 0.27 |
| STUCK | 17 | 289 | 87.2% | 9.7% | 3.1% | 0.18 | 0.03 |
| Other seated setups | 127 | 1,895 | 48.6% | 10.2% | 41.2% | 7.78 | 2.95 |
- Median slow setup: no signal on 82% of its days. 13 of the 55 had no signal at all since 12-02 (some were seated only days ago; 6 have under 5 days).
- Why their trades per day trail the other 127 (exploratory, exact split in logs): of the gap, 30% is fewer days
  with a signal, 56% fewer signals on those days, 15% more blocking (25% of signals trade, against 37%). So about 85% is scarce signals. The groups were sorted by pace, so some gap is built in.
- **What blocked them:** 438 distinct signals (setup + symbol + side + day). 430 follow the setup: spread, stop too tight for the cost, not shortable, stock
  halted. 5 were account blocks, 3 system. Their own daily stop or burst brake: 0. Three setups hold 47% of the 438; 16 have none.

| FORECAST ceiling: add blocked signals to the pace, not to the 30 trades | Leave SLOW + STUCK |
|---|---|
| **All blocks** | **12 of 55** (12 of 38 SLOW, 0 of 17 STUCK) |
| **Account blocks only** | **0 of 55** |
| Exploratory: blocks that follow the setup only / own brakes only | 12 / 0 |
| Exploratory: all blocks, with the pool of other setups lifted too | 17 |

This is a ceiling, not a proposal: these signals were blocked for cost, borrow or a halt. Nothing here says they would have made money.

| Descriptive split | Seated | SLOW + STUCK | No signal | All blocked | Traded | Leave at the ceiling |
|---|---|---|---|---|---|---|
| Generator | 109 | 32 (29%) | 75% | 11% | 14% | 10 |
| Other | 73 | 23 (32%) | 80% | 11% | 10% | 2 |
| Long | 92 | 30 (33%) | 82% | 9% | 10% | 5 |
| Short | 85 | 24 (28%) | 73% | 14% | 13% | 6 |

Both sides: 5 seated, 1 slow. Families: CWT04 4 of 4 slow (22% of days all blocked), ULT 2 of 7, CWT05 1 of 3, NM 0 of 11, SR 0 of 3; families with 1-2 setups 16 of 45. Small groups.
**Limits.** 17 sessions; no block reasons before 12-02. Without the 12-24 half day: still 55 (3 in, 3 out near the line), 77.0 / 11.4 / 11.6%, ceilings 12 and 0. By each setup's
own average (exploratory) 67 are slow, incl. all 55; 74% no-signal days, 17 leave. Rules changed 12-02, 12-07, 12-09, 12-15, 12-21; seats moved. STUCK is a statement about time
only: no reason to remove, bench or loosen anything. Configurations: 8 (2 planned, 6 exploratory).
