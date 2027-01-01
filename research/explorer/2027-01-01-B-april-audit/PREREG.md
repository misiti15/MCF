Educational only — not financial advice

# B25 — April 2025 audit: pre-registration (Explorer-B, 2027-01-01, written before anything is scored)

## Question
Three days in the week of 2025-04-03..04-11 made B5's rules look good. How many of our positive multi-year
results, and how many of the 200 generator-pool rules, still have a positive average after costs when that week
is taken out? (B18 asked what pays in shock weeks; B69 asks what exactly won. This only removes the week.)

## The window (fixed)
- **Primary:** the 7 sessions 2025-04-03, 04-04, 04-07, 04-08, 04-09, 04-10, 04-11.
- Two sensitivity windows, reported beside it, never used for the verdict: (S1) 2025-04-07..04-11 (5 sessions,
  B18's shock start); (S2) all of April 2025 (21 sessions).
- So 3 windows per item. No other window is tried for the verdict. Anything else is labelled "description".

## What is re-scored
1. **The 200 pool rules** (research/gen_pool_1222/pool.csv), source label **2-year screen**, rebuilt from the
   public bar packs with the pool's own code (the way B1 reproduced it: research/explorer/2026-12-23-B-upday-short-edge/code).
   No Alpaca bulk pull. The rebuild must first reproduce pool.csv (`all_n` exact, `all_exp_r` within 0.001R on
   at least 195 of 200 rules) or the pool part is reported as NOT DONE.
2. **Every multi-year study marked PASS or PROMISING** (Explorer, Kestrel, and the older research folders) whose
   record includes the window. The list is frozen in `INVENTORY.csv` (an inventory step that reads verdicts and
   file names only, no re-scoring) and pushed BEFORE scoring starts. Each item is re-scored from its committed
   per-day or per-trade file with its own headline measure and its own cost basis, unchanged.
   Items whose per-day record is not committed and cannot be rebuilt in this run are listed as NOT CHECKED, by name.
3. **Seated arena setups** with a committed 2-year backtest or 2-year screen per-day record, same treatment.
   Live records are not touched (Live began 2026-10; the window is not in it).

## Measures (all after costs; pool on the LR8 basis where B1's re-cost exists, and the screen's own production cost beside it)
For each item, with and without the window: trades, days, avg R (per trade), equal-day average, total R,
avg R w/o best day, avg R w/o top 2 days, best-day share, day-clustered t (t of the per-session mean).

Per-item label, fixed:
- **KEEPS**: average after costs > 0 without the window AND at least 50% of the with-window average.
- **SHRINKS**: > 0 without the window but under 50% of the with-window average.
- **FLIPS**: <= 0 without the window (was > 0 with it).
- **NEVER POSITIVE**: <= 0 even with the window (reported, not counted in the rates).
- **NOT AFFECTED**: no trades in the window. **NOT CHECKED**: no record available.

For the pool the tier-1 rule is also re-applied: train avg R > 0 without the window (valid = 2026, cannot change).

## Is April special, or would any week do? (the control)
Dropping any 7 sessions lowers some averages. For the pool: drop each other run of 7 consecutive sessions in
the panel (every rolling start, locked block never read, so runs never span it), and record (a) how many of the
200 rules are positive and (b) the pool's mean avg R. Report where the April week ranks among all runs
(percentile), separately for the 111 shorts and 89 longs. Also the same for "drop the 7 best sessions of each
rule" as the worst case. One test for the pool as a whole: the April week's rank on (a). No per-rule p-values
are hunted; if per-rule ranks are shown, Benjamini-Hochberg at 10% across the 200.

## Verdict rule (fixed now)
- **PASS** (our results do not hang on that week): at least 80% of the positive items KEEP, in the pool and in
  the studies separately, and the April week is not in the most damaging 5% of 7-session runs.
- **FAIL** (they do hang on it): under 50% KEEP in either group, or the pool's mean avg R turns <= 0 without it.
- **PROMISING** (mixed): anything between. The write-up names every FLIPS and SHRINKS item either way.
The verdict is about dependence on one week. It is not a verdict on any setup; no setup is moved, tuned or
filtered from it (an April on/off rule would be a day-type switch, rule 26).

## Counting
Configurations: 3 windows x (200 pool rules + the inventory items), all reported; 1 pool-level test.
Skeptic checks after scoring are labelled as such and change no label above unless they find a bug, which is
then disclosed with before and after.

## Data and limits known now
- Pool panel: 478 sessions 2024-10-01..2026-12-21, today's lab universe applied to the past (survivorship),
  first qualifying 5-minute bar per symbol-day, production-cost R. Locked block 2024-11-01..2025-02-28 never read.
- The pool was chosen out of 66,000 tries on data that included the window; B13 already showed the 111 shorts
  lose on earlier years. This audit does not repair that; it measures one week's weight only.
- Each study keeps its own engine label (2-year screen / 2-year backtest / event study); numbers from different
  engines are never added together.

## Addendum 1 (2027-01-01, before scoring): the frozen list
- `INVENTORY.csv` is frozen: 74 rows = the pool + 73 items found by three inventory readers (verdict lines and
  file heads only; no statistic computed). Column `plan` says what happens to each: RESCORE (a committed dated
  per-day or per-trade file holds the window), NOT CHECKED (summary numbers only; rebuilding each engine is outside
  this run and they are listed by name), WINDOW NOT IN RECORD, DUPLICATE.
- **Scope note, decided before scoring:** no Explorer study has an overall PASS or PROMISING on multi-year history.
  So the "studies" group is mostly positive sub-results inside FAIL studies plus older near-misses, finalists and
  admitted setups. The PASS / FAIL rates are therefore reported for two groups kept apart: (a) items whose own
  verdict was positive (PASS, PROMISING, finalist, admitted, "meets"), (b) positive sub-results of FAIL studies.
  The verdict rule uses the pool and group (a)+(b) together as "studies"; if fewer than 10 study items can be
  scored, the studies side is reported as description and the verdict rests on the pool alone.
- Where an item has several rules in one file (for example three near-miss files), each rule with a with-window
  average > 0 counts as one item; the count of rules scored is reported.
- Each RESCORE item must first reproduce its published headline from the file (within rounding); if it does not,
  it is reported as NOT REPRODUCED with both numbers and left out of the rates.
- Pool rebuild: reproduction gate passed 200 of 200 (results/repro.json). The LR8 top-up is B1's formula applied to
  both sides (slightly conservative for longs); LR8 is the primary basis, the screen's own cost is shown beside it.
  Labels use the per-trade average; the equal-day average is shown beside it.
- Disclosure: one inventory reader's shell output showed the first lines of two committed files with earlier,
  owner-authorised one-time locked-block scores (research/bdi/stack1009/locked.json, research/longhold/locked.json).
  No locked-block market data was read and those figures are used nowhere here.
