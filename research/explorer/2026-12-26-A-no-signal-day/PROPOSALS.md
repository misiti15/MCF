Educational only — not financial advice

# A11 proposals (nothing applied; the coordinating session decides what goes to the owner)

1. **Late look at a finished 5-minute bar (needs the owner's yes before any work).** The runner drops a bar's decision for good if no poll lands on the stock's next minute.
   Question: may we design and test, in Session replay only, a rule that lets the next poll still decide that bar if it is at most 3 minutes old?
   - Size: 1,244 of 24,739 trigger moments (5.0%), 12-02..12-24. **Their R is unknown**; later entries could be worse, and spread and borrow rules would still block some.
   - Possible conflict: rule 26 lists latency projects as stopped. This is about not skipping a bar, not about speed, but it is close enough to ask first.
     It would also change which trades are taken, so it needs a backlog entry, evidence and a ledger row.
2. **Partnership filter.** Should stocks tagged `ptp_with_exception` (GS, AGQ, UGL and 8 others) stay out? First confirm with Alpaca whether the 10%
   withholding applies to that tag. If it does, keep the rule as is. Changing it alters the universe, so it goes through the backlog.
3. **Exchange list.** Add TXSE to the allowed exchanges? 7 non-partnership names over $5M a day are out today, and more may move. Universe change, same route.
4. **Report-only counters (housekeeping).** One nightly line per account: first poll time, share of 5-minute bars left undecided, whether the universe was built after the
   open, and whether any stock is short of bars after a gap. All of it comes from files already saved.

**Not proposed:** any looser condition, on/off switch, bench or trim, or a change to rule 24. The eligible-day counts (t3_anatomy/eligible_days.csv) can feed topic A37.
