Educational only — not financial advice

# Truth list for B7: triggers the replay never decided (2026-12-26)

Source: **offline recompute** on the session packs. Not Session replay output, not Live. No R, no verdict on any setup.
Written without opening the prototype, a patched checkout, or anything they write.

## Read first: what went wrong
- **One of A11's 8 missed days on the test days is not in the list:** testingf 12-03, NM-AMS-N1-quiet-morning-short, CLSK 10:00.
- **Likely cause: two prior-day packs are cut short.** the last bar is 12:02 on 12-02 and 10:43 on 12-15. The replay's warm-up bars for **testingf 12-03** and
  **gen 12-16** then come from the morning, not from the prior close. A11 used refetched full packs. I did not refetch (no bulk network), so this is not proven by a repair run.
- The same damage shows against Live. 12-03: 163 of Live's 208 setup + name pairs come back, plus 14 Live never had. 12-16: 232 of 236, plus 16 (part of that can be breadth close to a limit).
- For B7 this is fair: the prototype replays the same damaged inputs. For agreement with A11 or Live on those two days it is not. Rows carry `warm_up_note`.
- **Causes are lopsided:** 58 of 68 rows are thin minutes. Always answering "thin minute" would score 85% on the cause bar. Entries off, late bar and born later have no case here.
- 68 rows is above the needed 50, but only two account-days have 10 or more (testingf 12-03: 15, explore1 12-14: 10), so the 80% per-day bar rests on those two.

## Counts

| Account-day | Lost | Thin minute | Before first poll | No poll | On silent seats |
|---|---|---|---|---|---|
| explore1 12-04 | 5 | 4 | 0 | 1 | 2 |
| testingf 12-03 (cut warm-up) | 15 | 8 | 7 | 0 | 2 |
| testinge 12-09 | 5 | 5 | 0 | 0 | 1 |
| testing 12-10 | 8 | 8 | 0 | 0 | 1 |
| testing2 12-11 | 4 | 4 | 0 | 0 | 1 |
| gen 12-16 (cut warm-up) | 9 | 9 | 0 | 0 | 0 |
| testingd 12-18 | 5 | 5 | 0 | 0 | 2 |
| livelab 12-24 | 0 | 0 | 0 | 0 | 0 |
| explore1 12-14 | 10 | 8 | 0 | 2 | 0 |
| **The nine** | **61** | **51** | **7** | **3** | **9** |
| testingf 12-23 | 5 | 5 | 0 | 0 | 0 |
| testinge 12-24 | 0 | 0 | 0 | 0 | 0 |
| testing 12-08 | 2 | 2 | 0 | 0 | 0 |
| **The three** | **7** | **7** | **0** | **0** | **0** |
| **All 12** | **68** | **58** | **7** | **3** | **9** |

65 rows are lab setups, 3 are coded (BEG-GNG-gap-and-go-long).

## Rules used
- **Lost** = the setup would have written a signal row at that bar (window, ADV, prefilter, universe, in-play, stop / target usable, refire chain) and no poll had that bar as the name's newest.
- **Refire as Live does it:** the chain is rebuilt from the day's bars, so a lost hit still silences the next bar. Such silenced hits are not lost; they sit in `raw_hits.csv.gz` (136 rows, any earlier hit, lost or not).
- **Evaluated** = a poll that was not stale, and whose cut (poll minute, or the late list) leaves the deciding bar as the name's newest bar.
- **Market columns:** each deciding poll's own breadth / SPY / QQQ values were compared with the full tables; they never changed a decision.
- **Cause, first true:** entries off; before first poll; missing/late bar (a poll came on that minute, the bar was hidden); thin minute (no trade in the bucket's last minute, no poll on the next bar's minute); no poll.
- **Bars that could only be decided at or after the flatten** are left out (15:55; 12:55 on 12-24).
- **Coded setups:** the class was called for every minute it could act, with ranks and peers, against the same calls at the real polls. Not "lab only".
- **9 coded triggers are not lost by this unit:** the poll came late, but a later poll writes a "missed: triggered at" row. They are in `raw_hits.csv.gz`.
- `silent_seat` = the seat has no other emitted signal in this recompute.

## Checks on myself
- **A11's 8 missed days: 7 found, same name, bar and cause.** 1 missing (above).
- **Live rows:** on the ten undamaged days I expect 705 setup + name pairs, Live has 703, both 701. All 4 only-mine and 2 only-Live cases are on 12-14 (Live's bar holes) and 12-08.
- **Silent seats:** the same seats as in Live's journal on all 12 account-days.
- **Unpatched Session replay, testinge 12-24:** 9 rows, the same 9. One small day only.
- **The class itself, called on bars cut at the deciding minute (peers too):** 65 of 65 lab rows confirmed. 1,252 sampled setup + name + bar cases, 0 wrong; most are quiet, few would fire.
- **Breadth:** equal to MCF's own table on every day.

## Limits
- Setup modules, feature maths and universe rules are MCF's own code, shared with the runner. This does not prove a mask is right.
- Live's bars missing in the middle (12-14 above all) are present in the pack, so that fault is not in this list.
- A skipped or submitted order is not simulated. Only one rule depends on it (no second entry at or before the last one), and it can't bite a later bar.

## Files
`truth.csv.gz` (the list), `raw_hits.csv.gz` (every undecided raw hit), `checks.json` (per day), `truth.py`, `finish.py`, `truth.sha256`.
Configurations tried: 1 rule set, no tuning. Code fixes on the first day's run only: lost digits in the breadth sums, and two speed fixes. explore1 12-04 ran just before the last speed fix (skip names that never pass the in-play rule) and was not rerun: no slot was free. A direct check shows that fix drops none of its rows.
