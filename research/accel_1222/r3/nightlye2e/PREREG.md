# nightlye2e (r3) — PRE-REGISTRATION (written 2026-12-23 ~02:20 UTC, before any measurement)

Educational only — not financial advice. Engine: Setup Generator **2-year screen** (generator panel, open months only).
The locked block 2024-11..2025-02 is never read: my trees symlink ONLY `frames/`, `context/`, `daily.parquet`,
`daily_parts/` of research/history2y/data (the `locked*` dirs are not reachable from the trees) and data.load asserts it.

Code: code branch commit decafa46d41f73092c6810d236d54d3f21fa60d3 (git archive into scratch; /home/user/MCF only read).
Variants (3 configurations in part 1):
* **OLD** = decafa46d4 unchanged.
* **NEW** = OLD + r2 draft_pr.diff generator hunks (K1 screen V2, K2 int date codes, K3 in-process existing_keys memo;
  K3 is a no-op in a one-batch CLI run, so NEW = "K1+K2" for the nightly path).
* **K4** = NEW + r2 ekcache2 (dynamic-dependency persistent existing_keys cache) wired into screen.existing_keys when
  `MCF_GEN_EKCACHE_DIR` is set; cache dir in scratch.

## Part 1 — nightly CLI single batch, end to end
Command (the real CLI, `mcf.research.generator.__main__.main`, wrapped only by stage timers + digests):
`run --date 2026-12-23 --n 10 --min-long 5 --specs 3000 --seed S --workers 3 --screen-workers 4 --discovery inputs/discovery_latest.json`
(dry run, production defaults: build workers 3 (spawn), screen workers 4, Setup lab seeds ON from
origin/mcf-data:discovery/latest.json extracted read-only into inputs/), full open panel, real panel symbol-day map.
NUMBA_NUM_THREADS=1, NUMBA_CACHE_DIR in scratch (pre-compiled once by a dev run so all variants load from cache).
* Seeds (never used before): rep1 S=20270111, rep2 S=20270112, rep3 S=20270113.
* Order (each variant once in each position): rep1 OLD, NEW, K4 · rep2 NEW, K4, OLD · rep3 K4, OLD, NEW.
* K4 warm-up: before rep 1, one K4 run with an EMPTY cache on seed 20270111 (= "K4 cold fill", timed and reported
  separately; it is also the forced-cold identity check). All rep K4 runs are then warm.
* Page cache: before EVERY run `sync; echo 1 > /proc/sys/vm/drop_caches` (works here; global, perf-only effect), so every
  run starts with a cold page cache. Residency of the frames files (mincore sample) is logged before the drop, after
  the drop and after the run.
* Before each run: log cgroup RSS, free memory and free disk; wait while other RSS > 8 GB or free disk < 1.5 GB.
  Exit 137 (OOM) -> retry the same run, max 3 attempts, every attempt logged in out/attempts.log.
* Reported: process wall seconds (whole CLI process incl. imports) per run; median and range per variant;
  per-rep ratio OLD/NEW and OLD/K4; stage split (panel load, screen, existing_keys, prior_eval, pick, other).
* Identity bar (per seed, all variants + K4 cold fill): 0 differences in per-spec result dicts (incl. seed specs),
  ranking, tier-1 set, existing_keys arrays + not-checked list, prior_eval dicts, whole run report (minus runtime_s),
  picks, and every panel array (sha256).
* Speed claim is made only if all 3 per-rep ratios are > 1; the headline is the ratio of medians with the per-rep range.
  If fewer than 3 reps complete, the claim is reported with the reps that did, labelled.

## Part 2 — K4 true-staleness test (pre-registered)
Map: the real generator panel builder (NEW tree `data.load(months=["2025-06","2026-03"], workers=1)`), i.e. the sample
months only (the cache stores (symbol, date) hits, which do not depend on the map; the map only turns them into ids).
Test tree = hardlinked copy of the K4 tree; every edited file is first un-linked (own inode) so no other tree changes.
1. Cold fill -> reference (production `_existing_keys` logic, ekcache2.reference) must equal cached.
2. Edit A (cross-folder JSON): research/ultimate_1119/modules/ULT-26_symbols.json (read by C5-NMW-S-short via vw_lib):
   remove the symbol with the most C5-NMW-S-short hits on the sample months (ties: alphabetical first).
3. Edit B (cross-folder import): research/bdi/cwt/live/cwt_live_lib.py — append a wrapper that redefines the lib function
   NM1-cwt09-g10-vwaploss-short calls so its mask excludes the symbol with the most NM1-cwt09 hits.
   Pass: after edits, warm cache result == fresh reference on the edited tree (0 differences), AND the edited setups' key
   arrays differ from the pre-edit ones (a real stale result would have been served by r1's key), AND the setups whose
   files were not touched are cache hits.
4. Guard test: add a synthetic lab setup (test tree only) whose module reads a parquet through pyarrow
   (`pd.read_parquet("<literal>.parquet")`). Pass: the audit hook does not see that read and the entry is refused
   (not cached). Also a second synthetic module that builds the path dynamically (no literal): expected to be CACHED and
   to go stale when the file changes — this is the stated residual risk, reported, not hidden.
5. Forced-cold identity on the real full panel = Part 1 K4 cold fill vs K4 warm reps (same seed 20270111).

## Part 3 — exact incremental panel build (month cache)
Per-month cache of build_month output; key = sha256 of (every mcf/**/*.py + research/history2y/lib.py source, month,
panel names, and (name, size, mtime_ns) of frames/month=M/*, context/month=M.parquet, headtail.parquet,
earnings_yf.parquet, daily.parquet). Disk allows only 3 months (~200 MB each): 2025-07, 2025-09, 2026-04.
Pass: (a) cached load bit-identical (dtype, shape, sha256) to a fresh build for every array incl. sym_names, for all 3;
(b) Panel built from cached parts == Panel from fresh parts (all panel_hashes); (c) changing the stat of one month's
context file (test data view: that file replaced by a copy) rebuilds only that month and the result is still
identical; (d) a code edit (comment appended to a mcf file in a test tree) misses all months. Timing: load vs build.

## Configurations counted
Part 1: 3 (OLD, NEW, K4). Part 2: 1 (ekcache2 v2 as in r2, unchanged). Part 3: 1. Total 5. Any deviation is written in
PREREG_ADDENDA.md before the run it covers.

This does not change time-to-verdict (live seat-sessions bind). If saved minutes go to more specs per run, n_tried must
be reported.
