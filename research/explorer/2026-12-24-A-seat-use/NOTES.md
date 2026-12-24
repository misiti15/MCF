Educational only — not financial advice

# A7: empty testing seats — how much live information is left on the table? (Explorer-A, 2026-12-24)

**Verdict: PROMISING by the letter of the test only. It changes no decision.** The limit is approved candidates, not room:
one in four seats sat empty, but few approved setups were waiting for one. Counting only seats that had a candidate,
filling them would have added **at most +3.4%** fresh live information (+3.0% without the half day). The +10.0% headline
forecast assumes a candidate for every free seat, and it then failed its own check against real new setups.

All numbers are **Live** (paper, LR8 costs in), Testing A-H, 12-07..12-24 (14 sessions), unless marked. The Graveyard is
excluded. 12-24 was a half day. A "fresh active day" is a setup-day with a trade in a symbol and side no other testing or
Generator setup traded that day. It is a study measure; the official rep is still the active day.

## Results

| Question | Answer | Status |
|---|---|---|
| T1. How many seats are empty? | 707 of 2,800 seat-days (25%); 662 of 2,600 without 12-24. Nothing was benched | description |
| Is there room? | Yes. Peak 83 of 400 lots and 22% of buying power; no skips for slots or buying power | description |
| T3. Why empty? First gate | The nightly seat audit closed 466 (66%), 137 of them in Testing H | description |
| T3. Why empty? What really held them back | About 476 (67%) had no candidate the rules then allowed. The audit alone cost about 78 | our reading of the notes |
| T4. Fill every seat the audit left free (hold-out 12-17..12-24, 97 seat-days) | +10.0% fresh active days, range +3.6% to +27.7%; without 12-24 +9.2%, range +3.1% to +25.4% | **PROMISING**, not a PASS |
| T4. Same, only seats with a candidate (34 at most) | +3.4%; +3.0% without 12-24 | below the +5% line |
| T2a. Does a failed audit predict trouble? | Over 1% skipped afterwards: 10 of 54 after a fail, 1 of 40 after a pass. All 10 were Testing H; without H 0 of 43 vs 1 of 40 | **not shown** |
| T2b. Are fills safe for the setups already there? | Skips rose 0.9 to 1.1 points against unfilled accounts, upper limit 2.0 to 2.6 (bar 0.5) | **not shown safe** (not shown harmful either) |
| T5. Can every runner carry 25 seats? | C, D, E, G yes under the strict slope. A, H, F, B miss: 28.9%, 16.3%, 5.0%, 2.0% late polls projected (bar 1%) | **not shown** |

## What we learned
1. **The two ways of counting name different winners.** The audit is the first gate, but behind most closed gates nobody was
   waiting. Stricter readings of the notes put "no candidate" at about 500 to 677 seat-days and the audit's own cost as low as 15.
   If picks could be made on demand, the gates would be the larger cause (up to 521). "No candidate" means none approved
   at that date: 200 screened Generator picks existed (2-year screen) but were not an approved source.
2. **New setups traded about as often as forecast, but mostly the same names.** The 20 newest made 25 active days against 28.8
   forecast, but only 5 net fresh ones against 22 (77% short). Do not plan fills with this rate, and do not read it as
   "fills gave no reps": in active days they nearly did what was expected.
3. **The audit's arithmetic is right:** a separate recomputation agreed on all 110 audits. What it caught was mostly one
   setup's own limit. In Testing H, 38 of 42 lot-cap / opposite-side skips had only the setup's own lots in the way, nearly
   all L3-gap-slope-fromopen-FD (exploratory).
4. **New setups directly blocked 5 signals of the setups already there:** 5 of 1,922 signals, or 5 of 681 (0.73%, upper limit
   1.7%) counting only signals sent or lost for room. Four of the five came on 12-18.
5. **Setups leave quickly.** 50 arrivals and 34 exits since 12-07. Exits ran about 11 a week, against a normal batch of 5
   Generator picks. One-time owner fills covered the gap. Exits come in steps (Friday reviews, rotations), so this is not a steady rate.
6. **The 200-second line is not where decisions are lost.** That takes a poll over about 297 s, which happened once since
   12-15. B's miss rests mostly on 12-17, A's is inflated by its shadow lane, and F's and H's depend on the slope used.

### What the 44 new setups have made so far
| Trades | Avg R | w/o best day | w/o top 2 days | Best-day share | Day t |
|---|---|---|---|---|---|
| 996 | +0.067 | +0.007 | -0.060 | 91% (12-23) | -0.11 |

**One day carries this record.** It is not evidence that new setups are profitable. None could reach 15 active days yet:
only 14 sessions exist.

## Fit with owner decisions
Nothing here argues against holding at 25 seats (12-22): 45 seats were still empty on 12-24. Nothing here supports a new audit
threshold, a bigger weekly intake, a cap of any kind or a speed project.

## Limits
- 14 sessions, 8 accounts, 3 fill dates. The 707 seat-days are 8 long empty stretches, not 707 cases.
- The forecast rate comes from 24 setups in 2 batches. Its range covers only their own spread, so it is too narrow. The point
  crosses 10% only because of Testing H's 12 free seats on the half day.
- "Had a candidate" depends on reading nightly notes: 34 seat-days, 10 if picks rejected on 12-21 are dropped, 0 if only
  picks named in that night's note count.
- The first pre-registration only asked for a lower limit above 0, which would have been a PASS on one reading of the rate.
  The critic's stricter rule (lower limit at least +5%), written before scoring, prevents that.
- Rule changes in the window: 25-seat cap 12-07; ROT-B5 12-09; GEN-BATCH-10 and ROT-B6 12-15; WBDEPLOY-1216 12-17;
  FRIDAY-1218, ROT-B7, GEN-WEEKLY-1220 and GEN-FILL-1221 12-21; SEAT-MIN from the 12-22 evening audit.

## Method and honesty log
- PREREG.md was pushed (commit 2d085b48) before scoring. AMENDMENTS.md was written before scoring by the critic, but is
  pushed only with these results, so its timing rests on the run order, not on a dated commit.
- 11 agents: 1 critic, 5 tracks, 4 verifiers with their own code, 1 skeptic. Verifiers: T2, T4 and T5 hold; T1 + T3 weaker
  (wording corrected here). The coordinating run recounted the 707 / 662 empty seats and 211 fresh days itself: same results.
- **Configurations: 148 tried** (tracks 66, verifiers 54, skeptic 28) against 14 planned, 20 after the amendments. None of
  the extra cuts changes a verdict.
- Known errors left in the agents' files: amendment 6 calls "halted" a symbol halt, but it is an account halt (one row, no
  verdict changes). Track files keep their first wording; verify_*/results.json and skeptic/results.json hold the corrections.

## Files
PREREG.md, AMENDMENTS.md, build.py, data/, t1_ledger, t2_audit, t3_supply, t4_fresh, t5_runners, verify_*, skeptic/, PROPOSALS.md.
