Educational only — not financial advice
# t2: did paper fill our targets too easily?
Source: Live (paper) vs SIP tape; run-ons are Live + 1-min counterfactual. 9 testing accounts, 2026-11-12..12-23 (29 sessions).
Brackets = 5-95% range, resampling whole sessions. "Trade-through" = the tape goes at least 1 cent past the limit before the stop.
Rule changes inside the window: 11-19 target-quote check, 11-20 stop rounding, 11-21/23 burst brake, 12-02 ARENA (1R 0.25% -> 0.125%), 12-03 halt scale.

**Answer: early target fills cost almost nothing. LR8 still slightly under-charges the target leg, mostly from cent rounding.**
- 3,873 targets checked. 3,749 (96.8%) traded through in the exit minute. 124 (3.2% [2.6, 3.9]) had not.
- Of those 124, 119 traded through later (94 within 2 minutes, slowest 120). 5 never did (0.13%; exact 95% range for the count: 2 to 12).
- The 5 (before costs): +0.81R each on paper, -0.09R when run on (1 hit its stop, 4 ended at the close). Far too few for a pattern.

| Version | Not filled | Cost per target exit, R | Cost per testing lot, R | Per target w/o costliest day |
|---|---|---|---|---|
| Simple: always filled at the limit | 0 | 0 | 0 | 0 |
| Trade-through (headline) | 5 | 0.0012 [0.0004, 0.0021] | 0.0003 [0.0001, 0.0005] | 0.0009 |
| Upper bound [added] | 12 | 0.0019 [0.0008, 0.0031] | 0.0004 [0.0002, 0.0007] | 0.0014 |
| Stricter: 2c or 0.03% past the limit [added] | 49 | 0.0075 [0.0043, 0.0106] | 0.0016 [0.0009, 0.0024] | 0.0061 |

- **Same-minute cases:** none. No lot hit its stop in the exit minute or in the same minute it later filled, so stop-first or fill-first gives
  the same result. The upper bound moves only because of the 64 targets with no print to check: on later bars 57 fill, 7 do not.
- **One big day:** 11-12 carries 35% of the cost (one lot, FEZ in Gen). The three costliest lots carry 85%.
- **LR8 target leg:** charge minus tape = -0.0037R per target exit [-0.0044, -0.0030] in the simple version, -0.0049R [-0.0062, -0.0036] with
  trade-through. The simple shortfall is all rounding: the broker limit is rounded to the cent toward entry, LR8 measures from the unrounded target.
- It is negative in all 9 accounts. Worst is Gen, -0.0148R [-0.0228, -0.0050]; the others are -0.0026 to -0.0071.
- **Whole target lot** (entry + exit): +0.0035R [+0.0022, +0.0048], so the entry charge covers it. All testing lots: +0.0296R simple, +0.0293R trade-through.

**Where** (cost per target exit; full table with ranges in results.json)
- Account: Gen 0.0059, G 0.0037, C 0.0024, A 0.0010; B, D, E, F, H zero. Each non-zero account rests on 1 or 2 lots.
- Touch-only share is higher in cheap stocks (under $10: 11%, thin cell; $10-25: 9%; $100+: 1.2%) and in 50+ share orders (9.5%, vs 0.9% for 1-2 shares).
- Target distance: 3 of the 5 misses are 1-1.5R targets (0.0050 [0.0001, 0.0108]), 2 are under 0.5R. Spread: 4 of 5 are in the 2-5 bp group. Counts too small to act on.
- Time: 10:30-12:00 is highest (0.0029); before 10:30 is zero. Period: 0.0016 before 12-02, 0.0005 from 12-02 (3 and 2 misses).
- Graveyard (info only): 6.6% touch-only, 16 of 2,996 never filled, 0.0039R per target exit [0.0020, 0.0060].

**Limits**
- One print of any size (odd lots count) past the limit is treated as a full fill. No queue, so 50+ share orders are flattered most.
- The print window opens 1 second before the paper fill. The 18 multi-part target lots are left out.
- Run-ons use today's time stops. One target lot had touched its stop earlier (-1.4R if stopped there); not in these numbers.
- Configurations: 2 planned (simple, trade-through) + 2 [added] = 4.
