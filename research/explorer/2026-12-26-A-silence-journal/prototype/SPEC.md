Educational only — not financial advice

# Silence journal: specification (A12 prototype, frozen design)

**What it is.** Once a day, one plain reason for every seat that wrote no signals row. While trading, the runner only takes notes it already has in its hands.
After the closing flatten it goes once over the bars it held, and writes one small file. It changes no decision. **Design only: nothing is merged, and no setup is judged by it.**

## 1. Reasons (first true line wins; amendment 7)
| n | Reason | True when | Who sees it |
|---|---|---|---|
| 1 | NOT LOADED | seat enabled in the day's frozen line-up, but no setup object was built; text = import error, or "unknown class" | `Silence.__init__` compares the line-up with the built list and reads `setups.LOAD_FAILURES` |
| 2 | WINDOW NEVER OPEN | the first bar it may decide closes at or after the day's flatten time | sweep, `runner.flatten` (half days included) |
| 3 | SETUP ERROR | an exception rose inside this seat's eligible / signals; the job ends as today | `Silence.error` reads the seat from the traceback; the exception rises again |
| 4 | ROW LOST | a signal passed every silent `continue`, or an order exists, but this seat has no signals row | `passed_on` notes against the journal |
| 5 | LOST TRIGGER | a trigger on a bar no poll decided (causes below), or "born later" | old-bar signals + sweep |
| 6 | SIGNAL UNUSABLE | the pattern was there, every hit had no usable stop / target | `LabStrategy.unusable` |
| 7 | ARMED, NOT CROSSED | a coded stop entry was drawn, price never crossed it while the order was good | `not_crossed` + sweep |
| 8 | NOT WATCHED | at least one eligible name, but not one in-window bar was looked at; detail = the main cause | the looked-at record |
| 9 | INPUT MISSING | a column the mask reads was absent or empty on every bar looked at (also when the SPY / QQQ bar was missing at every deciding poll) | sweep, `inputs()` |
| 10 | NO ELIGIBLE NAME | polls ran in the window, no name passed the seat's filters (volume, list, gap, rank) | sweep |
| 11 | LOOKED, NO TRIGGER | **earned, not left over**: names looked at, every missed bar accounted for and swept, nothing found | sweep |
| 12 | UNKNOWN | record gap, job ended before the window did, sweep unfinished, class unknown, or the journal itself broke | sweep |

Causes of a missed bar, tested in this order: poll ran but the bar had not arrived = **missing or late bar**; polls ran with entries off = **entries off: stale / kill switch / flatten only**
(or **setup error** for the poll that crashed); hole between two jobs = **record gap** (never called lost); **before first poll**; two or more minutes gone in a name that prints at least 95% of minutes, or a failed
fetch batch = **missing or late bar**; the bucket had no trade in its 4th minute, so a later bar decided it and no poll came = **thin minute**; else **no poll**. A bar that WAS looked at but shows a trigger later = **born later**.
If the poll ran and other seats looked at the name but this one did not, its own filter said no: not counted as missed.

**How "no trigger" is proven.** A lab setup recomputes its whole day at every look. A trigger on a bar nobody decided therefore comes back at the seat's next look at that name, as an old-bar signal that the runner throws away.
So: (a) a missed bar with a later look and no such signal is proven empty by the live code itself; (b) an old-bar signal is asked again on the bars cut at that minute (the setup's own `eligible` and `generate`);
(c) bars after the seat's last look on a name have no later look, so the sweep computes them. Any missed bar that is none of these makes the seat UNKNOWN.
One limit follows: a lab setup without refire shows only its first hit of the day per name. A missed hit hidden behind an earlier hit (traded, or with an unusable stop) is not a lost trigger under Live's rules and is not reported.

## 2. File
`silence/<day>.json.gz` on the account's data branch; JSON lines: a head line, one line per seat, then all lost triggers. No clock and no run time inside, so the same day gives the same bytes.
Fields: `n` / `why` reason (0 = HAD ROWS), `detail`, `ex` up to 3 names, `rows`, `names` eligible names, `bars` [to decide, looked at], `watched` share, `missed` counts by cause, `lost` [lost, born later], `flags`, `market` range of the market columns it read, `partly`.
`LOOKED` with `watched` under 0.9 carries the flag "partly watched" and is counted apart. Name-bars are counted per 5-minute bucket (lab) or per minute (coded).
Real lines are marked (R), taken from development replays or injected faults on them; the others are the format only (F).
```
# 1 (R)
{"seat":"RW6G1-ns2-up3-vwap2sd-short","n":1,"why":"NOT LOADED","rows":0,"detail":"ModuleNotFoundError: No module named 'no_such_package_a12'"}
# 2 (F)
{"seat":"X","n":2,"why":"WINDOW NEVER OPEN","rows":0,"detail":"first decision 13:00, flatten 12:55","names":882,"bars":[0,0]}
# 3 (R)
{"seat":"CWT04-backside-lh-a15-short","n":3,"why":"SETUP ERROR","rows":0,"names":83,"bars":[660,571],"watched":0.865,"missed":{"setup error":78,"thin minute":11},"detail":"ValueError: injected","ex":[["AEHR","11:05"]],"flags":["partly watched","record ends 11:05","setup error"]}
# 4 (R)
{"seat":"NM1-cwt09-g10-vwaploss-short","n":4,"why":"ROW LOST","rows":0,"names":165,"bars":[8400,7534],"watched":0.897,"missed":{"thin minute":860,"missing or late bar":6},"ex":[["AAOX","11:34"],["BEX","11:34"],["BHF","12:39"]],"flags":["missing or late bar","partly watched"]}
# 5 (R, no fault injected)
{"seat":"GEN-261029-09-RangeExpge1p6-Since950ATRlem0p43-OPEN-BRvwgt0p5-hold-short","n":5,"why":"LOST TRIGGER","rows":0,"names":1733,"bars":[15454,14202],"watched":0.919,"missed":{"thin minute":1247,"missing or late bar":5},"market":{"breadth":[0.339,0.654]},"lost":[1,0],"detail":"thin minute","ex":[["ENSG","10:20","thin minute"]],"flags":["missing or late bar"]}
# 6 (R)
{"seat":"NM1-cwt09-g10-vwaploss-short","n":6,"why":"SIGNAL UNUSABLE","rows":0,"names":165,"bars":[8592,7726],"watched":0.899,"missed":{"thin minute":860,"missing or late bar":6},"detail":"12 triggers","ex":[["AAOX","11:34"],["BEX","11:34"],["SOXL","11:34"]],"flags":["missing or late bar","partly watched"]}
# 7 (F)
{"seat":"X","n":7,"why":"ARMED, NOT CROSSED","rows":0,"names":20,"bars":[2000,1040],"watched":0.52,"missed":{"no poll":960},"flags":["partly watched"],"ex":[["ABC","09:49"]]}
# 8 (R)
{"seat":"NM-ETF-late-dip-di-long-WB1","n":8,"why":"NOT WATCHED","rows":0,"names":8,"bars":[104,0],"watched":0.0,"missed":{"entries off: kill switch":104},"detail":"entries off: kill switch","flags":["entries off: kill switch","partly watched"]}
# 9 (R)
{"seat":"GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short-WB2","n":9,"why":"INPUT MISSING","rows":0,"names":82,"bars":[1065,1037],"watched":0.974,"missed":{"thin minute":28},"detail":"qqq_fo"}
# 10 (R)
{"seat":"LD3-st2-idxturn-t05s1-long","n":10,"why":"NO ELIGIBLE NAME","rows":0,"names":0,"bars":[0,0]}
# 11 (R)
{"seat":"LD1-ns1-breadthup-t05s1-long","n":11,"why":"LOOKED, NO TRIGGER","rows":0,"names":1164,"bars":[24395,23214],"watched":0.952,"missed":{"thin minute":1162,"missing or late bar":19},"market":{"breadth":[0.162,0.517]},"flags":["missing or late bar"]}
# 12 (R)
{"seat":"CWT04-backside-lh-a15-short","n":12,"why":"UNKNOWN","rows":0,"names":83,"bars":[4564,4271],"watched":0.936,"missed":{"thin minute":124,"missing or late bar":3,"record gap":166},"detail":"record gap","flags":["missing or late bar","record gap"]}
```
Notes for a restart: `silence/<day>/<HHMMSS>.json.xz` (raw LZMA, settings `silence.XZ`; read them with `Silence.restore`), written once each, with the poll log (every 10 minutes, and at hand-over / close / error): polls and their state, a bitmap per bucket of the names looked at, seats per name and per bucket, exceptions to that, coded seats' polls, old-bar signals, passed signals, errors.

## 3. Hooks (line numbers in the patched files)
| Where | What it hands over |
|---|---|
| `execution/runner.py:287` | line-up, built setups, load failures; made last in the constructor |
| `execution/runner.py:291` | the only gate: catches every error, returns None into trading |
| `execution/runner.py:307` | day; merge what earlier jobs saved |
| `execution/runner.py:814` | a fetch batch that failed: first minute asked, poll minute, names |
| `execution/runner.py:1385` | poll time, entries on / stale / kill / flatten only, late SPY / QQQ bars; before the three silent returns of `_step` |
| `execution/runner.py:1429` | signal on a bar that is not the latest, at the point where it is dropped |
| `execution/runner.py:1439` | stop entry drawn, not crossed so far |
| `execution/runner.py:1535` | coded seat asked about a name in this poll |
| `execution/runner.py:1543` | the name's finished bucket record (bucket, set of seats), just before the runner replaces it |
| `execution/runner.py:1570` | signal passed every silent `continue` (in `_mark`) |
| `execution/runner.py:2040` | exception out of `step`; then `raise` |
| `execution/runner.py:2659` | with every status: save if 10 minutes passed, or at hand-over / close |
| `strategies/setups.py:596` | lab hit without a usable stop / target (set made at `strategies/setups.py:469`) |
| `cli.py:196`, `cli.py:222` | push the folder with the status; set the folder |
| `cli.py:233` | dead job: push the notes, then the same exception |
| `cli.py:246` | closing sweep, after the final push |
All go through `PaperRunner._sil`: any error of the journal is caught, printed once, and switches it off for the day (all seats then read UNKNOWN). No hook calls `eligible`, `signals`, the broker, or a data source; none returns a value trading reads.
`Silence` holds a pointer to the runner but only reads it. One trading function was split without changing it: `LabStrategy._signal` now calls `_make_signal` and notes a `None`.

## 4. When it runs in the job (`mcf/cli.py`)
Notes go out with every status push (`silence` added to the paths). After flatten, reconcile, what-if, the day's review and the last journal push: `runner._sil("finish")`, then one more push of `silence`.
On an exception, one extra push of the saved notes, then the same exception. This push happens only on a job that is already dead; it can delay the red cross in Actions by some seconds.
The sweep works on copies (contexts, setups, cache tables put back) in up to 4 forked helpers, with a time limit of 240 s; names not reached make their seats UNKNOWN. It makes no data request.

## 5. Restarts and dead jobs
- Second job: `restore` merges all saved notes before its first poll. Its first fetch brings all bars since 09:30; old triggers with a row or a saved look are not lost.
- Clean hand-over: the last file ends with `handover`; nothing is missing. Killed job: the last file has no ending, so the time from its last saved poll to the next job's first poll is a **record gap**; bars in it block LOOKED (UNKNOWN, flag "record gap").
- No job reaches the flatten (crash with no successor): there is no closing file. The nightly job must build it: a runner object as the replay makes it (dummy broker, that day's priors, the journal), `silence.dir` set, `restore(day)`, full-day bars in `_step_bars`, `finish()`. Without that step the day shows "no file", never a reason.

## 6. What the nightly offline job must do
The runner states only LOOKED, NO TRIGGER, plus the day's range of each market column the seat read (`market`). It cannot know whether the market gate or the stock pattern was missing, because a mask is one yes / no.
Nightly split, for reason 11 only: evaluate each condition of the module apart on the recorded bars and call it **gate off** (market or calendar condition false on every bar in the window), **never together** (each true somewhere, never on the same bar) or **pattern absent**.
The only existing condition map is A11's (`gate_map.csv`); using it means the split agrees with A11 by construction, **so it earns no credit in B3**. A seat whose conditions can't be separated stays plain LOOKED. The split must not touch reasons 1-10 and 12.

## 6b. How to run it in the replay rig
Set `r.silence.dir = <own folder>` in the hook (harness never runs `cli.py`). After the session, also after a crash: `r._sil("finish", workers=0)` for the real code only, or inside the session `finish(workers=0, reuse=True)` to use the rig's frames; both gave the same lines.
`r.silence.lines` holds the file's lines. In the "lost" rows the cause "born later" is NOT "a bar no poll decided": keep those rows apart when scoring B7. Times are the start minute of the deciding 1-minute bar.

## 7. What it can't see
- Whether a mask is right: it asks the same setup code as trading.
- A bar it never got. A quiet stock and a lost bar look alike under 95% printed minutes, so a small data hole in a thin name reads "thin minute".
- What a missing bar would have shown: triggers in bars the runner never held are flagged as unwatched bars, not found.
- "Born later" on a name looked at until the end of its window, when the change comes after the last look.
- Polls of a killed job after its last save; a job that never started; a name that never entered the priors, was cut by the universe, earnings or in-play filter (counts exist elsewhere).
- A coded class it does not know: UNKNOWN. Known: index dip, BEG-ORB, BEG-GNG, ORB20, SR, intraday momentum. For coded seats a filter that depends on rank is taken as it stood at the last poll.
- Which name an exception hit, if the exception is outside eligible / signals (context build, broker): then it is an account-level `job_error` in the head line and the seats read by coverage.
- Shadow and what-if rows (not seats). Lost R (never estimated).

## 8. Tests to write if it is ever built
1. Signals, trades, order log and state identical with the journal on, off, and raising on every call. 2. No trading line reads `silence`, `unusable` or `_sil`'s result (AST test). 3. `_decisions` equals `lab_decision_buckets` bar by bar on random bars with holes.
4. Save, restore, compare the whole record; same with a cut in every 10-minute slot. 5. One synthetic seat per reason 1-12, and per cause. 6. The precedence order, two facts true at once. 7. The filters in `static()` equal `LabStrategy.eligible` on every lab seat of a day.
8. The hint rule: full sweep of every missed bar and the short sweep give the same lost list. 9. `coded_minutes` equals the window each class really uses (breaks when a class changes). 10. Same day twice: same bytes. 11. File size and poll time limits. 12. Half day, first poll after the window, no polls at all, empty line-up.
13. `finish` leaves runner state, `_LAB_FRAMES`, `_LAB_D5`, `_LAB_BKT` and the context cache as they were.

## 9. Measured on development days only (Session replay; free to look at, no bar is scored here)
Failures and weak spots first.
- **File size is right at the limit.** explore1 12-07: closing file 1.7 kB, restart notes 47.9 kB (31 files), together 49.6 kB against 50 kB. The notes figure is the same record re-saved in the final format, not a new full run.
  The notes grow with the number of names under $5M volume that some seat may trade; an account with more seats (the Generator) was not measured and may be over. The first two formats took 242 kB and 106 kB. To shrink: delete the notes once the closing file is pushed.
- **Sweep time depends on free cores.** Real code, 3 helpers, shared machine: 42 s (explore1 12-07) and 37 s (testingd 12-22). A day where many names lose their last bars (crash, long gap at the end) sweeps more. The first version, which swept every missed bar, took 144 s with 2 helpers.
- Helpers copy memory as they work; the parent grew by about 60-180 MB at the end of the day. During trading the record itself is under 1 MB plus up to 10 minutes of buffered notes.
- Code size: 54 changed lines in three trading files plus one new file of 1,033 lines. That is a lot to review for a notebook feature.
- Not exercised on a development day: reasons 2 and 7 (no half day, no BEG-ORB / ORB20 seat). They have only the code path.
- Speed was taken in cached mode with a real clock around every hook call, not in exact mode: median 8 ms and 95th percentile 55 ms per poll (explore1), 2 ms and 36 ms (testingd), saves included. Live's median poll worked 24 s (explore1 12-07) and 21 s (testingd 12-22), from the poll logs (gap between polls less the runner's own wait), so 1% is about 210-240 ms. The scored test must repeat this in exact mode.

What held.
- explore1 12-07 (Session replay, 25 seats, 14 silent): 13 LOOKED + the index-dip seat LOOKED at 63% watched, 0 UNKNOWN; 7 lost triggers, all on seats that also had rows. testingd 12-22 (22 seats, 13 silent): 12 LOOKED, 1 LOST TRIGGER (thin minute), 0 UNKNOWN; 6 lost triggers in all.
- The short sweep (hints + last bars) and the full sweep of every missed bar gave the same lost triggers on explore1 12-07, and the same seat lines. Replay-cache sweep and pure sweep: same lines on both days.
- Runner state and shared caches were the same before and after `finish`. Notes read back gave exactly the same record (both days, and a random test of 145,113 name-buckets). `_decisions` equalled `lab_decision_buckets` on 15,473 random bars.
- ~200 names, cached mode, explore1 12-07: patched and unpatched gave the same calls, signals, trades, what-if and state, also with the journal raising on every call and with a folder it can't write.
- Informal fault runs by the designer (13 kinds, cached mode, not the scored test): each touched seat got the expected reason; a clean restart at 13:05 changed no seat. In the "hole" fault some of the 50 names print under 95% of minutes and read "thin minute" instead of "missing or late bar".
- Exact mode, 200 names, whole day (explore1 12-07), final version: same seat lines and lost triggers as the first version's full sweep; 0.9 ms median and 24 ms 95th percentile per poll (200 names, so not a speed result). A full-size exact run was not done.
- Two runs of the same day gave byte-identical closing files.

## 10. Development log (all configurations tried)
Reason logic, 3 versions (2 revisions of the 3 allowed). **v0**: full sweep of every missed bar. **v1**: a failed input check makes one seat UNKNOWN instead of the whole file; flag "window cut by the early close"; input check works when the replay wraps a module.
**v2** (frozen): old-bar signals as proof, sweep only after the last look; unusable hits counted only on bars the seat had to decide. Result on explore1 12-07 unchanged against v0.
Notes format, 5 versions (same content): 242, 106, 60, 57.5, 47.9 kB. Size settings tried on the way: 3 name orders, 2 list limits, 1 change limit, 6 packers. No other configuration was run.
Informal faults 1-6, 8 and 9 ran on v0; 10-14 on v2. Fault 7 (failed batch) ran only as a small test of the real `fetch` with 6 invented names: both failed batches were noted and the 3-minute hole was found.
Educational only — not financial advice
