# Skeptic PREREG (verify_compute), 2026-12-22, written before any run
Re-check of claim "compute". Independent re-run on inputs the author did not use:
1. Screen V2 identity + speed: months 2025-09 + 2026-03 (open), NEW seed 20261229, 1500 specs, 1 worker, 2 interleaved reps
   (order alternated: rep1 ref->V2, rep2 V2->ref). Pass = 0 differing per-spec JSON dicts, identical rank(), identical tier1.
   My own harness (not their bench_screen.py); reference = unmodified screen.spec_mask_idx.
2. Panel build V3 identity: month 2025-09 (not used by author) bit-identical arrays (NaN equal, dtype equal), 1 timing pair.
3. Overlap cache: code review of the key coverage (imports of lab modules outside their folder / mcf/), log check of the 600 s batch figure.
Locked block never read. Educational only - not financial advice.
