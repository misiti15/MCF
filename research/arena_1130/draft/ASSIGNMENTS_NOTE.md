# Draft: assignments regeneration note (ARENA-1130, NOT applied)

*Educational only — not financial advice.*

On the owner's yes, in the same commit as the config change (owner rule 2026-10-20, `tests/test_assignments.py`):

1. Apply the chosen option to a branch cut from the trading branch:
   `python research/arena_1130/draft/apply_draft.py . --option A1 --effective <EFFECTIVE>`
   (A2 / A3: same command with `--option A2` / `A3`; the map is the same file, add `--no-map` for rules only).
   The script checks that every account's enabled set equals "today's set ± the map moves" and exits 1 otherwise.
2. Regenerate the assignments, stamped at the time the change takes effect (a change merged after the close applies
   to the next session):
   `python -m mcf.report.assignments --at "<DATE> 16:05"`
3. Expected result (dry run 11-30, stamped "2026-11-30 16:05 ET" → `asof_session` 2026-12-01):
   - `last_change`: 27 changes (the map moves, each `from` → `to`).
   - Setups per account: primary 16, testing 18, testing2 18, explore1 18, livelab 18, testingd 18, testinge 18,
     testingf 18, gen 24, graveyard 34 (200 live setups, as today; none live in two accounts).
   - Account keys stay the same (`primary`, `testing`, ...). The display labels "Primary" / "On Deck" in
     `mcf/report/assignments.py` `ACCOUNTS` (and blueprint / daily_post / playing_time / team) change to
     "Testing H" / "Testing G" in a separate reporting commit (code, see TESTS.md); the JSON `labels` block follows.
   - `no_leaderboard` stays false for every moved setup (none is Graveyard-origin in a low-rep home).
4. Ledger: append the four lines of `LEDGER_DRAFT.jsonl` with `<EFFECTIVE>`, `<DATE>` and the owner's approval filled in,
   then `python -m mcf.research.ledger check`.
5. Merge only outside 09:30-16:00 ET (setup-freeze check). Primary's part is an epoch change: the Friday-after-close
   window (12-04) unless the owner waives C3-EPOCH for it.
