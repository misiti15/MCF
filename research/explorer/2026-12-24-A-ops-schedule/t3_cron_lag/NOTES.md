Educational only — not financial advice.

# T3 — what GitHub's schedule delivered, 11-01..12-23

6,923 cron times due (13 workflows, 28 cron lines, EST twins included), 938 scheduled runs. Landing = run created; it is not proof of useful work.

| Slots due | Slots | Runs | Share | Lag, best match | Shortest bound | In-order bound |
|---|---|---|---|---|---|---|
| 11-02..11-04 (3 sessions) | 389 | 117 | 30% | median 0.85 h | 0.37 h | 2.5 h |
| 11-05..11-30 | 3,108 | 359 | 11.6% | 7.4 h (95% 6.9-8.2) | 2.8 h | 9.1 h |
| 12-01..12-23 | 3,426 | 461 | 13.5% | 10.0 h (95% 6.3-14.8; max 26.9) | 4.1 h | 12.6 h |
| of which 12-01..12-15 | 2,206 | 277 | 12.6% | 14.8 h | 8.6 h | 17.3 h |
| of which 12-16..12-23 | 1,220 | 184 | 15.1% | 4.9 h | 1.7 h | 8.0 h |

Anchors (one slot a day, all bounds agree), December: store-bars 17 of 17 landed, median 9.6 h; primary-candidates 16/16, 8.9 h; tags1 17/17, 8.8 h;
discover 3/3, 7.6 h. Late, never lost.

**How it behaves.** A cron line holds one waiting fire; whatever else that line is due while it waits is swallowed. This rule explains 937 of 938 runs and leaves no fire
undelivered. It was inferred from this data, not taken from documentation. [added] Forward check with lags from the *other* workflows only: 457 runs predicted for
December weekdays, 455 landed; the only miss is 49 vs 47 on the 54-a-day lines.
- So a dense line does not get more: 54 a day -> 1.4 runs a session (2.6% of slots); 1 a day -> 0.98 (98%). More times on one line do not help while the lag is hours.
- 9 of 442 December line-sessions got nothing, all on 12-03: Wednesday's fires landed Thursday ~10:00 ET and swallowed Thursday's morning.

**One shared queue.** 93% of the lag variance is between sessions. Rank correlation between workflows 0.94-0.99 (66 pairs). Runs land in slot order 99.9% of the time.
Another workflow's lag predicts a line's lag to 0.04 h (median error, p90 0.4 h). Never draw lags independently per workflow.

**Hour, minute, weekday.** Lag shrinks through the day (Nov 05-30: 8.5 h for 07:xx ET slots, about 5.5 h for 17-18:xx). After removing session and clock time, minute marks
differ by under 0.02 h: an odd minute buys nothing. Mondays are slowest in Nov 05-30 (9.9 h vs 6.8-7.2 h, 4 Mondays); in December 13.1 h, but only 3 Mondays and the ranges overlap.
Raw share by hour/minute mostly reflects how dense the lines are, not GitHub's treatment of that hour.

**When it broke.** 11-02..11-04 lag was about 50 min. The dense guard / watchdog lines stalled from their 11:23 / 12:35 ET slots on 11-04; everything from about 09:45 ET on 11-05.
After 11-05 no weekday slot landed in under 2 h. Best sessions since: 12-17 and 12-18 (3.9 h); worst: 12-02 (26 h), 12-01 (22 h), 12-14 (21 h).
Cause unknown. The workflow edits merged 11-04 16:06 ET came after the stall had begun, so they did not start it. November is better only for its first 3 days.

**Silences with work due** (no scheduled run of any workflow; hours counted from the first due slot): 12-14 07:03 -> 12-15 04:58 (21.9 h, 203 slots; all of Monday);
12-01 11:00 -> 12-02 05:42 (18.7 h); 12-02 16:35 -> 12-03 09:59 (17.4 h); 12-10 09:23 -> 12-11 00:45 (15.4 h). 11-30, 12-07 and 12-14 had zero scheduled runs in the UTC day.
All of it was delay: the fires landed later.

**What it means for a trading start.** December: cron landed a trade or guard run before 09:30 ET inside their windows in 0 of 17 sessions (95% upper bound 16% one-sided).
A trade run landed at any time 08:00-15:55 in 5 of 17, the earliest at 10:16 ET (12-03).

## cron_model.json (for T5)
38 weekdays 11-02..12-23 (`scored` = December). `events` = what landed that ET day (minutes from midnight ET) with the three slot matches; `lag_curve` = [slot minute, lag] for slots due that session;
`line_landings_for_session` = landings per cron line, > 1440 = after midnight. Thanksgiving 11-26 is flagged, drop it. Resample whole sessions.
Landing times are facts and do not depend on the bound; the bound only matters when a pattern moves or adds a line. The shortest bound is wrong for dense lines (slots pass while a fire waits),
so use it only as the required optimistic run. 11-02..11-04 is another regime: do not mix it into a December forecast.

Limits: the API does not say which cron line started a run; the match is inferred (260 runs belong to one-line workflows, no choice of line there).
A lag near 24 h could in principle be the next day's fire; the one-line anchors rule that out (12-03 tags1 landed before that day's slot).
17 sessions with strongly linked neighbours: the intervals treat sessions as independent and are too narrow. Lines created mid-window count from their merge time.

Files: `hist.py` (cron lines over time, from a history clone of the default branch), `common.py`, `cron_lag.py` -> `results.json`, `cron_model.json`.
