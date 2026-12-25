Educational only — not financial advice
# A10 panel build and spec redraw (2-year screen; scored on data to 2026-10-07 only)
**1. PREREG premise is wrong for 13 of 22 runs.** The run notes say "valid ..2026-10-07", but that text is hard-coded. Trades / trades-per-day gives 426 sessions
for the 9 October runs (192 in 2026 = to 10-07), 446 for 11-25, 12-02, 12-04 and 466 for 12-05 (5), 12-20, 12-21 (4). So those 13 saw 20 or 40 sessions after 10-07
(to 11-04 / 12-03 if there is no gap). Valid counts agree: 1.00x of the file for October runs, 0.92-0.94x and 0.77-0.81x for the later ones. 10-08 on is unseen only for the 9.
Population by last session seen: 10-07 = 27,228 specs, 96 tier 1, 90 picks, 5 tier 1 neither skipped nor picked; 11-04 = 9,224 / 48 / 20 / 19; 12-03 = 30,052 / 154 / 50 / 65.
**2. Match.** Plain redraw misses the 95% rule in ALL 22 runs (67-77%): thresholds keep 2 figures and the rebuilt panel moves some by a rounding step. The random stream itself is right
(invalid-draw counts agree in all 22). Moving thresholds by 1-2 rounding steps (up to 7 for the two prior-day-level distances) until the logged hash fits confirms 100% of logged keys and all tier-1 specs; none had to come from the run files.
4 redraws never logged are kept as in_registry = False. 5 keys are in both 12-04 and 12-05 (that worktree did not have the 12-04 registry), so `key` alone is not unique: use run + key.
**3. Rebuild gap.** Top-50 train counts differ from the files by about 1% (median), avg R by 0.005-0.010R, worst 0.40R; valid counts are within about 0.2% (median) for October runs. Likely the March 2025
warm-up after the locked gap (not proven). Use `file_tier1`, `overlap_skipped`, `picked` (logged) for stage status; `tier1`, `score`, `rank` are recomputed. 18 of 160 picks were not tier 1 in the file.
| run | seed | specs (lab seeds) | plain match | hash-confirmed | tier 1: plain / confirmed / file | rankable: here / file | tier 1 here / also in file | valid n vs file | last session seen |
|---|---|---|---|---|---|---|---|---|---|
| 2026-10-19 | 20261019 | 3000 (0) | 71.4% | 100% | 9 / 16 / 16 | 1991 / 1990 | 18 / 16 | 1.00 | 10-07 |
| 2026-10-20 | 20261020 | 3146 (146) | 68.6% | 100% | 4 / 7 / 7 | 2126 / 2120 | 8 / 6 | 1.00 | 10-07 |
| 2026-10-21 | 20261021 | 3000 (0) | 71.8% | 100% | 3 / 7 / 7 | 1987 / 1981 | 8 / 6 | 1.00 | 10-07 |
| 2026-10-22 | 20261022 | 3000 (0) | 73.8% | 100% | 7 / 12 / 12 | 1981 / 1980 | 12 / 11 | 1.00 | 10-07 |
| 2026-10-23 | 20261023 | 3000 (0) | 73.6% | 100% | 7 / 12 / 12 | 1911 / 1908 | 13 / 12 | 1.00 | 10-07 |
| 2026-10-26 | 20261026 | 3000 (0) | 71.3% | 100% | 3 / 7 / 7 | 2000 / 1992 | 7 / 7 | 1.00 | 10-07 |
| 2026-10-27 | 20261027 | 3082 (82) | 66.7% | 100% | 4 / 10 / 10 | 2049 / 2044 | 12 / 9 | 1.00 | 10-07 |
| 2026-10-28 | 20261028 | 3000 (0) | 67.2% | 100% | 10 / 12 / 12 | 1978 / 1974 | 14 / 10 | 1.00 | 10-07 |
| 2026-10-29 | 20261029 | 3000 (0) | 66.9% | 100% | 5 / 13 / 13 | 1977 / 1974 | 11 / 10 | 1.00 | 10-07 |
| 2026-11-25 | 20261125 | 3148 (148) | 66.7% | 100% | 14 / 25 / 25 | 2071 / 2068 | 24 / 16 | 0.92 | 11-04 |
| 2026-12-02 | 20261202 | 3076 (76) | 74.6% | 100% | 10 / 15 / 15 | 1991 / 1997 | 13 / 9 | 0.93 | 11-04 |
| 2026-12-04 | 20261204 | 3000 (0) | 66.8% | 100% | 5 / 8 / 8 | 1946 / 1951 | 3 / 2 | 0.94 | 11-04 |
| 2026-12-05-b1 | 20261205 | 3000 (0) | 70.0% | 100% | 9 / 12 / 12 | 1933 / 1934 | 12 / 9 | 0.81 | 12-03 |
| 2026-12-05-b2 | 20261206 | 3000 (0) | 74.4% | 100% | 8 / 12 / 12 | 1961 / 1958 | 15 / 8 | 0.80 | 12-03 |
| 2026-12-05-b3 | 20261207 | 3000 (0) | 77.3% | 100% | 9 / 12 / 12 | 2014 / 2010 | 10 / 8 | 0.79 | 12-03 |
| 2026-12-05-b4 | 20261208 | 3000 (0) | 72.6% | 100% | 12 / 19 / 19 | 2001 / 2004 | 18 / 11 | 0.79 | 12-03 |
| 2026-12-05-b5 | 20261209 | 3000 (0) | 70.9% | 100% | 15 / 20 / 20 | 1977 / 1970 | 20 / 10 | 0.77 | 12-03 |
| 2026-12-20 | 20261220 | 3052 (52) | 74.4% | 100% | 6 / 12 / 12 | 2032 / 2025 | 10 / 6 | 0.81 | 12-03 |
| 2026-12-21-b1 | 20261221 | 3000 (0) | 70.1% | 100% | 7 / 14 / 14 | 1949 / 1947 | 12 / 8 | 0.78 | 12-03 |
| 2026-12-21-b2 | 20261222 | 3000 (0) | 68.8% | 100% | 7 / 13 / 13 | 1952 / 1942 | 14 / 9 | 0.80 | 12-03 |
| 2026-12-21-b3 | 20261223 | 3000 (0) | 69.9% | 100% | 11 / 18 / 18 | 1954 / 1948 | 14 / 8 | 0.78 | 12-03 |
| 2026-12-21-b4 | 20261224 | 3000 (0) | 69.8% | 100% | 16 / 22 / 22 | 2000 / 1997 | 24 / 14 | 0.80 | 12-03 |
Run order: dump_panel.py, redraw.py, score.py, forward.py (env MCF_ROOT, A10_PANEL). forward.py: only `A10_FROZEN=1` reads days after 10-07; run once, frozen, 2026-12-25 (`history.py forward`). Tested on 2026-09-01..10-07,
parity with screen.evaluate on 177 specs. Output N, S (LR8), G (gross), C and CG (average stock, net and gross), specs x days in specs.parquet order; flagged days are in days.csv and must be dropped.
C averages the whole $20M+ universe, as the generator's own control does. cache_hist and the 5-minute frames were deleted after the dump (rebuild: scratchpad build.sh).
forward.npz: 66,508 specs x 55 days (49 clean: H1 27, H2 22). history.py -> history.npz (N, S, C; 388 days 2025-03-24..2026-10-07, no gross). `history.py check`: counts equal specs.parquet for every spec; no average R printed.
