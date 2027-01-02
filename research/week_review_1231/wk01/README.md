Educational only — not financial advice

# WK-01 — refreshed review files (2027-01-02, journals through 2026-12-31)

- `footrace.json` = `python -m mcf.report.footrace --asof 2026-12-31` and `arena_reps.json` =
  `python -m mcf.report.arena_reps --until 2026-12-31`, run on the code branch at 597d7fd585 against the state-branch
  journals (heads 2027-01-01 21:23 UTC). Source: Live (run 1), LR8 R after costs.
- **Not committed to `docs/live/`.** Both files live on the code branch (`claude/intraday-trading-system-witis4`);
  `footrace.json` is rewritten there by the nightly job (last 2026-12-31 22:11 UTC), so the copies are kept here.
  `docs/live/arena_reps.json` on the code branch is stale (last written at the 12-18 Friday review, 311 setups vs 348
  here); the nightly commits only `footrace.json`.
- Check: exit_review (4), archive_review (1), retire_review (7) and the GY plan are identical to the nightly
  `docs/live/footrace.json` as of 12-31. FOOTRACE-EXIT: GEN-261125-09 (Gen), RW7-gapdn-bounce-early-short-FD (F),
  ST7-rsi50dn-long-pm-t1s1-FD-WB1 (G), CWT14-failbrk-orl-p10-long-WB5 (D). RETIRE-R3: 7, all Graveyard. GY-LIFE:
  GEN-261029-03.
- Nothing applied: no moves, no ledger entry, no assignments change. The decision is the card
  `../cards/WK-01-friday-date-rw7.json`; the table is `../kq12/TABLE.md`.
