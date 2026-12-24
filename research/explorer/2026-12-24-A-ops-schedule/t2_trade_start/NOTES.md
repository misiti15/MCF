Educational only — not financial advice.

# T2 trade-start cost (A6) — Live, 17 sessions 12-01..12-23, 10 accounts
Script `trade_start.py`, numbers `results.json`. R = after costs (LR8). Rule changes in the window: ARENA 12-02, HALT-SCALE 12-03, setup moves 12-03 / 12-09 / 12-15 / 12-21, poll fixes 12-11 / 12-15. 12-01 is before ARENA and is not in any trade or R baseline.

**Decision bar, from the code:** setups on 5-minute bars decide only when the newest 1-minute bar is the bucket's last (xx:x4 / xx:x9), so the 09:50 decision needs a poll between 09:50:00 and 09:50:59 whose newest bar is 09:49. There is no catch-up of older bars (`lab_decision_buckets`); the rare exception is a symbol whose next minute has no bar. No entries before 09:50 or from 15:50: 72 decision bars a day.

## Starts
- Polling from 09:30: 12 of 17 sessions. Late but in time for 09:50: 12-04 and 12-21. **Late past 09:50: 3 of 17 (12-03, 12-17, 12-18; 18%, exact 95% range 4-43%)**, always all 10 accounts together. 09:51:30 as the limit changes nothing.
- Account-bars lost at the start: **50** (3 per account on 12-03, 1 each on 12-17 and 12-18) = 0.4% of the window's 12,240.

| Session | Schedule before the start | Created | Job start | Prep | Trade step | First poll | First decision poll | Bars lost |
|---|---|---|---|---|---|---|---|---|
| 12-03 | no scheduled trade run; first guard run landed 09:59:00 and dispatched | 09:59:24 | 09:59:28-29 | 2.5-3.8 min | 10:02:37-10:04:06 | 10:02:58-10:04:29 | 10:05:10-30 | 09:50, 09:55, 10:00 |
| 12-04 | trade cron landed 04:10, guard 03:43 (both useless) | 09:43:01 | 09:43:05-06 | 2.2-3.6 | 09:45:49-09:47:35 | 09:46:05-09:47:58 | 09:50 | none |
| 12-17 | none before 12:52 | 09:48:33 | 09:48:37-58 | 2.7-3.8 | 09:51:55-09:53:25 | 09:53:21-09:54:50 | 09:55:11-33 | 09:50 |
| 12-18 | none before 12:38 | 09:49:50 | 09:49:58-09:50:14 | 2.3-3.4 | 09:52:58-09:54:09 | 09:53:20-09:54:36 | 09:55:10-27 | 09:50 |
| 12-21 | none before 15:59 | 09:30:21 | 09:30:28-44 | 2.3-3.6 | 09:33:27-09:35:03 | 09:33:46-09:35:43 | 09:50 | none |

- The cause is the time of the dispatch, every time. Runner queue was 4-25 s and prep was normal. **No session of the 17 was started in time by GitHub's schedule**: 16 by user dispatch (Claude task or a person; the API cannot tell), 1 by our guard.
- On 12-18 a catch-up at 09:33:30 dispatched borrow-record and longhold but not trade; the trade run came 16 minutes later. The records do not show why.
- Disagreements: the 12-21 note says "started by hand 09:23"; GitHub shows the run created 09:30:21. AMENDMENTS 11 expects a 09:21 start to miss the 09:31 poll; on 12-15 and 12-16 it made 09:30:01-02 in all accounts.

## Slack and dispatch time
- Created to last account ready: median 5.7 min, range 4.8-6.6 (n = 17). For on-time days this is Trade step + the slowest measured first poll (87 s; median 24 s, n = 50), so slightly pessimistic.
- Slack to 09:50 (last account): 12-01, 12-02 63 min; 08:48-08:51 dispatches 52-57; 12-15 and 12-16 23; 12-21 14.3; **12-04 only 2.0**; 12-18 -4.6; 12-17 -4.8; 12-03 -14.5.
- To poll at 09:30: latest dispatch on the slowest day seen 09:23. **Use 09:13 or earlier** (room for one 10-minute stall such as the 10-30 pip-cache hang); 08:50 also leaves time to retry. For 09:50 alone: 09:43 on the slowest day seen, 09:33 with the stall. 0 of 17 slower than 6.6 min still allows up to 16% slower (95%), so a check-and-retry matters more than the exact minute.
- Too early also fails: before 08:00 the job exits at its window check (12-02 06:14 and 07:29 did). A job trades until start + 335 min, so any start before about 10:20 needs a successor.

## Trades and R
Baseline = 11 on-time sessions (12-02, 12-07..12-16, 12-22, 12-23); "near" = 3 before + 3 after, where they exist (4 for 12-03, 5 for 12-17 and 12-18). Whole sessions resampled.

| Trades normally opened between 09:50 and the first poll | 12-03 | 12-17 | 12-18 | Three sessions |
|---|---|---|---|---|
| 9 testing accounts, all baseline | 23 (10-39) | 10 (3-18) | 10 (3-18) | **43 (17-74)** |
| 9 testing accounts, near baseline | 23 | 8 | 8 | 39 (16-65) |
| Graveyard, all baseline | 11 | 4 | 4 | 20 (12-29) |

- [added] Scaled to how busy each late day was: 32 + 15 + 11 = 58 for the testing accounts.
- 43 trades = 0.6% of the 6,823 testing trades since 12-02. About half (21) are Setup Generator.
- **R of those trades: -6.0R, range -32 to +12 (testing, all baseline); near baseline +7.9R, range -0.9 to +16.** Letting single days vary: -53 to +28. Cannot tell from zero, and only 3 late sessions. One baseline day (12-10) carries -50R of it.
- Net version (09:50 to first poll + 30 min, minus what was really traded): testing -24 trades (-63 to +21), +1.5R (-30 to +29). The late days were busier afterwards, so no net loss of trades can be shown; that is mostly day-to-day difference, not proof of catch-up.
- Graveyard's net R (+67R) must not be read as a cost: its setups simply lost on those three mornings, spread over 10:00-10:30 and not bunched at the first polls. The ranges treat the late day itself as fixed and are too narrow for that use.
- Average R of testing trades on baseline sessions is -0.027 (-0.107 to +0.050, n = 4,603); 09:50-10:05 -0.075 (-0.405 to +0.343, n = 257). Fewer trades is lost evidence, not proven lost money.

## Other outages over 10 minutes
One: Testing B 12-14, 10:08:03 to 10:27:32 (19.5 min, 4 bars). Its job was running; the inbox traces it to a broker request that hung. Not a scheduler fault. Hand-over gaps stayed under 7 min (topic A18). No scheduler-caused outage inside a session.
