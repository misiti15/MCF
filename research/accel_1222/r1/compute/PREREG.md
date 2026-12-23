# PREREG — track "compute" (r1), written 2026-12-22 before any timing or scoring

Educational only — not financial advice.

## Question
Where does wall-clock go when MCF turns ideas into scored setups (Setup Generator `python -m mcf.research.generator run`,
the 2-year screen it runs, bench10), and can it be made faster with IDENTICAL outputs?

## Engines in scope
1. Setup Generator (mcf/research/generator: data.load -> quantile_table -> generate -> screen -> existing_keys -> pick).
2. bench10 (research/ultimate_1119/top10/bench10.py): only the stages whose inputs exist locally (the 1-minute caches
   data/cache_hist and data/cache_fresh are NOT on this machine, so walk1 / t2 cannot be timed; stated, not guessed).

## Method
* Code is used read-only from /home/user/MCF (HEAD = research branch; generator code identical to the code branch).
  PYTHONDONTWRITEBYTECODE=1 and NUMBA_CACHE_DIR in my folder so nothing is written into the repo.
* Open months only (lib refuses the locked block; no MCF_HIST_ALLOW_LOCKED).
* Stage profile: time each stage of a dry-run (no --apply, no seeds from git) on the same inputs.
* Prototypes are written in my folder; the original functions are the reference.

## Development vs hold-out (pre-registered)
* DEVELOPMENT inputs: panel months 2025-06, 2025-07, 2026-01 (train+valid both present); spec seed 20261201, 600 specs.
* HOLD-OUT inputs (touched once, after the prototype is frozen): panel months 2025-09, 2025-10, 2026-03, 2026-04
  (different months), spec seed 20261222 and 20261223, 3000 specs each (different specs) — plus, if memory allows, the
  full open panel with one seed.
* Pass criterion (firm): on the hold-out, every per-spec result dict (train/valid/all stats, regimes, excess, per_day,
  recent stats, tier1, score) is IDENTICAL to the reference (exact equality after JSON round trip; floats compared
  exactly). Ranking order identical. Any mismatch on any spec = FAIL for that prototype (reported, not patched on the
  hold-out). Speed metric = median of 3 wall-clock runs, same machine, same worker count, reported before/after.
* Panel-build prototypes (caching) pass only if every array is bit-identical (np.array_equal with NaN equal).

## Error introduced
For an exact-identity speedup the decision error is 0 by construction; any non-identical result is reported as a
fail with the count of differing specs and how many tier1/rank positions moved.

## Counting
Every prototype variant tried is counted (configs_tried) and listed in RESULTS, passing or not.

## Out of scope
Making a simulator match live trade-for-trade (fastval swarm). No repo writes, no orders, no config changes.

## Addendum A (2026-12-22, before running it) — overlap-check cache
Profiling showed screen.existing_keys (overlap check vs every enabled lab setup on 2 sample months) took 353 s for 79
setups on this (shared) machine — more than the whole screen. Prototype existcache.py caches each (setup, month) hit
list under a content key (module bytes + sibling .py, window, min_adv, month frame signature, sha of all mcf/*.py).
Hold-out: fill the cache with the code-branch config of 2026-12-10 (aa89df45c8), then run with the code-branch head config
(c8249a3edf, 2026-12-21) and compare against a fresh reference run on that head config: every setup's key array and the
skipped list must be identical. Report cold / warm / reference wall-clock and hit/miss counts. Development: none beyond
reading the code (the prototype is written once; any fix after the hold-out run is reported as a fail + rerun count).
