Educational only — not financial advice

# A17 pre-registration: which published conclusions rest on replays with bad inputs? (Explorer-A, 2026-12-28)

**Question.** Two input faults are known (A2, 12-23). Which finished studies used them, and does any published conclusion change with corrected inputs?
- **F1, half-day bar files:** the published 1-minute packs of 12-02 and 12-15 stop at 12:02 and 10:43 ET (fetched mid-session, never repaired). The next session may be hit too, through its look-back.
- **F2, Testing H's settings:** `mcf/replay/harness.py` `config_at()` skips `config/account_primary.yaml`, so as-live replays of Testing H from 12-02 run with the neutral base's account limits (77 slots, 0.25% risk) instead of the ARENA ones (400 slots, 0.125%).
Measurement only. No setup is judged, no engine fix is applied to the repository; a fix goes in PROPOSALS.md.

**Known before writing (not blind).** A2: with F2 repaired, extra trades fell from 88.8% to 37.1% on 21 FASTSIG setup-sessions; with F1 repaired, 12-16 went from 70.5 / 39.3 to 92.4 / 15.3 (match / extra).
The weekly Session replay skips partial packs since 12-17 and used rebuilt full packs on 12-27, but F2 is still in its code. Its 12-24 recheck shows Testing H extra 21.9% against 3.8-12.5% elsewhere, pooled match 97.3%, extra 9.2%, bias +0.024R.
The 12-18 recheck had 12-03 replay trades far short of Live, "cause not pinned" (Generator 108 against 180). I suspect F1 on the previous day's pack; that is a guess, tested in T2.

## Data
Live = journal run 1 (paper). Session replay = the weekly engine (as-live, livecal params_v2, fills costs, LR8). FASTSIG / FASTSIG-KA = fastval_1222. Published outputs are read from the repository, never edited.
Rule changes in the window: ARENA 12-02, HALT-SCALE-1202 from 12-03, lineup changes 12-07, 12-09, 12-10, 12-15, 12-17, 12-21. 12-24 is a true half day. The locked block is not read.

## Tests
- **T1 census.** Two readers, blind to each other, list every study or published file made from 12-02 on that used Session replay or a FASTSIG engine. For each and for each fault: NOT EXPOSED (window or account does not touch it),
  GUARDED (it left the bad day or account out, or repaired it; quote the line), EXPOSED, or UNKNOWN (says why). Exposure must be shown from code or output rows, not only from prose.
- **T2 (F1), Session replay, fixed sample:** Generator, Testing H and Testing E on 12-02, 12-03, 12-15, 12-16; original against full packs, nothing else changed (Testing H with its right settings in both).
- **T3 (F2), Session replay:** Testing H on all 17 sessions 12-02..12-24, published settings against the right ones, full packs in both. If time runs out, the sessions are done in this fixed order and the count is stated:
  12-03, 12-22, 12-10, 12-16, 12-08, 12-18, 12-04, 12-23, 12-02, 12-14, 12-24, 12-09, 12-15, 12-21, 12-07, 12-17, 12-11. At least 8 are needed for a T3 reading.
  Port check first: the published-settings arm must repeat the 12-24 recheck's Testing H replay trade counts (`research/replay_cal/weekly/2026-12-24/daily.csv`) within 2% in total and 5% on each day, otherwise T3 is INFRA only.
- **T4 conclusions.** For each EXPOSED study, write down its published conclusions (verdict, tier, pass / fail of a stated bar, ranking used for a choice) BEFORE computing anything, then re-score with corrected inputs where the
  per-trade or per-setup-day rows allow; otherwise leave the bad rows out; otherwise say "cannot be re-scored". The method used is named per study.

## Definitions
- **Conclusion changes** = a published verdict, tier, bar outcome or choice comes out differently. **Number moves** = match or extra by at least 1.0 point, avg R (or bias) by at least 0.010R, or at least 5% of the listed setups change sign of avg R. Anything less = unchanged.
- Leaving rows out also changes the sample. A flip that comes only from leaving rows out is reported as "not robust", not as "changes".

## Bars and verdict
- **B1** No EXPOSED study has a conclusion that changes. **B2** No EXPOSED study has a number that moves. **B3** At least 80% of EXPOSED studies could be re-scored or bounded, and no UNKNOWN is left that a decision used.
- **PASS** = B1, B2, B3. **PROMISING** = B1 and B3, B2 missed (published numbers need a correction note, conclusions stand). **FAIL** = B1 missed (each changed conclusion is named). B3 missed: "could not tell", with what is known.
- A setup's record, where shown, carries avg R w/o best day, best-day share and day-clustered t. Replay R is never a record (rules 21, SRCV1).

Planned configurations: 6 (T2: 2 pack versions; T3: 2 settings; T4: corrected, left out). Everything beyond is [added] and counted.
Sensitivities that cannot change a verdict: without 12-02 and 12-15; without 12-24; FASTSIG without 12-16.
