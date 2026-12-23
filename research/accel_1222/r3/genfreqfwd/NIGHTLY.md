# GENFREQ nightly step: design (PROPOSAL for the owner, not applied)

Educational only — not financial advice. Research only: no orders, config, setups, rotation, seat or footrace change.

## Where
Step 7 of `research/reps2/nightly.py`, after the data branches are fetched and AFTER step 5 (footrace) and step 6
(C20), so it can never delay or change the footrace plan. Alternative: its own workflow after the nightly.

```python
def genfreq_step(day: str) -> str:
    try:
        from research.accel.genfreq import nightly_step as G      # files from this folder
        return G.main(["--day", day, "--repo", str(ROOT), "--ledger-dir", "research/accel/ledger",
                       "--runs-glob", "research/generator/**/*.json"])
    except Exception as e:                                         # isolation: one line, never raises
        return f"GENFREQ step error (isolated): {type(e).__name__}: {e}"
```
`G.main` itself also catches everything and returns one line (tested: a corrupt ledger line returns an
"isolated" error line with exit code 0).

## What it does each night
1. **Guard (append-only).** Every file in `research/accel/ledger/SHA256SUMS` must re-hash to its recorded value and
   every row hash must verify; otherwise it writes and scores nothing and reports which file changed.
   Tested: flipping one digit of one `P_rate` -> "changed genfreq-2026-12-22.jsonl; row hash ...:0".
2. **Write.** New generator picks (run files under research/generator/) with no frozen row get one, using the frozen
   OFFSET / B_fs (FROZEN.json) and the run file's exact screen day-rate. One file per day, never rewritten, its hash
   appended to SHA256SUMS. Tested: a run file with 1 known + 1 new pick -> 1 row; same day again -> 0; next day -> 0.
   **The committed file is the timestamp**: it must be committed the same night, before the pick's first seat.
3. **Score** on calendar dates only (12-31, 01-11, 01-21, 02-01, 02-10, 02-22, 03-03, 03-12, 03-23, 03-31):
   `adapter.py --branches` (git show of each account's journal.db and setups/<date>.json, read-only) then `score.py`
   -> `scores/score-<day>.json`, `scores/rows-<day>.csv`, `scores/history.jsonl` (the bar is evaluated once; later
   runs are marked POST_FINAL_DESCRIPTIVE).
4. **Output.** One line for the inbox (not the owner's evening message unless a FINAL result exists, per the
   evening-message rule).

## Dry run (measured, 1 CPU via `taskset -c 0`, this machine)
- Full chain (adapter over all 10 account journals 10-06..12-21 from git refs + scorer + guard): **40.5 s**
  (adapter 37.1 s, of which most is `git show` of the journal blobs). Production nightly uses `--lo 2026-12-22`, so
  the join is smaller; journal reading dominates either way. Under the 2-minute target.
- Adapter vs accel/truth on 10-06..12-21: 9,481 setup-dates, 46,526 trades: seated / active / trades identical on
  every row, R within 0.0013 (rounding). ARENA window alone: 3,101 rows identical, 5.8 s from local files.
- Scorer mechanics test (scratch `mechanics/`, NOT evidence: offset and baseline were estimated on overlapping
  labels): runs end to end, bootstrap CIs, calibration bins, status logic.

## Needs from the owner
- Yes / no (with any condition) to publishing the two hashes (PUBLISH.md) and to this nightly step.
- Nothing else: no queue-order change is proposed here. If the bar is met, a queue-order question goes to the
  Decision Desk with the numbers; low-rate candidates keep a guaranteed seat path (playing-time rule).
- Small generator fix worth considering (code PR, owner approval, outside market hours): write `all.days` for every
  pool/pick row. gen_pool_1222/pool.csv lacks it, which forced the weak per_day mapping for all 200 pool candidates.
