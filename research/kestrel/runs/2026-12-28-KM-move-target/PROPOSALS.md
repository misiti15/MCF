Educational only — not financial advice

# KM-01 — proposals (2026-12-28)

**For trading: none.** The run is a FAIL (Live, 36 OOS sessions: primary test +0.027, day t 1.24 vs 2.22 needed;
bridge to LR8 R 0 of 5). No filter, gate, skip rule, exit, size, setup or config change is proposed, and no report
column: a score that does not rank R should not sit next to live numbers.

Not proposed, on purpose: "skip the lowest-scored lots" (bottom decile −0.193R; top-minus-bottom +0.136R, t 1.63,
post-hoc). That would be a live filter from a short sample. Prior result: rule 26 STOP2 (2), 0 of 31 passed, 8 of
31 worse, −58.2R (research/crunch/w4_conditions/RESULTS.md). It would need the owner first.

## For the coordinating session (research housekeeping only; nothing here changes trading)
1. **Follow-up studies, added to the registry as open rows:** KM-11 (frozen v1 forward re-score, once, with KM-09),
   KM-12 (stock-only move label that starts after the fill), KM-13 (shared null / clustering helper for fitted
   scores), KM-14 (what the best and worst true moves share at entry beyond the 30 features).
2. **KM-09 hand-over:** `v1_train.py` and the fold models can be re-fitted deterministically (random_state 0);
   sessions after 2026-12-24 were not read by any agent in this run.
3. **Builder fixes for the next dataset version (v2 files; v0 / v1 stay as they are):** `dist_vwap_atr` on the bar
   basis (wrong on 195 split-basis lots), top-40 families from the training window only, a split-basis check on
   every lot, move labels that start at the first bar open after entry. These belong to KM-06 (feature library)
   when it is claimed.
4. **Wording for KNOWLEDGE:** "the average lot moves against its side after entry" must not be quoted without the
   entry-slip caveat (0.010 ATR of the −0.019 is the fill-to-next-bar give-back; the rest is t −0.54).

No owner decision is needed.
