Educational only — not financial advice

# A16 pre-registration: how much of a setup's record hangs on the exact moment its -2R daily stop fired? (Explorer-A, 2026-12-27)

**Question.** Each testing setup takes no new trades for the day once its R reaches -2. A day that just touches -2R and a day that just misses it can have very
different trade lists. How many Live setup-days since 12-02 are that close, and how far do a setup's figures move if the stop had fired a moment earlier, later or not at all?
**Audit only.** No change to the stop is tested or proposed: the shifts below are measurement error, not candidate settings. No "the stop cost or saved X R" total (rule 26).

**Known before writing (not blind).** A2: the replay's stop fires at another moment and makes 62 of its extra trades. A9: blocked daily-stop signals averaged -0.064R offline, "could not tell".
While building the table I saw: 1,082 traded setup-days, 177 with a refused signal from this stop, lowest point at or under -2R on 337, between -1.5 and -2.5 on 144, between -1.5 and -2 on 70.
The recorded path had reached -2R at or before the first refusal on 97.7% of the 177. I have not computed any changed trade list or any record under a shift.

## Data (Live paper, LR8 costs in, 17 sessions 12-02..12-24, Testing A-H + Setup Generator; Graveyard out)
- `paths`: each setup's closed R and open R (the stop's own mark: last 1-minute close less a market exit) at every recorded poll, about one a minute. `build/build_paths.py`.
- `signals`, `trades`: journal run 1 only. Trade R = `mcf.costs.cost_r_lr8`.
- **Blocked signals:** A9's frozen Yardstick (`../2026-12-25-A-signal-funnel/t2_yardstick/yard.csv.gz`, offline estimate, never Live; not available on 12-02 and 12-15) and its mask of
  signals another rule would have stopped. Every number that uses it says "offline".

## The stop, as Live ran it
V = closed R + open R (Testing A-H from 12-03); closed R only on 12-02 and in the Generator. It latches when V <= -2 at a moment the limit is checked (any setup's signal that gets as far as the check;
closed R also at each reconcile). It blocks entries only.
**Replica R0** repeats this on the recorded path. It must give the same taken / refused label on >= 95% of the entries and stop refusals of the 177 stop days and the near-miss days, or T2-T3 are reported as INFRA only.

## Shifts (nuisance set, frozen)
- **S1 time:** the latch acts one poll earlier / one poll later (about 60 s).
- **S2 mark:** V reads 0.10R lower / higher than recorded.
- **S3 wide mark:** 0.25R lower / higher. **S4 topic width:** 0.50R lower / higher (described only).
- **Core set = R0, S1, S2, S3** (7 versions). An earlier stop removes real Live trades (exact). A later or missing stop adds blocked signals at their Yardstick R, with their own R feeding V.
- R(day, version) = the setup-day's total R and trade count under that version.

## Tests and bars
- **T1 / B1 (how common).** Knife day = the trade list differs from R0 in at least one core version. B1 met if at most 10% of traded setup-days are knife days.
- **T2 (how big, no bar).** Range of the day's total R over the core set, for knife days: median, 90th percentile, largest.
- **T3 / B2 (the record).** Setups with >= 5 traded days and >= 20 trades in the window. Draw a core version at random for each knife day, 5,000 times; the 5-95% range of avg R per trade is the
  **stop range**. B2 met if for at least 90% of these setups the stop range's half-width is at most 25% of the day-clustered standard error of the same avg R.
- **T3 / B3 (the reading).** B3 met if at most 5% of these setups change sign of avg R, or of avg R w/o best day, inside their stop range.
- **T4 (are the shifts the right size? no bar).** From Live only: poll-to-poll change of V when V is within 0.5R of -2; wait between crossing and the next check; share of polls with an unmarked lot or stale data; how far V at the fire is beyond -2.
  Published beside the 0.10R and 0.25R, which stay as they are.
- **T5 (did it matter? no bar).** Setup moves and exits decided 12-04..12-24 on thresholds (ledger): recompute the deciding figure on the whole Live record with the knife days at their low and high end. Would any have crossed its line?

## Verdict
**PASS** (records do not hang on the second; one number per day is fine) = B1, B2 and B3. **PROMISING** = B2 and B3 but not B1. **FAIL** = B2 or B3 missed: propose a report-only range beside the affected figures.
If fewer than 20 setups qualify for B2/B3, or the offline side covers under half of the affected days, the verdict is "could not tell".

Planned configurations: 7 core versions + 2 described (S4) + 1 window = 10. Everything else is labelled [added] and counted. Sensitivity that may not change a verdict: without 12-02 and 12-15; without the half day 12-24;
Generator apart; Yardstick R less 0.05R; earlier side only (Live only, no offline number).
Any setup record cited shows avg R w/o best day, best-day share and day-clustered t.
Rule changes in the window: ARENA 12-02; HALT-SCALE-1202 from 12-03 (stop counts open losses in Testing A-H, not in the Generator); lineup changes 12-07, 12-09, 12-10, 12-15, 12-17, 12-21.
