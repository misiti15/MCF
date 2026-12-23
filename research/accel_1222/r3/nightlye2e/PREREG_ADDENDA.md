# PREREG addenda (each written before the run it covers)

ADDENDUM-2A (02:30Z, before any part-2 run): code reading shows ULT-26_symbols.json (LEV) is used by vw_lib only in a
function C5-NMW-S-short's mask does not call, so pre-registered Edit A cannot change any key. Edit A is kept (expected:
C5-NMW-S-short entries MISS and are recomputed, keys unchanged = conservative invalidation) and Edit A' is added:
research/ultimate_1119/modules/ULT-22_symbols.json (non-.py data file, a class r1's key missed) — remove the symbol with
the most ULT-22-wb4-wide-etf-long hits on the sample months (ties alphabetical); pass requires that setup's keys to change
and the cache to return the new keys. Edit B (cwt_live_lib.a7 wrapper excluding NM1-cwt09's top-hit symbol) also reaches
C5-NMW-S-short through vw_lib.a7 -> CW.a7 (a cross-folder import), so both cross-folder setups are tested by Edit B.

ADDENDUM-1B (03:3xZ 12-23, before resuming part 1): the host restarted at ~03:28Z during run r2_new attempt 1 (started
03:21:38; no exit code recorded; this is a host restart, not an OOM). Rep 1 (k4cold_s1, r1_old, r1_new [attempt 2 after
one OOM], r1_k4) is complete and kept. The driver resumes at r2_new (logged as a new attempt) with the pre-registered
order unchanged. Only change: the memory-cgroup path in run_part1.sh is now read from /proc/self/cgroup (the cgroup id
changed with the restart). Caveat stated in advance: rep 1 ran at load ~4-7 with other agents' jobs; reps 2-3 may run on
a quieter box, so absolute seconds are not comparable across reps; the within-rep ratios are the pre-registered measure.

ADDENDUM-2B (04:5xZ, after part-2 cold fill/ref0/pick, BEFORE the edit/ref1/warm1 phases and before any guard verdict):
the cold fill shows the audit hook DID see both synthetic reads (G1 literal and G2 dynamic, via pd.read_parquet on a
Path: pandas opens local files through Python's open). So pre-registered step 4's premise (G1 invisible) is false: G1 is
cached with its parquet recorded as a dependency (correct behaviour, not a guard test). Reported as such. To actually test
the guard, two more synthetic modules are added after warm1 (test tree only), reading through pyarrow's C++ filesystem:
G3 `pyarrow.parquet.read_table("<...>/g3_syms.parquet")` built from a quoted literal file name -> PASS = entry refused
(not_cacheable) on every run and its keys always equal the fresh reference; G4 same reader with the path built
dynamically (no literal) -> expected CACHED and STALE after its parquet changes (the stated residual risk; reported).
Phases: warm2 (adds G3/G4), then change g3/g4 parquet contents, then warm3 + ref3, compare. Also: G2's data edit (in the
pre-registered 'edit' phase) is now expected to INVALIDATE G2 (hook saw it), not go stale.
