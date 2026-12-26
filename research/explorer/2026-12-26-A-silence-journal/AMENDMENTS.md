Educational only — not financial advice

# A12 amendments (pre-registration critic, 2026-12-26, before any reason, recall or cost was scored). Tighten only; binding.
Code read: branch head 31f8c704. No replay was run by the critic. A11's published classes for the test days were read, so nobody here is blind to them.

**A. The replay hides what this topic measures**
1. **Every scored run, and its baseline, uses `exact=True`.** The fast path is not usable for any bar except the size of the file. `fast.py` `_gen_wrap` returns [] when
   the latest bucket has no hit, so an old-bar signal (the lost-trigger evidence) never reaches the runner; `contexts()` drops names no setup can act on, so "no eligible name" and
   every "names looked at" count would be false; the masks come from whole-day frames. If exact runs don't all fit, the missing account-days are "not run" and PASS is impossible.
2. **The harness removes faults before the runner sees them.** `account_config(as_live)` switches off a seat whose module file is missing (`_replay_missing_modules`), `ReplayFeed` / `livecal` replace
   `fetch()` (no failed batch, no revised bar), the shadow book is off, and the whole day is one process (no hand-over, no `restore`, no `flatten_only`). A bar that needs one of these is tested as in section F,
   never called "covered by the replay". The seat list comes from the frozen snapshot of the day, not from the runner's loaded setups.
3. **Live's bar holes are not in the replay.** livecal uses only `late` (a name's last bar). A bar missing in the middle (poll log `miss`; explore1 12-14 until ~14:25) is present in the replay. So B3 on 12-14 says nothing about that fault. Report per test day how many name-polls had a `miss` count that differs from the replay's; fault 6 below is the only test of it.
4. The clock is simulated: a slow patch can't change a replayed decision. B4 therefore proves "same logic", not "no effect Live". Say so beside the result.

**B. Seats and silence**
5. **Seat** = enabled in that day's snapshot after rotation (benched / away / archived are not seats). **Silent** = no `signals` row of any status for that setup, day and the account's real run id. Rows of the what-if and shadow runs don't count. Coded and IDX seats are in B2 (about 104 silent seats on the nine days: 97 lab + 7 coded).
6. **"No trigger" must be earned, never the leftover.** It needs positive proof: at least one name evaluated, and for every name the buckets add up: in-window = evaluated + skipped with a cause + swept later.
   Anything that doesn't add up is UNKNOWN. B2 also fails if UNKNOWN > 1% on any one account-day with 20+ silent seats, or if one seat gets two reasons or a reason that needs hand editing.

**C. Reasons, precedence and facts (frozen here)**
7. One reason per silent seat = the FIRST true line; all other true facts are written beside it as flags with counts, times and up to 3 names. Order:
   1 NOT LOADED (import failed, or class unknown: `_build_one` returns None with no entry in LOAD_FAILURES)
   2 WINDOW NEVER OPEN (no decision bucket could close before the day's flatten, known from the calendar; stated even when a fault happened too)
   3 SETUP ERROR (exception inside this seat's eligible / generate / mask; see 9)
   4 ROW LOST (a fresh signal passed every silent `continue` but no journal row exists)
   5 LOST TRIGGER (a signal bar no poll decided). Cause of the EARLIEST lost bar: before first poll / entries off (stale, kill, flatten-only) / no poll / thin minute / missing or late bar / born later (12)
   6 SIGNAL UNUSABLE (mask true, but every hit had an unusable stop / target or ATR <= 0)
   7 ARMED, NOT CROSSED (a coded stop entry was drawn but price never crossed; `_step` drops it without a row; A11 has no such class)
   8 NOT WATCHED (no in-window bucket of any eligible name was evaluated; cause as in 5)
   9 INPUT MISSING (a column the mask reads was absent or NaN on every evaluated bar; on some bars only = flag "input partly missing")
   10 NO ELIGIBLE NAME (names were polled, none passed `eligible`)
   11 LOOKED, NO TRIGGER (the nightly job splits it into gate off / pattern absent / never together)
   12 UNKNOWN
8. The order is a rule for display, not a cause. Watched share (evaluated / in-window name-buckets) is shown for every seat. LOOKED with a watched share under 90% carries the flag "partly watched" and is counted apart.
9. **An exception in a setup is not a one-seat event.** `_step`, `run` and `cli.py` have no guard round it: the job dies and all seats stop. The design may not add a try/except that lets
   trading go on (that changes decisions; it can only be a separate proposal). It must record the seat, then let the same exception rise. A mask column that is missing altogether (KeyError) is this case, not INPUT MISSING.
10. B1's second reader must also rule on these known drop places: `eligible` false; `_bucket_done`; `_borrow_blocked`; the refire cooldown (a lost bar silences the next good one); `max_signals_per_day`; `prefilter` and the heat setups' `n % 5` (a thin name may never be asked again); names out of `priors`, `top_n`, the in-play filter or the earnings list; `flatten_only`; job never started.

**D. Lost triggers (B7)**
11. **Unit:** seat + name + decision bucket that would have emitted a signal under Live's refire rules, given what was really emitted before it. Raw mask hits are a second table. Seats that had other rows count too; give silent seats separately.
12. **A signal with an old `bar_index` is only a hint.** It repeats at each later bucket, so count it once; and it is lost only if that name + bucket is not in an evaluated-record. `lab_bucket` keeps only the
   latest bucket per name, so the patch needs its own record. If the bucket WAS evaluated and the hit appears later (a late bar, breadth refilled), the cause is "born later", never "not polled".
   Hints alone have a ceiling: `eligible` is false after the window, so the last bar of a window (12-09 AMP 14:45, 12-11 HNGE 14:45) may never come back. An end-of-day sweep is therefore needed.
13. **Truth must not be the prototype.** It is written by another agent who has not seen the patch: bars from the session pack, masks on frames CUT at each decision bar with the breadth of that moment, and "evaluated"
   worked out from the poll log and bar times alone. It may not read the patch's file, counters, `lab_bucket`, or `r.bars`. It still shares the setup modules: say so, and don't call it proof that masks are right.
   The runner's own sweep uses the bars it held; it must cut the frame the same way (peers too), must not reuse the poll caches (`_LAB_FRAMES`, `_LAB_D5`, `_LAB_BKT`, lab_context `_CACHE`), and runs only after the flatten.
14. B7 needs all of: >= 50 true lost triggers in the pool (else "too few", not a pass); recall and false alarms pooled AND recall >= 80% on each account-day with 10+; false alarms = wrong / all claimed. The cause must also be right in >= 90%.
   For the 8 A11 missed setup-days (7 lab + BEG-GNG on explore1 12-04) the name, the bar and the cause must match A11, one by one.
   Coded setups: truth is the class called minute by minute; if the prototype can't see their lost triggers, B7 is "lab only" and those seats must read UNKNOWN, not LOOKED.

**E. Agreement with A11 (B3)**
15. **Frozen mapping.** 0 WINDOW NEVER OPEN -> 2. 1 MISSED -> 5. 2 / 3 / 4 -> 11, or 8 or 10 only if the sweep found no trigger either. 5 NOT TESTED -> not scored, listed. IDX "dip not deep enough" -> 11 (or 8 when
   its window closed before the first poll, as on 12-03). Reasons 1, 3, 4, 6, 7, 9 and 12 never agree with an A11 class: each is an error until shown by hand from the raw data that A11 was wrong, and is still counted in the 95%.
16. **B3 is too easy as written.** Of the 96 scorable lab seat-days, 83 are plain "no trigger" and 6 are the half-day calendar. A prototype that always says LOOKED and knows the calendar scores 92.7%, and 95% allows 4
   errors. So also needed: all 8 missed days named, all 6 half-day cases named, no false LOST TRIGGER beyond 5% of the 83, and the full confusion table printed.
17. **The split of LOOKED is not evidence if it reuses A11's code.** If the nightly split runs A11's gate map, its agreement is "same code twice" and carries no score. State what the runner knew by itself.
18. **"Silent in both" must not hide failures.** List every seat silent in Live but not in the replay and the reverse. Over 10% of Live's silent seats dropped = B3 fails. A missed day whose replay is not silent, or finds no lost trigger, counts as not named (no swap to another day).
19. **Days picked on the outcome.** Seven of nine were chosen for having a miss. Three more account-days join the test set, taken by the lowest sha256 of "A12|account|date" over the unused ones (Testing H, development days out):
   **testingf 12-23, testinge 12-24, testing 12-08** (35 silent lab seats, no A11 miss). Same bars, scored apart from the nine and pooled; B2, B3, B4 must hold in both groups. If not run: no PASS. No rate from the nine is quoted as typical.

**F. Same decisions, cost and restarts**
20. **B4.** First run the UNPATCHED code twice: any difference there must be explained before scoring. Then compare every column of signals and trades (order ids mapped by order of appearance), info JSON, row order, `moments`,
   `last_entry`, latches, number and order of quote / broker / data calls, and the order log. Extra calls to `eligible` or `signals` are banned inside a poll: `_moment` writes into the signal, `_bucket_done` records, and
   the caches are keyed by object. The patch is read-only on trading state; a test shows no trading line reads anything it wrote.
21. **B5.** Measured in exact mode with a real clock (`perf_counter`), per poll, on the busiest account; median AND 95th percentile added time <= 1% of the median Live poll's work time (not of the wait to the next minute; name the source). The end-of-day sweep: <= 60 s, after flatten, reconcile and the final journal push. Size = the compressed file incl. restart state, largest account-day. Memory <= 100 MB more.
22. **Restart.** Memory is lost at each hand-over, and a killed job never reaches the end of the day. The evaluated-record must be saved in small steps with the poll log; the second job merges it. Polls of the first job with no saved record are "not recorded" and block LOOKED (reason UNKNOWN, flag "record gap"); the second job may never present the whole day from its own half. The first fetch after a restart brings all bars since 09:30, so earlier hits come back as old signals: those with a journal row or a saved evaluation are not lost.
23. The test sets are opened once, after the hash of patch + mapping + truth code + fault list is saved. A bug found later is reported as a failed bar; a rerun is a second result beside the first. A development day is never counted in a bar. PROMISING also needs B2 without a hidden default (6) and rule 20's double baseline.

**G. Frozen fault list for B6** (scratch copy, exact mode, development day explore1 12-07; hook in `run_session(hook=...)` unless stated)
Each fault runs against the same clean run. The touched seats are written down from the rule in the table before the run. "Others same" = every other silent seat keeps its reason AND flags. Injected seats must be silent in the clean run,
except where the fault itself makes them silent. A fault that changes nobody is "not exercised" and must be re-aimed before scoring. All 14 must be right; one wrong = B6 fails.

| # | Fault | How to inject | Expected reason | Untouched |
|---|---|---|---|---|
| 1 | Module can't load | keep the seat enabled; point `module` at a file that imports a package that doesn't exist | 1 NOT LOADED, error text | all others same |
| 2 | Unknown class | coded seat with `class: no_such` (returns None, no warning) | 1 NOT LOADED, "unknown class" | all others same |
| 3 | Context column missing | drop QQQ from `r.fetch`'s result all day | 9 INPUT MISSING on silent seats whose mask reads a QQQ column | seats without QQQ context same |
| 4 | Stale data 10:30-11:15 | cut all bars at 10:25 for those polls | seats with a trigger lost there: 5, "entries off: stale"; window wholly inside: 8; the rest keep theirs + flag | windows that don't overlap: no flag |
| 5 | Kill switch, entries, from 11:00 | `MCF_HALT_FILE` written at 11:00 on the replay clock | as 4 with "kill switch" | windows closed by 11:00 same |
| 6 | Hole in the middle | remove one bar (a bucket's 4th minute and the next) of 50 names for all later polls | lost triggers there: 5, "missing bar"; others flag only | seats with no such name in reach same |
| 7 | Failed fetch batch | REAL `PaperRunner.fetch` with a fake data client serving pack bars; one batch raises on 2 polls in a row over 2 min apart (`last_fetch` moves on, so the bars never come back) | as 6, plus account flag "batch failed" with count; no plain LOOKED at full watched share | names in other batches same |
| 8 | Late start | first poll 10:03 | trigger lost earlier: 5, "before first poll"; window closed by 10:03: 8; else flag | windows opening after 10:03 same |
| 9 | No eligible name | one lab seat with `min_adv: 1e13` | 10 NO ELIGIBLE NAME | all others same |
| 10 | Unusable stop | GEOM "S" copy of a seat that fires, `stop_price` returns NaN | 6 SIGNAL UNUSABLE, count of hits | all others same |
| 11 | Exception inside a setup | `mask` raises on the first bar after 11:00 | that seat 3; the job ends as today; other seats 5 / 8 / 12 by coverage, never full-day LOOKED | reasons fully settled before 11:00 same; same exception with and without the patch |
| 12 | Restart at 13:05 (clean; then again as a kill -9 with the last save 10 min old) | run to 13:05, new `PaperRunner` on the same journal file, `restore`, carry on | clean: same as no restart; hard kill: "record gap" only for the unsaved polls | clean: ALL seats same |
| 13 | Row lost | `journal.record_signal` drops the rows of one seat silently | 4 ROW LOST with name and bar | all others same |
| 14 | The silence journal itself breaks | its recorder raises on every call; then its folder is read-only | all seats UNKNOWN, or no file and one log line | trades, signals and order identical to baseline (B4) |

Also with no fault: a second clean run gives a byte-identical file. A blind checker gets the 14 output files without labels and names each fault.

**H. Lead's amendments on run mode (written after timing only, before the prototype exists and before any score)**
24. **Exact mode does not fit.** Measured on explore1 12-07: 117 s and 151 s for the first two polls that close a 5-minute bar, so more than 2 hours per account-day per run. Item 1 can't be met on 12 account-days, twice.
   **This loosens item 1, so the price is fixed now: the best possible verdict is PROMISING, never PASS.**
25. **"Cached mode"** replaces it for the full days: the runner's real `_step`, `_contexts`, `eligible`, `generate`, `_enter`; no name dropped, no generate wrapper. Only the maths is cached (5-minute frames, masks, opening volume, breadth table).
   It must first equal exact mode (signals rows and, with the patch, the journal's facts) on exact runs from the open to 10:06 on two account-days, or on a fixed name subset for a whole day. What it can't show: hits "born later" from a revised bar or refilled breadth. Say so.
26. **B6 runs in exact mode on a fixed subset of about 200 names** (every name with a journal row for that account-day, SPY / QQQ / IWM / DIA, the rest by lowest sha256 of the symbol). Seats then see fewer names; that is fine for naming faults and says nothing about rates.
27. B4's double baseline (item 20): on at least two account-days; the patched-against-unpatched comparison on all that are run. Account-days not run are listed.
28. B1 is scored on catalogue A as first written against catalogue B; both were made blind. The prototype may then use both.
