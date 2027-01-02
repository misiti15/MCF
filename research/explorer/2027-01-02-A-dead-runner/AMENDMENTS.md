Educational only — not financial advice

# A25 AMENDMENTS — critic review of PREREG.md (written before any scoring, 2027-01-02)

Nothing was computed: no exposure, no what-if number, no market data. Code read as it runs live
(`origin/claude/intraday-trading-system-witis4` at affd70e0, which is also the repo's default branch, so dispatched workflows run this code).
File:line references are to that branch. Verdict thresholds are NOT moved by any item below; items 17-18 say where the bars are
close to decided in advance.

## A. Definitions that do not match the code

1. **A check can rescue by two rules, not one.** PREREG counts only "first check at or after m + 15 min". The watchdog also flattens any
   exposure from flatten time + 3 min (15:58; 12:58 on the half day) whatever the status age (`watchdog.py:34, 85-87`), and a failed closing
   flatten (`:82-84`). So a death at 15:50 IS rescued by a check at 15:59. Primary D(m) = first check c with
   (c − last pushed status > 15 min, strictly: `watchdog.py:68`) OR (c >= flatten + 3 min), and c < close + 5 min (`:45, 50`).
   Show PREREG's literal count beside it. This lowers the unchecked count; it is the code, not a loosening.

2. **A check at or after the close is not a market flatten.** After 16:00 the close is an extended-hours limit 0.5% through the broker's
   last price, DAY (`alpaca_broker.py:217-220, 235-251`); it may not fill. "Flatten at the next bar's open" is wrong there. For checks
   in [close, close + 5): fill only if a later extended-hours 1-min bar trades through that limit, else carried. Report how many rescues
   depend on such a check. Bars for those symbol-days must include extended hours.

3. **"Watchdog step succeeded" is not proof the account was checked.** The step exits 0 when the broker read fails (action none, "error":
   `watchdog.py:113-115`), when outage is disabled (`:53-55`) and in mode dry (`:122-124`; mode comes from the input / repo variable,
   `watchdog.yml:55`, and is in the step name, `:98`). A check = step succeeded AND step name says "mode act" AND the log has
   `WATCHDOG ok` or `WATCHDOG FLATTENED` (`watchdog.py:121, 126`). Read the logs for at least: every check used as a rescue at the edge of
   an unchecked stretch, every check with an action, and a random 5% of the rest; report the no-op share. Skipped accounts
   (no keys / no state branch, `watchdog.yml:71-75`) are not checks.

4. **"Last status write" must be the last status PUSHED to the data branch.** The watchdog reads `status.json` from the branch
   (`watchdog.yml:95`). The runner writes and pushes it every 2 min while trading, not every poll (`runner.py:2011-2014`,
   `config/default.yaml:1045`, push in `cli.py:170-196`), so at a death the branch copy is already 0 to ~3 min old. Keep m = last pushed
   status (as PREREG says) and state that the true death is up to ~3 min later; lots entered in that gap are missed by the grid.

5. **S2 "as designed" is undefined for deaths after 15:33.** m + 25 min lands after 15:58, and after 16:05 nothing runs
   (`watchdog.py:33, 50`). Define S2 flatten time = min(m + 25 min, flatten + 3 min), then + 1 bar. Say plainly that this is the kind
   reading: the cron line fires at :55 and :05 (`watchdog.yml:26`), so by the schedule alone no check falls in 15:58-16:05 at all.

6. **The flatten is not instant.** The watchdog cancels all orders, then closes symbol by symbol, waiting up to 20 s per symbol for
   shares to be released, 3 passes (`outage.py:115-135`, `alpaca_broker.py:196-227`), inside a job with a 10-minute limit
   (`watchdog.yml:48`). With many lots open the flatten can be cut off. Report the number of open symbols at each death point, and a
   sensitivity where S2 / S3 fills are spread over N symbols x the per-symbol time seen in real 15:55 flatten logs; flag points where
   that exceeds 10 min.

7. **Overnight mark: the code does not close a carried lot at the next open.** A leftover position is adopted by the next day's
   runner (5-day look-back) and closed at that day's 15:55 flatten, with no stop all day (`runner.py:542-550, 553`);
   close-at-open is a date-scoped switch, off by default (`runner.py:597-603`). The next day's watchdog does not see it unless the
   symbol is traded again that day (`outage.py:98-100`, `watchdog.py:110-111`). Keep the 09:30-open mark as primary but label it
   "someone closes it at the open", and ADD the code-true mark: next session's flatten bar [added, +1 configuration]. The bar pull
   must cover the whole next session, not 30 minutes.

8. **12-31 has no next session yet** (next is 2027-01-04). Lots carried from 12-31 cannot be marked overnight. Count them in the carry
   share and carried notional; leave them out of overnight R and say so. 12-24 carries span four calendar days (to 12-28); Friday
   carries span a weekend. List carry counts by gap length.

9. **S1 leg details.** (a) A lot with no target has a stop leg only (`alpaca_broker.py:136-140`): no target exit in S1. (b) Stop and
   target legs are DAY and work in regular hours only: use bars after m's own bar and before the close. (c) Same bar touches both:
   stop first. (d) A lot scaled out before m holds fewer shares and a different protective order (`-p`, or none after `-u`): use
   the journal `exit_parts` for shares at m, and list `-u` / mid-close lots (legs already cancelled, DATA_MAP 6) as "no stop leg"
   rather than giving them a stop.

10. **What S1 − S0 measures.** A dead runner loses the time stop, SPY exit, breakeven / trail, scale-outs, the stale-data protect step
    and the closing flatten (`runner.py:1985, 1998-1999, 1249-1264`). It does not lose the −2R latch or −20R halt effect on open lots:
    those only block new entries, they never flatten. Break S1 − S0 down by the lot's actual exit reason so "no flatten" is not mixed
    with "no time stop".

## B. Who sends the watchdog, and what that does to S3

11. **S3 is valid for ONE account dying alone.** The 10-minute checks are sent by a loop inside every running trade job, all 10
    accounts including the Graveyard (`trade.yml:170-171`, `handover.py:152-172`); "the loop dies with the job" (`:154`). One watchdog
    run checks all 10 accounts (`watchdog.yml:43`). So if one account's job dies, the other nine keep sending and S3's actual check
    times stand. If all jobs die together (run cancelled, GitHub fault, a bad start), nobody sends; only the cron is left, which A6
    measured at about one late run a day. ADD **S3-all** [added, +1 configuration]: all accounts dead at m, no check after the run
    already queued or running at m, so S3-all = S1 after that. Report both; the verdict stays on S3 as written, with this caveat on top.

12. **The cap runs out by arithmetic, not only by twin sends.** A send needs no run queued / running and none created in the last
    8 min (`handover.py:139-142`); ten loops are staggered one minute apart (`:155-156`), so a send goes out about every 8-9 min.
    Cap 45 bot sends a day (`:57, 143-145`). 09:35 + 44 x 8 min = 15:27. So the unchecked stretch is the same late-day block every
    session (this is constants, not a measurement). Report unchecked minutes by time of day and the last-check time per session, and
    say that unchecked points are not spread through the day. Also: a watchdog run stuck queued blocks every later send
    (`:139`); list such days (A6: 12-07).

13. **Code did not change in the window.** Last changes: `watchdog.py` / `watchdog.yml` 2026-11-20 (2b6c0c30, act mode everywhere);
    `handover.py` / `trade.yml` 2026-11-21 (9b0e91ef, sends from trade jobs, cap 45); `runner.py` / `alpaca_broker.py` / `session.py`
    2026-12-01 15:23Z (9608788e, ARENA), before the first scored session 12-02. `session_guard.py`, `outage.py`, `market_calendar.py`: none
    since 11-15. No split of coverage by code version is needed. The repo variable `MCF_WATCHDOG_MODE` is not in git: read the mode
    from each job's step name (item 3).

## C. Realised deaths: the data cannot show them as written

14. **Poll gaps are the wrong detector.** Poll records sit in memory and are written in 10-minute chunks (`runner.py:2594-2602`,
    `config/default.yaml:1053`); a crash loses up to 10 min of them, so a poll gap starts before the true death and a 6-minute restart
    can look like 16. And a runner that trades fine but cannot push (push failures are logged, never fatal: `session.py:134-168`) has
    no poll gap at all, yet the watchdog sees a dead run and flattens a healthy account. Use instead: (a) the data branch's commit
    times (`status <time> (<phase>)`, one about every 2 min) as the heartbeat the watchdog really sees: gaps > 15 min inside
    09:35..flatten; (b) trade job end times and conclusions; (c) watchdog logs with `WATCHDOG FLATTENED`. Classify each event: crash,
    hang (job alive), hand-over with a late or missing successor, push failure with a live runner ("false death"). Polls stay a cross-check.

15. **Hand-overs are planned gaps, not deaths.** At its slot end the job stops with "broker-side stops stay in place"
    (`runner.py:1984-1986`; job start + 335 min, `session.py:26-27`) and all accounts hand over together. Report their length
    separately. A crash has no successor unless one is already queued: the successor is sent only by the old job 28 min before its
    limit (`handover.py:233-254`), the guard works 08:40-15:30 only (`session_guard.py:26, 47`; 12:30 on a half day) and shares a cap
    of 8 sends (`:30`; A6: 5 of 697 guard checks ran). State for each realised death what restarted it and when.

16. **Death rate: count sessions, not account-sessions.** Deaths share causes across accounts. Give events per session (n = 21) with
    the interval; with zero events give the upper bound (about 13%), never "0". "Expected cost = rate x mean difference" stays a
    labelled illustration with that interval (rule 26: no raw what-if sums).

## D. Verdict bars and bias (thresholds unchanged)

17. **PASS is close to decided by what was already seen.** A6's late-day gap (item 12) puts roughly the last 6-10 of 77 grid points
    per session in the unchecked block, and clause (b) fires on ANY single S3 path with > 10% of equity carried, out of thousands of
    points. Not logically broken, so not changed. Required beside the verdict: share of death points and of account-sessions with a
    > 10% carry, median and 95th percentile carried notional, and the same with the worst session removed.

18. **FAIL is almost unreachable.** S1 has no flatten at all, so nearly every late-day point carries its lots overnight; "no S1 path
    carries > 10% of equity" can hold only if no account ever has > 10% gross open late in the day. Say this in NOTES; realistic
    outcomes are PASS or PROMISING. Not changed.

19. **Grid points are not independent.** Neighbouring 5-minute points share the same lots and nine accounts share the same market
    day. Every percentile is also shown by session: how many sessions supply the worst 5%, the figure without the worst session, and
    a day-clustered spread (one value per session). No t-test on raw points. Also show clause (a) weighted by open risk (R at stop and
    notional), since equal-weighting points treats a one-lot minute like a hundred-lot minute.

20. **Units and basis.** (a) Account R = $ difference ÷ (0.125% of that account's equity that session); name the equity source per
    account-day before scoring (`status.json` holds the last session only). (b) Stop basis: the journal stop is looser than a moved
    stop, so S1 is biased to look worse; count lots whose actual exit was breakeven / trail so the size of the bias is known, and
    note the job logs carry `STOP <sym> a -> b` lines for all 10 accounts (DATA_MAP 5), not only Testing H. (c) LR8 is an intraday
    cost model: overnight gaps, borrow on carried shorts and corporate actions are outside it (raw bars) — caveat on every carry R.
    (d) The grid's last point is flatten time itself, when the runner is already closing: end the grid at flatten − 5 min
    (15:50; 12:50 on 12-24) or report the 15:55 / 12:55 point separately.

## Facts for the analysts

- **Thresholds:** `watchdog_dead_min` 15, stale-data flatten 30, protect 15, entry pause 5 (`outage.py:23`, `config/default.yaml:1039-1044`).
  Dead = status age strictly > 15 min AND (position on a symbol with a prefixed order today OR an open prefixed order) (`watchdog.py:56, 68-71`).
- **Watchdog window:** 09:35 to calendar close + 5 min, exclusive (16:05; 13:05 on 12-24) (`watchdog.py:33, 45, 50`). After-flatten rule
  from flatten + 3 min (`:34, 85`). Flatten time = min(15:55, close − 5 min) (`market_calendar.py:120-124`).
- **Who sends it:** each trade job's background loop, every 10 min per job, staggered 1 min by account index, until 16:06 (also on a
  half day) (`handover.py:54-57, 152-172`). Send only if no run queued / in progress, none created < 8 min ago, < 45 bot sends today.
  Cron `5-55/10 13-21 UTC` exists but barely fires (A6). One run = 10 `watch (<account>)` jobs + `hunch-start`; per-account concurrency group,
  job limit 10 min (`watchdog.yml:43-48`).
- **What dies with a runner:** its own watchdog-send loop and hand-over helper (both background processes of the Trade step,
  `trade.yml:166-172`), status pushes, unwritten poll records (up to 10 min), all trade management and the 15:55 flatten. What stays:
  DAY stop / target legs at the broker until the close (`alpaca_broker.py:132-140`), other accounts' loops, the watchdog itself.
- **Status:** written and pushed about every 2 min while trading; every ~30 s pre-open; once as `handover` or `closed` at the end
  (`runner.py:1992, 2011-2014, 2024`). Polls: every ~60 s in memory, flushed every 10 min and at hand-over / close.
- **Restart paths:** hand-over by the old job only (28 min before the 355-min limit; job stops itself at +335 min); session guard
  08:40-15:30, cap 8 shared with hand-over; a job may still start until 16:05 and from 15:50 only runs the closing flatten
  (`session.py:28-29`, `trade.yml:95`). A restarted runner rebuilds lots from the journal and broker and adopts unknown positions
  (`runner.py:284-321`).
- **Overnight:** DAY legs end at the close; leftovers are adopted next session and closed at its 15:55 flatten unless someone sets
  `close_adopted_at_open` for that date.
- **Half day 12-24:** close 13:00, flatten 12:55, watchdog to 13:05, guard to 12:30; the 45 cap is not reached before 13:00 by the
  arithmetic in item 12.
- **December changes to cap / dispatch logic: none.** Last: 11-20 (act mode), 11-21 (sends from trade jobs). ARENA runner change
  12-01, before session 12-02. The local clone is shallow (47 commits, from 12-23); dates above are from the GitHub commits API.
- **Not checked by the critic:** the value of repo variable `MCF_WATCHDOG_MODE`; GitHub log retention for early December; whether
  any December session had a watchdog flatten. Builders should confirm each first.
