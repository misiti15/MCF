Educational only — not financial advice

# T5: which start pattern would have avoided the misses? (17 sessions, 12-01..12-23)
`python3 simulate.py <raw dir>` -> `results.json`. **Actual is measured (Live, GitHub records). Every other row is Simulated** from T3 landing times and the T4 dispatch record (corrected values). No R or trade counts are used, so setup and rule changes (ARENA 12-02, HALT-SCALE 12-03, moves) do not enter. The rescue setup itself changed 12-04 and 12-22.

## Verdict, by the pre-registered rule
**P2 (relay clock) = PROMISING**, the highest grade 17 sessions allow (AMENDMENTS 16). PASS is not reached: the stress run fails.
P0 = FAIL. P1 = FAIL (worse than Actual on both bars). P3 = at most PROMISING, not tested (no wait-timer record). P4 = cannot pass (token at a third party).

Read this next to the grade:
- **P2's 17 of 17 is by construction.** December had no failed relay, so the replay has nothing to fail on. It is not proof.
- With the one failed relay found in November (Hunch, 11-11; 1 hop of 79) P2 starts on time in only **94.7%** of simulated sessions: under the 99% bar.
- Night, weekend and long-chain hops have never been tried here. That is the untested assumption.

## Replay: k of 17 sessions
| Pattern | Start bar (10 accounts by 09:31) | By 09:50 | Evening bar |
|---|---|---|---|
| Actual, measured | 12 (exact 95% 44-90%) | 14 (57-96%) | 14 (57-96%) |
| P0 cron only | 0 (0-20%) | 0 | 1 (0-29%) |
| P1 strict (guard, watchdog, compass landings credited, early runs wait) | 7 (18-67%) | 7 | 9 (28-77%) |
| P1 generous [added] (any cron landing of any workflow credited) | 9 (28-77%) | 9 | 11 (38-86%) |
| P2 relay clock | 17 (80-100%) | 17 | 17 |
| P3 parked run, timer **assumed** exact | 17 | 17 | 17 |
| P4 outside caller, **assumed** punctual | 17 | 17 | 17 |

Both lag bounds: landing times are facts, so P0, P1 strict and P2 do not depend on the bound. For *moved* cron lines they do [added]: one single-time line per hour round the clock would start 15 of 17 (best match), 16 (shortest), 15 (in-order), still short of the bar, always missing 12-14. This gives cron fresh chances, which AMENDMENTS 15 forbids for the verdict.

## Simulated, 5,000 draws of whole sessions, seed 20261224
| Pattern and input | Start | Evening | Both bars (99 / 98)? |
|---|---|---|---|
| P2, December relay record (0 failures) | 99.9% | 100% | yes |
| P2, all relay records (1 of 79 hops) | 94.7% | 98.9% | no |
| P2 stress (relay 17.1% a day, run faults 32.6% a session) | 78.5% | 96.6% | no |
| P2 stress, trade relay record only (25.9%) | 68.8% | 95.0% | no |
| [added] P2 with successor queued 3 h early and re-sent; relay break assumed away | 99.9%; faults at stress 98.9% | 100% | yes; no |
| P3 assumed timer: December / 1 of 32 parkings fail / stress | 99.8 / 96.8 / 81.9% | 100% | yes / no / no |
| P4 assumed punctual / stress (16.2%) | 99.8 / 82.8% | 100% | yes / no |
Draws add no evidence: they restate the inputs. Zero failures in 17 still allows 16% (about 3/n).
Model: 5 hops a day (20:00, 01:30, 07:00, 12:30, 15:30 ET). A dead clock comes back only at a real guard-line cron landing >= 82 min later, or through the trade jobs' own loop 09:35-15:50. A run fault is an episode of 14 or 82 min (the two seen in 17 sessions) at a random time 08:30-20:00.

## Pattern by pattern
| | P0 | P1 | P2 | P3 | P4 |
|---|---|---|---|---|---|
| One fault that stops everything | late cron | late cron (one shared queue) | GitHub Actions outage; a broken clock queue; workflow disabled | Actions outage; one failed parking = next morning lost | Actions outage; caller down; token expired or leaked |
| Who restarts it | nobody | nobody | queued successor, trade loop in session, cron, Claude 08:50 task | next closing run (a day later), Claude task | caller's own retry |
| Runner minutes | none extra | up to 3,000 a day (10 trade jobs waiting from 04:30) | 1,440 a day; +41% a week on 4,864 a session | about 2 a day | 0 |
| Job slots of 20 | 0 | 10 | 1 (peak wanted goes 22 -> 23) | 0 | 0 |
| Queue (one running + one waiting) | as now | as now | own group `mcf-clock` | park a separate small workflow, never trade.yml | as now |
| Bot cap (trade 8 a day) | 0-1 | 0-1 | 1-3 + 1 hand-over; the 12-02 burst alone was 9 | same as P2 | a personal token is not counted as bot: no cap protects us |
| Half days, holidays | in the scripts | same | reads `market_calendar.py` | timer is a fixed number of minutes: weekend and holiday need their own | caller must know |
| DST | UTC twins | same | works in ET | one shift a year each way: 60 min wrong unless the woken job re-checks ET | caller's timezone |

**Double start cannot trade twice.** trade.yml gives each account its own queue (`mcf-trade`, `mcf-trade-testing`, `mcf-trade-gen`, ...; `cancel-in-progress: false`): the second run waits, a third replaces the waiting one, the running job is never cancelled.
On take-over the runner reads the day's broker orders by prefix, rebuilds fired signals and lots, and adopts leftovers (`_restore_from_broker`, `_restore_lots`, `_adopt_orphans`). Order ids are fixed per setup, symbol and day (plus signal minute). Seen on 170 account hand-overs without a double trade.
Kill flag: it lives on branch `mcf-control` and every run reads it, so a clock start does not undo a kill. Two remaining risks: a manual dry run could replace a waiting live run; and the queue names must never be changed.

**Code trap (P3):** `ACTIVE` in session_guard.py includes `waiting`. A parked **trade** run would make the guard and the hand-over believe every account is covered. (Their list starts at midnight ET, so a run parked the day before would be missed instead. Either way: do not park trade.yml.)

**GitHub terms: a real open point.** GitHub's terms, as shown by search, bar hosted-runner use that is unrelated to producing, testing, deploying or publishing the repository's software, and use that is a disproportionate burden on its servers (serverless computing is the example). A job that sleeps around the clock is closer to that line than what runs now. An account-level block would stop trading too. The owner should read the terms before P2 or P3 is built. P3 uses almost no runner time.

## Smallest change
**One line in store-bars.yml (line 60):** default end day = "today" only from 16:05 ET, otherwise the day before.
```
- end=$(TZ=America/New_York date +%F)
+ end=$(TZ=America/New_York date -d "965 minutes ago" +%F)
```
Counterfactual with the runs that really happened: evening bar 14 -> **15 of 17** (12-15 fixed), partial packs 2 -> 0. 12-01 and 12-02 would still be late, not damaged. It does not touch trading. Date arithmetic checked for four clock times; the workflow itself was not run. Packs already stored for 12-02 and 12-15 stay partial until someone rebuilds them.

**There is no one-line fix for the trading start.** What decided it was when the run was created: all 10 sessions created before 08:52 and both created at 09:21 were on time; all 5 created after 09:30 were late. The 08:50 Claude task without an approval stop (since 12-22) already does this: 2 of 2, too few to judge. Keep it, whatever is built.

## Documentation claims
docs.github.com could not be opened from here (blocked host). The points below come from search results that quote those pages: **read second-hand, not opened**.
| Claim | Source | Our own record |
|---|---|---|
| Cron can be late; under high load queued jobs may be dropped; the top of the hour is worst | [events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) | late: yes, median 10 h. Minute mark: no effect seen |
| Cron switches off after 60 days without activity in a public repository | same page | not seen; the repository is active |
| A timezone field for cron exists (preview in the server edition) | same page | not tried; would not cure the delay |
| workflow_dispatch from GITHUB_TOKEN does start a run | [GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token) | confirmed, 902 bot runs |
| One running + one waiting per group, newer replaces the waiting one; `queue: max` keeps up to 100 | [concurrency](https://docs.github.com/en/actions/concepts/workflows-and-actions/concurrency), [changelog](https://blog.github.com/changelog/2026-05-07-github-actions-concurrency-groups-now-allow-larger-queues/) | replacement confirmed (12-02); `queue: max` never used |
| Wait timer 1-43,200 min, not billed, free plan only in public repositories | [environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) | never used |
| Job limit 6 h, 20 jobs at once on the free plan, run limit 35 days including waiting | [limits](https://docs.github.com/en/actions/reference/limits) | 20 reached daily |
| Hosted-runner terms | [terms](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features) | - |
**Unverified:** how exact the wait timer is; whether a waiting job holds its queue place or a job slot; how long a run may wait in a group.

## Limits
17 linked sessions. Startup faults come in clusters: on 11-11 and 12-07 the next run stuck too, so a simple backup in the same queue fails with the first. Fault times and lengths rest on two episodes. The clock's own crash rate is unknown. A request GitHub refuses leaves no record. 82 min is an upper limit of the cluster length, not a measurement. [added] rows are extra and decide nothing: P1 generous, hourly lines, early successor, one-line fix.
