Educational only — not financial advice.

# WK-09 item 3 — class list freeze (FROZEN 2027-01-02, before the Mon 01-04 open)

Research only. Nothing live: no seat order, rank, config or code reads this list. Configurations tried: **1**.

## What is frozen

- **Class of a setup** = family × side × gate × window, computed by `classes.py` (mechanical, from the setup id and its
  config block; definitions in the file's header).
- **Board** (`out/class_board.csv`): Live, every account except the Graveyard, sessions 2026-12-02..2026-12-31 (21
  sessions, 8,040 lots, one rulebook: ARENA / U2; HALT-SCALE from 12-03, ROT-B8 / seat fills from 12-28), LR8 R after
  costs. 63 classes; **25 ranked** (≥ 40 lots and ≥ 8 traded days; bar set from the counts before any R was read);
  rank = avg R w/o best day.
- **Top third** = the first 9 ranked classes, `out/TOP_THIRD_CLASSES.txt`; the other 16 ranked classes =
  `out/REST_CLASSES.txt`. 38 small classes (511 lots) are unranked and belong to neither group.
- Hashes in `CLASS_FREEZE.sha256` (top-third list, rest list, `classes.py`, board).

| # | class | lots | setups | days | avg R | w/o best day | w/o top 2 | day t |
|---|---|---|---|---|---|---|---|---|
| 1 | GEN short mkt AM | 680 | 23 | 21 | +0.185 | +0.085 | +0.024 | 0.44 |
| 2 | NS4 short none FULL | 49 | 2 | 8 | +0.250 | +0.037 | −0.083 | 0.60 |
| 3 | RW6 short none FULL | 146 | 2 | 14 | +0.107 | +0.030 | −0.006 | −0.74 |
| 4 | GEN long mkt PM | 670 | 23 | 19 | +0.031 | −0.008 | −0.022 | 1.37 |
| 5 | NM short mkt AM | 40 | 6 | 11 | +0.066 | −0.024 | −0.094 | 0.22 |
| 6 | RW5 short mkt FULL | 114 | 1 | 17 | +0.024 | −0.057 | −0.141 | 0.55 |
| 7 | GEN short mkt MID | 246 | 11 | 20 | +0.029 | −0.061 | −0.131 | −0.42 |
| 8 | NM short mkt FULL | 65 | 1 | 13 | +0.001 | −0.092 | −0.146 | 0.60 |
| 9 | L3 short none FULL | 401 | 8 | 18 | −0.058 | −0.106 | −0.149 | −1.52 |

In sample (not evidence, the list was picked on these lots): top third 2,411 lots, avg +0.068R, w/o best day +0.032,
w/o top 2 +0.003, day t 1.40, best day (12-10) 55% of its R; rest 5,118 lots, avg −0.091R, w/o best day −0.108,
day t −2.46. Honest read: only 3 of the 9 "top" classes are above zero without their best day, none has a day t
above 1.4, and 7 of 9 are short classes in a month when shorts did better. The list may be mostly a side / month
effect; that is what the forward score is for.

## The one forward score (fixed now)

- **When:** once, at the first nightly run with ≥ 40 complete sessions from 2027-01-04 (half days count as sessions).
- **Data:** Live, every account except the Graveyard, LR8 R after costs, same loader (`load.py`).
- **Groups:** a lot belongs to TOP if its setup's class (same `classes.py`, config of the code branch on the score
  day, side = majority side of its forward lots) is in `TOP_THIRD_CLASSES.txt`; to REST if it is in
  `REST_CLASSES.txt`; lots of any other class (unranked or new) are reported separately and count in neither.
- **PASS = both:** (1) avg R w/o best day of TOP minus avg R w/o best day of REST ≥ **+0.05R** (each group without
  its own best session by total R); (2) day-clustered t ≥ **2.0** of the per-session difference (mean R of TOP lots −
  mean R of REST lots, sessions where both traded; `mcf.analytics.robust.day_t`).
- Also reported, not part of the pass: each of the 9 classes on its own (how many of 9 beat the REST average),
  w/o top 2 days, the result with GEN classes left out, with shorts and longs scored separately (side check), and the
  TOP − REST gap under each rule change inside the window (research/ledger.jsonl).
- **Until then:** no use in seat order, TOP30, admissions or rotation (the cuts were chosen in sample; any class-based
  seat order is OWNER: PROT-21 / PROT-23 / PROT-28, rule 26). A fail closes the idea; it is not re-cut on the same
  forward data.
