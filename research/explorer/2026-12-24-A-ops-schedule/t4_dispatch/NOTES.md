Educational only — not financial advice

# T4 dispatch path (A6). 17 sessions 12-01..12-23, times ET. Research only, nothing changed
Run: `python3 t4.py <raw dir> nov_trade_jobs.json.gz <out dir>` -> `results.json`, `dispatch_model.json` (simulator input, one record per session).

**1. Self-relay (evidence for P2).** No failure seen.
| Record | Sessions tried | Run created | Relay run took over | Old job end -> new job start |
|---|---|---|---|---|
| trade, December | 10 | 10 | 10 (100 account hand-overs) | median 3 s, max 16 s |
| trade, November 11-06..11-30 [added] | 14 | 14 | 13; on 11-06 a cron standby replaced the waiting run | median 2 s, max 8 s |
| hunch, December | 15 (27 hops) | 27 of 27 | 27 of 27 | median 3 s, max 36 s |
- December: 0 failures in 16 sessions with any relay, so the true rate could still be up to 17% (95% one-sided). With November: 0 in 30, up to 9.5%.
- The other 7 December sessions already had a trade run queued (4 cron, 3 user dispatch). All 17 had a successor for all 10 accounts.
- The first send came 12.5 s (median, max 16) after it was due. Poll gap at the hand-over: median 208 s, max 406 s (170 hand-overs, all triggers); most of it is the old job stopping and closing out, not dispatch.
- Not tested by this record: hops at night or at weekends, more than 2 hops in a row, a relay during a GitHub cron outage. A refused dispatch call leaves no run, and the hand-over logs are not kept.

**2. Created -> useful work (not queued behind another run).** First job starts after: bot 4 s median, 13 p90, 53 p99, 244 max (n 711); user 4 / 9 / 24 / 24 (n 240); workflow_run 3 / 6 / 56 / 56 (n 45).
Fresh trade start (17 runs): created -> Trade step 228 s median per account, 308 max; slowest account of a run 263 s median, 308 max. Send it by about 09:24 for 09:30.
"Created" is not "wanted": the intended time of a user dispatch is unknown.

**3. Failures and cancels.** Bot 902 runs: 6 failures, 28 cancelled. User 244: 0 and 1. workflow_run 55: 0, plus 5 skipped by design.
- 12-07 14:11 watchdog `startup_failure` (its 11 jobs ran 4 min late and passed); the 14:21 run never started and still shows "queued". While it was queued no bot watchdog was sent: 78 min without a check until a user dispatch at 15:33.
- 12-18 14:58 and 15:08: 4 watchdog runs, 6 jobs failed at checkout. The 2 job logs read show GitHub refusing connections / error 503.
- Cancels: 8 trade and 17 watchdog on 12-02 (item 4), 3 watchdog on 12-21 (twin sends).

**4. The 12-02 14:08-14:12 burst.** 9 trade dispatches, one per account about 30 s apart. Each account checks whether a run is already queued; 9 in a row did not see it.
Likely cause (inferred, logs not kept): GitHub's run list was out of date. Support: the watchdog did the same from 11:03 to 13:07 that day (129 sends; its own cap of 45 was reached at 11:43 and not noticed).
- Harm to trading: none seen. 8 waiting runs were replaced, the ninth took over; job gap 3-4 s, poll gap 193-325 s, against 92-406 s on the other 9 relay days. Each account's queue allows one running job, so no double trading.
- Hidden cost: 9 bot sends is over the cap of 8, so the guard could not have restarted a crashed session after 14:12 that day.
- The code still allows it: `run_trade` has no memory of its own send and trusts the list; the staggered re-check fails when the list is old. handover.py is the same today.
- Related hole: `account_covered` and the guard treat a queued run with no jobs as covering every account, with no age limit. A stuck run like 12-07 on trade.yml would block both the relay and the guard. Not seen so far.

**5. Caps.** Trade (8): 9 on 12-02, otherwise 0-1. Hunch (4): max 3. EOD (3): max 1. **Watchdog (45): reached on 14 of 17 sessions**, first at 11:43 (12-02), 13:16 (12-16), 13:56 (12-21).
Twin sends eat it (sends < 8 min after the previous one: 117 on 12-02, 0-15 on other days). 13 of 17 sessions had a gap over 20 min inside 09:35-16:05, 1,001 min in total, worst 177 min on 12-02.
**No session (0 of 17) had a watchdog check from 15:58 on**, when its after-flatten test begins [added]: the loops that start it end with the trade jobs (15:56-16:00). A higher cap alone would not fix that.

**6. Runner time.** 82,691 job minutes: trade 69,355 (84%), watchdog 6,284, hunch 6,214, all others 839. Empty runs: 315 of 1,671 runs (19%) but only 188 min (0.2%). The repository is public, so minutes are not billed; the job limit is what binds.
Peak concurrent jobs = **20 of 20 on all 17 days**, for 12-59 min a day (median 23), because 10 trade + hunch + 11 watchdog jobs = 22. Watchdog jobs waited for a runner 3 s median, 45 p90, 124 max (n 7,568). Trade hand-overs waited 23 s at most. Page builds are not in the count.

**7. Trade jobs.** 360 jobs, all ended "success". Those that stopped before 15:55 ran 336 min median, 340 max, against the 355 limit.

Definitions: "useful" follows AMENDMENTS item 7 step + clock only; data-branch commits were not checked here (T1 does that). Empty options-watch = no saved state or outside its windows. No candidate or bar was tested here.
Ideas for PROPOSALS (not applied): remember own send for 10 min; ignore queued runs older than ~15 min; count twins once against the watchdog cap; one watchdog run at about 15:59-16:04 from the eod-start job.
