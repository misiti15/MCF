Educational only — not financial advice

# Kestrel-M v4 — plan pointer (KM-04, 2-year pretraining)

The v4 plan is the pre-registration of run KM-04:
`research/kestrel/runs/2027-01-01-KM-2y-pretrain/PREREG.md` (build scout: DISPATCH.md in the same folder), pushed
before any 2-year lab trade was built or any outcome number existed. Research only, report only. `PLAN.md` (v0),
`PLAN_V1.md`..`PLAN_V3.md` and the v0-v3 files are untouched; v4 adds `v4_*` / `V4_*` files only.

**A trade score is never a gate, filter or size (rule 26, STOP2); a 2-year result is never a pass for a setup.**

## What changes vs PLAN.md (v0) and v1-v3
- **Source.** PLAN.md section 2's second source is built for the first time: **2-year backtest** lab trades of the
  Live-traded setups (round5 bench engine, LIVE-L costs; blocks P0 = 2023-01-03..2024-10-31 and P1 =
  2025-04-01..2026-10-05; locked block 2024-11-01..2025-02-28 never read). Training only, its own column, never
  scored, never averaged with Live. **Live lots (LR8) stay the only scoring population.**
- **Question.** Not "does the model rank Live lots" (v0-v3: no) but "does adding the lab trades make it rank them
  better than Live-only training": one primary test, the paired per-session difference in rank correlation,
  pooled (PL) minus Live-only (L), day-clustered t ≥ 2.0.
- **Features.** 19 inputs that can be built the same way in both sources = v3's 24 minus the two quote columns
  (`spread_bps`, `stop_cost_r`) and the three crowding columns. Decision-time geometry; no setup form, family
  code, identity or source flag. The Live-only reference is re-fitted on the same 19.
- **Weights.** Lab lot weight = min(0.2, Live training lots / lab lots): the lab rows together weigh as much as
  the fold's Live rows and never more than 0.2 per lot (PLAN.md section 2 cap). PL's regression target is centred
  by source.
- **Configurations.** 7 training recipes (L, P, PL, PS; diagnostics P0, P1, PG) = 9 estimators, + 4 no-fit
  baselines (setup avg, shrunk avg, random, LIVE-L cost table) + 2 shuffled-lab-label nulls of 30 refits = 13.
- **Controls new in v4.** Cost arithmetic (reads on Live gross R, the no-fit cost table, a gross-label fit),
  because LIVE-L is an exact function of two of the inputs; selection (P0 vs P1); a source-shift check with a
  source classifier (diagnostic, no outcome).
- **Verdicts.** PASS / PROMISING / FAIL (cost arithmetic) / FAIL / INFRA, fixed in PREREG section 8; INFRA
  minimums 150,000 lab lots, 250 lab sessions, 120 matched setups holding ≥ 50% of Live OOS lots.

## Unchanged
Ten journals, identical signals once, sessions 2026-10-06..2026-12-24 only (later sessions stay reserved for the
frozen forward re-scores KM-09 / 11 / 17 / 19); walk-forward by session date (20 training sessions, 5-session
test blocks, 1-session purge; OOS 36 sessions from 2026-11-04); PLAN.md section 8 boosted-tree settings, no
tuning; targets clipped to ±3R for training, true R for scoring; PLAN.md section 5 baselines and section 6
metrics; the session as the error unit; ARENA (2026-12-02) halves reported.

Files: `v4_fetch_bars.py`, `v4_inventory.py`, `v4_lab_trades.py`, `v4_build_dataset.py`, `v4_train.py`,
`v4_results.json`, `V4_RESULTS.md` (after the run). Data: `/home/user/kestrel_scratch/live_v4.parquet`,
`/home/user/kestrel_scratch/lab_v4.parquet` (never in git).
