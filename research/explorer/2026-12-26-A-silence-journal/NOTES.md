Educational only — not financial advice

# A12: one true reason for every silent seat (Explorer-A, 2026-12-26)

**Verdict: FAIL. Don't build this version.** The prototype works and changed no trade in replay, but it missed 5 of its 7 pre-registered bars, and
a far simpler version did better on the same days: about one log line plus a half-day rule got 140 of 141 silent seats right. The prototype got 124.

A "silent seat" is a setup that held a seat all day and left no row in the journal. All results are **Session replay** of recorded days through the real
runner, checked against an **offline recompute** and the **Live** journal. No R was scored and no setup judged. Nothing was merged.

## 1. The bars (12 account-days)

| Bar | Needed | Result | |
|---|---|---|---|
| B1 Blind second reader finds no missing drop place | 0 | 3 (three calls that can end the whole job) | **missed** |
| B2 One reason per silent seat | 100%, none unknown | 144 of 144, none unknown, but 3 reasons were wrong | **missed** (my ruling) |
| B3 Agrees with A11 | >= 95%, all 8 missed days, all 14 half-day seats | 124 of 141 (87.9%); 7 of 8; 0 of 14 | **missed** |
| B4 Same signals, trades and order with and without it | 0 differences | 0 on 12 of 12 days | held |
| B5 Cost | see section 4 | poll time and data requests fine; file and memory too big | **missed** |
| B6 14 faults put in on purpose | all named | 14 of 14; a checker also named all 17 unlabelled files | held |
| B7 Finds lost triggers | >= 90%, false <= 5%, all 8 of A11's days | 68 of 68, 0 false, but 7 of 8 days | **missed** |

- PROMISING allowed one miss. PASS was already ruled out: exact replays take over 2 hours per account-day, so I used a faster mode (AMENDMENTS 24-25).
- **Not all misses are the design's fault.** The 14 half-day seats failed because the replay closes at 16:00 on 12-24. The eighth missed day (CLSK, 12-03) failed because the
  12-02 bar file stops at 12:02. With the replay repaired, B3 agreement is 138 of 141 (97.9%). That is a second result and doesn't change the verdict.
- The three wrong reasons are the design's own bug: it called an input missing when the setup fills that column in itself.
- Seven days were picked because something went wrong on them. **None of these rates is typical.**

## 2. The simpler version wins (found afterwards, so an idea, not a result)

| Way to give a reason | Right, of 141 | Lost triggers found, of 68 |
|---|---|---|
| Always say "no trigger" | 119 (84%) | 0 |
| The same, plus the half-day calendar | 133 (94%) | 0 |
| **One log line where the runner drops an old signal, plus the calendar** | **140 (99%)** | **64, none false** |
| Nightly offline recompute, plus the calendar | 141 (100%) | it is the yardstick |
| Prototype, 1,033 new lines (replay repaired) | 138 (98%) | 68 |

- Why one line is enough: most setups recompute their whole day at every look. A trigger that no poll caught comes back later as an old signal, and
  the runner throws it away without a word (`runner.py:1405`).
- It misses triggers on the last bar of a setup's window and some hand-coded setups. It can't name crashes, setups that didn't load or lost rows. No such
  fault hit a silent seat on these days; the prototype named them only when we caused them.
- The simple options were scored on the same days that suggested them. They need fresh sessions (new topic A55).

## 3. Weak spots found in today's live code (not in the prototype)
Read in the code; the first three were also reproduced with the real runner. **How often they happen Live was not measured.**
1. **A restart can forget a setup's -2R daily stop.** If the stop fired on open losses and no later signal was refused before the hand-over, nothing on
   file says so. In the replay of 12-07, ST7Q bought VKTX at 13:55 after a restart; without the restart that entry was blocked.
2. **An order can be live without a journal row.** After sending the order, the runner asks the broker for positions before it writes the row (`runner.py:1887`).
   If that call fails, the job ends. The next job restores the order, not the signal row.
3. **One error in one setup ends the job for the whole account.** The same goes for some failed broker calls.
4. **All ten accounts share one morning stock-data file per day.** The first job to save it wins (`trade.yml:142`). No harm seen on the 6 days checked.
5. **A setup that fails to load shows only in the job log;** a misspelled class shows nowhere.
6. **One lost first trigger silences that stock for the day** in 204 of 229 standard ("lab") seats. A53 already covers this.

The merged list of silent drop places is in `b1/merged.csv`. Late or never-started jobs were missing from both readers' lists.

## 4. Cost of the prototype
- Per poll: median 0.3 ms, 95th percentile 41 and 48 ms, against a limit of 140 ms. No extra data requests.
- Largest file: 61.7 kB per account-day (limit 50). End-of-day memory: +300 to +1,780 MB with helpers, about +100 MB without (limit 100).
- Two patched runs took 7-10% longer than two unpatched ones. The added code explains almost none of it; probably machine noise, not proven.

## 5. Where the prototype can mislead
- If the first job's notes are lost, the second job gives false reasons: 11 of 14 silent seats, with no warning.
- If one of its end-of-day helpers dies, it can wait forever. The time limit didn't stop it.
- If polls stop but the job closes normally, a seat can still read "looked, no trigger" at 92-98% watched.

## Limits
- The same setup code sits behind the prototype, the replay and the yardstick. Nothing here shows that a setup does what its description says (A52).
- The replay clock is simulated: "changes no trade" means the same logic, not proof of no Live effect. Live's bar gaps (12-14) are not in the replay.
- 58 of the 68 lost triggers have one cause, a thin minute. Testing H was left out (the replay loads its wrong settings, see A2); the Graveyard was not run.
- 12-02 and 12-15 bar files are still cut short. They damaged the warm-up of 12-03 and 12-16 here.
- ARENA rules from 12-02 and HALT-SCALE-1202 from 12-03 apply to all days used.

## Method and honesty log
- PREREG.md was pushed first (8a260891), then the amendments and both blind lists (4d0161c3), before the prototype existed. The prototype was frozen by hash before the test days; that hash is only pushed with these results.
- 12 agents: 2 blind readers, critic, rig, yardstick, list comparison, designer, scorer, fault test, cost test, verifier, skeptic. The verifier reproduced every score with its own code.
- **Rulings by the lead after the scores:** B2 counts as missed, because a wrong reason needs correcting by hand. Fault 8 counts as right: the frozen table asks only for reason and cause, and
  the verifier agreed. Neither changes the verdict.
- The blind fault check was only partly blind: many files name their own fault in the first line.
- **Configurations: 52 as the agents counted them** (20 designer trials incl. 3 versions of the logic, 20 fault runs, 12 other) against 4 planned.
- Scratch data reached about 4 GB, inside the 5 GB limit, and was deleted at the end. Raw replay outputs went with it; per-seat results are kept.

## Files
PREREG.md, AMENDMENTS.md, catalogue/ and verify_catalogue/ (blind lists), b1/, prototype/ (SPEC.md, silence.patch), rig/ (faster replay), truth/, score/, faults/, cost/, verify_score/, skeptic/, PROPOSALS.md.

## Summary for the coordinating session (also here in case the message does not arrive)
- **A12 = FAIL.** The silence-journal prototype changed no trade in replay but missed 5 of 7 bars. Don't build it.
- **A simpler version did better:** one log line plus the half-day calendar named 140 of 141 silent seats right (prototype 124, or 138 with the replay repaired). Found afterwards; fresh test is A55.
- **PROPOSALS (nothing applied), most important first:** a restart can forget a setup's -2R daily stop (seen once in replay, count it Live: A56); an order can be live without a signal row (A57).
- **Topics:** A12 done, A55-A58 added.
- **Commits:** fb3ec3a0 (claim), 8a260891 (pre-registration), 4d0161c3 (amendments and blind lists), a7a4a899 (results).
