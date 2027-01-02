Educational only — not financial advice

# Kestrel-M v5 — plan pointer (KM-05, gross vs cost split of the v0 null)

The v5 plan is the pre-registration of run KM-05:
`research/kestrel/runs/2027-01-02-KM-gross-vs-cost/PREREG.md` (dedup scout: DISPATCH.md in the same folder),
written before any outcome number of the run existed. Research only, report only. `PLAN.md` (v0),
`PLAN_V1.md`..`PLAN_V4.md` and the v0-v4 files are untouched; v5 adds `v5_*` / `V5_*` files only.

**A trade score, cost forecast or slip forecast is never a gate, filter, floor or size (rule 26, STOP2, PROT-01 /
PROT-04); a lift before costs is a diagnosis, never a pass.**

## What changes vs PLAN.md (v0) and v1-v4
- **Question.** Part A: is there lift BEFORE costs that LR8 costs eat? Part B: do decision-time facts forecast a
  lot's entry slip and cost in R better than no-fit arithmetic on the quote and the stop distance?
- **Labels (all Live, paper fills).** Net `r` (LR8), gross `r_gross`, modelled cost `cost_r` = `r_gross` − `r`,
  entry slip `slip_r`, R from the reference price `r_ref` = `r_gross` + `slip_r` (not an attainable return).
  Identity: `r` = `r_ref` − `slip_r` − `cost_r`.
- **Features.** v3's decision-time lists only: GEOD (8, geometry + cost), STATE (16, no quote / stop / cost
  column), FULL (24). No fill-built, form, identity or v5 audit column is an input.
- **Configurations: 15.** 7 fits (G1 FULL / G2 STATE / G3 GEOD on gross R; N1 FULL on net R; R1 FULL on `r_ref`;
  S1 slip beyond the quote; C1 cost beyond the arithmetic) + 3 whole-window shuffled-target nulls of 30 refits
  (NG1, NG2, NS1) + 5 no-fit baselines (random, setup training mean, LR8 arithmetic, half-spread / stop,
  quote cross).
- **Primaries (Holm over 3):** G1 and G2 rank `r_gross` per session (day t ≥ 2.0); S1's absolute-error skill over
  the quote-cross baseline. Gap bar +0.10R per lot, before and after costs. "Costs eat it" = paired per-session
  difference between the gross read and the net read of the SAME score.
- **Verdicts.** Part A: PASS / PROMISING (lift before costs; sub-label "costs eat it") / FAIL (mechanical) / FAIL.
  Part B: PASS / PROMISING / FAIL (look-ahead) / FAIL (noise) / FAIL (arithmetic). INFRA minimums in PREREG section 8.
- **Review additions (PREREG section 13).** Part B also needs its skill on "clean lots" (last feature bar closed
  by the signal time: the feature bars are cut at the fill, a look-ahead for decision-started labels); "costs eat
  it" needs a cost gap of at least +0.03R per lot, not only a paired t; a Part A PASS must survive the order /
  latch block permuted; 776 model fits. Stated power at 36 sessions: rank skill about 0.07, gap about 0.17R.
- **Part B loss.** PLAN.md section 8 settings with `loss="absolute_error"` (fixed in advance; Part A keeps the
  default loss).

## Unchanged
Ten journals, identical signals once, sessions 2026-10-06..2026-12-24 only (later sessions stay reserved for the
frozen forward re-scores KM-09 / 11 / 17 / 19); walk-forward by session date (20 training sessions, 5-session
test blocks, 1-session purge; OOS 36 sessions from 2026-11-04); PLAN.md section 8 boosted-tree settings, no
tuning; Part A targets clipped to ±3R for training, true labels for scoring; the session as the error unit;
ARENA (2026-12-02) halves reported; `trades.meta` for costing only.

Files: `v5_build_dataset.py`, `v5_train.py`, `v5_results.json`, `V5_RESULTS.md` (after the run). Data:
`/home/user/kestrel_scratch/live_v5.parquet` (never in git).

## Review changes (2027-01-02, before any score)
Pointer text brought in line with PREREG section 13: Part B verdict rows, the "Review additions" bullet, fit
count and stated power. Nothing else changed; configurations stay 15, primaries stay G1, G2, S1.
