Educational only — not financial advice

# A16 check of T1 (census) and T4 (noise)
**Both tracks hold: 1,082 of 1,082 setup-days match T1's file, and every T4 headline number was reproduced.** All numbers are Live, 12-02..12-24, costs in.
Rule changes in the window: ARENA 12-02; open losses count in Testing A-H from 12-03; lineup changes 12-07, 12-09, 12-10, 12-15, 12-17, 12-21.
I wrote `rebuild.py` and `own.py` from PREREG, AMENDMENTS and the raw poll logs before opening the tracks' scripts; `compare.py` and `extra.py` came after.

## What I tried to break
- **Raw data:** V rebuilt from the poll files with my own parser: 200,139 of 200,139 rows, closed R identical. Open R differs by more than 0.02R on 452 rows (largest 0.08R) because I match a lot to its signal by price, the builder by time. No T1 count moves.
- **Cost basis:** all 4,063 recorded closed-R values equal a running sum of the day's trades after costs (within 0.006R). The Generator's stop is on the after-cost basis too.
- **Time zone:** every signal lands on a poll to the second. **Dropped setups:** none, in either direction.
- **Replica:** 11,313 of 11,315 labels, as the critic found.

## Corrections (none changes a verdict)
1. **T1 "same poll on 32":** 29 are at the same poll; on the other 3 the refusal came before V's recorded touch.
2. **T1 "no later signal for it to refuse" (135):** on 9 of these days the setup did have later signals (167), all refused first by another rule (159 by an account halt).
3. **T1 README "closed losses cannot come back":** too strong. 20 of the 79 closed-first days ended above -2.
4. **T4 "V back above -2 on 55 of 247":** 56 by the plain wording; on one of them closed R was at -2.
5. **T4 hand-overs:** 170 latched before, 6 after. "4 within 5 minutes" overlaps both groups (2 before, 2 after).
6. **T4 "a reading error cannot be measured directly":** one part can. For 2,806 lots the entry price changed between two polls, with the same symbol and size. The size is 0.07R a lot at the median and 0.20R at the 90th percentile, so 0.10R is a fair size for one lot, and small for many lots together.

## How firm is the rule 29 pass?
Thin. The 90th percentile is 0.237R against 0.25R. Resampling the 16 sessions gives 0.203-0.285R, over the limit in 29% of draws; 8 of 16 dates are over it on their own.
With a lot open and the stop not yet latched it is 0.335R [added]. The README should say "passes on the letter; could go either way".

Repeat visitors: shuffling within session and activity class [added] still gives chance (8-15 setups, 14 seen, p = 0.17), so T1's own caveat there is settled.
Configurations: 6 [added], none can change a verdict.
Run: `rebuild.py <data> <cache>`, then `own.py`, `compare.py`, `extra.py` with the same two arguments. Their output is merged in `results.json`.
