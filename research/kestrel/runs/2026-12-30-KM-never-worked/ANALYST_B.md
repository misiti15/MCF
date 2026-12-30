Educational only — not financial advice

# KM-02 — Kestrel-M v2 "never-worked lots at entry": Analyst B blind replication (2026-12-30)

**Result: Analyst A reproduces. Same verdict by the PREREG mapping: FAIL (mechanical).** Every number compared
agrees to at least 12 decimal places (largest difference in AUC 0.000000, in R 0.0000R; the bars for an
explanation were 0.005 AUC / 0.02R). Research only, report only: nothing here is a filter, gate or skip rule.

Source: **Live** lots (paper fills, run 1, ten journals incl. Graveyard as data, identical signals once), R after
LR8 costs, sessions 2026-10-06..2026-12-24 only (date fence re-applied at load; nothing from 2026-12-28 on, nothing
from the locked block). Rule-change context: ARENA rules from session 2026-12-02 and LR8 costs effective
2026-11-12 (LR8 basis on every row) sit inside the out-of-sample window.

## How this was done (blind)
- Written from `PREREG.md` and `ds_v2.parquet` only; `BUILD_CHECKS.md` (data integrity, no scores) was read.
  `v2_train.py`, `ANALYST_A.md`, `v2_results.json`, `oos_scores_v2.parquet` and `v2_train.log` were not opened
  until `replicate_b.py` had produced its numbers. `v2_train.py` has still not been read.
- Script: `replicate_b.py` (this folder): own fold code, own mid-rank AUC, own day t, own bridge.
- Configurations fitted here: **3 models** (M1 full, M2 GEO, M3 GEO + NWFORM + family; 8 folds each = 24 fits) +
  B1 / B2 without a fit. No tuning, no other feature set, threshold or window tried.
- **Not replicated: the N1 null** (30 shuffled-label refits = 240 fits). My run of it was stopped by the
  background time limit on a busy machine (about 22 s per fit) and was not restarted. A's null figures
  (null mean AUC 0.517, max 0.540, M1 0.598 above all 30) are therefore A's alone. The null cannot change the
  verdict: it only matters for PASS, and P1 already fails at leg 2.
- Also outside my scope (A's alone): M4, M5, M6, B3, the skeptic checks, the 0.10R / 0.25R label reads.

## Readings of PREREG I had to choose (all turned out the same as A's, since numbers match exactly)
1. Folds: test = days[s:s+5] for s = 21, 26, … (0-based), train = days[:s−1], one session purged. 8 folds,
   36 OOS sessions 2026-11-04..2026-12-24, 34,811 OOS lots, 34,656 with the primary label (155 missing `mfe_r`).
2. Training and scoring rows = lots with `nw_j` present; p_train = their training base rate (0.209 → 0.232).
3. `fam_code` = top-40 families by count over all training-window lots, rest one "other" code.
4. `r_dm`: setup mean from every training-day lot (labelled or not). Sensitivity with labelled lots only:
   V2 gap +0.012R (day t 0.45) instead of +0.014R: no change.
5. Bridge on scored lots (primary label present). Sensitivity on all 34,811 OOS lots: V1 +0.020R (t 0.74),
   V2 +0.017R (t 0.64), V2b −0.011R (t −0.46): no change.

## Side by side (OOS, 36 sessions, 34,656 scored Live lots; never-worked base rate 24.07%)

| item | Analyst B | Analyst A | diff |
|---|---|---|---|
| M1 mean per-session AUC (day t) | 0.5980 (8.73) | 0.5980 (8.73) | 0.0000 |
| M1 AUC w/o best 1 / 2 sessions; pooled | 0.5951 / 0.5923; 0.5785 | 0.5951 / 0.5923; 0.5785 | 0.0000 |
| M1 share of sessions above 0.5 | 88.9% | 88.9% | 0 |
| M2 geometry + cost: mean AUC (day t) | 0.6004 (10.67) | 0.6004 (10.67) | 0.0000 |
| M3 geometry + setup rate + family: mean AUC (day t) | 0.5989 (9.06) | 0.5989 (9.06) | 0.0000 |
| B1 setup's prior never-worked rate: mean AUC (day t) | 0.5542 (4.70) | 0.5542 (4.70) | 0.0000 |
| Leg 2: M1 − M2 paired (day t, one-sided p) | −0.0024 (−0.31, 0.620) | −0.0024 (−0.31, 0.620) | 0.0000 |
| Leg 3: M1 − B1 paired (day t, one-sided p) | +0.0438 (3.39, 0.0009) | +0.0438 (3.39, 0.0009) | 0.0000 |
| M1 − M3 paired (day t) | −0.0009 (−0.12) | −0.0009 (−0.12) | 0.0000 |
| Holm p: leg 2 / leg 3 | 0.620 / 0.0017 | 0.620 / 0.0017 | 0 |
| Needed t for legs 2 and 3 | 2.030 | 2.030 | 0 |
| Brier skill vs base rate: pooled; per-session mean (day t) | 0.0366; 0.0447 (4.19) | 0.0366; 0.0447 (4.19) | 0.0000 |
| Top-decile lift: ratio (day t vs 1); points (day t) | 2.03x (12.42); +23.7 pts (11.37) | 2.03x (12.42); +23.7 pts (11.37) | 0 |
| Bridge V1 pooled gap, flagged − rest (day t) | +0.018R (0.66) | +0.018R (0.66) | 0.000R |
| V1 gap w/o its most negative session | +0.031R | +0.031R | 0.000R |
| Bridge V2 inside-setup gap (day t) | +0.014R (0.55) | +0.014R (0.55) | 0.000R |
| V2 gap w/o its most negative session | +0.028R | +0.028R | 0.000R |
| Bridge V2b setup-mates gap (day t); flagged covered | −0.013R (−0.53); 83.9% | −0.013R (−0.53); 83.9% | 0.000R |
| V2 gap, M2 / M3 / B1 | +0.015R / −0.014R / +0.063R | +0.015R / −0.014R / +0.063R | 0.000R |
| V2b gap (day t), M2 / M3 | −0.044R (−2.63) / −0.056R (−2.42) | same | 0.000R |
| Null N1 (30 refits) | not run (time limit) | mean 0.517, max 0.540, M1 above all | n/a |
| P1 legs 1 / 2 / 3 | yes / **no** / yes | yes / **no** / yes | same |
| Verdict | **FAIL (mechanical)** | **FAIL (mechanical)** | same |

No difference above 0.005 AUC or 0.02R exists, so there is nothing to explain. The match is exact (same
sklearn 1.10.0, same seed, deterministic fits), which also means A's fold boundaries, label filter, `fam_code`
rule, shrink weights and metric code do what PREREG says.

## Groups of lots cited (Live, LR8 R, OOS 36 sessions; identical in A's file)

| group (M1 top decile within session) | lots | sessions | avg R | w/o best day | w/o top 2 days | w/o worst day | day t | never-worked rate |
|---|---|---|---|---|---|---|---|---|
| flagged | 3,484 | 36 | −0.093 | −0.099 | −0.104 | −0.086 | −5.40 | 47.6% |
| rest | 31,172 | 36 | −0.133 | −0.138 | −0.146 | −0.103 | −4.43 | 21.4% |

Best-day share is not meaningful for either group (both totals are negative: −325.3R and −4,143.5R; the best
session is a small positive against a negative total). A reports it as not a number; same data.

## What the numbers say in plain words
- Never-worked lots can be ranked at entry: the flagged tenth is never-worked 48% of the time against 24% overall.
- But the stop / cost geometry alone ranks them at least as well (0.600 against 0.598). The stock, market,
  crowding and setup-record columns add nothing on top of it (leg 2 fails, M1 − M3 is about zero).
- The flag does not reach R: flagged lots are not worse than the rest after costs (pooled gap +0.018R, inside
  setups +0.014R, both the wrong sign; setup-mates −0.013R, day t −0.53). More never-worked lots in the flagged
  group are offset by the rest of its lots, as expected when the flag is mostly "tight stop".
- One thing worth a look later, as a question only, not a finding: the geometry-only flags (M2, M3) show a
  setup-mates gap of −0.044R / −0.056R with day t −2.6 / −2.4, while their pooled and inside-setup gaps are about
  zero. It is a companion metric, one of several bridge lines read, and it decides nothing here. Anything that
  would turn it into a per-setup filter runs into guardrail STOP2 (rule 26: 0 of 31 such conditions passed,
  −58.2R, research/crunch/w4_conditions/RESULTS.md) and needs the owner asked first.

## Limits
- 36 OOS sessions, one market stretch, paper fills; lots overlap within a session (the session is the error unit).
- A blind replication from the same dataset checks the fold, fit and metric code. It does not check the dataset
  build (labels, features, de-duplication), which both analysts took from `ds_v2.parquet`.
