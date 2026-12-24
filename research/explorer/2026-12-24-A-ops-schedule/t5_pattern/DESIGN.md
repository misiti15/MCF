Educational only — not financial advice

> **Coordinator note: not ready for a dry run.** Apply fixes 1-7 in ../skeptic/design.md first. Known errors below: the mode can flip from act to dry, the heartbeat cannot be read, half-day times and the 16:04 watchdog check are wrong, and some restarts can end without a successor.

# Design for P2: one relay clock (not built, not tested, nothing changed)
**Aim:** start due jobs from one table without GitHub cron. **Status:** PROMISING, needs the dry run below. **Owner reads GitHub's hosted-runner terms first** (NOTES.md).
The Claude 08:50 task stays as an independent second starter. The clock sends no orders and holds no broker keys.

## Jobs and due times (ET, market days)
| Job | First send | Re-check / re-send | Done when (proof, not a green run) | Hard stop | Sends a day |
|---|---|---|---|---|---|
| trade | 08:50 | 09:00, 09:10, 09:20, then every 10 min to 15:20 | every account has a queued or running job (`session_guard.decide`) | 15:30, half day 12:30 | max 3 |
| borrow-record | 08:52 | 09:05, 09:20 | "borrow record <day>" on mcf-data-borrow | 16:00 | 3 |
| hunch | 09:42 | every 10 min | hunch run active | 15:50 | cap 4 (shared) |
| compass marks | mark + 1 min, 09:46-15:46 | next mark fills in | row in compass/<day>.csv | 15:50 | 25 |
| watchdog | 09:36, every 10 min | - | run started < 12 min ago | **last at 16:04** | 40 (cap 45, shared) |
| longhold fill check / evening mark | 09:46 / 18:20 | +20 min | commit on mcf-data-longhold | 10:45 / 19:20 | 1-2 |
| eod | backup 16:15 | 16:30 | 10 reports on the account branches | 16:45 | cap 3 (shared) |
| store-bars | 16:10 | 16:40, 17:30 | `1min-<day>.parquet` created after 16:05 | 18:50 | 3 |
| primary-candidates | after 10 EOD reports, else 16:45 | 17:15, 18:00 | "primary candidates" commit after 16:05 | 18:50 | 3 |
| compass after close | 16:35 | 17:15, 18:00 | "compass cond stats <day>" | 18:50 | 3 |
| tags1 | once the bar pack exists | +30 min | tags/<day>.csv.gz made after the pack | 19:40 | 3 |
| longhold weekly orders | Friday 19:10 | 19:40; next session 08:50 | plan and submit events | 09:28 next session | 2 |
| discover | Saturday 10:00 | 12:00 | "discovery + backlog" commit | 20:00 | 2 |
Options watch is left out: its scans run as dry runs today; that is a separate decision.
Half day (13:00 close): trade guard ends 12:30, watchdog last at 13:04, after-close jobs 3 h earlier except store-bars (keep 16:10, matching the one-line fix). Holiday: nothing. `market_calendar.HOLIDAYS` runs to 2027, but `EARLY_CLOSES` holds 2026 only: add 2027 before relying on it.

## Untested sketch
```yaml
name: clock
on:
  workflow_dispatch: {inputs: {mode: {type: choice, options: [dry, act], default: dry}}}
  schedule: [{cron: "17 * * * *"}]        # restart only; may land hours late
permissions: {actions: write, contents: read}
concurrency: {group: mcf-clock, cancel-in-progress: false}   # one runs, one waits
jobs:
  clock:
    if: vars.MCF_CLOCK != 'off'
    runs-on: ubuntu-latest
    timeout-minutes: 345
    env: {GITHUB_TOKEN: "${{ github.token }}", MODE: "${{ inputs.mode || vars.MCF_CLOCK || 'dry' }}"}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: {python-version: "3.11"}
      - run: pip install -q pandas pyyaml
      - run: python -m mcf.execution.clock --mode "$MODE" --max-minutes 335
```
```
start = now; successor_sent = None; sent = {}          # sent: (job, day) -> times
end = next of 20:00, 01:30, 07:00, 12:30, 15:30 ET that is >= 60 min away, at most start + 335 min
every 60 s until end:
    if control file says stop: exit without a successor
    day, close = calendar(now ET)
    for job in table, if due and now < hard stop and not done(job, day):     # proof read again after every restart
        if sent in the last 10 min: skip            # own memory: GitHub's run list was out of date on 12-02
        if bot sends today >= job cap - reserve: alert, skip    # trade reserve 4, for the hand-over
        if mode == act: dispatch(job); else log("would send")
    # hand-over, early and checked
    if now >= start + 60 min and no clock run is waiting and last try > 10 min ago:
        dispatch(clock, same mode); successor_sent = now
    if now >= start + 90 min and still none waiting: alert
    write heartbeat (time, own run id, successor id, sends) to the job summary
at end: exit; the waiting run takes over. A clock that dies in its first 60 min sends nothing, so it cannot loop.
```
Never sent by the clock: trade.yml with dry_run=true, kill.yml, account-check, anything outside the table.

## Restart rules
1. Clock dies, successor waiting: it takes over in seconds (relay median 3 s; whether it does so after a crash is what stage 2 must show).
2. Dies with no successor: the trade jobs' 10-min loop starts one 09:35-15:50; the Claude 08:50 / 17:30 tasks check the heartbeat; cron last.
3. Waiting run stuck > 15 min with nothing running (11-11, 12-07): send a new one, which replaces the waiting run. If that one sticks as well, alert. Do not cancel other runs automatically.
4. In handover.py and session_guard.py, separately: ignore a queued run with no jobs after 15 min, and remember an own send for 10 min.
5. Clock fully dead: everything works as today (Claude tasks, hand-over, guard).

## Alerts (system faults only, one a day per kind)
No Trade step in all accounts by 09:20. No waiting successor 90 min after a start. Heartbeat older than 20 min during 08:30-19:45. Cap reached. An evening file missing at 18:30.
The alarm must come from **outside** the clock (Claude task or a trade job): a dead clock cannot report itself.

## Dry-run plan with a stop rule
| Stage | What | Length | Go on if |
|---|---|---|---|
| 0 | One-line store-bars fix; pure-function tests: DST Sundays, 11-27 / 12-24 half days, 12-25, stale run list, 12-07 stuck run | before anything | tests green |
| 1 | mode=dry: hops for real, only logs "would send" | 10 sessions incl. 2 weekends (about 70 hops) | 0 breaks > 20 min; every due time logged within 2 min |
| 2 | cancel a clock run by hand once at night, once on a weekend | in stage 1 | successor runs within 5 min |
| 3 | act for report jobs only (store-bars, primary-candidates, compass, tags1, borrow) | 10 sessions | evening bar 10 of 10; no job sent more than 3 times |
| 4 | act for trade at 08:50, Claude task moved to 09:05 as backup | from then on | start bar met |
**Stop at once and go back** if: a relay break covers a due time; 2 failed hops within any 50; any account gets two running jobs or a double order; trade bot sends > 5 in a day; Trade hand-overs or watchdog jobs wait > 5 min for a runner; GitHub sends any usage notice.
70 clean hops still allow a 4.2% failure rate per hop. Proof of 99% / 98% needs about 299 / 149 clean sessions, so stage 4 stays under watch and never earns "proven" in weeks.

## Rollback (about 2 minutes, no code)
Set the repository variable `MCF_CLOCK=off`, disable the clock workflow, cancel its running and waiting run (a running job keeps its old value of the variable). Existing cron lines, hand-over, guard and Claude tasks are never removed in this plan. Trading jobs already running are not touched.

## If the terms or the +41% runner time rule P2 out
P3 is next: at the close, park a tiny "morning" workflow (not trade.yml) behind an environment wait timer; it wakes about 08:50 and then dispatches trade. Test first with a report-only job: 10 timed waits, note created -> started; needs three timers (overnight, weekend, holiday) and an ET check on waking.
