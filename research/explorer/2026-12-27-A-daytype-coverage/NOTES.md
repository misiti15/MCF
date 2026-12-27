Educational only — not financial advice

# A15: how many kinds of market day has a setup seen when it can be judged? (Explorer-A, 2026-12-27)

**Verdict: FAIL.** 15 active days and 30 trades is a thinner sample than it sounds. **128 of 194 setups (66%) made at least half of those trades
within 5 sessions in a row.** The cause is few trading days plus a few very busy ones, not one special stretch of market.
**We could not show that the kind of day changes results, so nothing is proposed.**

Live = paper trades, 57 sessions 10-06..12-24, all accounts. 194 setups, each counted up to the day it had 15 active days and 30 trades (rule 24).
"Kind of day" = the SPY 09:50 tag we already use: gap up / down / flat, then up / down / flat by 09:50 (9 kinds). Calendar = 490 sessions since 2024-09, locked block left out.

![coverage](charts/coverage.png)

| Bar (set before scoring) | Needed | Got | Met |
|---|---|---|---|
| B1a setups with less variety than their own pattern would get at other dates | at most 20% | 31.8% (54 of 170 testable) | no |
| B1b setups that traded the common kinds of day at least twice (half the Calendar) | at least 50% | 39.7% (77 of 194) | no |
| B2 setups with half their trades in one 5-session run | at most 10% | 66.0% (128 of 194) | no |
| B3 the kind of day explains daily results | p < 0.05 | p 0.92 | no, could not tell |
| B4 correcting for the mix of days forecasts later results better | upper limit below 0 | +0.0032 | no, could not tell |

**This FAIL is less surprising than it looks.** B2 was close to unreachable: 19 setups were forced over 50% by their dates, and the bar allowed 19.
B1 would also be missed from 23% of other start dates (overlapping, so context only). With "at least once" instead of twice, B1 would be met.

## 1. One stretch (B2)
- Few trading days alone explain 64 of the 128. The other 64 also need a few very big days. 44 of the 194 made half their trades on **one day**.
- No sign that busy days sit closer together than chance: shuffling gives about 121 setups, and 5 beat their own shuffle, which is luck level. Mild bunching could be missed.
- No single week did it. One vote per family still gives 56%.

## 2. Kinds of day (B1)
- Setups traded on a median 10 of their 15 active days. If every active day counted, 85% of setups would pass B1b.
- The dates matter too. A flat open with no early move is 37% of the Calendar, but came on only 3 of the 38 sessions from 10-31 to 12-24.
- **Low coverage does not mean few kinds of day.** The setups flagged in B1a traded on a median 7 of the 9 kinds, the others on 4. They lack repeats.
- The opposite trap: none of the first 16 sessions (10-06..10-27) had an early SPY move of 0.20%. October setups score well only because quiet days are common.
- B1b leans on Generator setups: 8 of 84 pass, against 69 of the other 110.

## 3. Does the kind of day matter? (B3, B4; Live, LR8 costs in)
- The 9 kinds explain 7.6% of the swing between sessions; random labels explain 15.3%. The test would usually see a true share of 26-29%, so a smaller effect could be missed.
- Re-weighting records to a normal mix of days left the forecast error unchanged (0.0905 against 0.0909), and slightly worse without the 10-30 group.
- The record on verdict day showed little link with the later one: correlation 0.05 (-0.17 to 0.25), 144 setups that kept trading.
- Setups with fewer trading days changed more afterwards (0.275R against 0.165R), but without the 10-30 group the range includes zero.

## What to take from this
1. When reading a record, look at **traded days** and the share of the busiest day, not only active days and trades. The best-day columns already help here.
2. **59 of the 68 setups with enough data on 12-24 are thin on at least one of the two measures.** That is a count, not a quality claim. Their verdicts are not void.
3. No reason here to lengthen, shorten or change rule 24. None of that was tested.

## Limits
- 194 setups are not 194 separate facts: they share one 57-session window, and 43 finished on 10-30.
- Tags use raw closes, so an ex-dividend day can look like a gap down (12-18 among them). Changing those tags changed no bar; the dividend dates and size are from memory, not checked.
- Rule changes in the window: lineups 11-16, 11-20 and 12-07..12-21; ARENA 12-02 (0.125% size, -2R per-setup stop); halt scaling 12-03.

## Method and honesty log
- PREREG.md, then the critic's AMENDMENTS.md (commit 33c562be), were both pushed before any score. The critic added B1b. Under the original wording B1 and B2 also fail.
- Not blind: the list of Live tags and the clock counts were seen before the bars were written.
- 10 agents: 1 critic, 4 tracks, 4 checkers with their own code, 1 skeptic. The coordinating run recounted 194 / 128 / 77 / 44 from the raw rows: same.
- **Configurations: 65** (9 planned, 4 from the critic, 52 added). Added ones are exploratory. Labels 14-16 were used by more than one track.
- Track files keep their first wording. Where they differ, this file and skeptic/README.md hold the corrected version.
- Rule 26: no result by kind of day is listed for any setup or family, and no switch, filter, size or cap is suggested.

## Files
PREREG.md, AMENDMENTS.md, PROPOSALS.md, build/ (SPY tags), t1_coverage (coverage.csv), t2_stretch (stretch.csv), t3_matters, t4_correct, verify_t1..t4, skeptic/, charts/.

## Summary for the coordinating session
- **A15 = FAIL.** 128 of 194 setups (66%) made at least half of their verdict trades within 5 sessions: few trading days and a few very busy ones, not a special stretch. The bar (10%) was nearly unreachable.
- **Whether the kind of day matters: could not tell** (p 0.92, 53 sessions). Re-weighting records to a normal mix of days did not improve forecasts.
- 59 of the 68 setups with enough data on 12-24 are thin on at least one measure: a count, not a quality claim.
- **PROPOSALS: none.** **Topics:** A15 done; A68-A73 added.
- **Commits:** 67a7503a (claim), 33c562be (amendments, before scores), bc96e7b3 (results), 6f5ae177 (topics).
