# PREREG — accel ground truth (2026-12-22)

Educational only — not financial advice.

Honest timing note: this file was written AFTER the tables were built, because this folder builds labels, not an
accelerator score. Every definition below was taken word for word from the task brief before any data was read. Two
things were ADDED after seeing the results; they are marked [added]. Nothing was changed after seeing results.

## Source and basis
- Source: **Live** only (run 1 of the 10 downloaded journals, fetched 2026-12-22 15:46 UTC, opened read-only).
  What-if (run 2) and Shadow (run 3) are written to their own files and never mixed into a Live number.
- Window: sessions 2026-10-06 .. 2026-12-21 (54). Rows dated 2026-12-22 (partial session) are dropped.
- R = LR8 R after costs (`mcf.costs.cost_r_lr8`, code branch config; pre-11-12 rows re-costed, journals untouched).
- Dedupe: strategy|symbol|date|entry_time[:16] across accounts, first account in the order primary, testing,
  testing2, explore1, livelab, testingd, testinge, testingf, gen, graveyard (same rule as mcf/report/footrace.py).
  21 duplicates dropped.
- Record = the setup's FULL live record across every account, Graveyard included (Graveyard setups keep trading live).

## Eventual verdict (one rule, one configuration)
- Reps: >= 15 active sessions (sessions with >= 1 closed trade) AND >= 30 trades. Below -> NO_REPS.
- GOOD = avg R > 0 AND avg R w/o best day > 0 AND day-clustered t > 1.
- BAD = avg R <= 0 AND avg R w/o best day <= 0.
- else UNDECIDED. Seated but never traded -> NO_TRADES.
- Day-clustered t = mean of per-session mean R / its standard error (mirrors mcf/analytics/robust.day_t).
- [added] `verdict_lenient`: POS = avg R > 0 AND w/o best day > 0 (no t condition), because GOOD has only 2 members.
- [added] `stable_*` / `reps_met_*` timing columns (when a verdict became allowed / stayed equal to the final one).

## Splits (one seed, one configuration)
- By setup: 70/30 by parent group (copies -WBn / -FD / NM- prefix kept with the parent so parent and copy never sit
  on both sides), stratified by eventual verdict x side x family (families with < 4 groups pooled), order = sha256 of
  "accel-truth-20261222" + group. Resulting test share: 103 / 326 setups.
- Out of time: fit < 2026-12-02 <= test. WARNING: 12-02 is also the ARENA rule change (1R = 0.125% equity, -2R
  per-setup stop in every account, 400 slots). Any OOT result mixes setup drift with the rule change.

## Configurations tried
1 verdict rule, 1 split seed, 1 OOT cutoff. No alternatives were tried or discarded.
