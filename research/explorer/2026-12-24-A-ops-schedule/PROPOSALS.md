Educational only — not financial advice

# Proposals from A6 (for the coordinating session; nothing here is applied)

## 1. Bar packs: never store today's bars before the close (housekeeping, one line; recommended)
`store-bars.yml` line 60: when no end day is given, use `date -d "965 minutes ago"` instead of today, so today counts only from 16:05 ET.
Also change the input text "empty = today". Counterfactual: half-day packs 2 -> 0, evening jobs on time 14 -> 15 of 17. No trading effect.
The date arithmetic is checked; the workflow has not been run. The 12-02 and 12-15 packs stay partial until someone rebuilds them (nothing overwrites a stored pack).

## 2. Second, independent trading start (owner decision; recommended)
Keep the 08:50 Claude start. Add a second one at about 09:05 that checks all 10 accounts and starts trade.yml only if one has no job.
Why: all 12 runs created by 09:21 were on time, all 5 created after 09:30 were late. A double start only waits in the queue.
Limit: both starts depend on Claude tasks and GitHub; 08:50 without an approval stop is only 2 sessions old. Also covers borrow-record (0 of 17 on time) if added to the same check.

## 3. Options watch: real or off (owner decision)
It has saved nothing since 12-02: dispatched scans use the default `dry_run: true`. Either send `dry_run=false` in the catch-up task (this sends e-mails), or switch the scans off. Leaving it as is gives no record.

## 4. Watchdog cap (runtime code; needs the usual skeptic review, after hours)
The 45-a-day cap ran out before the close on 14 of 17 sessions, and no check ran after 15:58 on any of them. Remember own sends for 10 minutes so twin sends do not use up the cap.
The same memory is needed for trade.yml: 12-02 sent 9 against a cap of 8, which left the guard unable to restart a crash after 14:12.
Also give a queued run with no jobs a 15-minute age limit; today it counts as covering every account for the rest of the day.

## 5. Relay clock P2: hold
`t5_pattern/DESIGN.md` is a sketch, **not ready even for a dry run**. First the 7 fixes in `skeptic/design.md`: one mode source, a readable heartbeat, early successor with a daily cap,
safe end time, half-day rules, end-of-day only through the existing check, fewer API calls. Then the owner reads GitHub's hosted-runner terms, and OPS-LATCH-HANDOFF is settled.
Cost: one job slot all day, about +41% runner minutes; the 20-job limit is already reached every session. Do not add more schedule lines instead (P1 is worse than today).

## Suggested backlog lines (ops)
- ops-storebars-close-guard: item 1
- ops-second-start-0905: item 2, closes most of OPS-SCHED-0847
- ops-options-watch-dryrun: item 3
- ops-dispatch-memory: item 4
