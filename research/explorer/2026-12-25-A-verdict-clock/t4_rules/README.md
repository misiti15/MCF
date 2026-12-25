Educational only — not financial advice
# T4: does the verdict clock lead anywhere? (A8, Live to 12-24, LR8 costs in; description, no pass mark)
Run: `python3 run.py` (add a cut date for a check, e.g. `2026-12-23`). Files: `results.json`, `seated_rules.csv` (182 seated setups), `crossers.csv` (53 crossers).
Ran after T2 was frozen and scored (T2 verdict: FAIL). Active days and signals equal arena_reps.json (326 of 326); the exit list equals footrace.json.

**Short answer.** Yes, and mostly downward. 50 setups completed the clock in a testing account since 12-02; 22 have already left (21 in the Graveyard, 1 retired),
a median of 2 further sessions after crossing. Three more leave on 12-28. No crosser had a day t of +2 or better.

**1. FOOTRACE-EXIT, 182 seated setups on 12-24 (68 have the full clock)**
| Group | Setups | Can the rule reach them? |
|---|---|---|
| Listed 11-20 admissions | 8 (2 READY) | Never, while the name list stays in the code |
| Rare (< 0.5 signals per seated day), not listed | 27 (0 READY) | Not while rare; the rate can change (1 is at or above 0.5 since 12-02) |
| Everyone else | 147 (66 READY) | Yes once READY; 81 still wait: 37 trades only, 13 days only, 31 both |
- Workbench copies in their first 15 days (10, of which 9 in the last row): the exemption adds nothing, the 15-day minimum already protects them.
- The rare exemption has not yet decided a case: at < 0.5 signals a day, 30 trades take more than 60 seated days; the longest-seated setup has 55.
- Exempt from this rule is not exempt from leaving: 3 of the 11 listed names went to the Graveyard on 12-15 by the Graveyard floor (GYH V1), a second rule
  (>= 40 trades, shrunk avg <= -0.10, w/o best day < 0, last 5 days < 0, clock met).
- Meeting it now: GEN-261125-09, GEN-261202-03 (leaves 12-28 on the floor), RW7-gapdn-bounce-early-short-FD (left untouched at each review, owner RW7-REEVAL).

**2. RETIRE-R3 (code: 20 TRADED days and 150 trades; the rule text also says sessions it traded)**
- Out of reach: 13 in Testing H, 3 with a Compass-type big-day cluster (can change). Other 166: 3 have the counts now, 0 meet the whole rule.
- FORECAST, untested at this range, if it stays seated (T2's F3, k 5, a method that failed its test and over-forecast hold-out trades about 1.7x, so dates
  lean early): counts met by 01-08: 4 more; by 01-29: 10; by 03-31: 32; later: 117. All 27 rare setups fall in "later".
- Next review: Friday 01-08 (Thursday 12-31 if the owner says yes to FRIDAY-DATE). Reaching the counts is not failing the rule.

**3. Setups that completed the clock 12-02..12-24, record frozen on the crossing day**
| Crossed in testing | n | avg R > 0 | > 0 w/o best day | > 0 w/o top 2 | pooled avg R | w/o best day | w/o top 2 | day t |
|---|---|---|---|---|---|---|---|---|
| All | 50 | 13 | 5 | 1 | -0.156 | -0.180 | -0.183 | -2.92 |
| Left testing by 12-24 | 22 | 0 | 0 | 0 | see results.json by_outcome | | | |
| Still in testing 12-24 | 28 | 13 | 5 | 1 | -0.063 | -0.096 | -0.108 | -0.60 |
- 12 of the 13 positive records are one-big-day records (best day >= 50% of R). Pooled best-day share: n/a (total below 0). Without 11-25: -0.088, day t -2.75.
- Doors out: FOOTRACE-EXIT 11, Graveyard floor 11. On the crossing day 12 already met the exit rule. 3 further crossers were already in the Graveyard (L3-COPIES).
- After crossing, the 28 still in testing: 608 trades, avg -0.024 (no verdict; leavers are missing from it by design).
- Without the 12-24 half day: 67 READY, 49 crossed in testing, 12 positive, pooled -0.159, day t -2.69. Same picture.

**Read with care.** "Left" and "stayed" are sorted by the record itself, so their gap proves nothing. Setups share the same days. Rule changes inside the records: 11-20 exit rule,
12-02 ARENA, 12-07 seat cap, 12-09 ROT-B5, 12-15 ROT-B6 / GEN-BATCH-10, 12-21 Friday review / ROT-B7. Ledger read from /home/user/MCF (newer than this checkout).
No filter, threshold or rule change is proposed. Configurations tried: 0 new (T2's frozen method reused).
