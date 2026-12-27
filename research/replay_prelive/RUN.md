# Pre-live Session replay of each Setup Generator batch — record only

*Educational only — not financial advice. Owner 2026-12-27: "replay each new Setup Generator (GEN) batch before it goes
live and record the results only". Nothing is blocked, changed or delayed by this: no config, assignment, ledger,
decision or weight edit, no orders, no owner message. Source name: **Session replay (pre-live)** (docs/GLOSSARY.md),
weight 0, never blended with Live. Purpose: research data for a later test of whether replay can flag bad setups
(research/replay_filter_1227/NOTES.md on the research branch: verdict NOT SHOWN because only 1 setup had a pre-live
replay; A-design/SHADOW_TEST.md, PREREG.md).*

## When

Right after a GEN batch is placed (GEN-WEEKLY-<mmdd>, GEN-FILL-<mmdd>, any Setup Generator seat fill), i.e. once its
ledger entry and account blocks are on the code branch. It reads only sessions BEFORE the batch's live start, so the
numbers are the same whenever it runs; a row written on or after the live start is flagged `late: post-start`.

## Steps

```bash
cd <checkout of claude/intraday-trading-system-witis4 with the batch merged>
pip install -e ".[dev,alpaca]" -q
export MCF_REPLAY_STORE=<persistent dir>     # optional; packs / priors / cached runs (default data/replay)
python research/replay_prelive/run.py --batch GEN-WEEKLY-1227 --jobs 3 \
    --records <research-branch checkout>/research/replay_prelive/records.jsonl
# then on the research branch (claude/charming-mccarthy-i3rhhr):
git add research/replay_prelive/records.jsonl && git commit -m "Pre-live replay record GEN-WEEKLY-1227 (record only)"
```

- `--batch` takes the ledger code (several codes with the same live start, comma-separated, run together); setups,
  target accounts and the live start (`effective`) come from the ledger entry. `--setups id@account,...`,
  `--live-start` and `--block-file` cover a batch that is not placed yet.
- Window: the 20 most recent completed sessions strictly before the live start (`--sessions`), complete packs only
  (half days complete after 13:05 ET); the locked block 2024-11-01..2025-02-28 is never read.
- Engine: the weekly replay engine (mcf/replay live runner, livecal params_v2, full live universe, production fills,
  exchange-calendar close), the account's CURRENT config with only the batch's setups enabled. Default (pooled): the
  whole batch in one host account (the most common target; every testing account runs the same ARENA rulebook), so the
  batch's setups share that host's slots / −20R halt with each other only. `--per-account` replays each target account
  separately. Cost: ~10 CPU-minutes per account-session -> a 20-session pooled run is ~70 min wall with 3 jobs.
- Rows are appended, never overwritten; a (setup, batch, window) already recorded is skipped. If any account-session
  fails, nothing is recorded (re-run: finished sessions are cached) unless `--allow-partial`.
- Row fields: setup, batch, account (target), replayed_in, replay_mode, source, window_from / window_to, sessions,
  trades, sessions_traded, avg_r, total_r, avg_r_wo_best_day, best_day_share (n/a when total <= 0), day_t,
  avg_r_wo_top2_days, cost_r_avg, cost_share (LR8 cost / gross |R|), trades_per_session, win_rate,
  planned_live_start, run_date (UTC), flag (`pre-start` / `late: post-start`), engine, commit, params, costs, weight 0.
  All R after LR8 costs on the replay's own fills (research/replay_cal/score.py `lots`).
