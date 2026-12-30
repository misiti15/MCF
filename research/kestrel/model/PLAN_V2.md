Educational only — not financial advice

# Kestrel-M v2 — plan pointer (KM-02, never-worked lots at entry)

The v2 plan is the pre-registration of run KM-02:
`research/kestrel/runs/2026-12-30-KM-never-worked/PREREG.md`, pushed before any label rate or score existed.
Research only, report only. `PLAN.md` (v0) and `PLAN_V1.md` / the v1 files are untouched; v2 adds `v2_*` files only.

## What changes vs v0 / v1
- **Target.** v0 predicted R after costs, v1 the signed 60-minute move. v2 predicts a yes / no label:
  **never-worked = the lot's best favourable excursion stays under 0.15R** (journal `mfe_r` < 0.15). Two secondary
  labels: the same rebuilt from 5-minute bars, and MarcoFlow's form (never more than +0.15% in favour). If
  `mfe_r` is missing in a way that depends on how the lot ended (rule fixed in the pre-registration), the
  bar-rebuilt label becomes primary.
- **Model.** The same boosted-tree settings as PLAN.md section 8, as a classifier; score = P(never-worked).
- **Controls for the mechanical part.** A tight stop, a wide spread or a late entry make a lot never-worked by
  arithmetic. The full model must beat a geometry + cost model, the setup's own prior never-worked rate, and (for a
  PASS) the two combined.
- **Features.** v0's 30 point-in-time columns with the v1 corrections (`dist_vwap_atr` on the bar basis, family
  codes from the training window only, price basis checked on every lot), plus the setup's prior never-worked
  count and shrunk rate (lots closed before entry).
- **Null.** 30 shuffled-label refits, not one.
- **Bridge to R.** Top tenth by P(never-worked) each session vs the rest, in LR8 R, pooled and inside setups.
  Report only: never a skip rule or filter (guardrail STOP2).

## Unchanged
Source Live (paper fills), LR8 costs, ten journals, identical signals once; sessions 2026-10-06..2026-12-24 only
(later sessions stay reserved for the forward re-score); walk-forward by session date (20 training sessions,
5-session test blocks, 1-session purge); the session as the error unit.

## Registered
10 configurations (6 fits + 1 null of 30 refits + 3 baselines), one primary test (three legs), verdict words
PASS / PROMISING / FAIL (mechanical) / FAIL defined in advance.

Files: `v2_build_dataset.py`, `v2_train.py`, `v2_results.json` (results file `V2_RESULTS.md` after the run).
