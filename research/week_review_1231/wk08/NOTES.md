Educational only — not financial advice

# WK-08 — four diagnostics and two small fixes (Sat 2027-01-02)

Every R figure is **Live** (journal run 1, state-branch heads of 12-31) after LR8 costs unless a line says Session
replay or 2-year screen. Rules in effect in the windows used: ARENA rulebook (12-02), HALT-SCALE-1202 (12-03),
ROT-B8 / GY-MOVE-1228 (12-28), seat fills GEN-WEEKLY-1220 / GEN-FILL-1221 (12-21), GEN-WEEKLY-1227 (12-28),
GEN-EXTRA-1228 (12-29), GEN-EXTRA-1229 (12-30). Locked block not read. No orders, no dispatches, no task edits.

| # | Item | Result | Where |
|---|---|---|---|
| 1 | New-seat defect check | **All four faithful**: 127 of 127 Live signals reproduced by the same-days Session replay (same stock, same bar); 51 matched lots, 51 identical stops and exit reasons. No fix PR. | `TABLE_new_seats.md` |
| 2 | Parent / copy overlap | 9 pairs live this week. **Above 80%: GEN-261022-05 (B) / -WB2 (C) 94%** (33 of 33 copy entries; −20.2R vs −20.0R on the shared lots) and RW6-ns2-up3-short-FD (C) / -WB2 (F) 88% (7 of 8, one session). | `OVERLAP.md`, card `../cards/WK-08-parent-copy.json` |
| 3 | `latch_counts_open.hits` = `{}` | **Real fault, reporting only.** Fixed in PR #359 (live path: yes, needs the rule-27 review). | below |
| 4 | Seat audit display + `arena_resources.json` | Done in PR #358 (live path: no). | below |
| 5 | Pre-live replay before 09:00 ET | No workflow exists for it; runbook + recorder timing in PR #361 (live path: no). One task-prompt line still needed. | below |
| 6 | Holiday sessions + catch-up check | Regression tests in PR #363 (live path: no) and on the research branch. One task-prompt line still needed. | below |

## Item 3 — the latch status after a hand-over

- What happened (Testing F, 12-31): RW7-gapdn-bounce-early-short-FD was latched on closed + open R at 14:05 ET and
  journaled 28 skips `setup daily loss limit (open)` until 14:10. The 14:13 hand-over started a new job. From 14:15
  to 15:00 the same latch journaled 23 skips as plain `setup daily loss limit`, and the status file showed
  `latch_counts_open.hits: {}`.
- Cause: `RiskManager.latch_open_hits` was kept in memory only. `_restore_latches` rebuilt the latch itself from
  the journaled skips, but not the mark that says it fired on open R.
- Effect on trading: none. The setup stayed latched; no entry got through.
- How often (`latch_label_flips.csv`): 31 setup-days and 320 relabelled skips between 12-02 and 12-31, six
  setup-days on 12-31 alone (Testing G, A, B, C twice, F), all switching at the 14:13–14:15 hand-over.
- Fix (PR #359): the restore also re-marks the latched setups whose journaled reason is the `(open)` one. It
  never latches or releases anything. Value `null` in `hits`, because the R at the latch was not journaled.
- Tie to OPS-LATCH-HANDOFF: related but not the same. That open owner item is a latch that fired on open marks
  with **no** skip journaled before the hand-over, so there is nothing to restore from and the setup is free again
  (12-17, Testing H and E; 0 signals got through). It changes latch state across a hand-over and stays with the
  owner. The PR does not touch it.

## Item 4 — who was in the way

- New report `python -m mcf.report.arena_resources` (PR #358): resource skips per account over the last 5 sessions,
  and for symbol-crowding skips "held by itself" vs "held by another setup", from the `held_by` the runner already
  journals.
- 12-24..12-31: Testing H 5 of 470 signals (1.06%): 4 lot-cap skips, all L3-gap-slope-fromopen-FD holding its own
  lots, and 1 skip held by another setup. Setup Generator 3 of 250 (1.20%), D 2 of 252, B 1 of 188, A 1 of 593, all
  held by another setup. G, C, E, F none. (The review's 5 / 435 for Testing H was a different 5-session window.)
- `docs/live/arena_resources.json` refreshed from 11-18 to 12-31 with a Testing H row. Every account is at or
  under 1.2%, far below the 5% ROT2 line, so no family cap switches on. The 1% and 5% rules are unchanged.
- Left for the main session: the seat-fill task has to run the report and paste its lines for the note to show
  the split (no task prompt was edited).

## Item 5 — replay timing

- There is no workflow, cron or dispatch for the pre-live replay: the session that builds a generator batch runs
  `research/replay_prelive/run.py` after the merge. So there was no workflow file to change.
- GEN-EXTRA-1228 was merged at 08:25 ET on its live-start day; the 70-minute replay landed at 09:35 ET.
- PR #361: `RUN.md` now says to start it from the batch's branch before the merge, due before 09:00 ET of the live
  start (latest start about 07:45 ET). `run.py` prints the estimated finish, warns `LATE START`, and adds
  `recorded_et` / `before_0900_et` to each new row. Record only; weight 0; nothing blocked.
- Left for the main session: one line in the generator batch task ("replay from the batch branch before the
  merge, done before 09:00 ET").

## Item 6 — holidays and the catch-up check

- `research/accel/ledger/nightly.py` already skips non-trading days (erratum 12-31). New test on this branch:
  `research/accel/ledger/test_nightly_sessions.py` (2 tests: 12-25 and 01-01 roster files are not sessions; anchors
  12-01, 12-10, 12-21, 12-31, 01-12). Run: `python -m pytest -q research/accel/ledger/test_nightly_sessions.py`.
- PR #363 pins the calendar function it relies on and the session guard's behaviour.
- The 12-29 duplicate (run 52597615357, 14:33 ET, cancelled, no effect) was dispatched from the Claude catch-up
  task, which looked at the morning run only. `mcf/execution/session_guard.py` already reads every trade run of
  the day; `--mode dry` is the read-only check to use. Left for the main session: point the task at it.

## Measured next week

- Replay: `before_0900_et: true` on every new row of `research/replay_prelive/records.jsonl`.
- Latch: on any day with `(open)` skips, `latch_counts_open.hits` is non-empty at the close and the reason does not
  change at the hand-over (re-run `latch_label_flips` query: 0 flips).
- Seat audit: the seat-fill note carries the "held by itself / another setup" line per account.
- Catch-up: no duplicate trade run while a relay run is live.
- Overlap: the GEN-261022-05 pair's % and R on shared lots, each Friday, until the owner answers the card.

## Tests

- #358: 1290 passed, 12 skipped. #359: 1289 passed, 12 skipped. #363: 1290 passed, 12 skipped.
- #361: 1288 passed, 12 skipped, 1 failed (`tests/test_poll_log.py::test_overhead_and_size_on_a_live_sized_universe`,
  the known timing test on a loaded machine); it passed on rerun (4 passed).
- No PR was merged; no auto-merge.
