# AMENDMENTS to PREREG (A6) — pre-registration critic, 2026-12-24, before scoring

Educational only — not financial advice. Binding where it differs from PREREG. No candidate pattern was added.
**What was looked at:** workflow files and their GitHub history, code windows, data structure (step names, job states, table schemas), file and commit
lists of the data branches, totals of runs and job end states, and the inbox notes PREREG already lists. No on-time / late / missed counts, lags, minutes, trades or R were computed.

## A. Slots and deadlines

**1. This table replaces the PREREG slot table.** All window dates are EST (ET = UTC-5). Every cron line carries an EDT twin that is *meant* to do
nothing in EST. PREREG did not separate those, so they would have been counted as misses or as wasted runs.
"Demand" = work really needed. Judge **evening** jobs on *finish*, not start: the 19:17 brief needs the file, not a started job.

| Workflow | Cron times in ET (EST) | Empty by design in EST | Demanded slot(s) → deadline | Cron slots a day (for T3) |
|---|---|---|---|---|
| trade | 07:35, 07:55, 08:35, 08:55; standby 09:15, 10:15 … 15:15 | 07:35, 07:55 (window opens 08:00) | **start, per account**: first poll ≤ 09:31 full; ≤ 09:50 in time for the first entry; later = late. Standbys: see 2 | 11 |
| session-guard | 07:03 … 15:53 every 10 min | 07:03-08:33 and 15:33-15:53 (window 08:40-15:30) | 41 slots 08:43 … 15:23, each ≤ 10 min | 54 |
| watchdog | 08:05 … 16:55 every 10 min | before 09:35, from 16:06 | per account, 09:35-16:05: no gap > 20 min, incl. 09:35 → first run and last run → 16:05 | 54 |
| borrow-record | 08:08, 09:08; retries 10:18 … 16:18 hourly | 08:08 (window opens 08:45); a retry after a good record | once, saved ≤ 09:30; later the same ET day = late | 9 |
| hunch | 08:40, 09:40; standby 10:10 … 15:10 | 08:40 (window opens 09:00) | loop step started ≤ 09:50 | 8 |
| compass | 08:45, 09:00 … 15:45 every 15 min, 16:00, 17:30 | 08:45, 09:00, 09:15, 09:30 | 25 marks 09:45 … 15:45 (**no 16:00 mark exists**), each ≤ 15 min; after-close table finished ≤ 19:00 | 31 |
| options-watch | 08:45, 09:00 … 11:45 every 15 min, 12:00; eod 15:20, 16:20 | 08:45, 09:00, 09:15, 09:30, eod 15:20 | 10 scans 09:45 … 12:00, each ≤ 15 min and never after 12:05; eod ≤ 19:00 **only on a day with a saved alert** | 17 lines, 16 distinct times (09:45 is on two lines) |
| longhold | 07:50, 08:45, 08:50, 09:45, snapshots 09:35 … 14:35 hourly, 17:20, 18:10, 18:20, 19:10 (= 00:10 UTC **next** day, Tue-Sat); Sat 10:00 | none exits on a window; 07:50, 08:45, 17:20, 18:10 are harmless twins | see 3 | 14 + Sat 1 |
| eod | 15:25, 16:25 | 15:25 (window opens 15:56) | per account, report saved ≤ 16:45 | 2 |
| store-bars | 16:40 | none | that session's bar pack published ≤ 19:00 | 1 |
| primary-candidates | 16:55 | none | build saved ≤ 19:00, started after the closing trade run ended | 1 |
| tags1 | 18:47 | none | that session's tags file saved ≤ 19:47 | 1 |
| discover | Sat **09:17** (its "10:17" comment is the EDT time) | none | same Saturday; **n = 3** (12-05, 12-12, 12-19) | Sat 1 |

A twin landing hours late can fall *inside* the window and do real work. Classify every run by the ET clock at its working step, never by the
line it came from. T3 (did GitHub deliver?) counts all lines, twins included; T1 (did the work get done?) counts demanded slots only.

**2. Trade standbys are insurance, not slots.** A job stops trading 335 min after its start, so a successor is demanded only if that lands before 15:55
(job started before 10:20). Score one line: "successor queued before the first job stopped: yes / no". The hand-over gap itself belongs to A18.

**3. Longhold "within 60 min" is wrong: the job decides its phase from the clock.**
- Evening mark: any weekday run from 16:30 to **23:59 ET**. After midnight it runs as the next day's "morning" (on a Saturday it does nothing), so
  that is a miss, not late. Planned 18:20; on time ≤ 19:20.
- Weekly orders, only 3 in the window (plans 12-04, 12-11, 12-18): plan built the same evening and orders sent between 19:00 and **09:28 ET the next
  session**. The 08:50 run is a backstop; on other days it is not demanded, and 60 min late (09:50) would miss the order window.
- 09:45 fill check: demanded on the 3 sessions after a plan, 09:31-10:45. Snapshots ≤ 60 min, display only.

**4. Start dates.** options-watch merged 12-02 11:42 ET: score from 12-03 (16 sessions). primary-candidates merged 12-02 14:24 ET: score from 12-02
(16 sessions). Everything else: 17 sessions. A UTC timestamp before 05:00 belongs to the previous ET day (a run at 00:10 UTC 12-01 is 11-30).

**5. Add "caught up after midnight" between late and missed** (store-bars, tags1, primary-candidates and compass can repair a past day). Without it a job
done at 03:00 would be called either "missed" or "late".

**6. "First decision bar covered"** = a poll at or before 09:50:00. Show 09:51:30 as a sensitivity line (the next poll in normal cadence); do not switch.

## B. What proves useful work

**7. A green run is not proof, and a successful step is not always proof** (several scripts exit politely or end in `|| echo`). Use step AND clock AND
artefact. The commit lists of the data branches and the release file dates may be read (GitHub GET only).

| Workflow (job) | Step that must have run (not skipped) | Also required |
|---|---|---|
| trade (`session (<acct>)`) | `Trade` started | a row in polls.json for that account; poll time, not step time, sets the start |
| session-guard | `Guard (dispatch trade.yml …)` success | step start 08:40-15:30 ET (outside it, it only prints a note) |
| watchdog (`watch (<acct>)`) | `Watchdog (mode act)` success | step start 09:35-16:05 ET; a dispatched run skips the window check, so check the clock. A `hunch-start` job is not a watchdog check |
| borrow-record | `Record (read-only GETs)` + `Save to the state branch` success | commit "borrow record <day>" on mcf-data-borrow. Skipped after `Already recorded?` = empty run |
| hunch | `Shadow loop …` started | a hunch commit that day on mcf-data-hunch |
| compass, marks | `Record the compass …` success, start ≥ mark + 1 min | row in compass/<day>.csv; `computed_at` ≤ 15 min after the mark, `backfilled` false. Backfilled = late, no information lost |
| compass, after close | `Nightly conditional stats …` success, start ≥ 16:00 | commit "compass cond stats <day>" (before 16:00 the step passes without doing anything) |
| options-watch, scan | `Run (market data GETs only …)` start 09:44-12:05 | `Save state` **not skipped** and a scans/ commit. Every real in-window scan writes one. `Save state` skipped = dry run (the default for a dispatch) = not useful |
| options-watch, eod | same step, start ≥ 16:00 | an outcomes/ commit, on alert days only |
| longhold | `Plan / mark …` and `Submit …` success (snapshot: `Mark / report / plan / status`) | phase by clock (3); plan or mark commit on mcf-data-longhold |
| eod (`report (<acct>)`) | `Build and email the report` + `Save the report …` success | commit "EOD report" on that account's branch, after its last trade job ended |
| store-bars | `Build and upload packs …` | `1min-<day>.parquet` on release bars-2026-12, use its created_at (a failed build is only a warning). 2-year month chunks are not a nightly slot |
| primary-candidates | `Build docs/live/primary_candidates.json` + `Save` success | started after the last account's closing trade job ended |
| tags1 | `Tag fresh sessions` + `Save tags …` success | commit adding tags/<day>.csv.gz (it is green even when the bar pack is missing: record "waited for store-bars" as the cause) |
| discover | `Mine` + `Publish` success | commit "discovery + backlog" on mcf-data |

**8. Known proof conflict, resolve before scoring options-watch:** on 12-24 the branch mcf-data-options-watch holds only a README and one commit
(12-03 13:32 ET). By rule 7 no in-window scan was ever saved. Find out from the step logs / clocks whether scans ran without saving or never ran in the
window; report it as its own line; never score those slots from green runs.

**9. Not failures, not duplicates:** a trade / hunch / watchdog / guard run cancelled while *waiting* (no steps) was replaced by a newer one in its queue: count it as
"replaced". Trade standbys, the three eod starters and the hunch standbys are doubled on purpose. "Duplicate" = two runs both doing *useful* work for one
slot (or ≥ 2 dispatches within 10 min, listed separately). Empty runs are split: "by design (EST twin / already done)" vs "came too late or too early".

## C. Confounds to state next to every number

**10. No cron line changed from 12-01 to 12-23** (checked per file). Only additions: options-watch and primary-candidates (item 4). For November in T3 use only
sessions after each line existed: hunch 11-05, compass 11-09 (17:30 line 11-19), watchdog 21:xx UTC hour 11-12, store-bars 11-17, tags1 11-23,
borrow retries 11-27. The November window change of borrow-record does not affect delivery, only usefulness.

**11. The rescue changed twice, so "Actual" is three regimes; never pool them without showing the split:** (a) 12-01..12-03 before the Claude fallback;
(b) 12-04..12-21 fallback tasks (first at 09:21 ET, hourly catch-up), 12-04 itself started by hand; starts could wait for a person's approval; (c) 12-22..12-23
after the permission change merged 12-21 10:24 ET, **n = 2**. A start at 09:21 or later is not expected to make the 09:31 poll (install + prep come first): that is schedule design, not dispatch
failure. T4 must not read "created" as "when it was wanted" for user dispatch: the intended time is unknown, only created → useful work is measurable.

**12. T2 baseline.** On-time comparison sessions from 12-02 on only, never 12-01. Rules changed inside the window: ARENA 12-02, HALT-SCALE 12-03, setup moves for 12-03,
12-09, 12-15, 12-21, poll fixes 12-11 and 12-15. So give two baselines (all on-time sessions; the nearest 3 on-time sessions before and after) and
the range. Late polls still take some earlier signals: lost trades = baseline minus actual, from 09:50 to 30 min after the first poll. Bootstrap whole sessions;
accounts on one day are one observation. State the number of late sessions; if < 5, give R only as a range with "cannot tell from zero" allowed.

**13. The inbox check is agreement, not blind recall:** those notes were read before the slots were written. Report disagreements, no recall percentage as evidence.

## D. T3 / T5: avoid circular inputs

**14. Anchor the lag on one-line workflows** (store-bars, primary-candidates, tags1, discover: one slot a day, so the match is nearly unambiguous). For the dense ones give both
PREREG bounds. T5 must be run under **both** bounds; a result that holds under only one is not a pass. A cancelled scheduled run still counts as *delivered*.

**15. No independent draws.** One GitHub outage hits every workflow at once, and trade's own lines share it. Replay each session with that session's own delivered
events. Specifically:
- **P0** = all `schedule` events + our own chains (guard, hand-over, watchdog, hunch, eod), minus every user dispatch and everything that only existed because of one.
  A scheduled guard run that found a session running *would* have dispatched under P0: count it as a start at its guard step.
- **P1** = extra lines may be credited only with what a dense line really delivered that session (guard, watchdog, compass lines), never with fresh chances.
  Model the 355-min limit: a run landing more than ~5 h before 09:30 dies before trading, and an earlier landing needs an earlier hand-over. Ten waiting trade
  jobs also hold ten runners.
- **P2** = use the record of our own bot hand-overs (trade, hunch) for each hop; the clock must survive nights and weekends or be restarted by something that is not
  itself cron-only. Count its starts against the caps in code: trade 8, hunch 4, eod 3, watchdog 45 a day.
- **P3** = check in code, not only in documentation: the guard and the hand-over count a run with status `waiting` as an active session, so a parked run would **switch off the
  guard**, and check whether a parked job holds the account's queue place. We have no records of a wait timer, so P3 cannot be more than PROMISING.
- **P4** = design only, cannot PASS (needs a third-party token).
Runner limit: 10 trade jobs + 11 watchdog jobs exceed 20 at once; report runner queue separately from GitHub schedule lag.

## E. Verdict

**16. The PASS bar cannot be reached with 17 sessions; say so in advance.** One bad session of 17 = 94%, so the replay can only say 17 of 17 or "misses the bar". Zero
failures in 17 still allows a true failure rate up to 16% (95% one-sided); with all 37 sessions since 11-02 (one a half day), 8%. Showing ≥ 99% needs about 299 clean sessions, ≥ 98% about 149. So:
- 5,000 draws do not add evidence. Report **k of 17 with its exact 95% interval** first, the simulation second.
- The stress run stays, with the upper bound taken per *session*, not per run or per account (these are not independent).
- **The best verdict this study can give is PROMISING.** PROMISING = 17 of 17 on both bars in the replay, under both lag bounds, plus the PREREG conditions on secrets, caps and
  order risk, and the untested assumption named. PASS would need a forward trial, whose length goes in PROPOSALS.md.
- Gap closed: a pattern better than Actual that misses a bar is **FAIL (improves, misses the bar)**. "Beats Actual" = worse on neither bar and better on at least one.

**17. One definition for each bar, per session.** *Start bar:* all 10 accounts have their `Trade` step started by 09:30 **and** a first poll ≤ 09:31 (PREREG used two different times);
show the 09:50 version beside it. For simulated starts use created → first poll from T4. *Evening bar:* all of eod (10 accounts), compass after-close, store-bars,
primary-candidates and tags1 useful by the item 1 deadlines (primary-candidates scored from 12-02; options eod and longhold reported, not in the bar). Dependencies count: tags1 cannot finish before
store-bars. If Actual's evening bar fails mainly because of tags1, show the bar without it as a sensitivity line, not as the verdict.

**18. Order safety is a design check, not a statistic:** for each pattern name the queue (`mcf-trade*` group) that stops a double start from trading twice, and what happens to a third run
(GitHub keeps only one waiting run per group and cancels the older one).
