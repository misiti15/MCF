# Weekly Session replay refresh — how to run it

*Educational only — not financial advice. Owner 2026-12-17: "refresh and recheck every setup that we currently have on
the leaderboard and have this done on a weekly basis … incorporate any new setups we add into the leaderboard."
Reporting only: no setup / exit / risk / config change, no orders (the replay broker is simulated), Alpaca market data
read-only with keys from the environment, the locked block 2024-11-01..2025-02-28 is never read.*

## What it refreshes

- `docs/live/replay.json` — the orange **Replay** band of the leaderboard (Replay trades / sessions / win rate / avg R /
  t / total R) for **every setup on the leaderboard** (`docs/live/assignments.json` accounts; Graveyard only with
  `--graveyard`), plus `wo_best` (avg R w/o best day, read by the simulated leaderboard). Source name: **Session replay**
  (docs/GLOSSARY.md). `meta[setup]` carries the accounts, the replayed window and replay vs live on the same sessions
  (live trades, matched %, extra %). `coverage` lists the sessions skipped (partial packs), setups replayed with 0 trades,
  setups not replayed yet and any per-session error. No silent caps.
- `research/replay_cal/weekly/<last session>/` — the replay-vs-live recheck (research/replay_cal/score.py, unchanged
  targets): match, extra, R bias (session-clustered CI), optimism, daily R correlation, per setup and pooled.
- The weight in `config/effective_sessions.json` is **never** changed by this job; if a tier is reached the result goes to
  the owner as a proposal.

## Engine (one engine, no new simulator — ENG1-A)

`python -m mcf.replay run --as-live --universe live --live-cal research/replay_cal/params_v2.json --fills costs`:
the live runner on the recorded session pack, each account's setups exactly as traded that session (frozen setups
snapshot + account limits then), the full live universe, the live poll schedule, recorded quotes where the account logged
them (from 2026-11-18), production fills; R per trade after LR8 costs on the replay's own fills (score.py `lots`).
Because it replays each account as traded, a setup's replay window is automatically its live window in that account
(it starts when the setup went live there; moves and copies are merged across accounts like the leaderboard does).

## Steps (the Saturday scheduled task runs exactly these)

```bash
cd <MCF checkout on claude/intraday-trading-system-witis4, up to date>
pip install -e ".[dev,alpaca]"                     # once
export MCF_REPLAY_STORE=<persistent dir>           # optional; default data/replay (packs, priors, cached runs)
research/replay_weekly/run.sh --jobs 4             # fetches the data branches, replays new sessions, writes the files
git add docs/live/replay.json research/replay_cal/weekly/<last session>/
git commit -m "Weekly Session replay refresh <last session>"   # reporting only; open a PR, merge outside 09:30-16:00 ET
```

- Incremental: per-session outputs are cached under `$MCF_REPLAY_STORE/runs/weekly-aslive/<account>/<day>/`, so a week
  adds ~5 sessions × ~9 accounts. Measured cost: ~10-35 CPU-minutes per account-session (full universe; Testing D and Generator the
  slowest), ~1.5 GB RAM per process; ~5 sessions × 9 accounts ≈ 13 CPU-hours ≈ 3-4 hours wall with 4 processes. Disk: ~20 MB per session pack + ~15 MB
  priors per session.
- `--no-replay` re-exports / rechecks from the cache only; `--start` widens the window back (default 2026-11-17, the first
  session after the last calibration; poll logs exist from 2026-10-22, packs from 2026-10-06); `--end` pins the last
  session; `--graveyard` adds the Graveyard.
- History: the as-traded replay reads each session's account limits and risk switches from the config committed before
  that session's open (`harness.config_at`), so the clone must reach back past `--start`. `run.py` deepens a shallow
  clone itself (`git fetch --shallow-since=<start − 21 days>`), and the replay now fails loudly when a session has no
  config commit (on the first run a shallow clone had silently replayed every older session with today's limits).
- Engine robustness (2026-12-17): one runner process per (account, session) — an out-of-memory kill loses only that
  pair; the broker's flatten waits run on the replay clock; a module whose fast-path mask raises falls back to the real
  code; a failed session leaves `error.json` and is retried next run (listed in `coverage.errors`).
- Half days (13:00 close, e.g. 2026-11-27, 2026-12-24; 2026-12-26 fix): the simulated broker clock and the poll schedule follow
  the exchange calendar (mcf.execution.market_calendar, offline), so the replay flattens at 12:55 like live; a half-day pack
  is complete when fetched after 13:05 ET.
- A session pack fetched before 16:05 ET of its own session holds only part of the day: the job leaves that session out
  and names it (2026-12-02 and 2026-12-15 were such packs when this job was first run).

## Output (stdout, 5 lines + the disclaimer)

1. window, sessions × accounts, skipped sessions, errors
2. leaderboard setups: with replay trades / replayed with 0 trades / not replayed yet
3. replay vs live, pooled: match %, extra %, R bias [95% CI], daily R correlation
4. tier reached (config not changed) and the files written
5. Educational only — not financial advice.

## Monthly

`python research/src_value/score.py --split <date> --replay-runs $MCF_REPLAY_STORE/runs/weekly-aslive --out
research/src_value/<date>` (first Monday of the month, after the close): how well each non-live source (2-year screen,
2-year backtest, Session replay snapshot and calibrated, Shadow) predicted LATER live results, with "Live earlier" as the
benchmark. A source earns weight only by the rule in research/src_value/NOTES.md.
