Educational only — not financial advice

# KQ-16 analyst A — scoring code (committed before the real run)

- `setup_mix.py` — the one helper (`setup_mix`): pooled gap G, inside part I, mix M, no-overlap N, which-setup W,
  fixed-effects gap F, D = I − W, V, tally, paired day t; delete-one-session jackknife; w/o best day / top 2 days.
- `test_setup_mix.py` — tool checks T1, T2, T6 (and the identity / zero-of-R checks) on synthetic lots. No real R.
- `score.py` — the registered computation: reconciles every lot count with data/cut_counts.csv BEFORE reading R,
  then scores the 41 configurations + the T4 reproduction once; T3, T4, T5 (1,000 placebo draws per cut), T6, T7;
  verdict words per Amendment A3; Benjamini-Hochberg over the 36 description cells.
- `make_tables.py` — turns the CSV outputs into the markdown tables of RESULTS_A.md (formatting only).
- `robust_copy.py` — verbatim copy of `mcf/analytics/robust.py` (code branch) for the standard bucket columns.

Run: `PYTHONPATH=<pylib with scipy> python3 score.py <run folder> <out dir> [--dry-run]`. The dry run permutes the
R columns across lots first, so nothing real is read.

Interpretations fixed before the real run (where PREREG + Amendment 1 leave a choice):
1. Jackknife n = sessions with at least one A or B lot of the configuration.
2. Amendment A3 step 3: "depends on setup weighting" (I and F opposite in sign) overrides a firm or leaning word
   (conservative: fewer firm words). The word under the listed-order reading is printed beside it.
3. T4 gap = the KQ-01 definition (mean over sessions of the per-session active-minus-quiet difference of mean R);
   the helper's lot-weighted figures on the same case are a description.
4. Degrees of freedom for p-values: sessions − 1; whole-session flags use the smaller side − 1.
5. A bucket's best-day share = best session's total R / the bucket's total R, shown only when the total is > 0.
7. T5 note, seen on the shuffled dry run before any real R: the registered placebo for C1-C3 shuffles the flag inside
   (setup, session) while F is the gap inside SETUPS, so the placebo mean of F is the part of F that comes from
   which sessions fill the buckets, and need not be zero. The registered rule is applied as written (mean outside
   0.005R -> INFRA). Diagnostic T5b (not a registered check, changes no verdict): the fixed-effects gap inside
   (setup, session) cells on the same draws, whose placebo mean must be zero if the tool is right; the real figure
   of that gap is printed beside it for C1-C3.
6. Analyst A also prints the blocks PREREG section 10 gives to analyst B (market-adjusted, own-setup thirds,
   Graveyard, W1), as the step brief asks for every registered table. Analyst B still recomputes blind.
