Educational only — not financial advice

# A15 pre-registration: how many kinds of market day has a setup seen when it reaches 15 active days? (Explorer-A, 2026-12-27)

**Question.** Rule 24 lets a setup be judged after 15 active days and 30 trades. Do those reps cover different kinds of day, or does one short market
stretch supply most of them? And does the kind of day change results enough for coverage to matter?
**Audit only.** No day-type on/off switch, no filter, no sizing, no change to rule 24 or any seat (rule 26). Read by setup, never as "trade X on Y days".

**Known before writing (not blind).** A8: 194 setups ever met the clock (all accounts), 43 of them on 10-30, one count date. A14: much of the link between setups is a
shared long or short day. I have seen the list of 57 Live tags: **none of the 16 sessions 10-06..10-27 had a SPY move of 0.20% or more by 09:50**, 10-28 was the first.
So early setups must have seen few kinds of day. I have not computed any coverage per setup, trade concentration, or result by tag.

## Data
- **Live** (paper, LR8 costs in, 57 sessions 10-06..12-24): `../2026-12-24-A-seat-use/data/`. One record per setup over all accounts, Graveyard included (A8's `forecast.load`).
  Results by day: mean `r` of the setup's trades that day; the same setup, symbol, side and entry time in two accounts counts once.
- **Tag** = `mcf.report.c3score.day_type`, unchanged: SPY gap (up / down / flat, 0.30%) x move from open to 09:49 close (up / down / flat, 0.20%) = 9 kinds. `build/spy_tags.csv`, SIP bars.
- **Calendar** = the 490 open sessions 2024-09-17..2026-12-24 with a tag. Locked block 2024-11-01..2025-02-28 never requested.

## Definitions
- **Clock day** = first day with >= 15 seated days AND >= 30 trades. **Clock record** = everything up to and including it. Expected: 194 setups (must reproduce).
- **Coverage** = share of Calendar sessions whose tag the setup has *traded* on at least 2 days in its clock record. Also given with 1 day, and for seated days.
- **Stretch share** = largest share of the clock record's trades inside any 5 consecutive market sessions. An even spread over 15 days gives 33%.

## Tests and bars
- **T1 / B1 (breadth).** Null: slide the setup's own pattern of traded days (same gaps between them) over every start in the Calendar that does not cross the locked gap
  or run past the end. B1 met if at most 20% of the setups have coverage below the 10th percentile of their own null (10% expected by luck).
- **T2 / B2 (one stretch).** B2 met if at most 10% of the setups have a stretch share >= 50%. Beside it: the same after shuffling the setup's daily trade counts over its own seated
  days (1,000 times), to tell real bunching from a small number of days; and the same share for the sum of positive R.
- **T3 / B3 (does the kind of day matter?).** Daily result minus the setup's own mean; average over setups per session for longs and for shorts. Statistic: share of the
  between-session variance explained by the 9 tags, bias-adjusted, longs and shorts added. p from 10,000 shuffles of tags over sessions, and from circular shifts of the tag series.
  B3 met if the larger p < 0.05. Power stated first: what true share would be seen 80% of the time with 57 sessions?
- **T4 / B4 (would correcting for it help?).** Setups with >= 5 traded days and >= 15 trades after the clock day. Predict their later mean daily R from (a) the raw mean daily R of the clock
  record, (b) the same record re-weighted to Calendar day-type frequencies: tag mean shrunk to the setup's mean by n/(n+5), unseen tags = the setup's mean. B4 met if (b) has the lower mean squared
  error and the 95% upper limit of the difference is below 0 (bootstrap over sessions and over setups, wider one used).

## Verdict
**PASS** (the reps are broad enough) = B1 and B2. **PROMISING** = exactly one. **FAIL** = neither.
B3 and B4 say whether breadth matters. They can't lift the verdict. If both are missed, no coverage column or rule is proposed; a miss with low power is written "could not tell".

## Described, no bar
- D1 The market we have seen: tag mix of the 57 Live sessions against the Calendar; how unusual is a 16-session run with no early move?
- D2 Who is thin: list the setups READY today (A8: 68 seated) with coverage under 50% or a stretch share >= 50%, as a plain count, no quality claim.
- D3 By clock month: coverage of setups that finished in October, November and December.
- D4 After T4: is the clock-to-later change larger for setups with below-median coverage?
Any setup record cited shows avg R w/o best day, best-day share and day-clustered t.

Planned configurations: T1 2 (>= 2 days, >= 1 day), T2 2, T3 3 (9 tags; gap only; early move only), T4 2 (9 tags; early move only), = 9. Everything else is labelled [added] and counted.
Sensitivity that may not raise a verdict: without the half days 11-27 and 12-24; without the cluster that finished on 10-30.

Rule changes in the window: lineup changes 11-16, 11-20; ARENA 12-02 (0.125% size, -2R per-setup stop), halt scaling 12-03, lineup 12-07, 12-09, 12-10, 12-15, 12-17, 12-21.
