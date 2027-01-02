Educational only — not financial advice

# Kestrel-M v6 — plan pointer (KM-06, point-in-time feature library + leak tests)

The v6 plan is the pre-registration of run KM-06:
`research/kestrel/runs/2027-01-02-KM-feature-library/PREREG.md` (dedup scout: DISPATCH.md in the same folder),
written before the library, the battery or any score of the run existed. Research only, report only. `PLAN.md`
(v0), `PLAN_V1.md`..`PLAN_V5.md` and the v0-v5 files are untouched; v6 adds `v6_*` / `V6_*` files only.

**v6 is a tool, not a new score. A leak or feature finding is never a filter, gate, skip, cap, floor or size
(rule 26, STOP2).**

## What v6 is
- **One builder** (`v6_features.py`): Live lots (paper fills, run 1, sessions 2026-10-06..2026-12-24, R after LR8
  costs) -> ids, features, labels and audit columns in separate frames, plus a registry that stamps every feature
  with when it is known (prior close / signal time / fill / outcome) and flags fill-built, cost-tied, path and
  record-built columns. It reproduces v0's 30 inputs and v3's 5 decision-time columns. No feature is invented.
- **One leak battery** (`v6_leaktests.py`): 9 automatic tests (provenance and stamps, source equality and price
  basis, rebuild after deleting or perturbing the future, later-field perturbation, a teeth check, missingness vs
  outcome, a single-column too-good screen, per-input permutation, shuffled-outcome rebuild).
- **A feature catalogue** (`V6_FEATURE_CATALOGUE.md`).

## Registered bars (all thresholds fixed in the PREREG)
- Bar I, parity: the builder matches the v3 reference on 47,822 lots x 71 columns (target bit-equal; pass at
  >= 99.5% per column with every mismatch explained).
- Bar II, positive controls: 24 of 24 planted faults FAIL (hand-audit catalogue A1-A9, B1-B6 and 5 generic leaks).
- Bar III, false alarms: 0 of 47 clean look-alikes FAIL; at most 1 of the 35 real feature columns.
- Verdict: PASS / PROMISING / FAIL / INFRA, read on the first full pass.

## Also reported, decides nothing
- The v0 walk-forward (PLAN.md sections 4, 6, 7, 8, unchanged) on library columns: 6 configurations. Expected to
  reproduce the v0 null (+0.015 per-session rank correlation, 0 of 5); a different number is a builder finding.
- A detection curve for 3 subtle planted leaks (75 frames).
- Configurations counted in PREREG section 9: 20 model fits, 3 baselines, 24 plants, 47 negative controls.
