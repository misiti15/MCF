# F96 ensembles — pre-registered 2026-12-20 BEFORE any TEST scoring by the synthesis lead

*Educational only — not financial advice.*

Eligible components = approaches that passed verification with no leakage found in predict.py:
a1, a2 (5-live), a5, a6, a7, a8 (5-live), a9. Excluded: a3 (Session replay overlaps the label window; not point-in-time),
a4 (hierarchy prior built from live records dated inside the TEST label windows; time-honest version anti-predictive).

No ensemble parameter is fitted. Thresholds are fixed here from base rates, not tuned. TRAIN numbers are shown as
diagnostics only and are IN-SAMPLE for the fitted components (their TRAIN rows were fitted on TRAIN), so they are
optimistic; a full leave-family-out re-run of 7 predict.py files was not done (memory / disk budget). Exactly 3 ensembles:

- **E1 rank-mean**: score = mean over a1,a2,a5,a6,a7,a8 of the percentile rank (over all 294 setups) of p_good.
  GOOD = top 10% of the 294 by score (GOOD base rate at W30 is ~11%); REJECT (BAD) = bottom 50%; else MIXED.
- **E2 reject-then-pick**: BAD if a9 tier is REJECT_0 or REJECT_5; else GOOD if a2 says GOOD; else MIXED.
- **E3 strict agreement**: BAD if a9 rejects OR E1 score in the bottom 50%; GOOD only if a2 AND a8 both say GOOD
  and a9 does not reject; else MIXED.

Hard binary call for accuracy: GOOD vs not-GOOD (MIXED counts as not-GOOD). Reject calls = BAD only.
Scored once on LOCKED/labels_test.csv (W30 primary; W40, W25 beside), same metrics as shared/PREREG.md.
