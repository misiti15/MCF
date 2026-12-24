Educational only — not financial advice.

# T1 slot catalogue: 17 sessions, 12-01..12-23 (Live: GitHub Actions records + the live poll log)

Files: `slots.csv` (2,028 slots), `incidents.csv` (per session), `inbox_check.csv` (notes vs records), `results.json`, `catalogue.py` (scores),
`proof.json` + `make_proof.py` (commit times, release times, scan logs used as proof). No R, trades or signals are used here.

## On time by job
| Job | Slots | On time | Late | Missed | On time by cron alone | Who served the on-time ones |
|---|---|---|---|---|---|---|
| Trade start, per account (first poll by 09:31) | 170 | 120 (71%) | 50 | 0 | 0 | user dispatch 120 |
| Watchdog, per account (no gap > 20 min) | 170 | 40 (24%) | 130 with gaps | 0 | 0 | bot 40 |
| Session guard, every 10 min | 697 | 5 (0.7%) | - | 692 | 5 | cron 5 |
| Borrow record by 09:30 | 17 | 0 | 12 | 5 | 0 | - |
| Hunch start by 09:50 | 17 | 8 | 9 | 0 | 0 | user 4, bot 4 |
| Compass marks | 425 | 54 (13%) | 333 | 38 | 12 | user 42, cron 12 |
| Compass after close by 19:00 | 17 | 17 | 0 | 0 | 3 | user 6, cron 3, nightly task outside the workflow 8 |
| Options scans | 150 | 0 | 0 | 150 | 0 | - |
| Longhold evening mark by 19:20 | 17 | 9 | 6 | 2 | 5 | cron 5, user 4 |
| Longhold weekly plan + orders / fill check | 3 / 3 | 3 / 3 | 0 | 0 | 2 / 0 | cron 2, user 1 / user 3 |
| Longhold snapshots (display only) | 102 | 5 | - | 97 | 5 | cron 5 (43 of 102 if any status refresh counts) |
| EOD report, per account by 16:45 | 170 | 170 | 0 | 0 | 0 | bot 160, chained run 10 |
| Bar packs by 19:00 | 17 | 14 | 1 next day | 2 partial | 1 | user 13, cron 1 |
| Tags by 19:47 | 17 | 14 | 1 next day | 2 partial | 1 | user 13, cron 1 |
| Primary candidates by 19:00 | 16 | 16 | 0 | 0 | 1 | user 15, cron 1 |
| Discover, Saturday | 3 | 3 | 0 | 0 | 0 | user 3 |

Of the 50 late trade starts, 20 (12-04, 12-21) were still in time for the first entry at 09:50; 30 (12-03, 12-17, 12-18) were not.
Successor queued before the first trade job stopped: 17 of 17, shortest lead 4.6 min.

**Session bars.** Start bar (all 10 accounts by 09:31): 12 of 17 (exact 95% interval 44-90%). By 09:50: 14 of 17 (57-96%). Evening bar: 14 of 17 (57-96%); it fails on 12-01, 12-02, 12-15, each time on bar packs and tags.
**Cron alone vs rescue.** Taking one job per session (9 jobs, 152 job-days; excludes the every-few-minutes jobs), 107 (70%) were fully on time: user dispatch 67, bot 20, cron 11, nightly task 8, chained run 1.
So cron alone gave 7%. At least 7 of those 11 landed before the planned time, so they were an earlier line running very late.
**Rescue regimes, not pooled** (start bar): 12-01..03 2 of 3; 12-04..21 8 of 12; 12-22..23 2 of 2. The last one is too short to judge.

## Empty and double runs
- Empty because they came too late or too early: trade 26 of 75 runs, hunch 26 of 80, compass 27 of 122, options 58 of 106, eod 17 of 98, guard 14 of 22, borrow 13 of 48, watchdog 16 of 867. Another 45 options runs were dry runs.
- Empty on purpose (already done, summer-time twin or chained start): eod 54, borrow 23, compass 23, store-bars 16, tags 16, watchdog 4, guard 3, options 3.
- Useful work done twice: primary candidates 14 extra builds, longhold evening 16 extra runs, discover 3, EOD 10 account-reports. No sign that this did harm; no account traded twice.
- Dispatches within 2 min of each other: watchdog 231, trade 8 (all 12-02 14:08-14:12).

## What stood out
1. **The options watch has never done its job.** All 29 in-window scans since 12-03 were dispatched as dry runs (the default), so nothing was saved or mailed. 19 of them, on 13 sessions, printed an alert.
2. **The watchdog runs out before the close.** Its cap is 45 dispatches a day; several accounts start it at once, so the cap was used up early on 11 of 17 sessions. About 860 min without checks per account over the 17 sessions. The cap as cause is read from the code plus the run count, not from a log line.
   One run stuck in GitHub's queue on 12-07 blocked all later ones (108 min).
3. **A late nightly run can leave a permanently partial file.** Bar packs and tags of 12-02 and 12-15 were built mid-session and are skipped by every later run. Research already knew (input-capsule study, 12-23).
4. **Seven hunch starts missed by about 2 min** (loop at 09:51:43-09:52:03, dispatch at 09:51). Borrow is similar: its usual rescue runs at 09:33, after the 09:30 deadline.

## Owner-inbox check (agreement, not blind recall)
22 written statements checked: 16 confirmed, 6 wrong in a detail. 7 problems nobody wrote down. Both lists are in `inbox_check.csv`. Main corrections:
12-17 was not a runner queue (created 09:48:33, on a runner 2-5 s later); 12-21 was created 09:30:21, not 09:23; the 12-02 cron outage began after 16:26 ET, not 21:21.
"Not written down" = no hit in a keyword search of the 12-01..12-23 notes.

## Limits
- The API cannot tell a Claude task from a person: both are "user dispatch".
- AMENDMENTS item 4 says 16 options-watch sessions; 12-03..12-23 is 15, so 150 slots. Correction, not a rule change.
- "On time" for a compass mark also needs its backfill flag off (more than 10 min late sets it). Ignoring the flag: 57 instead of 54.
- Compass after close counts the saved table, whoever saved it. The workflow by itself did it by 19:00 on 10 of 17 sessions.
- Watchdog status is a pass / fail on gaps > 20 min; `slots.csv` lists each gap and its likely cause.
- 12-01 is before ARENA (12-02). Setup moves and HALT-SCALE (12-03) do not affect these counts.
- [added] Outside the task: nearly all long-hold weekly orders expired unfilled: 33 of 33 (12-04, one partly filled) and 36 of 37 (12-18, one of the 36 partly filled). The jobs ran on time; the cause was not studied.
