Educational only — not financial advice

# WK-04 — evening jobs started from the closing run (2027-01-02)

**Result: PR-OPEN (PR #360, https://github.com/misiti15/MCF/pull/360, branch claude/wk04-0102, commit 8d93a8ed2), not merged.** The PR touches `mcf/execution/handover.py`, which is on the live path (the
trade jobs run it for the successor hand-over, the watchdog starts and the EOD start), so it waits for the rule-27
skeptic review. The trading parts of that file are not changed: `decide_trade`, `run_trade`, the watchdog loop and the
EOD decision give the same answers as before (existing tests unchanged and green). No order, setup, exit, sizing or
trading config is touched. D6 (session-start and in-session jobs) is a card, not a change.

Source of every count here: GitHub Actions run records (REST, read-only), runs created 2026-12-28..2027-01-01, read on
2027-01-02 (`run_counts_1228_0101.json`). No R figure in this task. Rule changes in the window: none that affect
these counts (they are job starts, not trades).

## What the records show this week (4 sessions 12-28..12-31, 01-01 closed)

| Job | Schedule runs | When they arrived (ET) | Dispatch runs | When (ET) |
|---|---|---|---|---|
| EOD reports | 5 | 20:11–22:06 | 4 by the closing run (4 of 4 sessions) + 1 by hand | 15:57–15:59 |
| Bar packs (store-bars) | 5 | 20:56–22:59 | 4 (Claude task) | 17:33–19:34 |
| Primary candidates | 5 | 20:59–23:02 | 4 (Claude task) | 17:08–17:33 |
| Tags (tags1) | 5 | 22:42–23:59 | 4 (Claude task) | 19:33–20:33 |
| Compass | 21 | 15:26–23:19 (none before 15:00) | 11 (Claude monitor) | 10:33–16:33 |
| Session start (trade) | 10 | 14:51–18:50 (none before the open) | 9 (5 Claude task / guard, 4 hand-over) | 08:35–14:33 |
| Late-start check | 5 | 15:42–18:46 (due 10:08 / 10:23) | 0 | — |
| Watchdog | 9 | 15:11–20:47 | 178 by the trade jobs | 09:35–15:55 |
| Hunch loop | 10 | 15:24–19:08 | 11 (10 by our chain) | 09:52–15:54 |
| Session guard | 9 | 14:24–20:10 | 0 | — |

- The schedule delivered about one run per cron line per day, hours late, for every workflow. The closing-run EOD
  start worked 4 of 4.
- Each evening job ran twice a night (a Claude-task dispatch, then the late cron) with no harm: the second run skipped.

## What the PR changes

1. `handover.run_eod` (trade.yml job `eod-start`, runs when the closing trade run's account jobs have ended, ~15:58 ET):
   after the EOD start it dispatches `store-bars.yml`, `primary-candidates.yml` and `compass.yml` with one input,
   `not_before` (16:40 / 16:20 / 16:02 ET).
2. Each of those workflows has a new first work step, `python -m mcf.execution.handover wait --until <not_before>`
   (at most 60 minutes). This matters: the closing run ends about two minutes BEFORE the 16:00 close.
   - Bar packs are never overwritten, so a pack built at 15:58 would be partial for good (that already happened on
     12-02 and 12-15, research/explorer/2026-12-24-A-ops-schedule). 16:40 ET is the time the cron line was written for.
     Second guard added: the build loop never builds today's session before 16:10 ET, whatever started the run.
   - `primary_candidates.last_closed_day` stamps the prior session before 16:15 ET, and EOD's booking pass must have
     saved the journals first (EOD took 1.4–1.9 min this week), hence 16:20.
   - The compass nightly table needs 16:00 ET or later, hence 16:02 (its job timeout stays 10 minutes).
3. `store-bars.yml` starts `tags1.yml` at its end (nightly form only, never from the 2-year month chunks), unless
   today's tags file is already saved.
4. Every cron line is unchanged and stays as the backup. Half days: the chain runs at ~12:58 and the three start times
   are more than 60 minutes away, so half days are left to the cron lines (same as today).
5. A run for tonight is never started twice by the chain: a chain run since 15:50 ET that is queued / running /
   succeeded, or any run created from `not_before` on, counts as covered; a failed chain run is retried once (cap 2).
   One failed dispatch never blocks the other two or the EOD start.

## Token and permissions (read from the code, not tested live — dispatching is not allowed from this task)

- `eod-start` runs with `GITHUB_TOKEN: ${{ github.token }}` and trade.yml has `permissions: actions: write`; the
  same call (`POST /actions/workflows/<file>/dispatches`) started eod.yml on 4 of 4 sessions this week and the
  watchdog 178 times. A workflow_dispatch made with the workflow token does start a run (that is how both work).
- All four targets accept `workflow_dispatch` (store-bars, primary-candidates, compass, tags1).
- store-bars already has `actions: write` + `GH_TOKEN` (it chains its 2-year months with `gh workflow run`), so
  starting tags1 from it needs no new permission.
- The new input exists only after the merge; dispatches go to the default branch, so nothing is sent with an
  unknown input.

## Second-run (idempotency) evidence — tests/test_evening_chain.py (13 tests)

| Job | Second run | Proof |
|---|---|---|
| store-bars | session already on the release is skipped; assets never overwritten (no `--clobber`) | `packs stored` lists the day from a releases fixture + the skip line in the loop |
| tags1 | `already tagged` per session; `no new tags` ends the run | existing skip logic asserted; store-bars does not start it again once the file is saved |
| primary-candidates | rebuilds the same file; `no change` ends the run | `build` twice on the same lots (16:24 and a 21:17 cron arrival) gives identical output apart from `generated` |
| compass | marks and nightly table are append-once | existing tests `test_update_idempotent_catch_up`, `test_update_appends_idempotent_and_chains_previous_close` |
| the chain itself | second closing-run check sends nothing | `run_eod` called twice: 4 dispatches, then 0 |

Full suite on the PR commit: 1,300 passed, 12 skipped.

## Honest limits

- Not run live: the first real proof is Monday 01-04 (if merged this weekend).
- The three chain runs sit waiting on a runner (about 42, 22 and 4 minutes a night).
- Tonight's Claude-task dispatches (17:08–20:33 ET) become third runs; they skip like the cron runs do. They can be
  dropped later once the chain has a week of clean runs (not changed here).
- I could not read the repository's secret names (the proxy refuses that path), so "MCF_ALERT_WEBHOOK is empty" is
  taken from REVIEW.md, not re-checked.
- Not in scope and not changed: the 10:08 late-start dispatch, in-session compass dispatches, extra morning starts
  → card `research/week_review_1231/cards/WK-04-D6.json`.

## Measured next week (5 sessions 01-04..01-08)

- `docs/live/primary_candidates.json` committed by ~16:30 ET on 5 of 5 (commit time of "primary candidates + dashboard
  data" on the code branch).
- Exactly one chain run per evening job per session (actor github-actions[bot], created ~15:58 ET), bar pack on the
  release by ~16:45 ET, tags file by ~16:50 ET.
- The late cron arrival of each job ends with "already on the release" / "already tagged" / "no change".
- Read with the same REST query as `run_counts_1228_0101.json`.
