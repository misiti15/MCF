Educational only — not financial advice

# ACCEL-LEDGER: nightly prediction ledger (record only)

**Owner decision 2026-12-24 (chat, ~11:00 ET): "yes, record only".** Owner condition: *update the owner as soon as there is
anything substantial.* Source: research/accel_1222/REPORT.md (section 4) and research/accel_1222/r2/predledger/.

## What it is

Every night, after the foot race, one dated file of **early signs per seated setup** is written and locked with a sha256
hash. Nothing can be changed later without the hash breaking, so early-warning ideas can be tested fairly on sessions
that had not happened when the rows were written.

- It is **evidence only**. It never benches, kills, ranks, rotates or gates a setup and feeds nothing in trading
  (rule 26 guardrail on early-kill verdicts; FOOTRACE / RETIRE-R3 / C3-BAR2 are unchanged).
- Source: **Live** (paper run 1) closed trades, LR8 R after costs (`mcf.costs.cost_r_lr8`), deduplicated across accounts,
  plus the seat roster (`setups/<date>.json`, enabled and not benched). Only rows dated on or before the ledger date
  are used. Graveyard seats are not ledger rows (their trades still count in a setup's record, as in the backfill).
- Schema `predledger/v1`, the exact writer of the ACCEL backfill (`writer.py` here is byte-identical, code sha256
  `848c9aca2dedb60147b3e89dbd3cf219c3a8f69400adcfcdd6f1ba86f7f64757`). Columns per row: seat sessions / active
  days / trades to date, P_avg, P_wo1 (avg R without the best day), P_dayt (day-clustered t), P_crt (cluster-robust t),
  P_shrunk (C3-BAR2 shrunk estimate), P_flag (avg R <= 0 and avg w/o best day <= 0), P_short, P_rate (active-rate
  placeholder), `h` = sha256 of the row.
- Rule changes inside the record: 2026-11-12 LR8 live cost model (every row is on the LR8 basis); 2026-12-02 ARENA
  rulebook (1R = 0.125% equity, -2R per-setup stop everywhere). Every row from 12-01 on is era "arena".

## Exact command (step 7 of research/reps2/nightly.py, after step 5 foot race and step 6 C20)

```bash
git fetch -q origin 'refs/heads/mcf-data*:refs/remotes/origin/mcf-data*'
python research/accel/ledger/nightly.py --day <YYYY-MM-DD>       # ~1 min, read-only journals
git add research/accel/ledger/rows/<day>.jsonl research/accel/ledger/rows/<day>.manifest.json research/accel/ledger/rows/SHA256SUMS
```

`research/reps2/nightly.py` runs it automatically (never fatal; the block gets an FYI line or an ALERT line). The nightly
commit must include the three files above (commit date = the publication date).

Check a past date without writing anything: `python research/accel/ledger/nightly.py --day 2026-12-21 --check`.

## Outputs

| file | what |
|---|---|
| `rows/<day>.jsonl` | one locked row per setup seated on <day> outside the Graveyard (~110 kB, ~180 rows) |
| `rows/<day>.manifest.json` | n rows, sha256 over the ordered row hashes, file sha256, code sha256, journal input hashes |
| `rows/SHA256SUMS` | append-only list of file hashes |

Append-only: an existing `rows/<day>.jsonl` is never rewritten. If a rebuild would differ, the step says so and keeps
the old file. Size ~40 MB a year in git (plain JSON lines, compress well).

## Published hashes

| date | rows | file sha256 | published |
|---|---|---|---|
| 2026-12-21 | 182 | `d36f5a713d112ff8430727baace7f4167c75f2cadac9836b771de1df7fab6519` | first in commit c2db90bc96 (2026-12-23, research/accel_1222/r2/predledger/ledger/); copied unchanged to rows/ on 2026-12-24 |
| 2026-12-23 | 182 | `311fdfd12f300cd767941dd5af69c4a04c627b9946296975d842181d2e63d175` | first nightly run, 2026-12-24 |

## Erratum 2026-12-31: the 12-25 holiday was counted as a session (fixed)

- Bug: `nightly.py` took every `setups/<date>.json` roster file as a session, and the data branches hold one for
  Fri 2026-12-25 (Christmas, market closed). Fix: `seats()` now skips dates that are not NYSE trading days
  (`mcf.execution.market_calendar.is_trading_day`). `writer.py` and `score.py` are unchanged (same code sha256).
- No row file was mis-dated: there is no `rows/2026-12-25.*`, and every row's `asof` is its own session.
- Three published files carry the holiday inside two fields: `rows/2026-12-28.jsonl` (179 of 184 rows),
  `2026-12-29.jsonl` (177 of 187) and `2026-12-30.jsonl` (177 of 199) have `seat_sessions_to_date` one too high, and
  `P_rate` (the active-rate placeholder) slightly low (largest gap 0.07 / 0.06 / 0.05). P_avg, P_wo1, P_dayt, P_crt,
  P_shrunk, P_flag, P_short, trades and active days are identical. None of the three is a block anchor, so no score
  ever reads them. 12-21, 12-23 and 12-24 rebuild to their published hashes with the fix.
- The ledger is append-only, so the three published files are NOT rewritten (their hashes stand). The corrected
  rebuilds are in `rows/errata/` with their own manifests and `SHA256SUMS`; use those two fields from there.
- Anchors with the fix: 12-01, 12-10, 12-21, **12-31** (block 12-22..12-31 = 7 sessions), then 2027-01-12.
  The "matured block 12-21" print on 12-30 was the bug; that block was scored on 12-31 (`scores/2026-12-21.json`).

Adapter check (2026-12-24): rebuilding 2026-12-21 from today's journals and setup rosters with `nightly.py --check`
gives the identical file hash `d36f5a71...6519` (182 rows), so the nightly input path equals the backfill's truth
tables. 2026-12-22 was not written (the owner asked for 12-23 as the first nightly row; 12-22 is not an anchor).

## Scoring (only when a block matures; this is when the owner hears about it)

Blocks are 7 sessions, anchored every 7th session from 2026-12-01: 12-01, 12-10, 12-21, then ~12-31 (12-25 and
01-01 are holidays). The step prints `matured_block` on an anchor day. Then, outside market hours:

```bash
python research/accel/ledger/score_block.py --anchor <previous anchor>      # e.g. --anchor 2026-12-21 on ~12-31
# -> research/accel/ledger/scores/<anchor>.json (+ block_rows.csv next to score.py: scratch, do not commit)
```

`score_block.py` builds the truth tables in a temp dir from the same journals and runs the frozen backfill scorer
(`score.py`, byte-identical). Check (2026-12-24): scoring the backfill's 12-10 block with it gives exactly the published
numbers (81 scored setups, forward-BAD share 0.58, P_avg rho 0.277 / AUC 0.682 ... P_short 0.161 / 0.576).
Firm bar, fixed in
research/accel_1222/r2/predledger/PREREG.md: >= 3 ARENA blocks of the same sign, the pooled CI excluding 0 on the wider
of the setup-cluster and day bootstrap, and the wrong-flag rate on forward-not-BAD setups stated.

**Owner update rule (condition of 2026-12-24):** a matured block is "substantial" -> one short line in the evening
research report ("MCF — prediction ledger": block n, sign per predictor, firm bar met / not met), from ~19:35 ET,
after the 19:17 brief (evening-messages rule). Nothing is sent on ordinary nights. Even a met bar changes nothing by
itself: using the ledger for any decision is a separate owner question (rule 26).

Check-ins: ~2027-01-07 (first matured block 12-22..12-31 scored), ~2027-01-14.
