Educational only — not financial advice

# B5: what the silence journal costs (frozen prototype, 2026-12-26)

**B5 FAILS.** Two of its limits are missed: file size and memory during the end-of-day sweep. Added time per poll, sweep time and data requests are inside the limits.
No setup was judged and no R was scored. The prototype files still match their frozen hashes.

| Part | Limit | Measured | |
|---|---|---|---|
| File size, largest account-day, restart notes included | 50 kB | **61.7 kB** (explore1 12-04, two jobs); 51.3 kB even with one job | **MISSED** |
| Extra memory | 100 MB | about 2.5 MB for the record while trading, but **+300 to +1,780 MB during the end-of-day sweep with 2 helpers** | **MISSED** |
| Added time per poll, busiest account (Generator 12-16) | 140 ms (1% of Live's median 14.0 s) | median 0.3 ms, 95th percentile 41 and 48 ms (two exact runs) | met |
| Same, only the 9 polls that close a 5-minute bar | 140 ms | median 18 and 23 ms, 95th percentile 52 and 55 ms, worst 73 ms | met |
| End-of-day sweep, 2 cores | 60 s | 38 to 57 s | met, thin margin |
| Extra data requests | 0 | 0 | met |

## What went wrong or stays open
1. **Size.** A normal Live day has two jobs, sometimes three (all 10 full test days had at least two; the state branches show it). The second job writes its name list again, which adds 6.5 to 10.8 kB.
   With a hand-over at 14:25: Generator 12-16 36.9 kB, explore1 12-14 57.9 kB, explore1 12-04 61.7 kB. The designer's 49.6 kB was for one job.
2. **Sweep memory.** Each helper is a copy of the trading process, and Python copies memory pages as it touches them. Two runs that did the same work took +304 and +1,758 MB, so the figure is erratic.
   Without helpers it adds 97 and 113 MB, right at the limit, and took 40 and 45 s. That is a measurement, not a changed design.
3. **Whole-poll comparison is not clean.** In exact mode with all names, both patched runs took longer than both unpatched ones: 7% to 10% (wall clock). The hooks add up to only 0.4 to 0.5 s of about 1,460 s, so they don't explain it.
   Single bar-closing polls differ by up to 66 s between two *unpatched* runs, so this method can't see 140 ms.
   A controlled repeat (300 names, one core, 5 runs each in turn, best time per poll) shows no slowdown: patched 3.8% *faster*, which is noise too. I read the 7-10% as noise from the shared machine, but have not proven it.
4. The exact runs stop at 10:31. The later hours were timed in cached mode (the hooks run the same code there).
5. The three-job days and a crash day (more to sweep) were not measured.

## Time per poll
Every hook was timed with `perf_counter`. "Busiest" = most lab seats x names among the 14 account-days whose line-up is on this machine: Generator 12-16, 28 lab seats x 5,102 names (next: explore1 12-14, 22 x 5,075).
Live's median comes from the recorded Live poll logs: time from one poll to the next, less the runner's own wait. Not every account-day of the month could be checked.

| Session replay run | Polls | Limit | Median | 95th percentile | Worst |
|---|---|---|---|---|---|
| Generator 12-16, exact, to 10:31, run 1 / run 2 | 53 | 140 ms | 0.3 / 0.3 ms | 41 / 48 ms | 71 / 88 ms |
| Generator 12-16, cached, whole day, run 1 / run 2 | 295 | 140 ms | 0.5 / 0.4 ms | 48 / 37 ms | 83 / 62 ms |
| explore1 12-14, cached, whole day | 249 | 190 ms | 6.5 ms | 59 ms | 101 ms |
| explore1 12-04, cached, whole day | 305 | 120 ms | 8.7 ms | 75 ms | 115 ms |

- Most of the cost is the save every 10 minutes (30 to 90 ms). explore1 pays more in the middle because its coded seats are asked about every name in every poll.
- One-off: 4 to 10 ms at job start, 83 to 203 ms to read the notes back after a hand-over.
- The machine was busy (load about 4 on 4 cores). The same bar-closing polls took about 1.6 times as long here as Live, so these times are more likely too high than too low.

## End-of-day sweep (real code, whole day, no extrapolation)
| Account-day | 2 helpers on 2 cores | 4 helpers on 4 cores | No helper |
|---|---|---|---|
| Generator 12-16 | 38, 57, 48 s | 28 s | 45 s |
| explore1 12-14 | 56 s | 42 s | not run |
| explore1 12-04 | 33, 42 s | not run | 40 s |

Live jobs run on 2 cores (research/ops/capacity1103), so the first column counts. It runs after the flatten and the last journal push. All sweeps finished with 0 UNKNOWN seats.
The scorer's one-process sweeps took 28 to 71 s; testinge 12-09 (71 s) was not timed with helpers. The prototype's own time limit is 240 s, four times this bar.

## Storage plan
| | Per account-day | Nine accounts, per session | Per year (252 sessions) |
|---|---|---|---|
| Today, all state branches (A2's figure, not re-measured) | | 59 MB | about 14,900 MB |
| Journal as built (mean 38.8 kB with one job + 9.2 kB for the hand-over) | 48 kB | 0.43 MB (+0.7%) | **109 MB** |
| If every day were the largest | 61.7 kB | 0.56 MB | 140 MB |
| Closing file only | 1.5 kB | 0.014 MB | 3.4 MB |

- The mean uses 10 full account-days, some picked for having a fault, and hand-over cost from 3 of them. Git's own overhead per push isn't in it. Nine accounts = Testing A-H and the Generator; Testing H was not measured.
- The restart notes are about 97% of the bytes and are useless once the closing file exists. Deleting them later doesn't shrink the branch, because git keeps history.
- If this is ever built: keep only the closing file on the branch and carry the notes between jobs another way (for example the Actions cache). That is an idea, not tested. It would meet the size limit only if the notes no longer count.

## Data requests and code
- **0 extra requests.** Broker, quote and fetch calls are the same line by line with and without the patch: three whole days (cached) and the exact morning. The sweeps made none. Signals, trades and end state were equal too.
- One extra git push a day (the closing file), not a data request.
- **Lines touched on the live path: 54 added, 3 removed** (runner 35/1, setups 7/0, cli 12/2). Plus one new file of 1,033 lines, about a third of which runs while trading.

## Runs
One frozen prototype, no revision. 4 exact runs with all names, 10 with 300 names, 4 whole days cached, 10 sweeps in 3 helper settings (2, 4, none). One hand-over time. Size of the other account-days read from the scorer's runs.
Files: `results.json` (all numbers), `measure.py`, `hooks.py`, `whole.py`, `busiest.py`, `build.py`, `pss.py`, `small.sh`, `small.py`, `live.py`.
