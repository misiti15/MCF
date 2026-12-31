Educational only — not financial advice

# KM-03 — proposals (2026-12-31)

**For trading: none.** The run is a FAIL (Live, paper fills, R after LR8 costs; 36 OOS sessions 2026-11-04..12-24,
1,576 setup-session cells, 31,301 lots; rank skill inside setups W1 +0.018, day t 1.40, W2 +0.023, day t 1.92;
top quarter minus rest −0.010R, t −0.57, and +0.008R, t 0.54, against a +0.05R bar; top quarters −0.143R and
−0.129R per lot, −0.152 / −0.133 w/o best day, −0.158 / −0.141 w/o top 2 days, best-day share n/a, day-clustered t
−3.84 / −3.95). No filter, gate, skip rule, cap, exit, size, setup or config change is proposed, and no report
column. Rule-change context: ARENA from session 2026-12-02 is inside the window (19 sessions before, 17 from); LR8
basis on every row.

Not proposed, on purpose:
- **Any per-setup use of a within-setup score** ("take a setup's top-ranked lots", "skip its bottom ones"). That
  is a live per-setup filter from a short sample. Prior result: rule 26 STOP2, 0 of 31 hand-made per-setup rules
  passed, 8 of 31 worse, −58.2R (research/crunch/w4_conditions/RESULTS.md). It would need the owner first, and
  this run gives no evidence for it: about as many setups got worse as better (89 / 80 and 85 / 84 of 169).
- **Anything on stop width, spread or volatility** (the eight-fact control ranks at +0.043, t 4.51; +0.030R,
  t 2.49; top quarter −0.115R, −0.126 w/o best day, −0.132 w/o top 2 days, n/a, day t −2.75). It is entry friction
  in R units: +0.011 (t 1.17) from the reference price, one family in R, no win-rate gap. The default stop /
  target is a protected item (PROT-27) and the cost filter is a live rule; nothing here is evidence to change
  either.
- **"Earlier lots are better" / a cap on a setup's later lots.** The entry-order line (+0.054, t 3.69 on
  Graveyard-journal lots; +0.007 elsewhere) is the footprint of the −2R latch choosing which later lots exist,
  not a forecast. Daily trade caps are a rule-26 ask-first topic.
- **Reading the tape column "the other way"** (side × SPY drift ranks at −0.114 inside cells). The comparison
  group is known only after the session, and acting on a session's tape would be a day-type switch (rule 26).
- **"A perfect ranker is worth +1.06R per lot."** That uses the future; it sizes the spread inside setups, it is
  not R a rule could have collected (raw what-if, rule 26).
- **A study of what the setup × day component is made of** (27% of R variance against 4% by chance; analyst C's
  fifth idea). Measurement would be allowed, but its only use is a day-type reading (rule 26 ask-first) and KQ-02
  already measured the shared-day links between setups. Not added to the registry; flagged for the owner's
  judgement only if day-type work is ever reopened.

## For the coordinating session (research housekeeping only; nothing here changes trading)
1. **Follow-up studies, added to the registry as open rows:** KM-19 (frozen v3 forward read: geometry control and
   a no-fit friction rank, net / gross / reference-price R, win-rate gap registered), KM-20 (shared-path-safe
   within-setup measure, tool; re-read v0-v3), KM-21 (ranker trained on cell-demeaned pairs, no path columns),
   KM-22 (names in play across setups). Suggested order: KM-20 before KM-19 and KM-21 (leak skeptic).
2. **Reading notes, not code changes:**
   - Any report or study that compares a setup's lots inside one session (first vs later lots, "with the tape" vs
     against it, early vs late entries) carries two selection effects: the latch decides which later lots exist,
     and lots of one session share one market path. Neither is a forecast.
   - In a book that averages −0.13R per lot, a score can lift R by picking lots whose R sits nearer zero (wide
     stops) without picking winners. A within-setup R gap should be shown with its win-rate gap.
   - The paper fill equals the decision quote on 69% of lots; `mcf.research.meta.entry_meta`, named in the v2
     corrections, does not exist (use `v3_build_dataset.py`'s cost step).
3. **KM-09 / KM-11 / KM-17 hand-over:** `v3_train.py` re-fits deterministically (random_state 0); no agent in this
   run loaded a session after 2026-12-24 (one row COUNT of later trades was issued by the first build-check run
   and removed; NOTES.md §6 item 5).
4. **Wording for KNOWLEDGE:** "geometry ranks lots inside setups" must not be quoted without "as entry friction
   per R of stop, with no win-rate gap and a top group that still loses".

No owner decision is needed.
