Educational only — not financial advice

# A12 scoring: B2, B3, B4, B7 (first score, 2026-12-26)

Prototype, mapping and truth hashes matched before any patched test day was run (`OPENED.json`) and again at the end. The scoring rules (`score.py`) were saved before any output was read and not changed since.
Sources: patched and unpatched runs = **Session replay** (cached mode, rig, code 31f8c704). A11 and the truth list = **offline recompute**. Silent seats of the day = **Live** journal.
No R scored, no setup judged. Cached mode is used, so the best possible verdict is PROMISING (amendment 24).

## Verdicts (first score; these stand)

| Bar | Needed | The nine | The three | All 12 | Verdict |
|---|---|---|---|---|---|
| B2 one reason, unknown <= 1% | 100% | 105 of 105, 0 unknown | 39 of 39, 0 unknown | 144 of 144, 0 unknown | **Holds on the counts**, see note |
| B3 agrees with A11 | >= 95% | 94 of 103 = 91.3% | 30 of 38 = 78.9% | 124 of 141 = 87.9% | **FAIL** |
| B3 lab seats only | >= 95% | 87 of 96 = 90.6% | 27 of 35 = 77.1% | 114 of 131 = 87.0% | **FAIL** |
| B3 A11's missed days named | all 8 | 7 of 8 | none in this group | 7 of 8 | **FAIL** |
| B3 half-day cases named | all | 0 of 6 | 0 of 8 | 0 of 14 | **FAIL** |
| B3 false LOST TRIGGER | <= 5% | 0 of 83 | 0 of 27 | 0 of 110 | holds |
| B3 Live's silent seats dropped | <= 10% | 0 of 104 | 0 of 38 | 0 of 142 | holds |
| B4 same signals, trades, order | 0 differences | 9 of 9 days | 3 of 3 days | 12 of 12 days | **Holds** |
| B7 recall | >= 90% | 61 of 61 | 7 of 7 | 68 of 68 | holds |
| B7 false alarms | <= 5% | 0 of 61 | 0 of 7 | 0 of 68 | holds |
| B7 cause right | >= 90% | 60 of 61 | 7 of 7 | 67 of 68 = 98.5% | holds |
| B7 A11's 8 days match | 8 | 7 | none | 7 of 8 | **FAIL**, so B7 fails |

**Note on B2.** Three reasons are shown wrong below. If amendment 6 ("a reason that needs hand editing") covers a wrong reason, B2 fails too. My pre-written rule only counted reasons. The lead should decide.

## What went wrong, and whose fault it is

1. **Prototype fault: 3 seats read INPUT MISSING, and that is false** (gen 12-16: GEN-POD1022-01, -02, -03). The detail says "date, symbol" is missing. These modules fill in those two columns themselves when they are absent
   and go on normally. The prototype counts any column name a mask reads that is not in the incoming frame. A11 says gate off (2) and pattern absent (1). Any module that adds its own columns would trip this. It is a real design bug.
2. **Rig fault: all 14 half-day cases read NOT WATCHED ("no poll")** instead of WINDOW NEVER OPEN. The replay's clock closes at 16:00 on 12-24, so the prototype saw a flatten at 15:55. This was known before scoring.
   With the close set to 13:00, all 14 are right.
3. **Input fault: CLSK on testingf 12-03 is not found.** The shared 12-02 pack stops at 12:02, so the warm-up bars are wrong. I fetched the full 12-02 bars for three names only (`check_clsk.py`).
   With the cut pack CLSK does not trigger and LFST and PDBC do. With the full day CLSK triggers at 09:59 and LFST and PDBC do not. So A11 is right about Live, and the prototype is right about what it was fed.
   The seat was still called LOST TRIGGER, before first poll, but on the wrong names. It counts as not named.
4. **Rig fault, new: cached mode is NOT equal to exact mode for a seat that reads the daily market column `disp_prev`.** The whole-day masks were built before that value was loaded, so the seat could never fire.
   It hits one seat, ETFDISP-late-dip-hidisp-long, on testing 12-08 and 12-10. Live and the truth both have its rows (TQQQ and SOXS; SPXL); the replay had none, and the prototype said LOOKED, NO TRIGGER.
   These are the only two seats silent in the replay but not Live. The rig's validation days had no such seat. The prototype showed `disp_prev` = 3.09 beside the reason, so its own line did not reveal the fault.
5. **Prototype fault, small: 1 wrong cause.** testingd 12-18, DKS 12:11. The stock really had no trade at 12:09 and 12:10 (thin minute), but it prints 97% of its minutes, so the 95% rule called it "missing or late bar".

## Second result, beside the first (both rig faults repaired, prototype unchanged)

12-24 rerun with a 13:00 close, testing 12-08 and 12-10 with the daily column loaded; patched and unpatched each (8 more runs).

| | The nine | The three | All 12 |
|---|---|---|---|
| B2 | 104 of 104 | 38 of 38 | 142 of 142, 0 unknown |
| B3 agreement | 100 of 103 = 97.1% | 38 of 38 | 138 of 141 = 97.9% |
| B3 lab only | 93 of 96 = 96.9% | 35 of 35 | 128 of 131 = 97.7% |
| Half-day cases | 6 of 6 | 8 of 8 | 14 of 14 |
| A11's missed days | 7 of 8 | none | 7 of 8 |
| B4 | identical | identical | 12 of 12 |
| B7 | 61 of 61 | 7 of 7 | 68 of 68, cause 67 |

**B3 and B7 still fail**, only because of CLSK. The 12-02 pack was not repaired, so there is no replay in which CLSK is found. The three wrong INPUT MISSING seats are all that is left of the disagreement.
In the repaired 12-24 runs some exits still come after 13:00, so use them for reasons only.

## B3 in detail

**A11's eight missed days** (name, bar, cause)

| Account-day | Seat | A11 | Prototype | Named |
|---|---|---|---|---|
| testingf 12-03 | NM-AMS-N1-quiet-morning-short | CLSK 10:00, before first poll | LFST and PDBC, before first poll | **no** |
| explore1 12-04 | ULT-09-failed-vwap-reclaim-short | IREX 13:30, thin minute | same | yes |
| explore1 12-04 | BEG-GNG-gap-and-go-long (coded) | ATRC 10:31, no poll | same | yes |
| testinge 12-09 | LIQ-pdl-sweep-open15-vwap-long | AMP 14:45, thin minute | same | yes |
| testing 12-10 | GEN-261020-08 | LIND 10:15, thin minute | same | yes |
| testing2 12-11 | ST7-rsi50dn-long-pm-t1s1-FD | HNGE 14:45, thin minute | same | yes |
| testingd 12-18 | GEN-261028-03 | BRVE 13:05, thin minute | same | yes |
| testingd 12-18 | GEN-261029-10 | BURL 10:00, thin minute | same | yes |

**Confusion table, seats silent in both, all 12 account-days (first score; in brackets the repaired rig where it differs)**

| A11 class | 2 WINDOW NEVER OPEN | 5 LOST TRIGGER | 8 NOT WATCHED | 9 INPUT MISSING | 11 LOOKED |
|---|---|---|---|---|---|
| 0 window never open (14) | 0 (14) | 0 | **14** (0) | 0 | 0 |
| 1 missed (8) | 0 | 8 | 0 | 0 | 0 |
| 2 gate off (69) | 0 | 0 | 0 | **2** | 67 |
| 3 never together (7) | 0 | 0 | 0 | 0 | 7 |
| 4 pattern absent (34) | 0 | 0 | 0 | **1** | 33 |
| 5 not tested (1, not scored) | 0 | 0 | 0 | 0 | 1 |
| Index dip not deep enough (9) | 0 | 0 | 0 | 0 | 9 |

- In the "missed" row all 8 seats read LOST TRIGGER, which the 95% counts as agreement. The CLSK seat is right only by class, on wrong names.
- Not scored: livelab 12-24 GEN-261221-08 (A11 "not tested"). The prototype says LOOKED.
- Silent only Live: none. Silent only in the replay: ETFDISP on testing 12-08 and 12-10 (fault 4). After the repair: none.
- 16 of the LOOKED seats were watched under 90% (12 in the nine, 4 in the three) and carry the "partly watched" flag.
- The split of LOOKED into gate off / absent / never together was not run and earns nothing (amendment 17).

## B4

- Compared line by line: signals, trades, what-if, every broker and quote call in order, moments, last entries, latches, risk state, looked-at buckets, every generated signal. 0 differences on 12 of 12.
- The closing sweep left the runner's state unchanged on all 12.
- Double unpatched baseline (from the rig): explore1 12-04 and testing 12-10 with 0 differences; livelab 12-24 differs only in flatten order ids stamped with the computer's clock, which the compare masks.
- The compare does catch changes: the two unpatched versions of testing 12-08 (before and after the fault 4 repair) are reported as different.
- The clock is simulated. This proves the same logic, **not** "no effect Live" (amendment 4).

## B7

- Unit: setup + name + deciding bar. Only two days have 10 or more true rows (testingf 12-03: 15 of 15, explore1 12-14: 10 of 10). Silent seats only: 9 of 9.
- Without the two days with cut warm-up bars: 44 of 44, but that is under the 50 needed.
- "Born later" rows: 0, so counting them as claims changes nothing. None of the 9 late-but-journaled coded triggers was claimed.
- **100% looks too good, so I tested it a third way.** The unpatched runs log every old-bar signal a setup returned: 64 rows. All 64 are in the claims. The other 4 claims are 3 coded triggers and one bar at the end of its window (DIHP 10:30 on testing 12-08), which cannot come back as an old signal.
- Truth and prototype share MCF's setup code and one reading of "decided". This says nothing about whether a mask is right.
- 58 of 68 causes are thin minutes, so the cause score is weak evidence. Entries off, late bar and born later have no true case here.

## Is "LOOKED" earned?

`coverage_check.py` recounts name x bucket from poll times, late lists and bars alone. The looked-at count is the same on 133 of 134 silent lab seats; the other (C5-NMW-S-short, livelab 12-24) differs by 2 of 93,057.
Seats with rows differ by up to 1%; the likely reason is that Live's rule stops asking about a name it could not borrow, which my recount leaves out.

## What this does not show

- **Live's bar holes (amendment 3).** On explore1 12-14, 451,743 of 1,257,112 name-polls (35.9%, 3,251 names) had fewer bars Live than in the replay. On the other 11 days: 0. So 12-14 says nothing about that fault.
- Hits born later from a revised bar, failed batches, restarts, entries switched off: not in these runs.
- The nine were mostly picked for having a miss. No rate here is typical.

## For the other bars

- **B5 size:** on explore1 12-04 the restart notes are 49.9 kB and the closing file 1.4 kB, together 51.3 kB, over the 50 kB limit. That is the largest of the 12.
- Sweep time here (one process, shared machine): 28 to 71 s. I lifted the 240 s limit so it could not decide a reason; it was never reached.

## Files
`results.json` (first score), `results_half_day_repaired.json`, `results_rig_repaired.json` (second result), `seats*.csv.gz` (one row per seat), `claims*.csv`, `files/` (the prototype's closing files), `check_clsk`, `coverage_check`, `miss_check`, `gencheck.py`, `run_day.py`, `score.py`, `score2.py`.
Configurations: 1 prototype, 1 scoring rule set, 3 rig states (as built; 12-24 close repaired; both faults repaired). 20 runs.
