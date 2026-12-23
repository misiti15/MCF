# PREREG — track "computestack" (r2), written 2026-12-22 ~20:35 UTC BEFORE any timing or identity check

Educational only — not financial advice. Engine: Setup Generator 2-year screen (generator panel, open months only).

## Code under test
* Code branch `claude/intraday-trading-system-witis4` at commit decafa46d41f73092c6810d236d54d3f21fa60d3 (file CODE_COMMIT),
  extracted with `git archive` (mcf/, config/, research/*.py|json|jsonl|yaml|txt) into `code_old/`; history2y data and the
  two parquet side files are symlinks to the read-only originals. Not the 12-04 research-branch checkout.
* `code_new/` = identical copy + the candidate patch (draft PR diff = `diff -ru code_old/mcf code_new/mcf`):
  - K1 Screen V2: `screen.spec_mask_idx` = cached (window, min_adv) row index per panel + one numba pass per spec,
    first passing row per symbol-day (r1/compute fastscreen2, verified r1/verify_compute). The cache is built in
    `screen()` before forking so workers share it.
  - K2 Panel build V3: the two integer-code replacements in `data.build_month` (r1/compute fastbuild).
  - K3 existing_keys once per process: `screen.existing_keys` memoised in-process under a key = sha256 of the
    config yaml bytes read + every enabled lab module file and every file in its folder + months/accounts/prefix +
    id(panel). (Not the persistent disk cache.) A production nightly run is one batch per process, so K3 saves only in
    multi-batch drivers (GEN-FILL style).
  Nothing else changes. No repo writes; the patch lives in scratch only.

## Hold-out inputs (never used before by r1 or its verifier)
* Panel: the FULL open panel (all 23 open months; locked months refused by data.load's assert; never read).
* Spec seeds 20261231, 20270101, 20270102; 3,000 random specs each (production default); `--no-seeds` (no Setup lab
  seeds: no git here; GEN-FILL 12-21 also had 0 seed specs); n=10, min_long=5 (CLI defaults); date "2026-12-23"
  (only names), dry run (apply=False).

## Measurements
E1 PRODUCTION CLI, cold process, end to end (what `python -m mcf.research.generator run` does with defaults: panel
   build workers=3 spawn, screen_workers=4 fork, NUMBA_NUM_THREADS=1): old vs new, alternating order, 3 reps each
   (seeds 20261231 / 20270101 / 20270102, same seed for the old/new pair). Wall-clock of the whole process + stage split.
E2 WARM-PANEL MULTI-BATCH (GEN-FILL style, workers=1, screen_workers=1): one process loads the panel once, then runs
   3 batches old and 3 batches new interleaved (old,new / new,old / old,new) on the same panel, seeds as E1.
   Reported: per batch and per 3-batch run (sum of the measured batches of each path = the measured run time).
E3 NUMBA JIT: compile time of the V2 kernel in a fresh process with an empty cache dir (cold) vs loading from
   cache=True (warm), 3 reps each.
Stage split (E1, E2): panel load, quantile_table, tried_families, generate, screen, rank, existing_keys, prior_eval
   (evaluate of every prior GEN setup), pick, other (= total − named stages).

## Exact-identity pass bar (firm), checked on EVERY E1/E2 old/new pair
1. Every per-spec screen result dict identical (JSON, sort_keys, exact floats).
2. Ranking order identical; tier-1 key set identical.
3. existing_keys: identical key arrays for every setup and identical not-checked list.
4. prior_eval dicts identical (including `_keys` arrays).
5. Picks and final chosen setups: the whole run report identical except `runtime_s`.
6. E1 only: every panel array sha256 identical between old (original build) and new (V3) build.
Any difference anywhere = FAIL of the stacked patch (reported with counts, not fixed on the hold-out).
Error introduced is reported as the count of differences (expected 0).

## Speed metric
Median of the 3 reps (E1 whole process; E2 per batch and 3-batch run), ratio old/new. Machine is shared (4 cores,
other swarms running); load average logged at each run start. No result is dropped.

## Optional (4) cache-key fix
Only if time allows after E1–E3: persistent existing_keys cache with a key over the module's whole folder (all files)
plus every file actually opened/imported while the module runs (found by a Python audit hook on a sample month).
Firm only if all current enabled lab modules (58 expected) are shown covered and an edit to a symbol JSON copy and a
cwt_live_lib copy each produce a cache miss. Development = the 12-21 config; nothing to tune.

## Counting
Every variant tried is listed in results.json (configs_tried). Nothing applied; merging is an owner-approved code PR
outside 09:30–16:00 ET.
