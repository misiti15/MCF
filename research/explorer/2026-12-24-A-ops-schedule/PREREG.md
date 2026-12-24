# PREREG — A6 scheduled-job reliability (Explorer-A, written 2026-12-24 before scoring)

Educational only — not financial advice. Research only: no workflow, config, setup, order or scheduled-task change is made here.

**Questions.** (1) How often did each scheduled job run on time, late, not at all or twice from 12-01 to 12-23, and what started it?
(2) What did late trading starts cost in decision minutes and trades? (3) Which ONE scheduler pattern would have avoided the misses?

**Why not a repeat.** capacity1103 measured load, the 11-05 hand-over fix covers the 14:40 job limit, OPS-SCHED-0847 is an open to-do line
with no study, A18 (open) covers dead air at the hand-over. Nobody has measured cron delivery or compared start patterns.
Not a rule 26 item: this is about jobs starting at all, not about order speed.

**Seen before writing (so not blind).** Run counts per workflow and trigger; the list of start times of trade, session-guard, eod, store-bars and
primary-candidates runs; the owner-inbox notes on late starts (12-03, 12-04, 12-10, 12-17, 12-18, 12-21); workflow files. It was already
visible that GitHub's schedule lands hours late and that most sessions were started by dispatch. Not seen: cron lag distribution, slot table,
minutes lost, dispatch delays, anything in R. Because of this look, the catalogue is descriptive; only the pattern test (T5) has a pass bar.

## Data (all GET; no Alpaca bulk pull)
- `data/runs.json.gz`, `data/jobs.json.gz`: every workflow run 11-01..12-24 and every job + step time of runs since 12-01 (GitHub Actions API).
- `polls.json`: every poll time of the 10 accounts (Live), 17 sessions 12-01..12-23. 10 live journals (Live, read only).
- 12-24 (half day, still running) is not scored. 12-01 is before ARENA (12-02): shown separately in anything measured in trades or R.
- Triggers: `schedule` = GitHub cron; bot dispatch = our own workflows (guard, hand-over); user dispatch = a Claude scheduled task or a person
  (the API cannot tell these two apart; say so); `workflow_run` = chained.

## Slots and deadlines (frozen). On time = useful work started by the deadline; late = done later the same evening / session; missed = never
| Slot (ET, each session) | Deadline |
|---|---|
| trade start, per account | first poll <= 09:31 full, <= 09:50 first decision bar covered |
| session-guard, every 10 min 08:43-15:23 | each 10-min slot served within 10 min |
| watchdog, every 10 min 09:35-16:05 | no gap > 20 min between runs |
| borrow-record | by 09:30 |
| hunch start | by 09:50 |
| compass, every 15 min 09:45-16:00 + after-close | each slot within 15 min; after-close by 19:00 |
| options-watch 09:45-12:00 every 15 min + eod 16:20 | each slot within 15 min; eod by 19:00 |
| longhold slots as written in its workflow for EST | each within 60 min |
| eod report per account | by 16:45 |
| store-bars, primary-candidates | by 19:00 (before the 19:17 brief) |
| tags1 | by 19:47 |
| discover (Saturday 10:17) | same day |
A run whose job exited at its own time-window check did no useful work: it does not serve a slot and is counted as an "empty run".
Duplicate = a second run doing the same slot's work, or >= 2 dispatches of one workflow within 10 min.

## Tasks
- **T1 catalogue:** slot table per workflow and session: on time / late / missed / duplicate / empty, and which trigger served it. Check against
  the incidents written in the owner inbox (recall and disagreements).
- **T2 trade start:** per account and session: first poll, missed decision minutes between 09:50 and first poll, cause chain (cron / dispatch / runner
  queue / prep). Trades lost = that account's mean trades in the same clock minutes on on-time sessions. R shown as a range with its uncertainty,
  never a raw what-if sum.
- **T3 cron lag:** share of cron slots GitHub delivered and their delay, by weekday, hour, minute mark (:00/:15/:30/:45 vs odd) and month (11 vs 12).
  Delivered runs do not say which slot they belong to, so give both bounds: nearest earlier slot (shortest delay) and in-order matching.
- **T4 dispatch path:** created -> job start -> useful work, for bot and user dispatch; failures, cancels, startup failures, races (12-02 14:08-14:12),
  the bot cap (8 a day), and empty-run overhead in runner minutes.
- **T5 pattern test:** replay the 17 sessions with T3 / T4 inputs. **Candidates, 5, no others without an amendment:**
  P0 cron only (what we would have without rescue). P1 = P0 + earlier / denser cron lines and a run that lands early waits for its window.
  P2 = relay: one light clock job that starts due jobs from one table, passes itself on before its limit, restarted by cron or the guard if it dies.
  P3 = the previous day's last job parks the next morning's run (GitHub environment wait timer) - design + documentation check.
  P4 = outside scheduler calling the dispatch API - design; needs a token held by a third party.
  Actual (cron + Claude tasks + bot) is the baseline. Simulation: sampled per session from the observed delivery / delay record, whole sessions
  resampled (outages come in stretches), 5,000 draws, fixed seed; plus a stress run with every failure rate at its 95% upper bound.

## Verdict (one line, INFRA study)
- **PASS:** one pattern starts trading by 09:30 in >= 99% of simulated sessions AND gets the evening jobs in by deadline in >= 98%, also in the
  stress run, needs no secret at a third party, respects the bot cap, adds no order risk (a double start must queue, never trade twice), and its key
  assumption is backed by our own records, not only by documentation.
- **PROMISING:** meets the bars at measured rates but fails the stress run, or rests on an assumption we could not test.
- **FAIL:** no pattern beats Actual on both bars.
Output is a design in PROPOSALS.md. Nobody changes a workflow in this run. Anything outside this plan is marked [added] and counted.
