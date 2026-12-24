Educational only — not financial advice

# Independent check of T4 (dispatch path)
Scripts base.py, v1-v6.py; output recompute.txt. Own numbers (v1-v3) were made before reading the author's code; v4-v6 are follow-ups that compare with it. GitHub GETs only.

**Holds:** nearly every December number (relay 10/10 and 27/27, speeds, 6 of 902 failures, 12-02 burst, watchdog cap and gaps, 20-job ceiling, 82,691 min).

**Wrong: "0 failures in 30 sessions with November".** The November part looked only at trade.yml. The Hunch relay failed on 11-11: run 43096478204,
sent by the bot at 15:30:38 as the old loop ended, is a `startup_failure` with no jobs. The cron run behind it (43097119816, 15:37) never ran and was cancelled on 11-26.
The last Hunch commit that day is 15:30:35. The loop stayed dead to the close (about 24 min lost; research only, no orders).
- November Hunch relay: 27 of 28 hops. Any relay, 11-06..12-23: 1 failed session of 32, upper bound 14.0% (not 0 of 30, 9.5%). Hops: 1 of 79.
- Same shape as 12-07: startup failure, then the next run stuck in the queue. Two episodes in the record, so it recurs.

**For the simulator**
- `relay_record.with_november_added_sessions` 30 -> 32, failures 0 -> 1, `with_november_added_failure_ub95` 0.095 -> 0.140. December values (0/16, 0.1707) are right.
- 0/16 mixes trade and Hunch. Trade relay alone is 0/10 = 25.9% (0/24 with November = 11.7%).
- `github_side_run_faults.sessions_hit` 1 counts only 12-07. With the 12-18 checkout failures it is 2 of 17, bound 0.326 (not 0.250). A trade job begins with the same checkout step.
- A relay that lives inside its job dies with it: on 11-11 the explore1 trade job failed at 13:14 and that account had no job until another account's relay at 14:29 (76 min).

**Small differences**
- 244 user / 55 workflow_run runs include weekends; on the 17 sessions they are 238 / 53. Bot is 902 either way.
- Empty runs: 315 needs the author's rule that a scan outside its window is empty. My looser rule (no work step ran) gives 219 of 1,671 (13%), or 264 with unsaved options-watch runs. Minutes are tiny either way.
- p99 bot start 53 s (all jobs) or 55 s (without helper jobs); p99 poll gap 395 (nearest rank) or 354 (interpolated).
- 11 of the 13 watchdog-gap sessions follow the cap; 12-03 was a late start and 12-07 the stuck run.
- "No age limit" on a queued run: the list only holds runs created since midnight ET, so the block ends with the day.
