Educational only — not financial advice

# KH-10 ANALYST C — lane C (anatomy and usability) on DEV, and an independent rebuild of the DEV A1

Run 2026-12-31-20 KH, area KH-10. Written 2027-01-01 before the freeze. **DEV only** (16 sessions
2026-10-20..2026-11-10, 18,607 name-sessions, 721 movers, base rate 3.87%). Only `universe10_dev.parquet` was
opened; nothing under `locked/`, no purge file, no pre-live file. Source of every number: **a bar study on Live
session bars with live-ingested news stamps** (Alpaca news `created_at` before 09:50:00 ET). Not Live trades, not
a 2-year backtest, not a Session replay. No trade is built, so no R and no cost line appears (LR8 applies to any
trade number added later). Target = `y` (KH-04's label, PREREG Amendment 1). Direction is not asked.
Alpaca requests by this analyst: 0. MarcoFlow: 0.

Code: `code/analyst_c_anatomy.py` (sha256 first 12 `8b9daa3e3638`). Outputs: `analyst_c/`.
Re-run: `/home/user/kh10-scratch/venv/bin/python code/analyst_c_anatomy.py`.

**Configurations scored by this analyst on DEV: 23 of lane C's 24 registered (C1, DC1 x3, DC2 x3, DC3, DC4 x2,
DC5 x8, U1-U5; U6 "not done") + 5 exploratory post-hoc (X1-X5, labelled, cannot be finalists) = 28.** The
rebuilds of B1, PB1 and A1 and the `y1530` side check of C1 are re-reads of other lanes' registered cells, not
new configurations. HOLDOUT configurations scored: 0.

## In plain words (failures first)

1. **Without results headlines the tag is weak.** Names with a non-results headline became movers 3.49% of the
   time against 2.91% for matched no-headline names: **C1 = +0.59 points** (ratio 1.20, day t +2.01, carry t
   +2.70, 11 of 16 sessions positive). That is 1.7 extra movers a session among about 297 flagged names.
2. **Net of the matcher's own placebo nothing is left on DEV.** PB1 (first control against the other controls)
   is +0.57 points, so C1 − PB1 = **+0.02** (t +0.02). PB1 is one noisy number (sd 2.9 points a session, 89% of
   it from one day, t +0.79); on C1's own units the same placebo is −0.08 (post-hoc X1). The honest reading:
   C1 is small and positive, the "net" form cannot confirm it on 16 sessions.
3. **The HOLDOUT will most likely not clear its bar even if C1 is real.** MDE at 24 sessions and t 2.40 is
   0.77 points (real sd 1.16); the DEV value is 0.59, and the floor is +0.5 NET of a placebo whose own noise is
   2.5 times C1's. Expect FAIL or "no reading" for lane C; PROMISING would need a bigger effect off-season.
4. **The headline tag is mostly the earnings tag.** Results names: 29.9% movers against 10.6% for matched
   controls (**+19.3 points**, t +5.67). Results headlines are 13.6% of flagged names but **55% of flagged
   movers** (209 of 378). The whole tag's +3.03 points (B1 rebuild) is carried by that 13.6%.
5. **By kind, only EARN and (weakly) DEAL and OTHER show anything.** ANALYST notes, the second largest kind
   (1,447 names): +0.58, t +0.92, 76% from one day. MNA, OFFER, FDA, LEGAL are thin (69-209 names) and inside
   noise.
6. **A headline that exists only in the 09:30 batch adds nothing** (non-results names: −0.08 points, 924 names,
   post-hoc X4). Pre-market stamps (04:00-09:30) are the strongest window (+4.41), overnight +3.03, first 20
   minutes +1.99, but all three include results names.
7. **Usability: the tag is wide and the extra movers are out of reach of a 50-name list.** 258-414 names a
   session are flagged (29.5% of the eligible list). 67% of the movers with a non-results headline sit beyond
   rank 100 of the price score, where a flagged name is a mover 3.1% of the time against 2.2% unflagged: far too
   thin to lift into 50 names.
8. **The A1 swap is about zero on DEV.** The headline weight swaps 10.6 names a session; swapped-in names hit
   14.1%, swapped-out 12.4%: 24 movers in, 21 out, **+0.19 movers a session** (t +0.54, all of it one day).
   A1 rebuild = **+0.45 points** (t +0.59), equal to analyst A's value (0.446 against 0.446).
9. Matching caveat for the skeptics: C1's controls are less liquid and less often common stock than its units
   (liquidity percentile 0.46 against 0.59; common stock 73% against 95%). On common stocks only C1 is +0.57
   (t +1.44, post-hoc X5): same size, weaker t.
10. Good news: the matcher loses nobody (0 units dropped, 0.8% with fewer than 5 controls), the matched facts
    balance (s9, gap, opening range, early volume within 0.005), and B1 / PB1 / A1 reproduce analysts B and A to
    the last digit from separate code.

## 1. MDE line (printed before any cell mean)

C1's per-session matched difference, in points. 80% power: (t bar + 0.86) x sd / sqrt(sessions).

| sd | value | 16 DEV, t 2.40 | 16 DEV, t 1.71 | 24 HOLDOUT, t 2.40 | 24 HOLDOUT, t 1.71 |
|---|---|---|---|---|---|
| real | 1.16 | 0.95 | 0.75 | **0.77** | 0.61 |
| flag shuffled within session (20 seeds) | 1.25 | 1.02 | 0.80 | 0.83 | 0.65 |

Shuffled flag: mean C1 +0.13, sd of the 20 means 0.29. The real sd is no larger than the shuffle sd: the
session-to-session spread of C1 is what the matcher gives for a random tag of this width.

## 2. The gated cell C1 and its neighbours (DEV; B1 form; points of P(mover))

Unit = flagged name-session; controls = same-session names with NO headline in the same opening-range quintile
x gap tercile x early-volume tercile, the 5 nearest by s9 (ties A-Z). n = units. "Best share" = best day's share
of the summed per-session values. Carry t = Newey-West, 3 session lags.

| cell | n | sessions | avg | w/o best day | w/o top 2 | best-day share | day t | carry t | unit % | control % | ratio | best day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **C1 `hl_other` (gated)** | 4,751 | 16 | **+0.59** | +0.37 | +0.27 | 40% | +2.01 | +2.70 | 3.49 | 2.91 | 1.20 | 2026-11-06 |
| PB1 placebo (rebuild; `hl_any` units) | 5,496 | 16 | +0.57 | +0.07 | −0.28 | 89% | +0.79 | +0.86 | 4.36 | 3.79 | — | 2026-10-27 |
| **C1 net of PB1** (per session) | 4,751 | 16 | **+0.02** | −0.26 | −0.56 | not meaningful (sum near 0) | +0.02 | +0.02 | — | — | — | 2026-10-23 |
| C1 side check, `y1530` | 4,751 | 16 | +0.54 | +0.33 | +0.22 | 43% | +1.85 | +2.28 | 3.47 | 2.93 | 1.18 | 2026-11-06 |
| B1 `hl_any` (rebuild, lane B's cell) | 5,500 | 16 | +3.03 | +2.70 | +2.46 | 16% | +5.93 | +7.76 | 6.93 | 3.90 | 1.78 | 2026-10-28 |

DEV rule Z3 (C1 > 0): **holds**. C1 positive sessions 11 of 16; worst session −1.25 (2026-10-21). DEV rows are
never "marked" (DEV bar for the record 2.92): no row below C1's level clears it except the ones that contain
results names.

## 3. Anatomy (DEV, descriptive; same form)

| cell | n | sessions | avg | w/o best day | w/o top 2 | best-day share | day t | carry t | unit % | control % | ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DC1 overnight `hl_on` | 2,539 | 16 | +3.03 | +2.69 | +2.41 | 17% | +5.38 | +7.32 | 6.96 | 3.93 | 1.77 |
| DC1 pre-market `hl_pm` | 2,663 | 16 | +4.41 | +4.04 | +3.66 | 14% | +6.03 | +8.86 | 8.82 | 4.41 | 2.00 |
| DC1 first 20 minutes `hl_open` | 1,636 | 16 | +1.99 | +1.58 | +1.33 | 25% | +2.87 | +4.66 | 5.83 | 3.84 | 1.52 |
| DC2 exactly 1 item | 3,764 | 16 | +2.77 | +2.43 | +2.20 | 18% | +5.08 | +5.13 | 6.37 | 3.61 | 1.77 |
| DC2 exactly 2 items | 1,215 | 16 | +4.09 | +3.17 | +2.42 | 27% | +2.99 | +3.86 | 8.38 | 4.30 | 1.95 |
| DC2 3+ items | 521 | 16 | +3.07 | +2.33 | +1.81 | 29% | +2.04 | +3.63 | 8.24 | 5.17 | 1.59 |
| DC3 results `hl_res` | 749 | 16 | **+19.32** | +18.02 | +16.58 | 13% | +5.67 | +7.90 | 29.90 | 10.58 | 2.83 |
| DC4 `hl_fresh` (from 2026-10-27) | 496 | 11 | +8.09 | +6.75 | +6.04 | 24% | +4.37 | +3.90 | 13.63 | 5.55 | 2.46 |
| DC4 `hl_any`, not fresh (same sessions) | 3,465 | 11 | +2.71 | +2.29 | +1.86 | 23% | +4.30 | +6.68 | 6.09 | 3.37 | 1.81 |
| DC5 first item EARN | 1,093 | 16 | +11.17 | +10.26 | +9.36 | 14% | +6.60 | +6.34 | 17.86 | 6.69 | 2.67 |
| DC5 first item DEAL | 615 | 16 | +1.70 | +1.43 | +1.19 | 22% | +2.53 | +2.06 | 4.39 | 2.68 | 1.64 |
| DC5 first item OTHER | 1,839 | 16 | +0.93 | +0.69 | +0.43 | 30% | +2.11 | +3.65 | 3.71 | 2.79 | 1.33 |
| DC5 first item ANALYST | 1,447 | 16 | +0.58 | +0.15 | −0.08 | 76% | +0.92 | +0.96 | 4.11 | 3.53 | 1.16 |
| DC5 first item MNA (thin) | 209 | 16 | +1.23 | +0.36 | −0.26 | 72% | +0.86 | +0.75 | 4.68 | 3.45 | 1.36 |
| DC5 first item FDA (thin) | 121 | 16 | +0.75 | −0.00 | −0.82 | 100% | +0.48 | +0.52 | 3.98 | 3.23 | 1.23 |
| DC5 first item OFFER (thin) | 107 | 16 | +1.53 | +0.30 | −0.63 | 82% | +0.72 | +0.70 | 5.80 | 4.27 | 1.36 |
| DC5 first item LEGAL (thin) | 69 | 15 | +6.73 | +3.64 | +1.15 | 50% | +1.55 | +1.25 | 8.78 | 2.04 | 4.29 |

Reading.
- **Time:** all three windows are positive, pre-market strongest. They are not exclusive and all hold results
  names, so they say where results headlines are stamped as much as when news matters.
- **Count:** 1, 2 and 3+ items give the same lift within noise (+2.8 / +4.1 / +3.1). The count adds nothing
  over "any".
- **Fresh:** a name with no headline in the prior 5 sessions shows 3 times the lift of a name that is always in
  the news (+8.1 against +2.7), on 11 sessions and 496 names. In the results season a "fresh" headline is often
  the results one; this row cannot separate the two.
- **Kind:** EARN carries it. On the HOLDOUT FDA, OFFER and LEGAL are under 200 units (BUILD): "thin", no t.

**Exploratory, post-hoc (counted; cannot be finalists; not part of the frozen holdout unless the freeze lists
them as post-hoc side rows).**

| cell | n | sessions | avg | w/o best day | w/o top 2 | best-day share | day t | carry t | unit % | control % | ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|
| X1 PB1 on C1's own units | 4,747 | 16 | −0.08 | −0.22 | −0.33 | n/a (sum < 0) | −0.24 | −0.31 | — | — | — |
| X2 `hl_other` and an item before 09:30 | 3,827 | 16 | +0.76 | +0.57 | +0.46 | 30% | +2.68 | +4.12 | 3.66 | 2.90 | 1.26 |
| X3 `hl_other`, first item not EARN kind | 4,308 | 16 | +0.48 | +0.28 | +0.15 | 45% | +1.52 | +2.21 | 3.38 | 2.90 | 1.17 |
| X4 `hl_other`, only the 09:30 batch | 924 | 16 | −0.08 | −0.36 | −0.56 | n/a (sum < 0) | −0.14 | −0.15 | 2.87 | 2.95 | 0.97 |
| X5 `hl_other`, common stocks only (units and controls) | 4,530 | 16 | +0.57 | +0.33 | +0.17 | 45% | +1.44 | +1.88 | 3.52 | 2.95 | 1.19 |

- X3 matters for C1's meaning: 443 `hl_other` names have an EARN-kind first item that the results regex does
  not mark (previews, call notices, guidance wording); they are movers 4.5% of the time. Without them C1 drops
  from +0.59 to +0.48 (t +1.52). Part of "other news" is still earnings-adjacent.
- X4 / X2: the 09:30-batch-only names carry none of C1, so the leak question on 09:30 stamps (leak skeptic
  item 1) cannot be what produces C1.

## 4. Matching fairness for C1 (units against their controls; no outcome)

| fact | units | controls |
|---|---|---|
| s9 (mean) | −3.508 | −3.514 |
| gap percentile | 0.486 | 0.488 |
| opening-range percentile | 0.538 | 0.535 |
| early-volume percentile | 0.497 | 0.496 |
| ATR % percentile | 0.510 | 0.498 |
| **liquidity percentile (`ladv`)** | **0.592** | **0.460** |
| **common stock share** | **95.4%** | **73.4%** |
| median prior close | $114 | $121 |

4.99 controls a unit; 0.8% of units have fewer than 5; 0 dropped; 23,689 pairs on 9,788 distinct control
name-sessions (a control is reused 2.4 times on average, which is part of why PB1 is noisy). The liquidity and
common-stock gaps are for the statistics skeptic (items 5 and 7) and lane B's DB2 / DB7.

## 5. Usability (DEV)

**U1 width.** Headline names a session: median 332 (258 to 414), 29.5% of the eligible list (22.6% to 35.6%).
With a results headline: 749 of 5,500 flagged = 13.6% (4 to 103 a session, median 50; DEV is the results
season, the HOLDOUT has 2.2%, BUILD). Non-results names: 241 to 393 a session. By session:
`analyst_c/U1_width_by_session.csv`.

**U2 overlap with the earnings mark** (shares only; no precision at short list lengths, KH-29 fence).

| | count | share |
|---|---|---|
| movers, DEV | 721 | 100% |
| movers with any headline | 378 | 52.4% of movers |
| movers with a results headline | 209 | 29.0% of movers; **55.3% of flagged movers** (per session mean 53.2%, range 0% to 86%) |
| movers found by a non-results headline only | 169 | 23.4% of movers (10.6 a session) |
| movers with no headline | 343 | 47.6% of movers |

Raw mover rates (unmatched): results names 27.9%, non-results names 3.56%, no headline 2.62%, all 3.87%.
Non-results names are 25.5% of the list and hold 23.4% of the movers: as a group they are **below** the base
rate; the unflagged names are lower only because the results names have been taken out of the comparison.
Kind by results mark: `analyst_c/U2_kind_by_results.csv` (650 of 749 results names have an EARN first item).

**U3 where the flagged movers sit, by rank on the price score s9.**

| group | n | top 50 | 51-100 | beyond 100 |
|---|---|---|---|---|
| all movers | 721 | 31.9% | 10.8% | 57.3% |
| movers with a results headline | 209 | **74.6%** | 12.0% | 13.4% |
| movers with a non-results headline | 169 | 20.7% | 12.4% | **66.9%** |
| movers with no headline | 343 | 11.4% | 9.3% | 79.3% |

Mover rate by rank band, flagged against not flagged: top 50: 34.4% (555 names) against 15.9% (245); ranks
51-100: 12.2% (376) against 7.5% (424); beyond 100: 3.1% (4,569) against 2.2% (12,438). The price facts already
hold three quarters of the results movers. The movers they miss are mostly non-results or no-headline names
deep in the list, where the flag's hit rate is 3%.

**U4 swap table of A1** (S1 with the leave-one-session-out weight against s9, top 50; analyst C's rebuild).

| | a session | total | movers | hit rate |
|---|---|---|---|---|
| swapped in (all flagged) | 10.6 (3 to 15) | 170 | 24 (15 results, 9 other) | 14.1% |
| swapped out (none flagged) | 10.6 | 170 | 21 | 12.4% |

| per-session value | n | sessions | avg | w/o best day | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|
| net movers gained | 340 | 16 | +0.19 | 0.00 | −0.14 | 100% | +0.54 | +0.72 |
| hit rate in − out (points) | 340 | 16 | +3.35 | +1.75 | +0.29 | 51% | +1.06 | +1.36 |
| **A1 rebuild**, recall@50 (points) | 721 movers | 16 | **+0.45** | +0.08 | −0.28 | 84% | +0.59 | +0.79 |

Recall@50: s9 32.35%, S1 32.80%. Fitted weights on all 16 sessions: b = 1.0601, c = 0.4967, **c / b = 0.4685**
(leave-one-out range 0.433 to 0.527); analyst A's `candidate_coefs.json` has the same b and c. 7 sessions
positive, 5 negative, 4 zero. A headline moves a name by about as much as 0.47 units of s9: enough to swap 1 in
5 of the list, and the names it brings in are movers no more often than the ones it pushes out.

**U5 cost profile of the swapped names** (`hs_x` = KH-04's 11:21 half-spread table mapped by price bucket only:
the liquidity-tercile cuts of that table are not stored in git; it understates 09:51).

| | swapped in | swapped out | s9 top 50 |
|---|---|---|---|
| n | 170 | 170 | 800 |
| median prior close | $99 | $91 | $106 |
| under $20 | 6.5% | 10.6% | 8.5% |
| median ATR % | 3.17% | 2.98% | 3.08% |
| median ADV20 | $207M | $149M | $168M |
| half-spread (table, bp) | 6.2 | 6.2 | 6.4 |
| common stock | 96.5% | 78.2% | 90.1% |
| leveraged / inverse | 0.0% | 5.3% | 2.1% |
| easy to borrow (flag) | 97.1% | 82.9% | 91.6% |

The swap does not pull in cheaper or wider names: swapped-in names are a little more liquid, and they replace
funds and leveraged products with common stocks. Cost is not the problem here; the missing lift is.

**U6 spread gate at 09:51: not done** (no stored quote sample; the costs skeptic may pull one, PREREG section 10).

## 6. Frozen spec recommended for the HOLDOUT (lane C)

Nothing is tuned: lane C has no fitted number. The spec is PREREG's, made exact by the code that ran on DEV
(`code/analyst_c_anatomy.py`: `match_pairs`, `b1_form`, `pb1_form`, `stats`).

- **Rows:** all rows of `locked/universe10_holdout.parquet` (24 sessions), sorted by session, symbol. Target `y`.
- **C1 units:** `hl_other` = True (`hl_any` and not `hl_res`).
- **Control pool:** same session, `hl_any` = False, same cell `or20_q5` x `gap_t3` x `rvol_t3` (45 cells);
  pool sorted A-Z; the 5 smallest |s9 difference| with a stable sort (ties A-Z); fewer than 5 -> all; none ->
  unit dropped and counted (INFRA if more than 20% dropped; C1 needs >= 1,500 units).
- **Per-session value:** 100 x [mean `y` of matched units − mean over units of (mean `y` of the unit's
  controls)]. Ratio = mean over sessions of the unit rate / mean over sessions of the control rate.
- **PB1 (the placebo C1 is netted against):** lane B's PB1 exactly, i.e. units = `hl_any`; per unit the `y` of
  control rank 1 minus the mean `y` of control ranks 2-5 (units with at least 2 controls); session mean.
  One PB1 number for both B1 and C1, as PREREG section 8 reads ("NET of PB1").
- **Gate (unchanged):** Z1 mean(C1) − mean(PB1) >= +0.5 point, day t and carry t (Newey-West, 3 lags, sessions
  in date order) of C1 >= 2.40; Z2 C1 > 0 without the best day and without the top 2 days, best-day share < 50%;
  Z3 DEV C1 > 0 (holds: +0.59). Best verdict PROMISING.
- **Descriptive rows, same form:** DC1 `hl_on`, `hl_pm`, `hl_open`; DC2 `n_items` = 1, = 2, >= 3; DC3 `hl_res`;
  DC4 `hl_fresh` and `hl_any & ~hl_fresh` on rows with `fresh_defined`; DC5 `hl_any & hl_kind == K` for the 8
  kinds (FDA, OFFER, LEGAL printed "thin", no t); U1-U5 as in section 5 (U4 / U5 with the frozen S1 weight
  c / b, not a holdout refit); U6 "not done" unless the costs skeptic pulls quotes.
- **Side rows the freeze may add, labelled:** C1 on `y1530` ("side check, y1530", allowed by Amendment 1);
  X1-X5 as "exploratory, post-hoc" (counted as 5 more configurations if printed). Suggested order of usefulness:
  X1 (placebo on C1's own units), X5 (common stocks), X3 (no EARN-kind first item), X2 / X4 (09:30 batch).
- **Known before the score (counts from BUILD, no outcome):** 6,752 HOLDOUT units for C1; only 154 HOLDOUT
  results names, so DC3 will be wide; the HOLDOUT is mostly off-season.

## 7. What this means for the question (DEV only; no verdict before the HOLDOUT)

- The "who is in play" tag works where it is an earnings tag, and the price facts already find most of those
  names (75% of results movers are in the price score's top 50). That is KH-06's lesson again, now measured
  with gap and early volume inside the match.
- Other news gives at most about +0.6 point of mover rate on a 3% base. Spread over 300 names a session it
  cannot fill a 50-name list.
- Salvage, for a later pre-registration if the HOLDOUT agrees (not proposed here): the results mark as the
  decision-time clean earnings flag is KH-29's question; the "fresh headline" row (+8.1 points, 11 sessions) and
  the "no 09:30-batch-only names" form are the two places where a narrower tag could carry more than the wide
  one. Both need an off-season block to be separated from results.
- No filter, gate, watchlist switch or sizing use is proposed (rule 26 ask-first).

## 8. Files written by analyst C

- `code/analyst_c_anatomy.py`
- `analyst_c/dev_out.txt` (full printout), `analyst_c/dev_cells.csv`, `analyst_c/dev_per_session.csv`,
  `analyst_c/dev_summary.json`, `analyst_c/A1_rebuild_per_session.csv`, `analyst_c/U1_width_by_session.csv`,
  `analyst_c/U2_kind_by_results.csv`, `analyst_c/U3_rank_bands.csv`, `analyst_c/U3_rate_by_band_flag.csv`,
  `analyst_c/U4_swaps_by_session.csv`, `analyst_c/U5_cost_profile.csv`
- `ANALYST_C.md` (this file)

Not touched: REGISTRY.md, KNOWLEDGE.md, NOTES.md, PROPOSALS.md, the other analysts' files, any config, ledger,
backlog or inbox. No git add / commit / push by this analyst.
