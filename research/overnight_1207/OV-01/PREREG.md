# OV-01 "Better picker" — pre-registration (written 2026-12-08 before any scoring)

Educational only — not financial advice. Research only: no config / setup / ledger change.

Question: the weekly walk-forward pick (docs/live/primary_candidates.json `account_sim`, Monday pick from trades before
that Monday only) ranks eligible setups by C20. Does another ranking key pick better books?

Engine (reused, no new simulator): `mcf.report.primary_candidates` at witis4 49221f4d — `_wf_proven` eligibility
(>= 20 prior lots, avg R w/o best day > 0, non-Graveyard lots) and `_sim_book` ($100k, 1R = 1% of start-of-day
balance, 4x buying power, compounding). Baseline reproduction check: C20 top 10 = $59,663, top 5 = $78,716, all = $39,355.
Only the ORDER of the eligible set changes between rules; the gate is identical for every rule.

Ranking keys (computed per setup on the prior lots only), grid = 6 challengers x 2 book sizes (5, 10) = 12 configs
+ the current rule (C20) x 2 = 14 scored configs:
- R0 C20 (current; R of first 20 lots per setup-day / (those lots + 20))
- R1 shrunk avg R, k = 50: n/(n+50)*avg + 50/(n+50)*(-0.10)
- R2 shrunk avg R, k = 150 (C3-BAR2 form): n/(n+150)*avg + 150/(n+150)*(-0.10)
- R3 avg R w/o best day
- R4 day-clustered t (t of the per-session mean R, mcf.analytics.robust.day_t)
- R5 recency-weighted avg R per trade, weight 0.5^(age/10), age = market sessions before the pick Monday
- R6 min(whole-record avg R, avg R over the last 20 market sessions); < 5 trades in those 20 sessions -> whole-record
Ties: by lots (desc), then name. Base-rate baseline: random N of the eligible set, 200 draws (mean R / week).

Sources (labelled separately, never blended):
- Live: closed live lots, 10 journals run_id=1 (non-Graveyard for picking and trading, as the engine), LR8 R after
  costs, identical signals once; picks from 2026-10-19, last session 2026-12-07 (8 Monday picks; the last week = 1
  session). Rule changes inside the window: ARENA 2026-12-02 (one rulebook, -2R per-setup stop everywhere, 1R = 0.125%),
  HALT-SCALE-1202 2026-12-03 — and many setup moves (ledger).
- 2-year backtest: WB-TOP30-1204 workbench parent run (bench10 engine: LR8 basis + borrow, testing book), 58 setups
  live in 12-2026, 2024-10-01..2026-10-08, locked block 2024-11-01..2025-02-28 absent (asserted). Entry time = tod,
  exit = xt. Scoring starts the first Monday with >= 10 eligible setups. Caveat known in advance: the 58 are survivors
  chosen in 12-2026 and many GEN setups were mined on this same history (in-sample), so levels are flattering; only the
  RELATIVE comparison of ranking keys is read.

Metrics per config: final equity and max DD (engine, 1% risk), green weeks, R per trade, total R, avg R w/o best day,
avg R w/o top 2 days, best-week share, day-clustered t of the book's daily R, and the paired weekly difference in book R
vs R0 at the same N (mean, t over weeks).
Verdict rule (declared now): PASS = a challenger beats R0 at BOTH N on the 2-year backtest with paired weekly t >= 2.0
AND is not worse than R0 on live at both N. PROMISING = 2-year t >= 1.5 at both N, or 2-year t >= 2 at one N with live
not worse. FAIL = no challenger reaches that. Live alone (8 weeks) can never PASS; it is reported for direction only.
