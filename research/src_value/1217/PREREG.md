# SRC-VALUE re-run 2026-12-17 — pre-registration (written before any result was looked at)

*Educational only — not financial advice. Research only; no config change. Owner-approved reporting job 2026-12-17.*

Script: `research/src_value/score.py --split 2026-12-01 --replay-runs <weekly calibrated replay runs> --out research/src_value/1217`
(method, metrics, bootstrap 2,000 / seed 20261117, shrink K=20 and the weight rule unchanged from research/src_value/NOTES.md).

Configurations (each at min later-live trades 10 and 20 = 2 per variant; every one will be reported):
1-12. the original 12 (2-year screen avg R / valid R, 2-year backtest exp R / unseen exp R, Session replay snapshot
      09-01..10-21) — same definitions, later live now runs to 2026-12-16 (snapshot read from research/replay_weekly/snapshot_1022.json).
13-14. Shadow (to 12-01): shadow trades 11-17..12-01 -> live after 12-01 (replaces the 11-17 "Shadow, no later live" row).
15-16. Session replay calibrated (to 12-01): the weekly calibrated as-traded replay 11-17..12-01 -> live after 12-01.
17-18. Session replay calibrated, extra only (to 12-01): only replay trades live did NOT take (no decision-bar match) -> live after 12-01.
19-20. Live earlier (to 12-01), benchmark: live 11-17..12-01 -> live after 12-01 (the ceiling any source can be judged against).
Total: 20 configurations. Sessions 12-02 and 12-15 have partial session packs (fetched 12:04 / 10:44 ET) and are not replayed.
