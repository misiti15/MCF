Educational only — not financial advice

# B6: 14 injected faults (2026-12-26)

Source: **Session replay**, exact mode, explore1 12-07 (development day), 201 names, 25 seats, 14 of them silent in the clean run. Frozen prototype, unchanged.
A replay can't show Live timing. No setup is judged and no R is scored.

**Result: 14 of 14 right by the frozen rule table. The first scoring said 13 of 14:** see fault 8.

## What went wrong or stays weak
- **Fault 8 failed my own extra check.** `expected.csv` wanted SHOP 09:52, the minute the stop order was armed. The file says 09:53, the minute the price crossed it; the clean run's journal (`armed_bar` 953) agrees with the file.
  The frozen table asks only for reason 5 and "before first poll", and both are there. I ruled it right after seeing the output. `expected.csv` is untouched and `results.json` keeps both verdicts.
- **Two branches had no case on this day:** no seat's window lay wholly inside the stale spell (fault 4), and none closed before 10:03 (fault 8). NOT WATCHED was tested only by faults 5 and 11.
- **Faults 6 and 7 needed aiming.** The first aim (PBI 10:24) was dropped before scoring: the trigger is gone from the bars left after the hole, so nobody could find it.
  Only ULT-09's two triggers survive a hole, so the 50 names got their hole at 10:49 or 11:29. In fault 7 no seat fell silent, so the lost trigger was checked in the file's list, not as a seat's reason.
- **A data hole in a thin name is partly called "thin minute".** In fault 6 this hit 2 of 18 extra missed bars for $95M+ seats, and 8 of 28 for a $20M seat. Reasons and flags were still right.
- **Four seats already carried the "missing or late bar" flag in the clean run,** so faults 6 and 7 don't test the flag there. Their counts did rise (for example 1 to 17 and 1 to 20).
- **In fault 11 the flag "setup error" also sits on healthy seats,** because their bars were missed in the poll that crashed. Easy to misread as "this setup is broken".
- **After a crash there is no file until someone builds it.** Here the test called the closing step by hand. The nightly step that should do it is not written.

## One line per fault
"Others" = silent seats that had to keep reason and flags (the blank ones are listed as touched because the fault reaches all or most seats).

| # | Fault | Expected | Got | Others unchanged | Verdict |
|---|---|---|---|---|---|
| 1 | Module can't load (LD1) | 1 NOT LOADED + error text | 1, "No module named 'numba_fast'" | 13 of 13 | right |
| 2 | Unknown class (IDX1) | 1, "unknown class" | 1, "unknown class: index_dip_bounce_v2" | 13 of 13 | right |
| 3 | QQQ missing all day | 9 on the 5 seats that read QQQ (one of them, ST7Q, had rows before) | 9 on all 5, column named | 10 of 10 | right |
| 4 | Stale data 10:30-11:15 | SR-R10F: 5 "entries off: stale"; 18 seats keep theirs + flag | same, NVDU 10:59 named | 5 of 5, no false flag | right |
| 5 | Kill switch from 11:00 | 4 seats: 5; 4 seats: 8; 15 keep theirs + flag | same | 2 of 2, no false flag | right |
| 6 | Two bars gone in 50 names | ULT-09: 5 "missing or late bar"; others flag | same, OKLO and TEM named | 5 of 5 | right |
| 7 | Real fetch, one batch fails at 10:50 and 10:54 | OKLO listed as lost, "missing or late bar"; flags; count 2 | same; every silent seat in reach shows a lower watched share | 6 of 6 | right |
| 8 | First poll 10:03 | BEG-GNG: 5 "before first poll"; 11 keep theirs + flag | same | 9 of 9, no false flag | right (first scoring: wrong, my bar) |
| 9 | No eligible name (GEN-261029-01) | 10 | 10 | 13 of 13 | right |
| 10 | Unusable stop (ULT-09) | 6, 2 hits | 6, "2 triggers" | 14 of 14 | right |
| 11 | Setup raises after 11:00 (GEN-261027-03) | 3; seats cut off: 5, 8 or 12 | 3; the rest 8 or 12, none LOOKED; same exception and trading as unpatched | 2 of 2 settled seats | right |
| 12 | Restart 13:05, clean | as without a restart | all 25 seat lines identical | 14 of 14 | right |
| 12 | Same, kill -9 (last save 12:53) | 2 seats 12 "record gap" | same; gap 12:53-13:05, the 7 unsaved polls | 12 of 12 | right |
| 13 | Rows of ST8 dropped | 4, SBIT 11:59, GFL 14:14 | same | 14 of 14 | right |
| 14 | Recorder raises | all 25 UNKNOWN, trading same as unpatched | same, one log line, 0 trading differences | - | right |
| 14 | Folder can't be written | no file, one log line, trading same | same, 0 trading differences | - | right |

**No fault:** two clean runs in separate processes gave byte-identical files (closing file and all notes). Clean patched and unpatched runs: 0 differences in calls, signals, trades, what-if and state.

## Side finding: a restart can forget a setup's daily loss stop (not caused by the patch)
In both restart runs one row differs from the run without a restart: ST7Q VKTX at 13:55 is **submitted**, where the clean run skipped it for "setup daily loss limit (open)". ST7Q had hit its limit on closed plus open R before 13:05.
`_restore_latches` in `runner.py` rebuilds that stop only from closed trades or from an earlier skip row, and there was none yet. The next job therefore trades the setup again.
I ran the same clean restart on the **unpatched** code after scoring: signals, trades, calls and state equal the patched restart exactly. So the behaviour is in today's code. Seen once, in Session replay; I did not check whether it has happened Live.

## How it was run
- `expected.csv` was written from the rule table, the seats' windows and the unpatched run, and hashed before the faults ran (`frozen_before_runs.sha256`). `score.py` was hashed too, then changed once for the fault 8 ruling. I had read the prototype's code and its designer's informal fault log, so I was not blind.
- Fault 3: IDX1 was added to the touched seats before any run, because its signal is read on QQQ.
- To fit all runs, later runs were forks of the first one and shared the live code's own 5-minute frame cache (key: name, day, bar count, last bar). Every poll, mask and look ran for real. The clean pair and the unpatched run came from three separate processes.
- Fault 7: the replay's bars went through the real `PaperRunner.fetch` with a fake client, batch size 50. All other batches matched the replay's bars at every poll.
- Fault 14's read-only folder is a path under `/proc`, because root ignores file permissions.
- Kill -9: the runner was dropped with no closing code, and its 13:03 save was deleted, so the last one was 12 minutes old.
- Runs: 20 scored (1 per fault, plus variants of 11, 12 and 14, the clean pair and unpatched), 1 extra after scoring, 4 small aim checks and 5 smoke tests on 6 names. No tuning.

## Blind check
`blind/` holds 14 files under random names, plus `clean.json.gz` for reference. Fault 12 is the kill -9 version (the clean restart has no visible trace), 14 is the version with a file.
**Give the checker only `blind/` and the fault list.** This page, `results.json` and `expected.csv` give the answers away. The key is outside this folder: `/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad/faults/key.json`.
