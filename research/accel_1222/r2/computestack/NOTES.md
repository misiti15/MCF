# computestack (r2) — stacked generator speedups, measured end to end

Educational only — not financial advice. Engine: Setup Generator 2-year screen (generator panel, open months only;
locked block 2024-11..2025-02 never read — data.load asserts it). Code: code branch at decafa46d4 (CODE_COMMIT).
Pre-registration: PREREG.md (sha256 in PREREG.sha256) + PREREG_ADDENDA.md (every deviation, written before the run it covers).

## What was stacked (draft PR diff: draft_pr.diff, scratch only)
* K1 Screen V2 — `screen.spec_first_idx`: cached (window, adv floor) row lists (int32) + one numba pass per spec,
  first passing row per symbol-day. Used by `evaluate` (so screen, prior_eval and pick all use it). Built before fork.
* K2 Panel build V3 — two integer-code replacements in `data.build_month`.
* K3 existing_keys once per process — in-process memo keyed by config bytes + every enabled lab module's whole folder.
* Draft test: draft_tests/test_generator_screen_identity.py (300 random specs on a synthetic panel; passes).

## Hold-out results (seeds 20261231 / 20270101 / 20270102, 3,000 specs each, n=10, min_long=5, dry run, no seeds)
Identity bar (per-spec dicts, ranking, tier-1 set, existing_keys arrays + not-checked list, prior_eval incl. keys,
whole run report incl. picks, panel arrays): **0 differences in every one of 7 old/new pairs** (21,000 spec results,
10 picks per pair, 60 lab setups / 47,399 overlap keys, 143 prior GEN evaluations, 80 panel arrays on 30.3M rows).

### E1 — production run, cold process, FULL open panel (30,274,538 rows), screen workers 4, build workers 1
| | old | new | ratio |
|---|---|---|---|
| whole process | 1,139 s | 648 s | **1.76x** |
| panel load (build) | 551 | 274 | 2.01 |
| screen (4 workers) | 260.8 | 69.2 | 3.77 |
| existing_keys | 297.9 | 292.9 | 1.02 (one batch per process: memo cannot help) |
| prior_eval (143 GEN) | 21.5 | 7.0 | 3.09 |
| pick | 3.6 | 0.8 | 4.7 |
1 rep only (old first, load 2.6 -> new, load 1.3). The reversed-order 2nd rep was OOM-killed twice (shared cgroup).
Caveat: single unreplicated pair; old ran first, so a disk-cache order effect on panel load cannot be excluded; the
panel-load ratio (2.0x) is larger than r1's per-month V3 measure (-19..-33%), so treat ~1.76x as an upper-ish point.

### E2 — warm panel, multi-batch (GEN-FILL style), 6-month open panel (8,180,444 rows; memory fallback, ADDENDUM-MEM)
| | 1 screen worker | 4 screen workers |
|---|---|---|
| median batch, old | 573.8 s | 374.5 s |
| median batch, new (memo warm) | 55.3 s | 43.5 s |
| first batch in a process, new (computes existing_keys once) | 476.1 s | 289.4 s |
| 3-batch run in ONE process (measured, w1) | 1,579 s -> 575 s = **2.75x** | n/a (3 batches over 2 processes) |
Stage medians (w1, old -> new): screen 154 -> 48 s (3.2x), existing_keys 381 -> 1.6 s (memo; 408 s on the first new
batch), prior_eval 6.6 -> 2.0 s, pick 0.9 -> 0.3 s; quantile/tried_families/generate ~1 s each, unchanged.
The never-broken-down "~220 s overlap + pick" in r1 is almost entirely existing_keys (266-416 s here under load);
pick itself is < 1 s and prior_eval 5-21 s.

### Multi-worker (2)
Fork + numba with NUMBA_NUM_THREADS=1: no deadlock or hang in any forked run that used the compiled kernel (E1 new: 1 process; E2 4-worker new path: 3 batches; dev smoke: 2 batches). The kernel compiles/loads in each child from the shared cache dir.
Multi-worker speed is confounded by machine load (load 3-15 on 4 cores from other swarms): same-pair ratios are clean,
cross-pair ones are not. At similar load, 4 workers vs 1 gave only ~1.0-1.6x on the screen for both paths (the box had 4 cores shared with load 10-15); the K1 ratio holds at 4 workers (screen 3.2-3.8x within each pair).

### E3 — numba JIT
Cold compile of the K1 kernel (4 signatures, 1-4 conditions): 1.36 / 1.72 / 1.39 s; with cache=True warm: 0.31 s.
Negligible against a 650 s run.

## Where the time goes now (new path, full panel, one batch): existing_keys 293 s (45%), panel load 274 s (42%),
screen 69 s (11%). The next exact lever is the overlap check (see (4)).

## (4) persistent existing_keys cache (optional)
Dependency audit (deps.py, audit hook + static imports, 60 enabled lab setups of the code-branch config on 2025-06):
r1's key (module + sibling .py + mcf/*.py) misses 7 setups: ULT-22 (ULT-22_symbols.json), ULT-HV1 and ULT-HV2
(H5V_symbols.json), ETFDISP-late-dip-hidisp-long (ULT-32_symbols.json), C5-NMW-S-short (vw_lib reads
research/ultimate_1119/modules/ULT-26_symbols.json from ANOTHER folder and imports cwt_live_lib), NM1-cwt09 and
CWT09-...-WB4 (cwt_live_lib from research/bdi/cwt/live). The verifier's CWT14-...-WB5 is NOT a miss on the code branch
(its module lives in research/bdi/cwt/live). A whole-folder key (K3's memo signature) still misses the cross-folder three.
ekcache2.py records dependencies dynamically per entry (audit-hook opens + imported research sources + module folder),
re-imports research libs fresh per entry, and refuses to cache an entry with an unseen data-file literal.
Test (code-branch config, 60 lab setups x 2 sample months = 120 entries, per-phase processes; light symbol-day map, ADDENDUM-K4b):
* cold fill 428.7 s (0/120 refused after the v2 guard fix; v1 refused 64/120), fresh reference 302.1 s;
* fully warm: 120/120 hits in 1.4 s, setup key arrays and skipped list IDENTICAL to the reference (60 setups, 49,861 keys);
* after editing ULT-22 / H5V / ULT-26 / ULT-32 symbol JSONs and cwt_live_lib.py: 42 entries (21 setups) missed and were
  recomputed (147.4 s), result IDENTICAL to a fresh reference on the edited tree (325.8 s); all 7 setups that r1's key
  would have served stale are among the misses (0 not covered). The whole-folder rule also re-runs the other 14 setups
  that share those folders (conservative).
* Limit: the edits happened not to change any hit on these months, so no stale result was demonstrated, only correct
  invalidation. Readers that bypass Python's open audit (pyarrow C++ paths) are covered only by the literal guard;
  frames/context use the r1 size+mtime signature. Needs a cache dir outside git (~1.8 MB for 120 entries).
* Projection (not measured end to end): a nightly single-batch run would drop from the measured 648 s to ~357 s.

## Not done / limits
* E1 has 1 rep, not 3 (memory). E2 used a 6-month panel instead of the full panel (memory) — identity is the bar, and
  E1 covers the full panel.
* The month cache (~4.9 GB) was not built (disk).
* bench10 not timed (1-minute caches absent, as r1).
* This does not shorten time-to-verdict: live seat-sessions remain the bottleneck (truth track).
