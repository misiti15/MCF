# Weekly Session replay recheck — 2026-12-24

*Educational only — not financial advice. Reporting only: no setup / exit / risk / config change; config/effective_sessions.json not changed.*

Run: `research/replay_weekly/run.sh --jobs 4 --end 2026-12-24` (research/replay_weekly/RUN.md), fresh store (no cache carried
over: all 243 account-sessions replayed). Source name: Session replay (docs/GLOSSARY.md).

- Window 2026-11-17..2026-12-24: 27 sessions × 9 accounts (Graveyard excluded), skipped 0, errors 0.
- **Half days now use the calendar close.** The replay's simulated broker clock closed every session at 16:00 and the
  calibrated poll schedule froze the flatten time at install (15:55), so on 13:00 half days (2026-11-27, 2026-12-24) the
  clock jumped past the last bar and the flatten found nothing to fill on. Fixed in this PR (mcf/replay/broker.py
  `get_clock` reads `market_calendar.close_minutes` offline; mcf/replay/livecal.py reads `r.flatten` at each sleep;
  run.py's partial-pack check uses close + 5 min). Replay only: no live / trading code touched. 11-27 now matches live
  99.2% (496 replay vs 490 live trades; last week's run had 412), 12-24 100% (143 / 143), every account flattened at 12:55.
- Sessions 2026-12-02 and 2026-12-15: published packs still partial, so full packs were rebuilt locally with
  `python -m mcf.replay.packs build` (Alpaca market data GET only, each session's own dated universe.csv:
  ecb876c81 / c6bdd7d4a). The packs on the Release were not changed.
- Leaderboard setups 179 (15 new since 12-18, incl. C5-NMW-S-short and 14 GEN-261220/261221): 166 with replay trades,
  13 replayed with 0 trades, 0 not replayed.
- Replay vs live (pooled, same sessions): **match 97.3%** (12-18: 94.7%), extra 9.2%, R bias +0.024R [+0.019, +0.028]
  (replay rosier than live), daily R corr 0.99, sign agree 91%. Same window as last week (11-17..12-18) re-scored on
  this run: 97.1% (was 94.7%): +84 replay trades on 11-27 (half-day fix) and +151 on 12-03 (last week's 12-03 replay
  stopped short, e.g. Generator 108 vs 180 live; now 180 / 180 — cause of last week's shortfall not pinned, its cache is
  gone). New sessions 12-21..12-24: 99.7%.
- Per account: Testing H (primary) 96.3%, Testing G (testing) 96.0%, Testing A 96.7%, Generator 98.5%, Testing C 95.8%,
  Testing B 98.1%, Testing D 98.5%, Testing E 98.0%, Testing F 96.5%.
- **Tier:** pooled match crossed 95% → the "partial" tier (0.2) by config/effective_sessions.json's match bar; it does
  NOT reach 0.35 (extra 9.2% > 2%, optimism +0.024R). Rule 21 decision bar: FAIL. Config not changed — proposal to the
  owner (owner inbox 2026-12-26). Note SRCV1: research/src_value (re-run through 12-24) still finds no non-live source
  that predicts later live results (calibrated replay Spearman +0.05/+0.06, CI spans 0).
- Files: scorecard.json, per_account.csv, per_setup.csv, daily.csv (research/replay_cal/score.py, unchanged targets).

Educational only — not financial advice.
