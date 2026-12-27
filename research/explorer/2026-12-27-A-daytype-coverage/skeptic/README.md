Educational only — not financial advice

# A15 final skeptic: verdict FAIL stands (B1 and B2 both missed); three explanations need softer wording

Live (paper), 57 sessions 10-06..12-24, 194 setups at their clock day. T3 and T4 use LR8 costs. All numbers here are my own code (`s1.py`, `s2.py`).

| Bar | Needed | Got | Met |
|---|---|---|---|
| B1a our weeks not unusual | worst flagged share <= 20% | 31.8% (54 of 170) | no |
| B1b broad (added by the critic) | half of setups reach 50% coverage | 39.7% (77 of 194) | no |
| B2 not one stretch | <= 10% with half their trades in 5 sessions | 66.0% (128 of 194) | no |
| B3 kind of day matters (can't lift the verdict) | larger p < 0.05 | 0.919 | no, "could not tell" |
| B4 correction helps (can't lift the verdict) | upper limit < 0 | +0.0032 | no, "could not tell" |

**The critic's tightening did not cause the FAIL.** With the original B1 (strictly below the 10th percentile) 26.8% are flagged, still over 20%. B2 was never changed.
**But the FAIL says little that is new.** B2 was close to unreachable (19 setups forced over, 19 allowed). B1 as amended is missed by 23% of all 401 later start dates,
and by 3 of the 7 earlier separate 57-session windows. The starts overlap, so this is context, not a p-value.

## Disagreements settled
1. **T1, few traded days or the dates? Both; it depends on the part.** Share of setups reaching 50% coverage:

| | traded days only | every day on a seat |
|---|---|---|
| our dates | 39.7% | 85.1% |
| other dates | 54.9% | 90.8% |

   For B1b, silent days cost far more (45 points) than our dates (15), so the track had the order right there. At other dates the bar would still just be met, so the dates tip it: the checker is right on that.
   For B1a the setup is compared with its own pattern at other dates, so few days alone can't cause the miss. Drawing the same number of days at random from each setup's own seat still flags 23% (20-27%), against 27.8% actual.
   So most of B1a comes from which weeks we had, seen through few days; which days a setup picked adds about 5 points.
2. **T3 power:** 26% true share is seen 82% of the time with the long/short link we observed (29% for one side alone). "About 26-29%" is right.
3. **T3 "10% or more looks unlikely" must go.** It rests on one tag. With the dividend-date tag for 12-18, the raw share goes from 7.6% to 11.7%,
   and a true 10% then gives a value this low in 4% (8% one side) of simulations, not 0.6% (2%). Moving 11-20 over its thin edge gives 12.1%. Keep "could not tell".
   B3 itself is stable: over 25 pairs of cuts the adjusted share runs from -10% to +7%, middle -1%.
4. **T4 traded-days split** without the 10-30 cluster: gap 0.091R, interval -0.009 to 0.192. It includes 0, as the checker said. Clock record against later record: correlation 0.05 (-0.17 to 0.25, clock dates).
5. **T2 "5 or 6":** 5 with 10,000 separate shuffles; one more setup sits right at the edge. Luck level either way.
6. **D2 was never joined up:** 59 of the 68 READY setups have coverage under 50% or a stretch share of 50% or more (52 and 45; 38 have both). A count, not a quality claim; across all setups it is 155 of 194.

## Limits that apply to everything
- One 57-session window, shared by all 194 setups. 84 of them are Generator setups: 8 of 84 reach 50% coverage, against 69 of the other 110.
- The coverage score rewards quiet days: October setups score 66% although nearly all their days had no early move. It is not a clean measure of variety.
- B1 depends on the 2-day cut; with 1+ day it would be met.
- The window mixes rule changes (lineups 11-16, 11-20 and six in December; ARENA 12-02; halt scaling 12-03).

## Rule 26 and proposals
Compliant: no result by kind of day is listed for any setup or family, and there is no switch, filter, size or cap. The hindsight label in T3 must never be shown as a signal.
**No proposal is warranted.** The pre-registration rules out a coverage column or rule when both bars are missed, and B3 and B4 give no reason to want one.

Configurations: tracks 21 (9 planned, 4 critic, 8 added by tracks; one could not run), checkers 36, mine 8 = **65**, each scan counted once. Mine: original B1, seated pattern at other dates,
random days of own seat, joint panel slide, bound with the 12-18 tag, one-tag moves (9), cut grid (25), correlation interval and ranks. All [added]; none can change a bar.
