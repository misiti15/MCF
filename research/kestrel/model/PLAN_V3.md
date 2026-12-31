Educational only — not financial advice

# Kestrel-M v3 — plan pointer (KM-03, within-setup ranking)

The v3 plan is the pre-registration of run KM-03:
`research/kestrel/runs/2026-12-31-KM-within-setup/PREREG.md`, pushed before any dataset was built or any outcome
number existed. Research only, report only. `PLAN.md` (v0), `PLAN_V1.md`, `PLAN_V2.md` and the v0 / v1 / v2 files
are untouched; v3 adds `v3_*` / `V3_*` files only.

**A within-setup score is never a live per-setup filter (rule 26, STOP2). No proposal to gate, trim or filter a
setup can come from this run.**

## What changes vs v0 / v1 / v2
- **Question.** v0-v2 ranked lots mostly across setups (3.3% of within-session pairs are same-setup). v3 asks
  only: inside a setup, on the same session, does the score put the setup's better lots above its worse ones?
- **Target.** LR8 R (clipped to ±3 for training) minus the setup's mean, the mean taken from the fold's training
  rows only (shrink weight 20). Scoring is on true R inside (setup, session) cells of 5+ lots, where the setup's
  level cancels, so no mean is estimated on a test block.
- **Features.** 24 point-in-time columns, no setup form, no family code, no setup identity (a running setup record
  ranks below chance inside a setup by arithmetic). Geometry is taken at the DECISION price, not the fill (the five
  fill-built v0 columns are flagged and used only in a diagnostic).
- **Controls.** A geometry + cost only fit (the model must beat it), a state-only fit, a fill-geometry fit, the v0
  `r_hat` re-fit read inside setups, and the same features on the raw (not demeaned) target.
- **Nulls.** 30 whole-window label-shuffle refits (not a within-session shuffle), 30 within-setup shuffle refits,
  20 random-score seeds (which also give the minimum detectable effect).
- **Costs.** `cost_r_lr8` is handed `trades.meta` so multi-part exits are costed as booked (v2 correction);
  entry-time fields still come from `signals.info` only.

## Unchanged
Source Live (paper fills), ten journals, identical signals once; sessions 2026-10-06..2026-12-24 only (later
sessions stay reserved for the frozen forward re-scores KM-09 / KM-11 / KM-17); walk-forward by session date
(20 training sessions, 5-session test blocks, 1-session purge); PLAN.md section 8 boosted-tree settings, no
tuning; the session as the error unit; ARENA (2026-12-02) halves reported.

## Registered
10 configurations (7 fits + 2 nulls of 30 refits each + 1 random baseline). Primary family W1 / W2 on the
per-session within-setup rank correlation (Holm over two); a top-quarter vs rest gap bar of +0.05R per lot;
verdict words PASS / PROMISING / FAIL (mechanical) / FAIL defined in advance.

Files: `v3_build_dataset.py`, `v3_train.py`, `v3_results.json` (results file `V3_RESULTS.md` after the run).
