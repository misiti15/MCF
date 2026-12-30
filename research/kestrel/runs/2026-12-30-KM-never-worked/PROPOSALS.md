Educational only — not financial advice

# KM-02 — proposals (2026-12-30)

**For trading: none.** The run is a FAIL (mechanical) (Live, 36 OOS sessions, 34,656 lots, R after LR8 costs: full
model 0.598 against 0.600 for stop / target geometry alone, difference −0.002, day t −0.31; flagged tenth −0.093R
per lot, −0.099 w/o best day, −0.104 w/o top 2 days, best-day share n/a, day-clustered t −5.40, against −0.133R for
the rest; gap +0.018R, t 0.66). No filter, gate, skip rule, exit, size, setup or config change is proposed, and no
report column: a score that flags lots which lose LESS than the rest should not sit next to live numbers.
Rule-change context: ARENA from session 2026-12-02 is inside the window; LR8 basis on every row.

Not proposed, on purpose:
- **"Skip flagged lots" or "skip a setup's flagged lots"** (the setup-mate gap is negative at t ≤ −2 for four
  geometry-type scores, read after the fact, while the registered gaps beside it are flat). That would be a live
  per-setup filter from a short sample. Prior result: rule 26 STOP2, 0 of 31 passed, 8 of 31 worse, −58.2R
  (research/crunch/w4_conditions/RESULTS.md). It would need the owner first.
- **"Dropping never-worked lots would save 8,617R"**. That sum uses the future and is a raw what-if (rule 26).
  It sizes the class; it is not something a rule could have collected.
- **Anything on stop width or target distance** (tight-stop lots lose most per lot; wide-stop lots least). It is
  a description in R units of cost and geometry, not a tested change, and the default stop / target (PROT-27) is a protected item.
- **An earlier exit for lots that have not worked.** Already tested and failed: research/giveback_1119, −126R
  (t −0.62).

## For the coordinating session (research housekeeping only; nothing here changes trading)
1. **Follow-up studies, added to the registry as open rows:** KM-15 (target-aware dead-trade label after the
   fill, geometry control on every label), KM-16 (journal excursion fields: audit and clean rebuild, tool), KM-17
   (frozen v2 forward re-score: ARENA-only R gap and long / short split, once, with KM-09 / KM-11), KM-18 (twin
   lots and the number of independent lots, tool).
2. **A reading note, not a code change:** the journal's `mfe_r` starts at the floor of the entry minute (pre-fill
   prints count), is not floored at the realised exit and is empty on reconcile-closed lots; `mcf/report/brief.py`
   counts an empty value as never-worked (`fillna(0) < 0.25`). Reports that quote "never worked" or "MFE" shares
   from the journal carry these faults (about 1.2% of lots wrongly "worked", 0.6% wrongly "never-worked", 2.7%
   empty). Whether to change the runner or the brief is not this run's call: runtime code goes through the normal
   review path. KM-16 measures how much any published figure moves first.
3. **Builder fixes for the next dataset version (v3 files; v0 / v1 / v2 stay as they are):** excursion labels
   that start after the entry minute and are floored at the gross exit; target-capped lots scored separately;
   decision-time geometry columns beside the fill-built ones; parsed `trades.meta` handed to `cost_r_lr8`
   (114 multi-part exits before 2026-11-12 are costed as one part today, largest error 0.10R); whole-window
   shuffle as the null. These belong to KM-06 (feature library) and KM-13 (null harness) when they are claimed.
4. **KM-09 / KM-11 hand-over:** `v2_train.py` re-fits deterministically (random_state 0; about 3 minutes); no
   agent in this run read a session after 2026-12-24.
5. **Wording for KNOWLEDGE:** "the model flags never-worked lots at twice the base rate" must not be quoted
   without "and so does the stop width alone, and the flagged lots lose less than the rest".

No owner decision is needed.
