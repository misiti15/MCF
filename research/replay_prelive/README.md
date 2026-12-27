Educational only — not financial advice

# Pre-live Session replay records (Setup Generator batches) — record only

Owner 2026-12-27 approved: "replay each new Setup Generator (GEN) batch before it goes live and record the results only".
Nothing here blocks, changes or delays any setup. The rows are research data for a later test of whether replay can
flag bad setups before they take a seat (research/replay_filter_1227/NOTES.md: verdict NOT SHOWN, because only 1 setup
had a replay from before it went live; design in A-design/SHADOW_TEST.md and PREREG.md).

- `records.jsonl`: one row per setup per batch, append-only (never overwritten). Source **Session replay (pre-live)**,
  weight 0, never blended with Live. All R after LR8 costs on the replay's own fills.
- Made by `research/replay_prelive/run.py` on the code branch (claude/intraday-trading-system-witis4; how to run:
  research/replay_prelive/RUN.md there). Window = the 20 completed sessions strictly before the batch's live start, so
  no live session of the batch is ever inside its replay.
- `flag`: `pre-start` = recorded before the batch's first live session; `late: post-start` = recorded after it went live
  (the window is still pre-start; only the recording time is late, so the numbers could not have been seen before the
  start but were not blind to the first live sessions either).
- `replay_mode`: by default the whole batch is replayed together in one host account (every testing account runs the
  same ARENA rulebook); the batch's setups then share that host's slots and −20R halt only with each other.

Log of runs:

| Run (UTC) | Batches | Setups | Window | Flag | Commit |
|---|---|---|---|---|---|
| 2026-12-27 | GEN-WEEKLY-1220 (5), GEN-FILL-1221 (9); live from 12-21 | 14 (pooled in Testing G) | 2026-11-20..2026-12-18 (20 sessions, 11-27 half day) | late: post-start | c0a9d8ebf7 (= squash 86e0bf6a05, PR #347) |

Educational only — not financial advice.
