Educational only — not financial advice

# A16 verify T3 and T5: independent rebuild

**Result: the numbers of both tracks hold.** Own code, written from PREREG + AMENDMENTS and verify_t2's day table before reading `record.py` or `decide.py`. T2's errors do not change T3 or T5.

**T3**
- B2 52 of 67 (77.6%), 27 of 42 knife setups (64.3%): missed. B3 6 of 67 (9.0%): missed. All 67 rows give the same pass and the same flips; the largest gap in reach / SE is 0.022 (random draws there, every combination listed here).
- Plain half-width: 61 of 67 and 36 of 42. All sensitivities repeat, except the Generator row: 9 of 10 and 5 of 6 here, 8 of 9 and 4 of 5 there (T3 drops a setup with under 3 Generator days). No verdict changes.

**T5**
- 46 moves, 43 setups: every quoted figure repeats. Live / low / high figures agree within 0.0001 on all 46. 20 moves have a knife day, 3 cross. The 12-24 counts (103 / 218 / 129 checked, 0 depend on knife days) repeat with every mix tried.

**What must be added**
1. **NM-AR-AM-gapdown-capitulation-long is not a real timing doubt.** All 21 entries of 12-10 came at one poll (10:50:19 ET), when the setup held nothing and V was 0. A stop could not have fired there; the -4.3R open loss first shows at the next poll, 348 s later. Only the "one poll earlier" version, taken literally, removes them.
2. Without that one version [added], T5 has **1 crossing, not 3**: NM-HL-T75-pm-long on 12-18 (part offline).
3. That last crossing needs 4 blocked signals whose spread is unknown. If unknown signals were stopped by another rule as often as known ones (64.7%), it crosses in about 26% of cases, within a version that is 1 of 7. So no crossing rests on a possible event seen in Live data alone.
4. Without that version [added], T3 still misses both bars: B2 53 of 67 (79.1%), 28 of 42 (66.7%); B3 5 of 67 (7.5%). **But "the earlier side alone (Live only) also misses both" no longer holds:** B2 61 of 67 (91.0%) with 22 of 28 knife setups (78.6%, bar 80%), B3 3 of 67 (4.5%, met). On Live data alone B2 fails by one setup and B3 is met. The clear miss comes from the later, offline side.
5. Only one sign change is then left that is not already near zero: GEN-261029-06 short, avg R w/o best day -0.036 to +0.001 (best-day share 226%, day t 0.22).
6. The parent record of GEN-261022-05 differs because the ledger quoted the booked cost basis: +0.409 and +0.018 repeat exactly that way; one LR8 basis gives +0.405 and +0.013. RW6-ns2-up3-short-FD is probably the same, but its Graveyard journal is not here, so not confirmed.

**Checked and ruled out:** double-counted lots or signals (0 duplicates), cost basis, wrong cut-off dates, dropped setups, wrong last-5 / last-10 days when a day loses all its trades, seed luck.
**Not redone:** S5 was only re-scored from T2's table; the +/-1R stress and the "kept" and graduate rows were read, not rebuilt.

[added] Without either S1 shift: B2 56 of 67 (22 of 33), 5 flips. Without "one poll later" only: 55 of 67 (25 of 37), 6 flips. Both bars stay missed.

Limits: 5 to 17 days per setup; removing a version after seeing it is a stress check and changes no registered verdict. Failure on the way: a cost-basis check first gave nonsense (repeated row numbers), fixed in `parents.py`.
Files: `own_t3.py`, `own_t5.py`, `compare.py`, `parents.py` (run in that order, usage in each), `own_setups.csv`, `own_t3.json`, `own_t5.json`, `results.json`.
Configurations: 10 T3 readings re-run + 1 drawn instead of listed, 4 T5 readings re-run (main, less 0.05R, no unknown, every mix), 9 [added] = 24.
Rule changes in the window: ARENA 12-02; HALT-SCALE-1202 from 12-03; lineup changes 12-07, 12-09, 12-10, 12-15, 12-17, 12-21.
