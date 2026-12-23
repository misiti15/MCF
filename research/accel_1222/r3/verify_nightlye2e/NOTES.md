# verify_nightlye2e (independent skeptic). Educational only - not financial advice. Engine: Setup Generator 2-year screen.
Re-derived: medians/ratios from out/*.json (exact match); identity 0 diffs across all 10 stored runs (own comparison).
Own re-run (trees rebuilt from decafa46d4 + k123.diff, data symlinked open months only):
- dev (2 months, 1000 specs, seed 20270201): OLD 283.5 s, NEW 257.0 s, 0 diffs.
- full panel, 3000 specs, workers 3/4, seed 20270202, cache dropped, quiet box (load ~1): OLD 526.8 s, NEW 391.5 s = 1.35x
  (screen 137->58, panel_load 133->94, existing_keys 232->230). 0 diffs. Peak RSS self 8818->9688 MB, children 5239->6033 MB.
Issues: generator now runs WEEKLY (GEN-WEEKLY, 1 worker "for memory", 12-20 runtime 1077 s, 52 seed specs screened) not
nightly; benchmark screened 0 seed specs (all 144 'seen'); K1 adds ~0.8-0.9 GB peak RSS (NEW OOM 3 of 6 attempts vs OLD 0/3);
K4/K5 keys include code_sig over every mcf/**/*.py: 22 commits touched mcf/ between the 12-02 and 12-20 GEN runs (>=1 per
week), so on the weekly cadence K4/K5 would be cold almost every run (K4 cold 753 s > NEW 512 s).
Single re-run pair only (no reps); trees deleted.
