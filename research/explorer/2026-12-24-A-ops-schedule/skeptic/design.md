Educational only — not financial advice

# Skeptic review of the P2 relay-clock design and the one-line store-bars change (A6)
Read: t5_pattern/DESIGN.md + NOTES.md + simulate.py, trade / guard / watchdog / hunch / eod / compass / longhold / store-bars workflows, handover, session_guard, watchdog, runner (restore), market_calendar, longhold runner. Nothing was run on GitHub or changed. Checks: `design_runs_check.py`, `design_successor_window.py`.

## Bottom line
- **Orders: no double-trade path found.** Dec 1-23, Live, 10 journals: 11,415 submitted signals, 0 repeated broker order ids, 0 repeats of the same setup + symbol + signal time.
- **The clock as written is not ready to build, not even as a dry run.** Seven defects need fixing first (below). None is a reason to drop the idea; the grade PROMISING stands, with the plain reading "17 of 17 is by construction".
- **The one-line change is sound** and is the only part ready to go to the owner now.

## Must fix before a dry run
1. **The clock can silently flip act -> dry (or dry -> act).** The hourly cron line lands in the same queue and replaces the waiting successor. A cron run has no `mode` input, so it takes `vars.MCF_CLOCK || 'dry'`. An act clock then becomes a dry clock at the next hop with no failure shown. The same happens to a restart sent without a mode. Fix: one source of truth (the repository variable), no mode input, print the mode in the heartbeat.
2. **The heartbeat cannot be read from outside.** It is written to the job summary: that is uploaded when the step ends (up to 335 min later) and no read API was found (second-hand search result). Every outside alarm and restart rule 2 rest on it. Fix: use the run list (is a clock run in progress, how old), plus a small heartbeat file on its own branch. That needs `contents: write`; the design asks only for read.
3. **No successor in the first 60 min of each hop.** Five hops = about 5 h a day with nothing queued. A checkout failure there (6 of 11,785 jobs since 12-01 failed, all at checkout, all 12-18) ends the chain. A 07:00 hop that fails at startup leaves only the Claude 08:50 task to start trading. Fix: send the successor after about 5 min; to stop fast loops use a minimum age for the sender and a daily cap (for example 12).
4. **The chain can end by itself.** With "end at least 60 min away" and "send from minute 60", 55 of 1,440 possible start minutes (3.8%) leave 10 min or less to send, a few leave none. Normal hops are not affected, restarts are. Fix: 90 min, and always try once more before exit.
5. **"After-close jobs 3 h earlier" on half days breaks two jobs.** Longhold decides from the clock: before 16:30 it does a fill check, not the evening mark, and orders go only from 19:00. Moved to 15:20 / 16:10 it would build no weekly plan. Compass conditional stats do nothing before 16:00 and never store a half day, so its proof never appears: 3 wasted sends and a false alarm. Fix: keep longhold at its normal times; drop the compass table on half days; last compass mark 12:45.
6. **Weekly orders are not always Friday.** The code uses the last session of the week (12-24 is a Thursday). Fix: `rebalance_due`, not the weekday. The 08:50 next-session run is a backstop.
7. **EOD must go through `decide_eod` with `auto=true`.** The table sends it at 16:15 by the clock alone. If an account is still closing (its flatten may retry to 16:05, then it reconciles), a green early EOD makes the later eod-start skip. Without `auto=true` existing reports are rebuilt and Testing H's e-mail goes out again.

## Must fix before stage 4 (trade starts)
8. **Restart rule 2 needs a change in handover.py that no stage contains.** Today's 10-min loop starts only the watchdog. The simulation already credits this loop with reviving the clock from 09:35. It runs beside live trading: outside market hours, tests, separate skeptic review.
9. **Restart rule 3 has no actor at night.** "Nothing running" means the clock is dead, so it cannot see it.
10. **A stuck trade run still blocks everyone.** `decide` counts a queued run with no jobs as covering all 10 accounts, without an age limit. The clock reuses it, so it inherits the hole (seen on watchdog 12-07). The 15-min age rule is a precondition, not a side item.
11. **Account list and calendar.** Guard passes "which keys exist" flags; the clock has none, so an account without keys would look missing all day. Without broker keys `market_open_today` answers "open" on every holiday: use `is_trading_day`; a surprise closure is then not seen (harmless for trade, which exits by the broker clock).
12. **Cap 45 for the watchdog is already used up on 14 of 17 days (T4).** A clock watchdog at 16:04 would be refused. Even if sent it is too late: created -> check takes 48 s median, 91 s p90 (n 8,386), over 60 s in 34%; the check stops at 16:05:00. Send at 15:59 and 16:01 with 2 reserved sends (half day 12:59 / 13:01). It would also be the first time the act-mode after-flatten check really runs beside the runner's own retry: test that pair in the drill first.
13. **Request budget.** GitHub's token limit is 1,000 calls an hour for the repository (search result quoting the docs), shared with the hand-over and guard. The sketch re-reads every proof every 60 s: my estimate 6-8 calls a minute in session, up to about 15 while 10 EOD reports are pending (= 900 an hour). Exhaustion would block the hand-over. Fix: check own memory first, read proofs every 5-10 min, stop below 300 calls left.

## State at the hand-over (OPS-LATCH-HANDOFF)
- Closed-R stops and halts are rebuilt from the journal. A stop fired on **open marks** with no skipped signal journaled is lost: the marks live in memory only (`_latch_last`). 12-17: 2 such stops, 0 signals let through.
- The clock does not cause this, but the design never mentions it and says only that broker orders are read back. A start at 08:50 hands over at about 14:25, leaving about 85 min of entries after it; a 09:21 start about 52 min. On-time days already hand over at 14:17-14:27, so no new exposure against a normal day. List it as a known open item and settle it before stage 4.

## Runner slots
All 17 sessions touched 20 of 20 jobs. Median time at the limit is 23 min a day; one permanent extra job makes it at least 29 min (12-02: 59 -> 82). Trade hand-overs waited 23 s at most so far. Acceptable, but the stop rule (> 5 min wait) should be 60 s for trade.

## Rules
- Rule 26: no conflict (job starts, not order speed). PROT-13 covers the hand-over: changes 8 and 10 need its restart drill and >= 98% of decision minutes. Moving the Claude task and building the clock need the owner. "Consistency over churn" argues for the one-line fix now and the clock later.
- GitHub's terms are a real open question; I agree they come first.

## The one-line change
Clock arithmetic re-checked for 8 times: 16:04 gives the day before, 16:06 gives today, 02:30 / 03:00 give the finished session, Mondays after both 2026 clock changes are right. Explicit dates and the month chain are untouched. Limits: a manual run with today's date can still store a partial pack; a no-input run before 16:05 now means "yesterday" (update the input text); 12-02 and 12-15 stay partial and nothing overwrites them. 14 -> 15 of 17 is one session: the gain is no more damaged files, not a proven better rate.
**Smaller than the clock for the trading start:** keep the 08:50 task and add a second independent send at about 09:05 (a second run only queues). This covers a failed first send with no slot, no terms question and no code. Needs the owner; 2 of 2 so far is too few to judge.
