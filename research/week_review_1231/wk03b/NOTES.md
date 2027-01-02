Educational only — not financial advice

# WK-03b — journal archive DRY RUN on a copy of the Graveyard journal — 2027-01-02

**Verdict: PASS, with one honest condition.** Moving rows dated before 2026-12-01 out of the Graveyard `journal.db`
takes it from 80.1 MB to 32.0 MB (bar ≤ 40 MB) and every reader total is identical — but only when readers open the
archive files together with `journal.db`. Readers as they are today read `journal.db` alone and would lose the
October–November record. So the archive cannot be applied before a small reader change is merged.

Nothing was applied to any state branch. All copies were deleted after the run. Source of every number below: **Live**
journals on the state branches as of the 2026-12-31 session (`origin/mcf-data*`, read-only `git show`); R is on the LR8
cost basis unless it says "raw". No rule / config change is involved in any figure (row counts and sums of the same
rows, before vs after).

## 1. What was done (scripts in this folder)
1. `git show origin/mcf-data-graveyard:journal.db` → scratch copy (80,121,856 bytes, sha256 4c9ad434…).
2. `archive_dryrun.py`: rows with session date before 2026-12-01 in `trades` (date), `signals` (day), `orders`
   (created_at) copied byte-for-byte, same ids, into `journal_archive_2026-10.db` and `journal_archive_2026-11.db`;
   deleted from the main copy; `VACUUM`; a small `archive_manifest` table (file, month, row counts, sha256) added to
   the main copy. `runs` (3 rows) is copied into each archive, not moved. `sqlite_sequence` is kept, so new ids
   continue at 56,723 / 69,835 / 25,895 (no id is ever reused).
3. Proof nothing changed: archives + main, re-joined in id order, hash (sha256 over every column of every row) to
   exactly the original `trades`, `signals` and `orders` tables. Running it twice gives byte-identical archive files.
4. `compare_readers.py`: the real reader code (no copy of its logic, no simulator) with only the Graveyard
   `git show …:journal.db` answered from the local file. Three scenarios: A original, B archived main with readers
   unchanged, C archived main + archives through an archive-aware open.

## 2. Sizes (MB = 1,000,000 bytes)
| File | Size | Rows (trades / signals / orders) |
|---|---|---|
| original `journal.db` | 80.1 | 56,722 / 69,834 / 25,894 |
| **main `journal.db` after archive + VACUUM** | **32.0** | 15,693 / 21,568 / 10,279 |
| `journal_archive_2026-10.db` | 5.8 | 6,145 / 6,161 / 2,547 |
| `journal_archive_2026-11.db` | 40.3 | 34,884 / 42,105 / 13,068 |

- Integrity check of the main copy: ok. Open orders among moved rows: 0. Open trades among moved rows: 0. Run time 1.3 s.
- Each state push stores a new compressed copy of `journal.db`: 14.8 MB today, 5.4 MB after the archive (zlib level 6).
  The Graveyard branch had 80 `journal.db` commits on 12-31 alone, so the archive also cuts repository growth by about
  two thirds for this branch. (GitHub reports the repository at about 26.7 GB.) Archive files are written once a month
  and never change.
- Steady state with "archive everything older than the previous calendar month": the main file holds at most about two
  months. At 1.43 MB a session that is about 59 MB on 01-29 and about 34 MB after the February archive (projection,
  not a measurement). It stays under the 85 MB warning unless Graveyard volume grows by more than about 40%.

## 3. Reader totals — A original vs B (readers unchanged) vs C (archive-aware)
| Reader | Figure | A original | B main only | C main + archives |
|---|---|---|---|---|
| c20 (`read_journals` + `build`) | lots, all accounts | 49,368 | 37,712 | 49,368 |
| | total R, all accounts (LR8) | −6,960.28 | −5,229.33 | −6,960.28 |
| | Graveyard lots | 16,463 | 4,807 | 16,463 |
| | Graveyard total R (LR8) | −2,277.87 | −546.92 | −2,277.87 |
| | Graveyard P/L $ (broker fills) | −10,627.42 | −522.82 | −10,627.42 |
| | Graveyard P/L $ after costs (pnl_adj) | −14,861.95 | −1,823.94 | −14,861.95 |
| footrace (`live_trades` + `build`) | rows / total R (LR8) | 49,368 / −6,960.28 | 37,712 / −5,229.33 | 49,368 / −6,960.28 |
| | exit / archive / retire lists | 4 / 1 / 7 | 4 / 1 / 6 | 4 / 1 / 7 |
| leaderboard (Graveyard, `Journal` + `scorecard.leaderboard`) | setups / trades | 137 / 16,463 | 78 / 4,807 | 137 / 16,463 |
| | total R (raw r_multiple) / P/L $ | −1,394.54 / −10,627.40 | −274.63 / −522.81 | −1,394.54 / −10,627.40 |
| arena_reps | trades / signals / shadow days | 49,389 / 138,443 / 2,781 | 37,733 / 101,314 / 2,593 | 49,389 / 138,443 / 2,781 |
| shadow_calib (Graveyard rows) | rows | 1,471 | 1,100 | 1,471 |
| restart reads (12-31: today's signals, today's trades, open orders) | realized R raw / P/L $ | −23.1571 / −91.85 | −23.1571 / −91.85 | −23.1571 / −91.85 |

- **C vs A: identical in every reader** — not only the totals: the full `c20.json`, `footrace.json`, leaderboard and
  `arena_reps.json` documents and the trade frames hash the same (`reader_diff.json`).
- **B vs A: different, as expected.** With unchanged readers 81 of 316 C20 setup rows and 82 of 137 Graveyard
  leaderboard rows change, one RETIRE-R3 candidate drops off the list, and 1 of the 15 Graveyard foot-race leaders
  changes. The TOP30 C20 order does not change (it is non-Graveyard). This is why the reader change must come first.
- The live runner's restart (`runner.restore`) reads only today's signals, today's trades and open orders, all of which
  stay in the main file: identical in A and B. That is evidence, not the restart drill PROT-13 asks for.

## 4. The reader change the archive needs
- One helper, e.g. `mcf.journal.connect_full(path_or_branch)`: open `journal.db`; if it has an `archive_manifest`,
  fetch / open each listed `journal_archive_<YYYY-MM>.db` from the same folder or branch, `ATTACH` it, and put TEMP
  views named `trades`, `signals`, `orders` (archives first, then main, ordered by id) in front of the tables. Every
  existing unqualified `SELECT` then returns exactly the old rows. With no manifest the helper does nothing, so it can
  be merged and run for days BEFORE any archive exists (old and new behaviour are the same file read).
- Where it has to be used: the 12 `git show <branch>:journal.db` sites in `mcf/` (shadow_calib, arena_reps, daily_post,
  footrace, c20, inactive, team, intraday, reconcile_pl, blueprint, replay/export, replay/store), 3 workflows
  (t1x, t2-diag, tags1), 2 scripts, and the history reads through `mcf.journal.Journal` (EOD scorecard / leaderboard,
  dashboard, brief, c3score). About 134 research scripts also read `:journal.db`; only the ones in the nightly loop
  need the helper, the rest are finished one-offs.
- Found in the dry run: the `Journal` class runs its schema script at open (`CREATE INDEX … ON trades`), which fails
  with a view in front of the table ("views may not be indexed"). So `Journal` needs its own read-only step after the
  schema script; the live writer keeps writing to the real tables and never sees the views.
- SQLite attaches at most 10 files by default. Monthly files are fine until about October 2027; before then, closed
  months are merged into one file per year (same byte-for-byte check), or the helper loads archives in turn.
- Live path: the runner itself does not change (it reads today's rows only). `Journal` is on the live path, so the PR
  needs the rule-27 skeptic review.

## 5. Variant V2 — move only `signals` and `orders`, keep every `trades` row
- Main file 47.3 MB (archives 3.5 + 27.3 MB). **Fails the ≤ 40 MB bar.**
- c20, footrace and the leaderboard are identical with NO reader change (they read `trades` only); arena_reps and
  shadow_calib still differ and would need the helper.
- `trades` keeps growing (about 8 MB a month in the Graveyard) and the main file still carries up to two months of
  signals and orders (about 24 MB a month), so it is back at the 85 MB warning by about the end of February and at
  the limit around April (projection): about three months bought, not a fix. Useful only as the quick stop-gap if
  the full version cannot be ready before the limit.

## 6. Dates for all 10 state branches (estimates)
Rate = the faster of December's average and the last 10 sessions (MB per session, from each journal's own rows scaled
to its file size; for the Graveyard the same method predicts 31.6 MB for December vs 32.0 MB measured). Dates use
weekdays less US market holidays and are approximate beyond January.

| Account (branch key) | MB now | MB / session | 85 MB warn | 92 MB fault | 100 MB limit | Main after a pre-12-01 archive |
|---|---|---|---|---|---|---|
| graveyard | 80.1 | 1.43 | 2027-01-07 | 2027-01-14 | 2027-01-22 | 31.6 (measured 32.0) |
| testing2 | 32.5 | 0.40 | 2027-07-13 | 2027-08-06 | 2027-09-03 | 8.8 |
| gen | 28.2 | 0.54 | 2027-06-04 | 2027-06-24 | 2027-07-16 | 11.8 |
| primary | 26.9 | 0.40 | 2027-08-02 | 2027-08-26 | 2027-09-24 | 8.8 |
| testing | 25.2 | 0.24 | 2027-12-28 | 2028-02-04 | 2028-03-23 | 5.3 |
| testingf | 17.1 | 0.36 | 2027-09-30 | 2027-10-27 | 2027-11-29 | 8.0 |
| testinge | 16.8 | 0.39 | 2027-09-15 | 2027-10-11 | 2027-11-09 | 8.5 |
| testingd | 15.0 | 0.34 | 2027-10-29 | 2027-11-30 | 2028-01-03 | 7.4 |
| explore1 | 13.4 | 0.33 | 2027-11-17 | 2027-12-17 | 2028-01-24 | 7.2 |
| livelab | 11.9 | 0.27 | 2028-01-28 | 2028-03-06 | 2028-04-17 | 5.9 |

Only the Graveyard is urgent. The next one (Setup Generator) is about five months out.

## 7. Conflicts and guards (why this is an owner card)
- **DQ-P3 / rule 32 "journals never rewritten".** Archiving changes no value: every row is moved byte-for-byte and
  the re-joined tables hash to the original. But the `journal.db` file itself is rewritten (rows removed, VACUUM), so
  it is close enough to ask. Rule 20 (records kept, never deleted) is met: nothing is deleted, the archives stay on the
  same branch.
- **PROT-13 (restore halt and latch at restart; hand-over) — adjacent.** Change guard: a restart drill showing
  restored state = pre-restart state, plus ≥ 98% of decision minutes polled. Not run here (it needs a session
  checkout and the broker read path); the dry run only shows the restart queries return the same rows.
- **Rule 27** skeptic review for the `Journal` change. Apply outside market hours only (a weekend), Graveyard first.

## 8. Fallbacks if the owner says no
| Option | What it takes | Cost / limits |
|---|---|---|
| Git LFS for `journal.db` | `.gitattributes` on 10 branches, LFS in every workflow checkout | Every `git show <branch>:journal.db` reader then gets a pointer file, so the same ~30 readers must change anyway. Each push stores a full 80 MB object: ~80 pushes a session ≈ 6 GB a day for the Graveyard alone, which runs past GitHub's included LFS storage / bandwidth within days and becomes a paid, growing bill (check the current quota before choosing). Not recommended. |
| Split by year (`journal_2026.db` + new `journal.db`) | Same mechanics and same reader change as the monthly archive | The 2026 file would be 80 MB (allowed, above GitHub's 50 MB warning). The new main file grows 1.43 MB a session and is back at 85 MB after about 60 sessions (early April), so it needs a split by quarter at least. Monthly is the same work with more headroom. |
| V2: archive `signals` + `orders` only | Section 5 | 47.3 MB, no change to leaderboard / c20 / footrace readers; buys about three months. Still rewrites the file (same DQ-P3 question). |
| Push the journal less often | workflow / cli change | Does not change the file size; the limit still arrives about 01-22. |
| Do nothing | — | Warning about 01-07, fault alert about 01-14, Graveyard state push rejected about 01-22: a broken hand-over (system fault), Graveyard only. |

## 9. If approved — order of work
1. PR 1 (can go now, no archive exists yet): `connect_full` helper + `Journal` read step + the reader sites + tests
   (helper is a no-op without a manifest; test with a split fixture that totals equal the unsplit fixture). Rule-27 review.
2. Restart drill on a Graveyard state copy (PROT-13 guard): restore before vs after the archive, same state.
3. Weekend of 01-09/10 (before the 92 MB fault level, about 01-14): run the archive on `mcf-data-graveyard` only, with
   the sha256 proof and the A-vs-C reader check as a hard gate (abort and leave the branch untouched if anything differs).
   Ledger entry.
4. First weekend of each month after that; other accounts only when they pass 60 MB.

## Measured next week
- Nightly ops line (PR #357): Graveyard size and projected date each night against the 1.43 MB / session estimate.
- If approved and applied: Graveyard `journal.db` ≤ 40 MB after the archive weekend, c20 / footrace / leaderboard
  totals identical the night before vs the night after (same check as section 3), no rejected state push.

## Files
- `archive_dryrun.py`, `compare_readers.py`, `diff_scenarios.py`, `branch_sizes.py` — the scripts (scratch copies only).
- `dryrun_v1.json`, `dryrun_v2.json` — sizes, row counts, hashes. `reader_diff.json` — A / B / C totals.
  `branch_sizes.json` — the 10 branches.
- Card: `research/week_review_1231/cards/WK-03b-journal-archive.json`.
