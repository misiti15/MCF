Educational only — not financial advice

# A16 verify T2: independent rebuild of the stop replica and the shifts

**Result: T2's numbers hold.** Own code, written before reading `t2_sim/sim.py`.
- 9,738 setup-day x version rows (9 versions): trades removed, trades added, uncovered lots and total R all identical. 1,849 of 1,849 changed lots identical. No-unknown reading: 1,593 of 1,593 rows identical.
- One latch index differs, harmlessly: Testing C 12-23 SR-R9D S1+ (latched at the day's last poll; T2 writes "no stop", mine "after the last poll"). No list changes.
- Fidelity (Live): 7,671 of 7,673 labels, first refusal 176 of 177, within 5 polls 1,493 of 1,495.
- B1: 130 of 1,082 = 12.01%, missed. No-unknown [added]: 93 = 8.60%.
- Ruled out: time zone (every signal lands on a poll), cost basis (6,966 trade R equal a fresh `cost_r_lr8`), closed R (equals the raw poll logs), double-counted lots (none), look-ahead (added R feeds the stop only from 60 s after its exit).

**Corrections**
1. S5: the list changes because of S5 on **3** setup-days, not 4. The fourth is the Generator 12-11 replica miss, which is in every core later version and has nothing to do with booking. My S5 moves the latch on 63 days (T2: 62); the one extra is a tie between two PURR lots.
2. S2+ releases 247 refusals, not 248 (S3+ 481, S4+ 873 confirmed). The gap to the no-feed count (247 / 472 / 1,002) is the added-trade feed: it moves the latch on 0 / 3 / 10 stop days. This closes T2's open point.
3. "56% unknown" is 57.0% of the 3,275 usable first refusals (1,868), 54.6% of all 3,421.

**Stress checks [added], none may change a verdict**
- Where the spread is known, another rule would have stopped 64.7% (910 of 1,407). If unknown signals were stopped at that rate, B1 would be about 111 days (5-95%: 107 to 116), at or under 108 in 14% of draws. About 75% of the unknowns must be stopped to meet the bar. So 12.0% and 8.6% are the two ends; the middle sits just over the bar. (Unknowns may differ from knowns; draws treat signals as independent.)
- "S1 one poll later" alone brings in 46 of the 130 days; the core set without it has 84, S2 and S3 alone 70.
- The second-largest width (16.65R, Testing A 12-10) cannot happen as a timing error: one poll earlier the setup held nothing, so the stop had no loss to act on; those 21 entries are what made it fire. It is the only such day out of 20. Without that version: still 130 knife days, T2 median 1.02R, 90th percentile 3.04R, largest 20.19R (part offline).
- S1 makes all of the width on the top two days, but on the next two (13.30R and 8.29R) the mark shifts alone already give the full width.

Files: `indep.py` (rebuild, 12 s), `s5.py`, `compare.py`, `extra.py`, `results.json`, `compare.json`, `s1_earlier_days.csv`.
Run in that order: `PYTHONPATH=/home/user/MCF:verify_t2 python verify_t2/<script> <data dir> <A9 folder> verify_t2`.
Configurations: 11 re-run (T2's own) + 4 [added] (unknowns masked at a rate, without S1+, S2+S3 only, without the impossible S1-) = 15.
Failures on the way: one crash in `compare.py` (duplicate index), fixed; no figure changed.
Rule changes in the window: ARENA 12-02; HALT-SCALE-1202 from 12-03; lineup changes 12-07, 12-09, 12-10, 12-15, 12-17, 12-21.
