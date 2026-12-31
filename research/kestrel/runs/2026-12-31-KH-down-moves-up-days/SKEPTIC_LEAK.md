Educational only — not financial advice

# KH-06 SKEPTIC (leak) — look-ahead, survivorship and data

Run 2026-12-31-02 KH, lane H, area KH-06. Written 2026-12-31 about 03:40-04:30 ET (market closed).
Source of every number: **bar study** on 2-year history bars (to 2026-10-05) and Live session bars (from
2026-10-06). Trade rows: engine "KH-04 bar-return event study with costs". Not Live trades, not a 2-year backtest.
No setup or rule change applies to a bar study; the only seam in the window is the bar tier at 2026-10-06.
Alpaca requests 0, MarcoFlow 0. Public release packs: 26 downloaded, reduced and deleted. Locked block
2024-11-01..2025-02-28 not read (asserted in each script). Nothing committed or pushed.

The holdout was already scored, so **everything I fitted or split here is post-hoc**: about 69 readings
(24 in step 2, about 29 in step 3, 16 in step 4), none a finalist, none a new verdict.

## 1. Bottom line

**The three FAIL verdicts stand.** I reproduced A1, A6 and C1 to the last digit with my own refit, and no data
attack moves them. I found no look-ahead in the price features, the lists, the trade form or the SPY states.

Four things do change how the run should be read:

1. **The earnings calendar is not decision-time clean.** It keeps one headline per 45-day cluster and picks the
   session with the biggest full-day volume, which is known only at 16:00. The effect on the numbers is small
   (precision 22.8% becomes 20.0-22.4%), but the calendar must not be used as a feature as it is.
2. **A6 (% label, +2.87) is mostly leveraged products that the class file does not know.** On common stocks it is
   +1.60 and does not clear the bar on the day-clustered t.
3. **The "less fall left on up days" timing row has no decision-time version.** With the 09:50 state in place of
   the close-of-day label the difference is +4.1 points (t 0.71), not −20.6.
4. **The "lean toward a bounce" after bad earnings is only in the back-filled sessions.** On the 26
   live-ingested sessions B1 is −2.6 (t −0.64).

## 2. Verdict per claim and corrected headline numbers

Cells: value; w/o best; w/o top 2; best-day share; day t / carry t. "w/o best" drops the highest session.
Best-day share is n/a on negative totals.

| claim (HOLDOUT.md) | reported | mine | verdict |
|---|---|---|---|
| A1 side-aware minus side-free, recall@50 | −0.79 | **−0.794** (n 164,756, 141 sessions; −0.886; −0.978; n/a; t −1.52 / −1.40). Range under 7 data filters −0.54 to −1.10 | **stands** (FAIL) |
| A6 % label | +2.87 (t 5.08 / 4.38) | reproduced +2.865. **Common stocks only: +1.60** (n 122,036, 141 sessions; +1.43; +1.28; 11%; t 2.35 / 2.66; 2-year bars +1.74, Live bars +1.37) | **weakened**: a leveraged-product effect, not a tier break |
| B1 bad-earnings mark, down minus up | −4.67 (t −1.80 / −2.19) | calendar mark reproduced. **Decision-time mark: −3.77** (921 marks, 76 sessions; −4.27; −4.77; n/a; t −1.64 / −2.18; dropping the most negative session −3.02) | **stands** (FAIL); "bounce" reading weakened |
| F1 own earnings: 22.8% of marked names in the down 25 | 22.8% | calendar 22.81% (n 1,714, 120 sessions). **Decision-time: 20.0%** (any results headline, n 1,932, 137 sessions) or **22.4%** (first in 45 days, n 1,632, 128 sessions). Base 2.14%. Up 25: 20.1% / 22.5% | **stands, slightly weakened** |
| F3 live-ingested headline marks movers | +11.07 vs controls | stamps hold (section 4). Precision 3.37% down / 3.32% up vs base 2.12% (n 13,570, 44 sessions) | **stands** (as "who", not "which way") |
| C1 short the shortable top 50, LR8-strict | −0.109R | **−0.109R** (5,585 trades, 141 sessions; −0.119; −0.127; n/a; t −2.83 / −2.94). Range under data filters −0.105 to −0.115 | **stands** (FAIL) |
| Timing: fewer down-movers with 1 ATR left on up days | −20.6 points (t −3.30) | ex-post reproduced. **By the 09:50 state S950: +4.1 (t 0.71)** HOLDOUT, −7.0 (t −1.36) DEV-score | **weakened**: description only, largely by construction |
| BUILD: "the 2-year tier is survivor-biased" | stated | 2,496 of 8,224 pack names vanish before the last 20 packs, 150-600 a quarter | **weakened**: dead names are in the packs |
| Features, lists, trade form, SPY states free of look-ahead | BUILD checks | 5 sessions rebuilt from raw packs, all equal; 421 day labels equal | **stands** |

## 3. Attack 1 — independent rebuild from raw bars

`code/skeptic_leak_01_rawrebuild.py`, output `skeptic_leak/01_rawrebuild.json`. My own long-format pandas code,
nothing imported from the builders. Every decision-time fact is computed after deleting all bars that start at or
after the decision.

Sessions: 2026-02-11 (DEV), 2026-08-12 (2-year bars), 2026-10-06 (first Live session), 2026-11-30 (after the
half day), 2026-12-16 (after a short pack). 1,123-1,255 eligible names each.

| item | result on all 5 sessions |
|---|---|
| prior close, 09:30 open, 20-minute high / low / volume, 09:49 close, VWAP leg | largest relative difference 0 (VWAP 5e-16) |
| 10:29 close, 60-minute high / low / volume | 0 |
| gap_s, mo_s, vw_s, lo_d, pd_ret | largest absolute difference 3e-14 |
| best down / up move from 09:50, decision minute | 0 differences |
| top-25 lists: down 09:50, up 09:50, down 10:30 | **0 names differ** |
| label after deleting every bar before 09:45 | 0 rows change |
| short trade, 09:51 and 10:31 entries (184-202 names a session): entry price, gross R, validity | 0 differences |
| SPY 09:50 / 10:30 returns and S950 label | equal |
| ATR14 on 2026-10-06 from my own 15 daily bars (1,115 names without a history gap) | 2e-15 |

Step 4 recomputes S950, S1030 and the ex-post day type for all 421 scored sessions: 0 mismatches. 32 sessions
sit within 1 basis point of the S950 threshold, so that split is fragile at the edge.

## 4. Attack 2 — were the catalyst facts knowable at 09:50?

`code/skeptic_leak_03_catalyst.py`, output `skeptic_leak/03_catalyst.json`.

**The leak.** `research/earnings_cal_1222/build_calendar.py` `pick()` chooses, among the results headlines of one
45-day cluster, the session whose full-day volume ratio is largest. 1,033 of 7,750 events had more than one
candidate; 254 of the 1,714 F1 rows come from such events. The clustering also looks forward: a later headline
can remove an earlier one.

**What it removed.** I rebuilt the mark from the raw headlines with the calendar's own regexes and name match,
without the volume pick. 297 name-sessions carry a results headline in the window that the calendar dropped.
Only 3.7% of them are in the down 25 (base 2.14%), and their median full-day volume is 1.18x normal against
2.39x for the calendar's rows. The calendar dropped the duds using the day's volume.

| mark at 09:50 (HOLDOUT) | n | sessions | in down 25 | in up 25 | excess over base, per session (w/o best; w/o top 2; share; t day / carry) |
|---|---|---|---|---|---|
| calendar F1 | 1,714 | 120 | 22.81% | 22.75% | +25.3 (24.7; 24.0; 3%; 10.45 / 11.31) |
| calendar, single-candidate events | 1,460 | 111 | 23.22% | 24.11% | +25.4 (24.8; 24.1; 4%; 9.87 / 9.14) |
| calendar, multi-candidate events | 254 | 83 | 20.47% | 14.96% | +19.9 (19.0; 18.0; 6%; 5.76 / 5.33) |
| **decision-time: any results headline** | 1,932 | 137 | **20.03%** | 20.13% | +18.6 (18.0; 17.4; 4%; 9.50 / 9.92) |
| **decision-time: first in 45 days** | 1,632 | 128 | **22.37%** | 22.49% | +22.9 (22.3; 21.7; 3%; 9.62 / 9.44) |
| dropped by the calendar | 297 | 94 | 3.70% | 3.70% | +2.4 (1.3; 0.3; 44%; 1.37 / 1.24) |

Per-session averages weight thin sessions more, so they sit above the pooled percentages.

**B1 with decision-time marks** (sessions with at least 3 marks; down minus up, per marked name):

| mark | marks | sessions | mean | w/o best | w/o top 2 | w/o most negative | t day / carry | in down 25 / up 25 |
|---|---|---|---|---|---|---|---|---|
| calendar (reported) | 836 | 66 | −4.67 | −5.26 | −5.86 | −3.82 | −1.80 / −2.19 | 18.3% / 20.0% |
| any results headline and under prior close | 921 | 76 | **−3.77** | −4.27 | −4.77 | −3.02 | −1.64 / −2.18 | 16.4% / 18.5% |
| first in 45 days and under prior close | 791 | 64 | −4.24 | −4.84 | −5.46 | −3.12 | −1.49 / −1.89 | 18.2% / 20.2% |
| calendar, back-filled sessions (before 2026-10-19) | 469 | 40 | −6.00 | −7.01 | −8.07 | −4.87 | −1.77 / −2.22 | 17.3% / 21.5% |
| calendar, live-ingested sessions | 367 | 26 | −2.62 | −4.06 | −5.42 | −0.33 | −0.64 / −0.75 | 19.6% / 18.0% |

My pooled levels for the calendar mark (18.3% / 20.0%) differ slightly from HOLDOUT.md's 17.8% / 20.5%, which
are taken inside the 66 scored sessions; the gated value −4.67 is identical.

B1 is a FAIL on every version. The reversal lean sits in the back-filled era and is absent where stamps were
seen live.

**Stamps.**
- News items: 132,519. Back-fill era ids form one narrow wedge (122,197,089-122,438,048), as KH-02 found.
- Live era: 4 of 34,305 items (0.012%) are stamped more than 30 minutes before an earlier id.
- No item has an edit stamp different from its creation stamp.
- 12,663 of 42,750 F3 rows have their latest stamp in the 09:30 batch; only 1 row is stamped after 09:35. KH-02
  measured availability 19-73 seconds after the stamp, so the 09:50 decision is safe.
- On live-ingested sessions the mark is not carried by the 09:30 batch: precision 3.44% with earlier stamps only
  (n 9,692) against 3.20% for marks that need that batch (n 3,878).
- All 184 INTRADAY F1 rows are stamped 09:30-09:49 on the session day.

## 5. Attack 3 — data filters on A1 and C1

`code/skeptic_leak_02_rescore.py`, output `skeptic_leak/02_rescore.json`. Rankers refitted by me on the 280 DEV
sessions (296,363 rows), logistic C = 1.

| HOLDOUT variant (post-hoc) | A1 points (sessions; t day / carry; 2-year / Live) | C1 LR8-strict R (trades; t day / carry) |
|---|---|---|
| as scored | −0.794 (141; −1.52 / −1.40; −0.59 / −1.13) | −0.109 (5,585; −2.83 / −2.94) |
| no history-gap rows | −0.756 (141; −1.41 / −1.32) | −0.110 (5,582; −2.86 / −2.99) |
| no session after an excluded pack | −0.870 (138; −1.66 / −1.54) | −0.105 (5,467; −2.66 / −2.81) |
| no first 15 Live sessions (ATR spans the seam) | −1.048 (126; −1.87 / −1.77) | −0.115 (4,951; −2.86 / −3.26) |
| all three filters | −1.098 (123; −1.91 / −1.84) | −0.109 (4,831; −2.67 / −3.10) |
| class-known rows only | −0.544 (141; −0.91 / −0.86) | — |
| names still in the last 20 packs only | −0.628 (141; −1.19 / −1.10) | — |
| every top-50 name short, ignoring class and borrow | — | −0.116 (6,460; −2.93 / −3.07) |

Other C1 rows: before costs +0.013R (best-day share 74%); at the quote −0.240R. The 606 top-50 rows without a
class row (8.6% of the list, not tradable in C1) would have lost −0.207R LR8-strict (132 sessions, t −2.52 /
−2.64). The December borrow and class snapshot did not hide a profit.

**Data defects found, none of which moves a verdict.**
- **Stale prior close after an excluded pack.** On 2026-11-30, 2026-12-03 and 2026-12-16 (and 3 DEV sessions)
  the "prior close" is two sessions old: on 2026-12-16 it differs from the real prior close for 1,155 of 1,159
  names. This touches gap_s, rs_spy, ssr_f and the bad-earnings side on 3,604 HOLDOUT rows (2.2%).
  `prev_is_lag1` is true on those rows, so the flag does not show it. One of these sessions is the most negative
  B1 session.
- **Tier seam.** 21 pack names open 10% or more away from the 2-year tier's last close on 2026-10-06; the break
  rule holds out only the 4 at 50% or more. Of the other 17, one (OPCH, 13 rows) is eligible in the next 15
  sessions and none is on a list. Median absolute gap that day 0.5%, 99th percentile 5.2%.
- **Seam universe.** 47 pack names end exactly on 2026-10-05 and 54 start exactly on 2026-10-06 (about 1%).

## 6. Attack 4 — A6 and the class file

A6's gain is +4.41 on 2-year bars and +0.30 on Live bars. By month it is +6.1, +5.8, +5.0 (June-August), +1.9
(September, still 2-year bars), −0.9, +1.3, 0.0 (October-December). DEV-score months range from −0.6 to +4.9.
The fall starts a month before the seam, so it is not a tier break.

Names without a class row are 11.1% of 2-year-tier rows but 29.7% of its % list (Live: 10.7% and 15.8%). They
are mostly single-stock leveraged and volatility products (LITX, NBIL, UVIX, MVLL, MSTZ, RKLX, SMCX, PLTU,
TSDD, SVIX): 863 list rows, median absolute beta 4.0 against 0.95 for all rows, 83% with absolute beta of 2 or
more. The `lev_inv` flag does not see them because it needs a class row.

| A6 variant (HOLDOUT, post-hoc) | value | w/o best | w/o top 2 | share | t day / carry | 2-year / Live |
|---|---|---|---|---|---|---|
| as scored | +2.865 | +2.714 | +2.590 | 6% | 5.08 / 4.37 | +4.41 / +0.30 |
| no flagged leveraged / inverse rows | +2.843 | +2.625 | +2.433 | 8% | 4.29 / 3.57 | +3.48 / +1.79 |
| class-known rows only | +1.838 | +1.672 | +1.524 | 10% | 3.00 / 3.17 | +2.24 / +1.16 |
| **common stocks only** | **+1.599** | +1.432 | +1.283 | 11% | 2.35 / 2.66 | +1.74 / +1.37 |

So the side-aware facts mostly add "this is a leveraged product and the index is moving" (the `tide` and beta
terms). On common stocks the gain is +1.6 points on both tiers and misses the 2.54 bar on the day t.

The same gap understates every row that relies on `lev_inv`: DA6 (no tide, no leveraged funds), fact F13 and
the "no leveraged funds" readings. Fact F12 (not common) and the `common` filter of A5 and lane C are correct.

## 7. Attack 5 — the up-day label and the timing row

`code/skeptic_leak_04_daytype_timing.py`, output `skeptic_leak/04_daytype_timing.json`.

The gated cells use only S950 / S1030 (verified). The timing row uses the ex-post type, as HOLDOUT.md says. Two
problems with reading it as a finding:

1. **By construction.** The ex-post type is SPY from 09:50 to the close, the same window the fall is measured
   in. On ex-post up days the 25 biggest down-moves are simply smaller: 56% of them reach 1 ATR in total against
   70% on down days (DEV-score 71% against 91%).
2. **No decision-time version.**

| share of the down 25 with at least 1 ATR left at 09:51 | up | down | diff | t |
|---|---|---|---|---|
| HOLDOUT, ex-post day type (32 / 39 sessions) | 37.8% | 58.4% | −20.6 | −3.30 |
| HOLDOUT, **S950 state at 09:50** (47 / 44 sessions) | 48.9% | 44.7% | **+4.1** | 0.71 |
| DEV-score, ex-post day type (54 / 35) | 49.1% | 72.7% | −23.6 | −4.36 |
| DEV-score, **S950 state** (52 / 54) | 52.7% | 59.7% | −7.0 | −1.36 |

Measured against each name's own move, the gap is smaller: 79% of the move is still ahead on ex-post up days
against 90% on down days (t −3.64); by S950 it is 86% against 85%.

## 8. Attack 6 — survivorship, locked block, process

- **Dead names are in the packs.** 8,224 names appear in a good pack; 2,496 are last seen before the final 20
  packs, spread over every quarter (334, 155, 236, 300, 342, 596, 519 from 2025 Q2). Eligible rows of names
  that later vanish: 2.2% of DEV rows, 2.4% of DEV down-list rows, 3.7% of DEV up-list rows; HOLDOUT 2-year tier
  1.4% / 1.5% / 1.6%. Down-movers are not over-represented among them.
- **Class and borrow snapshot (December 2026)** is a real look-ahead in lane C's filter. Its effect is shown in
  section 5: none.
- **Locked block.** Scratch files run 2025-03-03..2026-12-23; news and calendar start 2026-04-29; the sector
  map's window is 2023-10-02..2024-09-30 by its own notes. Nothing dated inside the block.
- **Order of work.** Commits: pre-registration 07:49 UTC, build 08:21, freeze 08:32, holdout 08:37. My refit
  from DEV rows alone reproduces the holdout numbers exactly, so the frozen weights carry no holdout information.
- **Holdout reuse.** This window (2026-06-01..2026-12-23) was also the holdout of KH-04 and KH-05, and the nine
  side-free facts come from KH-04. "Scored once" is true for this run only. It does not matter for a FAIL; it is
  one more reason to treat A6 as a lead at most.

## 9. For NOTES.md

- Three FAILs stand; headline numbers unchanged (A1 −0.79, B1 −4.67 or −3.77 with a clean mark, C1 −0.109R).
- Report A6 as +1.6 points on common stocks (t 2.35 / 2.66), not +2.87.
- Report own-earnings precision as 20-22%, and say the calendar picks the event day with that day's volume.
- Report the timing row as ex-post description with no 09:50 counterpart.
- Data tools worth fixing before the next lane-H run: the calendar's volume pick, a class row for leveraged
  single-stock products, and the prior close after an excluded pack.
- Rule 26: nothing here proposes a day-type switch, a gate, a hedge or a sizing tilt.

## 10. Files

- `code/skeptic_leak_01_rawrebuild.py`, `code/skeptic_leak_02_rescore.py`, `code/skeptic_leak_03_catalyst.py`,
  `code/skeptic_leak_04_daytype_timing.py`
- `skeptic_leak/01_rawrebuild.json`, `02_rescore.json`, `03_catalyst.json`, `04_daytype_timing.json`
