# Weekly Session replay recheck — 2026-12-18

*Educational only — not financial advice. Reporting only: no setup / exit / risk / config change; config/effective_sessions.json not changed.*

Run: `research/replay_weekly/run.sh --jobs 2 --end 2026-12-18` (research/replay_weekly/RUN.md). Source name: Session replay (docs/GLOSSARY.md).

- Window 2026-11-17..2026-12-18: 23 sessions × 9 accounts (Graveyard excluded), skipped 0, errors 0.
- Sessions 2026-12-02 and 2026-12-15 now included: their published packs were partial (fetched 12:04 / 10:44 ET), so full
  packs were rebuilt locally with `python -m mcf.replay.packs build` (Alpaca market data GET only, each session's own dated
  live universe.csv). The packs on the Release were not changed.
- Leaderboard setups 168: 157 with replay trades, 10 replayed with 0 trades, 1 not replayed yet (C5-NMW-S-short, Testing C,
  starts 2026-12-21).
- Replay vs live (pooled, same sessions): match 94.7% (12-17 weekly: 94.5%; 12-17 held-out recheck 94.2%; 11-17: 87.1%),
  extra 10.4%, R bias +0.021R [+0.016, +0.027] (replay rosier than live), daily R corr 0.99, sign agree 89%.
- Tier: below 95% pooled → weight 0 (unchanged). Per account, Testing B 97.6%, Testing D 96.4%, Testing E 96.5% were
  already above 95% last week; none newly crossed. Every account still fails "extra ≤ 2%" and "no optimism".
- Files: scorecard.json, per_account.csv, per_setup.csv, daily.csv (research/replay_cal/score.py, unchanged targets).

Educational only — not financial advice.
