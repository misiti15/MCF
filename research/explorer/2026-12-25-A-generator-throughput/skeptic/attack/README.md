Educational only — not financial advice
# A10 skeptic 2: attack on the conclusions (Explorer-A, 2026-12-25)
**Verdict the frozen rules imply: UNDERPOWERED** (rule 26: nothing shown, both smallest visible gaps above 0.05R: G1a 0.0896R, G5 0.0622R). Not FAIL, and not proof that the gates do nothing.
Read by the letter, rule 7 fails and rule 26 would say INFRA. Addendum A1 changed that openly: committed 22:53:40, forward file written 22:57:07. The final note must say so.
T2 numbers are **2-year screen**, R after LR8 costs, 49 clean days 2026-10-08..12-23, unless marked. **Live** appears only in the census and T3. Checks marked (post) were chosen after the results were known; none can change the verdict.
| Claim | Ruling | My numbers (own code) |
|---|---|---|
| T1 funnel and 105 -> 83 (Live seats) | **HOLDS** | 72,121 drawn, 66,139 legal, 66,504 screened, 43,714 rankable, 298 tier 1, 67 overlap, 89 never examined, 142 + 18 = 160 picks, 143 seated, 139 signal, 137 trade; 105 old enough, 83 judged, 22 slow (all with 15+ days) |
| T1 seat-days (Live) | **HOLDS** | 4,292 in all, 704 Graveyard, 1,710 to the clock = 20.6 per judged setup, 1,481 after it, 769 slow, 332 too early; 51.7 all-in. With 15 *traded* days only 33 are judged, so always print the definition |
| Forward days are unseen (Track A) | **HOLDS, with limits** | Labels use rows to 10-07. The grammar date can't be undone, but on the 41 days after 10-19 G1a is +0.0221 net, +0.0066 gross. Family rejections, the one route by which later picks touch the draw: 6 of 72,121 |
| Day flags | **HOLDS** | 12-02 has 28 of 63 bar times, 12-15 has 12. Relative volume is off on 12-03 (0.97) and 12-16 (0.92), normal is about 0.75. No unflagged day has missing bar times. 12-01 sits last in days.csv but is in date order in forward.npz |
| G1a not shown | **HOLDS** | +0.0262 net, +0.0097 gross reproduced. t = 0.99 with the frozen SE, 1.52 with the kindest one, 1.38 jackknife: no fair SE choice makes it a finding |
| "Much of the G1a gap is cost" | **WEAKER** | Gross keeps 37% of the net gap; 31-47% after matching on market filter, liquidity, time or activity. The gross range (-0.053 to +0.073) can't settle the split. Say "may be cost" |
| G1a is just market direction | **NOT SUPPORTED** | Matched on side x exit x market filter: +0.0305 net, +0.0140 gross. The raw gap does shrink, from +0.0411 to +0.0288, so raw gaps carry some direction |
| G1a not a few-day result | **WEAKER** | 29 of 49 days help. Without the best 1 / 2 / 3 / 5 days: +0.019 / +0.014 / +0.010 / +0.001 (without the worst 5: +0.058) |
| 28,450 specs = a big sample | **WRONG if ever said** | They act like at most about 40 separate series (49 days cap it at 48). The sample is the days. The scorers did handle this |
| G5 not shown | **HOLDS** | +0.0082 net; +0.007 to +0.010 under six other matchings |
| G5 was a fair chance to pass | **WRONG** | (post) Kept raw R must be above 0, but the average spec made -0.106 in H2. Spec scores repeat at 0.078 net, 0.026 gross (H1 v H2). That suggests a lasting spread near 0.04R, so even a perfect pick would gain about 0.06R. The kept fifth was above 0 in 0 of 16 earlier windows. Only perfect hindsight clears the bar (+0.077) |
| Lost-good luck count is fair | **HOLDS, but blunt** | (post) On 14 earlier windows the real count is inside the luck range 14 of 14 times, median 0.87 of the luck mean, so luck is set slightly high. Don't read 522 v 844 as "fewer than luck" |
| "No good specs lost" | **WEAKER** | (post) The H1 rule flags 5% of specs given a true +0.10R, 28% at +0.20R, 59% at +0.30R. It would miss most good ones. Say "none shown". Using excess R instead: 5,068 specs, H2 same-cell gap +0.0045 |
| T3 passes (Live v 2-year screen, same trades) | **HOLDS, bar too low** | 0.891 reproduced; 0.746 to 0.955 when days are resampled. The average stock alone gives 0.511, so 0.5 can be met by market direction. Stock-specific part: 0.852. Quote 0.675 (unmatched) for carry-over |
| Random specs lose after costs | **HOLDS** | 65,995 specs, 215.4m overlapping trades: -0.108 (w/o best day -0.111, top 2 -0.115, share n/a, day t -24.6, 0 of 49 days green); gross +0.008, day t 1.10 |

**New (post, one look, not a finding): the first gate uses production costs, not LR8.** On the same 2026 trades, 100 of the 284 tier-1 specs drop to 0 or below once LR8 is charged; 144 stay positive in both blocks (LR8 labels start 2025-03-24).
All 169 scored specs with LR8 labels: gap +0.0495 net, +0.0292 gross, still under the smallest visible gap. They still lost: raw -0.045, w/o best day -0.074, w/o top 2 days -0.108, best-day share n/a (negative total), day t -3.5. Tier 1 as is: -0.085, -0.115, -0.135, n/a, -4.6 (scorer's t; -5.2 mine).
**One Live R looks wrong:** MP short 2026-11-18, GEN-261023-06, +16.63R on a 1R target (screen +0.97R). It needs a check before that setup's record is used.
**Practical steps (no rule or setup change):** 1. Write the real last session into each run file; the note is fixed text and wrong for 13 of 22 runs. 2. Store the full spec in the registry, not only its hash; 29% of draws had to be recovered by trial. 3. Log every tier-1 spec as picked, overlap (with the partner's sample size) or never examined. 4. Show LR8 R beside production R in the run file. 5. Keep one shared bad-day list. 6. Flag any Live R above its target size. 7. Print the smallest visible gap before choosing a pass bar.
**New topics (none is in TOPICS.md A1-A42 / B1-B43):**
- *LR8 at the first gate:* freeze both label sets now, score them on sessions from 12-28 only, and state first how many days are needed to see 0.05R.
- *Pick order:* longs are examined first and the batch then fills up, leaving 89 specs unread. Count how the batch changes if sides alternate; no scores.
- *Why the 2025 block does not rebuild:* only 49.6% of 450 logged specs match (2026: 91.8%). Find the changed input and give each panel a version stamp.
- *Stock-days the screen never sees:* 2,746 of 12,490 Live Generator trades. Which universe rule leaves them out, and is their Live R different?
- *Capped exits, screen v Live:* same trades, Live is 0.058R worse with a target and 0.009R without. Fill rule, bar order or entry lag?
- *Impossible R:* scan every Live trade for R beyond its target or stop size, trace the risk figure used, and list the setup records that change.
Files: attack.py/.json, lost.py/.json, census.py/.json, t3x.py/.json, random_specs.py.
