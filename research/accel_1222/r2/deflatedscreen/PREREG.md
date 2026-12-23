# PREREG — track "deflatedscreen" (r2), written 2026-12-22 BEFORE any score is computed or joined to live outcomes

Educational only — not financial advice.

## Question
Does a generator-overfitting discount (CSCV probability of backtest overfitting, deflated Sharpe, permutation-null
deflated t), computed only from generator-time information, rank placed GEN setups better than the generator's own
raw screen score and better than the base rate, on later Live results?

## What I already saw before writing this (disclosure)
- verdicts.csv counts for GEN-prefixed setups: 157 rows; BAD 22, UNDECIDED 8, GOOD 1, NO_REPS 111, NO_TRADES 15;
  part fit 109 / test 48. I did NOT look at any GEN setup's live R, nor at any per-setup verdict vs screen score.
- Run reports: picks' recorded screen stats (train/valid n, exp R, score). No live data joined.

## Universe
GEN setups that are raw generator picks with a frozen spec in a run report: research/generator/runs/*.json (13 runs),
research/generator/genfill_1221/batch01-04.json (code branch) and research/generator/genx_1205/batch01-05/run.json
(research branch). Excluded: Workbench copies (-WBn: modified, not generator output), GEN-POD* (hand-made), unplaced
picks (no live record). One "run" = one generator invocation (22 runs/batches), each with its own n_tried.

## Panel (2-year screen engine, generator.data, open months only)
- Months 2024-10, 2025-03 .. 2026-10 (the locked block 2024-11..2025-02 is never read: data.load asserts it).
- Rows with date > 2026-10-05 are DROPPED from every score (uniform cut before the first live session 10-06, so no
  panel day overlaps any live outcome; all runs are dated >= 10-19). The original runs saw slightly different end dates
  (Oct runs: to 10-07; Dec runs: possibly to 12-03) — stated, not reproduced.
- Code: /home/user/MCF read-only (generator/arena code identical to the code branch, diff checked), with the r1/compute
  V2 first-hit kernel (exact identity verified by r1 + its verifier). PYTHONDONTWRITEBYTECODE, NUMBA_CACHE_DIR in my folder.
- Sanity check (not a score): recompute each pick's train/valid n and exp R on <= 10-07 and compare with the run report.

## Trial set per run (for PBO / DSR / null)
Regenerate the run's random specs with its own seed: quantile_table(P, seed), generate(qtab, n_random, seed,
seen = registry keys dated before the run, avoid = {}). n_random = n_tried - seed specs screened. The family-avoid set
of that day cannot be rebuilt, so the trial set is an approximation of the one the run screened (validation: share of
the run's non-seed picks whose key is in the regenerated set). Picks are added to their run's trial set if missing.

## Scores (all from the panel <= 2026-10-05; no live data)
Per spec: first qualifying bar per symbol-day, production-cost R of its side x geometry (generator definition).
- RAW (comparator, primary): the run report's recorded screen `score` (what the generator actually ranked by).
  RAW-T (secondary comparator): my full-period day-clustered t on the cut panel.
- PBO (CSCV, per pick): 20 open months -> 10 blocks of 2 consecutive months (Oct 1-5 joins the last block);
  all C(10,5) = 252 IS/OOS splits. Performance = mean R per trade in the half (a spec is ranked in a half only with
  >= 10 trades there). PBO_i = among splits where pick i is in the IS top quintile of its run's trial set, the share
  where its OOS relative rank is below the median. Never IS top quintile -> PBO_i = 1. Lower = better.
  Run-level classic PBO (argmax IS -> OOS rank < median) is reported per run (not a per-setup score).
- DSR (deflated Sharpe, Bailey & Lopez de Prado 2014, per pick): series = per-active-day sum of R; SR = mean/sd;
  T = active days; skew g3, kurtosis g4 of that series; V = variance of SR across the run's scored trials (>= 30
  trades); N = the run's n_tried; SR0 = sqrt(V)*((1-g)*Phi^-1(1-1/N) + g*Phi^-1(1-1/(N e))), g = 0.5772;
  DSR_i = Phi((SR_i - SR0) sqrt(T-1) / sqrt(1 - g3 SR_i + (g4-1)/4 SR_i^2)). Higher = better. **PRIMARY score.**
- DEFL (permutation null, per run): null panel = the r_* outcome columns permuted jointly across rows WITHIN each
  (day, minute) slot (seeded; keeps the market/timing component and the random baseline, destroys the stock-level
  signal->outcome link). The run's whole trial set (same n_tried) is re-screened on its null panel (1 permutation per
  run, seed = run seed). DEFL_i = t_i - max_j t_j(null) where t = full-period day-clustered t. Also reported: per-pick
  spec-specific null z_i = (t_i - mean)/sd over 50 within-slot resamples of the pick's own rows.
Configs: RAW, RAW-T, DSR, PBO, DEFL, Z = 6 scores; 1 null method; 1 block scheme; 1 cut rule. All counted and reported.

## Outcomes (Live run 1, LR8 R after costs, truth/trades.csv; joined only after all scores are frozen + hashed)
- Per setup avg R per trade (all accounts), eras: ALL (10-06..12-21), PRE (< 12-02), ARENA (>= 12-02). A setup enters
  an era's test with >= 10 trades and >= 3 active days in that era.
- not-BAD: verdicts.csv verdict in {UNDECIDED, GOOD} vs BAD (verdicted only; ~31 GEN, 9 not-BAD: tiny, CIs given).

## Hold-outs
- H1 by-setup: GEN universe setups in split.json test part; the cut threshold is fitted on fit-part GEN setups.
- H2 out-of-time by run date: fit = runs dated before 2026-11-15, test = runs dated 11-25 and later (threshold from fit).
  Expected to be thin (late runs have few sessions); reported as is.

## Decision rule ("low priority" cut) and firm bar
- Cut = bottom tercile: threshold = 33rd percentile of the score among the FIT setups (same rule for RAW and each new
  score). Kept = above threshold.
- Gap = mean(avg R | kept) - mean(avg R | cut), unweighted across setups; 2,000 grouped bootstrap resamples over
  truth parent groups (seed 20261222); paired: the same resamples for every score.
- FIRM only if, for the PRIMARY score (DSR), on H1 in the ALL era: (a) gap 95% CI > 0 (beats base rate / random cut)
  AND paired gap(DSR) - gap(RAW) 95% CI > 0 (beats raw); AND (b) not-BAD share among cut <= not-BAD share among kept,
  with the share of not-BAD demoted stated (Wilson CI); AND the H2 gap point estimate has the same sign (H2 too thin
  for a CI bar). Other scores/eras are reported as secondary (multiple comparisons: 6 scores x 3 eras x 2 hold-outs).
- Secondary: Spearman(score, avg R) with grouped bootstrap CI; AUC for BAD among verdicted.
- If it fails: say plainly this closes the generator-screen-to-live question for these scores.

## Rules
No repo writes, orders, config or rule changes. Locked block never read. Panel never written to disk (disk ~2.2 GB).
Any queue-priority use is an owner decision; nothing applied.

## Addendum A (2026-12-22 ~21:15 ET-agnostic, BEFORE any score exists and before any live join) — implementation deviations
- Memory: the full 28.8M-row panel was OOM-killed twice in the shared memory cgroup (other agents' jobs). The compute was
  rewritten to stream month by month (stream.py), each month built in 3 symbol chunks. Real per-spec results are exact
  (chunked vs unchunked build: 0 of 20 pick results differ on 2025-06; additive per-day sums, moments at month end).
- Null: the within-slot permutation (and the per-pick resamples) now permute within (day, minute, symbol-chunk) instead
  of (day, minute): a random 1/3 partition of each slot. Still a valid within-slot null (slightly stricter). One permutation
  per run, seeded by run seed + month + chunk.
- qtab: ONE quantile table from a uniform 3% sample of all train-month rows (seed 20261222), not each run's own 400k
  sample. Trial sets are therefore approximate: 74-86% of each run's regenerated random keys are in that day's registry
  (logged per run in stream.log / meta); 2-5 of 5 and 5-9 of 10 picks per run are in their regenerated set (missing picks
  are appended). Picks' own stats are exact regardless.
- PBO detail fixed now: a combo where the pick has < 10 OOS trades is excluded from its PBO_i (neutral).
- Everything else as pre-registered. Configs unchanged (6 scores).

## Addendum B (before the live join) — DSR precision
scores.csv first stored DSR rounded to 4 decimals; 145 of 160 picks rounded to 0.0000, which turns the primary score into a
tie. Fixed before any join: column DSR now holds the DSR z-argument (Phi^-1 of the deflated Sharpe probability; identical
ranking to the unrounded probability), DSR_p the probability. No outcome was seen. Note for the reading: only 15 of 160
picks have DSR_p > 0.00005 and the max is 0.07 — by the deflated Sharpe, no pick clears the expected best-of-N noise.
Panel check: Oct-run picks reproduce their recorded train/valid trade counts within a few trades (53% / 64% exact) and
exp R within 0.013 (data/earnings-file refreshes since October); Dec-run valid stats differ as expected (they saw data to 12-03).
