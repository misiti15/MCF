Educational only — not financial advice

# KH-20 Survivorship bend — ANALYST B: opening-range lift, gap lift, recall@50 of the 09:50 score

Run 2027-01-01-20 KH, lane H, area KH-20. Written 2027-01-02 (market closed). Independent analyst B; own code
(`code/analyst_b_lifts_recall.py`), the other analysts' files were not read.
**BAR STUDY** on **Live session bars** (L4, L5, L6, L8; 2026-10-06..2026-12-31) and **2-year history bars**
(Y3, Y4; 2025-04-07..2026-10-05). Not Live trades, not a 2-year backtest, not a Session replay. The two tiers
are never mixed in one number. No trade is formed, so no R is shown and no cost model applies. Facts are read
at 09:50 ET; movers are measured from 09:50 on. No bar was opened by this stage (builder's files only); no
Alpaca or MarcoFlow request.

**Configurations scored by this analyst: 6 pre-registered (L4, L5, L6, L8, Y3, Y4) + 12 POST-HOC cells asked
for by the task brief (the same 6 with the mover list held fixed, two denominators) + 1 POST-HOC look at the
dropped names' own counts + 1 basis check (recall level against KH-04). Total 20.** Nothing was re-thresholded
or re-windowed.

## 1. Failures and limits first

1. **The Live answer rests on one name on one morning.** S-LIST drops 5 entities / 56 eligible name-sessions
   (PREREG's FAIL line is 8 / 100). For recall@50 (L6) the two universes give a different number on **1 of 57
   sessions**: 2026-11-02, ROKU (gap 1.13 ATR, opening range 1.12 ATR, then fell 1.23 ATR after 09:50: a real
   mover that all three lists caught). Every other session is identical to the last digit. By the pre-registered
   bar this part of the run is **FAIL: too few dead names at 0-3 months to measure a bias in lifts or recall.**
2. **The classes below are "FIRM-NONE" by the letter of PREREG section 7, and that overstates what is known.**
   The ± 2 standard error band is built from sessions of which 58%-98% are exact zeros; it bounds what these 5
   names did, not what dead names in general do. The real sample size is 5 entities (2 of them = 42 of 56 rows).
3. **The one firm row (Y3, gap lift on 2-year history bars) is two thirds arithmetic.** A lift is recall times
   n_E / 50, so a universe with 0.61% more names has a 0.61% higher lift at the same recall. Of Y3's +0.039,
   +0.026 is that arithmetic and +0.013 is a real change in who gets caught (day t 1.65, not firm).
4. **PREREG expected the gap lift to be OVER-stated by survivors (buy-out mornings as false alarms). Not seen.**
   The sign is the other way on both tiers, and on Live session bars no dropped name was ever a false alarm of
   the size imagined: the 5 dropped names were on the gap top-50 twice in 56 name-sessions (1 hit, 1 miss).
5. The hole of the 2-year tier before 2026-10-06 is not measured here (names that died before the 2-year pull
   are in no pack). P-GONE only moves the pull date 6 weeks later; its 15 names were alive for the whole 2-year
   block, so Y3 / Y4 say nothing about a name's last weeks.
6. TRUE recall@50 on the daily basis is 1.6 points below KH-04's minute basis on the 53 shared Live sessions
   (section 6). Under the 3-point flag line, but not zero: a Live number here is not KH-04's Live number.
7. Holm over all 12 configurations needs analyst A's six p-values. My classes do not depend on them (section 3).

## 2. Headline numbers

d(s) = rate on the full universe − rate on the survivor-style universe, same session, everything rebuilt inside
each universe (catalogue, percentiles, score, top-50 lists). Positive d = **the survivor-style universe
UNDER-states the rate.** Lifts are plain multiples (lift@50 = recall of the fact's top 50 / (50 / n_E)); recall
is in %. "Day t" = `mcf.analytics.robust.day_t` on d(s).

| # | tier | survivor universe | rate | name-sessions full / survivor | sessions | full | survivor | mean d | relative bias | day t | raw p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| L4 | Live session bars | S-LIST | opening-range lift | 64,754 / 64,698 | 57 | 5.3307 | 5.3165 | **+0.0142** | **+0.27%** | 1.61 | 0.113 |
| L5 | Live session bars | S-LIST | gap lift | 64,754 / 64,698 | 57 | 3.6318 | 3.6193 | **+0.0126** | **+0.35%** | 1.44 | 0.157 |
| L6 | Live session bars | S-LIST | recall@50, % | 64,754 / 64,698 | 57 | 23.800 | 23.762 | **+0.037 pts** | **+0.16%** | 1.00 | 0.322 |
| L8 | Live session bars | S-REBUILD | recall@50, % | 64,754 / 64,402 | 57 | 23.800 | 23.836 | **−0.037 pts** | **−0.15%** | −0.57 | 0.574 |
| Y3 | 2-year history bars | P-GONE | gap lift | 405,452 / 402,971 | 373 | 4.2387 | 4.1995 | **+0.0392** | **+0.93%** | 5.01 | 8.4e-07 |
| Y4 | 2-year history bars | P-GONE | recall@50, % | 405,452 / 402,971 | 373 | 28.193 | 28.174 | **+0.018 pts** | **+0.06%** | 0.41 | 0.685 |

**Direction and size in one line.** Where anything shows at all, the survivor-style universe UNDER-states the
09:50 rates, by 0.2%-0.9% of the rate for the two lifts (mostly the n_E arithmetic) and by 0.04 points of recall
or less (not different from zero on either tier). Nothing is near the 10% "material" line; nothing is near 2%.

Robustness columns (PREREG section 6 and 7):

| # | w/o best day | w/o top 2 days | best-day share of sum d (day) | sessions d = 0 | d > 0 / d < 0 | t on 5-session blocks (blocks) | mean d ± 2 SE, as % of the survivor rate | dropped entities / name-sessions (sessions touched) |
|---|---|---|---|---|---|---|---|---|
| L4 | +0.0055 | +0.0050 | 62% (2026-11-02) | 57.9% | 24 / 0 | 1.35 (11) | −0.06% .. +0.60% | 5 / 56 (24) |
| L5 | +0.0038 | +0.0035 | 70% (2026-11-02) | 59.6% | 23 / 0 | 1.27 (11) | −0.14% .. +0.83% | 5 / 56 (24) |
| L6 | 0.0000 | 0.0000 | 100% (2026-11-02) | 98.2% | 1 / 0 | 1.00 (11) | −0.16% .. +0.47% | 5 / 56 (24) |
| L8 | +0.0008 | +0.0387 | 102% (2026-10-14) | 94.7% | 1 / 2 | −0.55 (11) | −0.70% .. +0.39% | 12 / 352 (57) |
| Y3 | +0.0366 | +0.0347 | 6.8% (2026-09-21) | 0.8% | 350 / 20 | 4.78 (74) | +0.56% .. +1.31% | 15 / 2,481 (373) |
| Y4 | +0.0102 | +0.0024 | 44% (2026-02-27) | 82.6% | 33 / 32 | 0.43 (74) | −0.25% .. +0.38% | 15 / 2,481 (373) |

"Best" = the largest d in the direction of the mean. L8's sign flips without its top 2 days: it is three
sessions of one hit each (2026-10-14 −2.13, 2026-11-02 +2.13, 2026-12-10 −2.08 points).

## 3. Pre-registered bar applied (PREREG section 7)

| # | Holm-adjusted p: lowest possible (my 6 only) .. highest possible (x 12) | sign holds w/o top 2 | sign holds with the largest dropped entity put back | put-back range of mean d (5 largest dropped entities, one at a time) | class |
|---|---|---|---|---|---|
| L4 | 0.56 .. 1.00 | yes | yes (ROKU back: +0.0034) | +0.0034 .. +0.0142 | **FIRM-NONE** (by the letter; see 1.2) |
| L5 | 0.63 .. 1.00 | yes | yes (ROKU back: +0.0024) | +0.0024 .. +0.0126 | **FIRM-NONE** (same caveat) |
| L6 | 0.96 .. 1.00 | no (0.000) | no (ROKU back: exactly 0) | 0.000 .. +0.037 | **FIRM-NONE** (same caveat; one event) |
| L8 | 1.00 .. 1.00 | no | yes (AGQ back: −0.037) | −0.037 .. +0.001 (GS back: +0.001; ET back: 0.000) | **FIRM-NONE** |
| Y3 | 5e-06 .. 1e-05 | yes | yes (KVUE back: +0.0394) | +0.0289 (ROKU back) .. +0.0394 | **FIRM-SMALL** (+0.93%; block t 4.78 >= 2) |
| Y4 | 1.00 .. 1.00 | yes | yes (KVUE back: +0.019) | −0.010 (ROKU back) .. +0.025 (QRVO back) | **FIRM-NONE** |

- Holm over all 12 cannot be finished here (analyst A holds six p-values). It does not matter for these rows:
  Y3 stays under 0.05 even multiplied by 12, and no other row has a raw p under 0.11.
- FIRM-NONE test: |relative bias| < 2% and mean d ± 2 SE inside ± 3% of the survivor rate. All five rows pass
  it with room. With the SE taken from 5-session blocks instead of days the bands widen by at most a quarter
  (L4 −0.14% .. +0.68%, L5 −0.22% .. +0.91%, L6 −0.17% .. +0.48%, L8 −0.73% .. +0.42%, Y4 −0.24% .. +0.37%) and
  stay inside ± 1%.
- Reverse checks: Y3 against L5 has the same sign (+); Y4 against L6 has the same sign (+, both near zero). No
  reverse check is firm with the opposite sign.
- **Verdict input from my part:** L4, L5 and L6 each get a class, so they would count as "firm" rows; but the
  S-LIST dropped set (5 entities / 56 name-sessions) is under the 8 / 100 line, which reads **FAIL** whatever
  the classes say. I agree with that reading for my three rates: one ROKU morning is not a measurement.

## 4. What is arithmetic and what is real

The same d split exactly in two: (recall full − recall survivor) x n_E / 50, plus survivor recall x (n_E full −
n_E survivor) / 50. The second part is the pool-size arithmetic: it exists even if the dropped names were
never movers and never on a list. (Not a new configuration; the two parts add to d on every session.)

| # | recall of the fact's top 50: full / survivor | mean d | part from recall changing (day t; sessions where it is not 0) | part from the pool being larger |
|---|---|---|---|---|
| L4 opening-range lift | 23.523% / 23.486% | +0.0142 | +0.0086 (t 1.00; 1 session) | +0.0056 |
| L5 gap lift | 15.971% / 15.933% | +0.0126 | +0.0086 (t 1.00; 1 session) | +0.0039 |
| Y3 gap lift, 2-year history bars | 19.685% / 19.626% | +0.0392 | +0.0128 (t 1.65, block t 1.71; 48 sessions) | +0.0264 |

- On Live session bars, everything that is not arithmetic is the single ROKU morning of 2026-11-02.
- On 2-year history bars the firm part of Y3 (t 5.0) is the arithmetic; the recall part alone is +0.06 points
  of gap-list recall, not firm.
- PREREG's table listed the pool-size effect for the base rate only (negative there). For a lift it runs the
  other way: the survivor universe has fewer names, so "random" is a little easier and the lift a little lower.

## 5. List rebuilt inside each universe against list held fixed (POST-HOC, asked by the task brief; 12 cells, counted)

Both things change when names are dropped: the candidate pool (the 50 picks are re-made among the kept names)
and the mover list (a dropped mover is replaced by the 26th-best name). Three ways to count, all as full minus
survivor:
- **Rebuilt** = PREREG (sections 2-3): pool and list both rebuilt.
- **F1, list held fixed, kept movers only**: movers = the full universe's catalogue; a dropped mover leaves
  both the hits and the denominator; no replacement mover.
- **F2, list held fixed, all movers**: the same list, but a dropped mover stays in the denominator as a miss
  (a rebuild cannot find a name it does not carry).
- "List effect" = F1 rate − rebuilt rate = what the replacement movers do to the survivor rate.

| # | rebuilt: mean d (day t) | F1: mean d (rel.; day t; w/o best; w/o top 2; block t) | F2: mean d (rel.; day t; w/o best; w/o top 2; block t) | list effect (day t) |
|---|---|---|---|---|
| L4 | +0.0142 (1.61) | +0.0046 (+0.09%; 0.52; −0.0024; −0.0031; 1.00) | +0.0142 (+0.27%; 1.61; +0.0055; +0.0050; 1.35) | +0.0096 (1.65) |
| L5 | +0.0126 (1.44) | +0.0078 (+0.22%; 0.97; +0.0002; −0.0002; 1.15) | +0.0126 (+0.35%; 1.44; +0.0038; +0.0035; 1.27) | +0.0047 (1.71) |
| L6 | +0.037 (1.00) | +0.001 (+0.01%; 0.04; −0.028; −0.029; 0.07) | +0.037 (+0.16%; 1.00; 0.000; 0.000; 1.00) | +0.036 (1.72) |
| L8 | −0.037 (−0.57) | −0.033 (−0.14%; −0.54; +0.005; +0.020; −0.81) | +0.040 (+0.17%; 0.60; 0.000; −0.039; 0.46) | −0.004 (−0.07) |
| Y3 | +0.0392 (5.01) | +0.0198 (+0.47%; 3.03; +0.0175; +0.0159; 2.88) | +0.0521 (+1.24%; 7.34; +0.0497; +0.0474; 6.58) | +0.0194 (4.08) |
| Y4 | +0.018 (0.41) | **−0.090** (−0.32%; −2.51; −0.083; −0.076; −2.92) | **+0.129** (+0.46%; 3.26; +0.123; +0.116; 3.63) | **+0.108** (3.73) |

Sessions: 57 (L rows) and 373 (Y rows); name-sessions as in section 2. Sessions with d = 0: L4 57.9%, L5 59.6%,
L6 94.7% (F1) / 98.2% (F2), L8 84.2% / 94.7%, Y3 0.8%, Y4 66.0% / 87.7%. Best-day shares of the Y rows: 4.9%-11.7%;
of the L rows 62%-100% or more (one day carries them; full columns in `analyst_b/fixed_list_cells.csv`).

What it says, in plain words (2-year history bars, where there are enough names to see it):
- **Pool effect (F1): the survivor universe looks slightly BETTER at recall, by 0.09 points.** When 15 names are
  removed, the picks they took (137 of 18,650 top-50 places) go to the next kept names, which catch a few more
  kept movers.
- **List effect: and slightly WORSE by 0.11 points.** The replacement movers (26th-best names promoted into the
  catalogue) are harder to find at 09:50 than the movers they replace: the dropped names that were movers were
  caught at 38 of 132 = 28.8%, in line with kept movers (27.7%), while the promoted 26th-place names are caught
  less often.
- **The two cancel: net +0.018 points (day t 0.41).** This is the surprise of my part: each half is visible
  (|t| 2.5-3.7, post-hoc, not Holm-corrected, 12 cells) and about 0.3%-0.5% of the rate, opposite in sign.
  A study that held the mover list fixed (for example a stored catalogue scored against a rebuilt universe)
  would see the −0.09 or the +0.13, not the +0.02. Still under 0.5% of the rate either way.
- On Live session bars F2 equals the rebuilt number for L4-L6 because no replacement mover was ever caught.
  F1 is zero to two decimals. Nothing there to read.

## 6. Checks

| check | result |
|---|---|
| Own rebuild against the builder's columns (`y`, `top50_or`, `top50_gap`, `top50_score`, `n_E`), all 5 universes, all 430 sessions | **0 cells differ** in 64,754 + 64,698 + 64,402 + 405,452 + 402,971 rows. Catalogue, percentiles, frozen score and top-50 lists were recomputed by `rebuild()` in my script from the raw facts and `mv_up` / `mv_dn`; the rates use my columns. |
| Missing facts | 0 rows on either tier. |
| PACK recall@50 against KH-04's committed per-session numbers (`holdout/holdout_per_session.csv`, `recall50_B`), 88 shared sessions of 2-year history bars | 22.607% both; largest session difference 7e-15. The 2-year score is KH-04's, exactly. |
| **TRUE recall@50, daily basis, against KH-04's minute basis, 53 shared Live sessions** (the check the builder did not print) | **23.95% here against 25.56% in KH-04: −1.61 points** (day t −2.43; largest single-session gap 14.7 points). Under the 3-point flag line. Expected direction: one fact (`rvol20`) is defined differently, the floor is $95M on daily bars instead of $75M on minute-built bars, and only 90% of catalogue names are shared. The frozen score was fitted on the minute basis. It does not touch the paired differences (one fixed score on both universes). |
| Sessions | 57 Live (`scored_base`), 373 2-year; same set as `sessions.csv`. R4-R6 need no repeat flag, so all 57 are used. |
| Levels, for orientation | Live TRUE: opening-range lift 5.33, gap lift 3.63, recall@50 23.8% (a random 50 names: about 4.4%). 2-year PACK: gap lift 4.24, recall@50 28.2%. 2,648 Live movers and 16,997 2-year movers in total (both sides count once). |

## 7. The dropped names themselves (POST-HOC look, 1, counted; thin counts, no test)

| | dropped name-sessions | were movers | on the opening-range top 50 (hits) | on the gap top 50 (hits) | on the score top 50 (hits) | kept names: mover rate / top-50 rate |
|---|---|---|---|---|---|---|
| Live session bars, S-LIST | 56 | 3 (5.4%) | 3 (1) | 2 (1) | 2 (1) | 4.09% / 4.40% |
| Live session bars, S-REBUILD | 352 | 10 (2.8%) | 10 (2) | 27 (1) | 11 (2) | 4.10% / 4.4% |
| 2-year history bars, P-GONE | 2,481 | 132 (5.3%) | 143 (38) | 77 (25) | 137 (38) | 4.19% / 4.6% |

- The S-LIST rows that touch any list are six: ROKU 2026-10-07, 10-21, 10-22, 11-02, 11-03 and KVUE 2026-10-30
  (`analyst_b/dropped_events_live.csv`). VRNS, INDV and VAL never made a list or the catalogue.
- S-REBUILD's gap-list entries are mostly two leveraged metal funds (AGQ, UGL: 20 of the 27): large overnight
  gaps, then quiet after 09:50 (0 hits in those 20; the 1 hit in 27 is ROKU). That is a fund effect caused by a partnership flag, not
  survivorship, and it is why L8 leans the other way (survivors very slightly overstate recall, t −0.57).
- P-GONE names are movers a little more often than kept names (5.3% against 4.2%) and sit on the gap top 50
  less often (3.1% against 4.6%) but hit more when they do (25 of 77 against 3,258 of 18,573 = 17.5%). This is
  the whole of Y3's non-arithmetic part. 15 names; ROKU put back alone takes a quarter of Y3 away.

## 8. What surprised me

1. Recall@50 on Live session bars changed on one session out of 57. I expected small, not a single event.
2. The gap lift bends the opposite way to the pre-registered guess, on both tiers, and most of the firm part is
   arithmetic that PREREG did not list for lifts.
3. On 2-year history bars the pool effect and the list effect on recall are each visible and cancel almost
   exactly (−0.09 and +0.11 points). "Which list is held fixed" matters more than survivorship itself.
4. The daily-basis score finds 1.6 points fewer movers than KH-04's minute basis on the same dates.

Optimistic reading, honestly earned: for the three 09:50 facts this lane leans on, nothing here says the 2-year
tier is bent by the names it lost in its last 6 weeks (bias under 1% of the rate, recall within ± 0.4%). What
stays open is the part nobody can see yet: names in their last weeks before a buy-out or delisting. The
forward check of PREREG section 10 (a list snapshot 60+ days after 40 new sessions) is the way to get more than
5 of them.

## 9. Files

- `code/analyst_b_lifts_recall.py` — everything above; about 25 s; reads only the builder's files.
- `analyst_b/per_session.csv` — config, session, r_full, r_surv, d, n_E, dropped counts, movers, hits, the two
  fixed-list rates, the two parts of d.
- `analyst_b/cells.csv` — one row per pre-registered configuration, every column of sections 2-4.
- `analyst_b/fixed_list_cells.csv` — the 12 POST-HOC fixed-list cells.
- `analyst_b/putback.csv` — mean d with each of the 5 largest dropped entities put back, per configuration.
- `analyst_b/dropped_look.csv`, `analyst_b/dropped_events_live.csv` — section 7.
- `analyst_b/summary.json` — all of it, with the rebuild check and the recall-level check.

Educational only — not financial advice
