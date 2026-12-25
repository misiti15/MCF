Educational only — not financial advice
# Independent check of T1 (status) and T4 (rules)
Run `python3 run.py`, then `python3 extra.py`. Own code from the raw tables; the track files are read only to compare.

**Exact matches (Live to 12-24):** 182 / 133 / 81 / 68; missing legs 65 / 36 / 13; days and trades for all 182 setups; exemptions 8 / 27 / 147;
the 3 exit names; RETIRE-R3 13 / 3 / 166 / 3 / 0; all 53 crossers (date, avg R, day t); outcomes 28 / 21 / 1; doors 11 / 11; the no-12-24 versions.

**Small differences, all simulation noise at a class line (FORECAST)**
- T1 classes, three other seeds: SOON 24, ON THE WAY 35-36, SLOW 36-38, STUCK 17-18; 1-3 setups differ from the track.
- "4 setups change without 12-24" is about that noise size (mine: 6); arena-days-only: 18 against 16.
- RETIRE-R3 dates: 4 / 10 / 33 / 116 against 4 / 10 / 32 / 117.

**Wording that needs a fix**
- T4 "mostly out": 22 of 50 (44%) had left by 12-24, 25 of 50 (50%) with the 12-28 moves. Half, not most. 28 were still in testing on 12-24.
  Support for the milder claim: of setups seated in testing since 12-02, 39 of 107 with a full clock are out, against 3 of 117 without one.
- T1 "1.7x too many trades, so dates lean early": 1.7x is the error in total trades. On T2's hold-out F3 gave 20 setups a >= 50% chance and 19
  crossed (14 of the 20). The sum of chances was 27 against 19, 1.4x too high. So the weekly arrival totals lean high more clearly than the 50% dates.
- 13 of the 25 SOON setups lack only seated days: their date is the calendar, not F3. The T2 FAIL matters for the other 12.
- 3 of the 68 READY setups leave testing on 12-28 (ROT-B8, already in the ledger). T1 does not name them.
- The pooled crosser record is mostly old: 62% of its trades are from before ARENA (12-02), and 5 setups make 37% of them.

Two extra exploratory tables were made (leave rate by clock state, hold-out 50% calls); neither changes a verdict.
