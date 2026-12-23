Educational only — not financial advice

# A1: can seat placement get us more live information per seat? (Explorer-A, 2026-12-23)

**Verdict: FAIL for account placement (closed). No usable lever in family mix.** Setups are quiet because they have no
signal, not because of the account they sit in. Nothing here supports changing a seat.

All numbers are **Live** (paper, LR8 costs in), 9 testing accounts, Graveyard excluded, unless marked PROJECTION.
Main window: 12-02..12-22, 15 sessions, all under the ARENA rulebook. "Hold-out" = 12-14..12-22 (7 sessions); accel_1222
had already used all of it except 12-22, so it is time-ordered but not fully fresh. A "setup-day" is one setup holding
one seat for one session.

## Results

| Question | Answer | Verdict |
|---|---|---|
| Why are setups silent? | 2,646 setup-days: 995 traded, 1,651 silent (62%). Of the silent ones, 1,363 (83%) had no signal, 263 (16%) were stopped only by checks that follow the setup anywhere (spread, cost, borrow...), 25 (1.5%) by something the account controls | - |
| Most that re-seating could recover | Hold-out: 7 setup-days, +1.5% of active days. 12-02..12-11: 18, +3.5%. The bar was +5% | **FAIL** |
| Best re-seating, learned on 12-02..12-11 | -1.2% on the hold-out (95% range -3.1% to +0.4%). 21 near-equal seatings ran from -2.3% to +0.7%: no detectable gain | **FAIL** |
| Are some accounts "faster"? | None shown once setup mix is allowed for (shuffle test p = 0.14). Weak test: only 7 setups changed testing account in this window, so gaps of several points can't be ruled out | INFO |
| Are some families "faster"? | Yes: RW3, RW5 and L3 traded on 90% of setup-days in both halves, against 38% for the whole book | see below |
| Is an active day fresh information? | Partly. About 1.25-1.35 active days are worth one independent day. 16% of trades copy another setup's symbol and side within 10 minutes | INFO |

### Why "add more of the busy families" is not a plan
- 40 more seats in RW3 / RW5 / L3 project to +31% raw active days (PROJECTION, 95% range +25% to +41%). By the letter of
  the pre-registration that is PROMISING. It does not survive the overlap check:
  - Counting only symbol + side that no other testing setup traded that day, the gain is +1.7% (range -12% to +21%).
  - Using the measured overlap inside families, it becomes a loss of 5% to 12% (no range computed; few pairs).
  - A looser count (not entered by another setup in the prior 10 minutes) still gives +24%, so the size depends on the definition.
- No new setup joined these families in the hold-out, and their records are weak:

| Family, testing accounts, since 10-06 | Trades | Avg R | w/o best day | Best-day share | Day t |
|---|---|---|---|---|---|
| RW3 | 605 | -0.024 | -0.065 | n/a (total below 0) | -0.41 |
| RW5 | 549 | +0.028 | -0.007 | 126% | +0.22 |
| L3 | 2,660 | -0.381 | -0.424 | n/a (total below 0) | -1.97 |

  These span rule changes (12-02 ARENA). One day, 11-25, gave L3 -1,072R on 1,340 trades; without it avg R is +0.044 and w/o best day -0.003.
- The three busiest Setup Generator families, which we *could* fill, project to +0.6% (PROJECTION; range crosses 0).
- [added] For new Generator setups, the family's past rate barely predicts how busy they will be (rank correlation 0.13, range -0.10 to 0.32, 78 setups).

### Setup Generator
It traded on 25% of setup-days, about 11 points below similar setups elsewhere; not significant after checking nine accounts.
Up to about 4 of those points come from its fixed -20R halt, which fired on 5 dates. Testing A-H dropped that halt from
12-03 and the Generator kept it on purpose (ledger 2026-12-03-halt-scale-1202). The rest could be luck, or that busier
setups graduate out. This study did not measure whether the halt helps or hurts R.

## What to take from this
1. Stop looking at account placement as a way to speed up verdicts. Even with no conflicts or halts at all, it adds about 1%.
2. The open question is the 83%: a gate that was off, a pattern that never came, or a signal that was never written down.
   The journal can't tell these apart. That is the next topic (A11).
3. Any future "more active days" claim should show the raw and the overlap-adjusted count side by side.

## Limits
- We only see blocks that left a journal row. Stale data or a missed poll would sit inside "no signal"; accel_1222 put lost decision bars at 0.7%.
- 15 sessions, one rulebook. Overlap rests on 73 setup pairs, 3 per top family; the within-family correlation (0.25) has a range of -0.04 to 0.57.
- Seat order (who is first in line) was not tested.
- An active day is not proof of a better verdict: accel_1222 found early records barely predict later ones.

## Method and honesty log
- PREREG.md was pushed (commit f301168f) before any account, family or placement number was computed. A critic then added 10 stricter definitions, also before scoring.
- 12 agents: 1 critic, 5 tracks, 5 verifiers with their own code, 1 overall skeptic. The coordinating run recomputed the silence counts separately (same result). Rebuilt tables match accel_1222 exactly (46,526 trades, 7,985 setup-days).
- **Configurations: 113 tried (43 tracks, 62 verifiers, 8 skeptic) against 12 planned.** Not counted: 21 search starts, 200 random seatings, all 3-family combinations, shuffles, leave-one-out. Everything beyond the 12 is exploratory.
- Verifiers: T1, T3, T4 hold; T2, T5 weaker than first claimed. This file uses the corrected wording; each track's results.json keeps its original claim, and verify_*/results.json holds the corrections.
- After verification two chart titles were toned down (T2, T4); the re-runs gave identical numbers.

## Files
PREREG.md, build.py, data/, t1_silence .. t5_newinfo (tracks), verify_* (checks), skeptic/, charts/ (5 PNG), PROPOSALS.md.

## Summary for the coordinating session (send_message was not available in this run)
- **A1 = FAIL.** Moving setups between accounts can add at most about 1.5% active days on the hold-out (bar +5%). 83% of silent setup-days had no signal at all (Live, 12-02..12-22).
- **Busy families (RW3 / RW5 / L3):** +31% raw (PROJECTION), but only +1.7% when repeated symbols are not counted, and weak records. Not a lever.
- **PROPOSALS: none.** Nothing for the owner to decide.
- **Topics:** A1 marked done; A11-A15 added. A11 (what is a no-signal day?) is the natural follow-up.
- **Commits:** f301168f (pre-registration), 7ba9550ab (results).
