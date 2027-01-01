Educational only — not financial advice

# KH-16 ANALYST A — lane A, the takeable ceiling (DEV block only)

Written 2027-01-01 (market holiday). **Bar study, 2-year history bars, 280 DEV sessions 2025-04-07..2026-05-21
(survivor-biased: understates trips).** No trade, no R, no cost row in this lane (it counts list rows and move
size under the restriction proxy of PREREG 4a). Files opened: `lists_dev.parquet`, `names_dev.parquet`,
`sessions.csv`, `build_counts.json`. **No `holdout_outcomes_*` file was opened.** No Alpaca / MarcoFlow request.
Nothing committed. The proxy is NOT validated here (A15 is a holdout-pass row): every number below is "by the
bar proxy".

Code: `code/analyst_a_ceiling.py` (sha256 `fa7fd10a1ffc…`). Tables: `analyst_a/dev_rows.csv` (every row, all
statistics), `analyst_a/dev_per_session_d950.csv` (per-session BLK / RSIZE), `analyst_a/config_count.json`.

**Configurations scored: 56 = 28 registered lane-A rows on DEV (3 gated, 25 descriptive) + 28 POST HOC.**
Before the script ran, one schema look printed row counts per list (blocked rows, state counts, the mean of
`S_after`): the same quantities as rows A4a / A7, not counted twice.

## 1. Failures and limits first

1. **The primary cell has no DEV leg on its own tier.** A1 is registered on the 53 Live-tier holdout sessions.
   What is scored here is the DEV leg of row A12 (2-year history bars). It understates: delisted names are
   missing and about 10 names have no reference close.
2. **On DEV the restriction is NOT a material cut of the liquid ATR-ranked list.** A1 = 5.05 points, on the
   5-point null (day t 0.13) and under the 10-point bar; the 95% interval 4.22..5.88 does not reach the bar. On
   DEV, M1 ("the restriction bites late / rarely at the ideal entry") stands. This is a DEV reading, not a verdict.
3. **A3 (carry-over hits repeat movers, M3) is not shown on DEV**: +0.64 points (bar +3), day t 1.24, and the
   pooled value has the other sign (−0.33). Median session −2.28: on most sessions no carried name is on the list.
4. **84 of 7,000 D950 rows have no reference close** (no state; dropped from numerator and denominator as PREREG
   4a says). Worst case, all 84 counted as blocked: A1 = 6.32 points (PH28, post hoc). Still under the bar.
5. **One session carries a visible share**: 2025-04-09 has BLK 69.6 (66 carried liquid names after the April
   2025 fall) = 4.9% of the summed per-session values. Without it 4.82, without the top 2 sessions 4.71.
6. **Class is one undated snapshot**; 2 sessions have no `common` row on D950 (A9 on 278 sessions).
7. **No borrow number on DEV is a result.** Rows A14a-f need the dated flag (Live tier, holdout pass). The six
   "backward snapshot" rows below are a code dry run, labelled so.
8. Rows not scorable on DEV: A8a-c (stored Live catalogue), A12 holdout leg, A14a-f, A15. 39 − 11 = 28 scored.
9. Spread is wide and skewed: 116 of 280 sessions have BLK = 0; 46 have BLK >= 10; 7 have BLK >= 20. The mean
   is the registered headline; the median session is 3.58.

**Measured MDE of the primary cell on DEV** (2.49 x sd / sqrt(sessions), printed before any mean): **1.06
points** (sd 7.09, 280 sessions). At the same sd the 53 Live-tier sessions give about 2.4 points: a true 10-point
cut against the 5-point null is detectable there; a 6-7 point one is not.

## 2. Gated rows on DEV (2-year history bars; per-session mean is the headline, in points)

| row | what | rows | sessions | mean | pooled | w/o best day | w/o top 2 | best-day share (of sum) | null | day t | carry t | 95% interval | bar |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **A1** (DEV leg = A12) | BLK(D950): size blocked at the ideal entry | 6,916 | 280 | **5.05** | 5.35 | 4.82 | 4.71 | 4.9% | 5 | 0.13 | 0.10 | 4.22..5.88 | >= 10: **under** |
| A2 | RSIZE(D950): size under restriction | 6,916 | 280 | **6.72** | 7.25 | 6.47 | 6.30 | 4.1% | 5 | 3.38 | 2.72 | 5.72..7.72 | >= 15: **under** |
| A3 | P(on D950 given carried) − P(given not) | 5,208 carried names | 261 | **+0.64** | −0.33 | +0.37 | +0.16 | 43% | 0 | 1.24 | 1.19 | −0.38..+1.66 | >= +3: **under** |

- **Takeable ceiling, restriction only, D950 on DEV: 94.9% of move size for an entrant at the ideal entry
  (100 − A1); 93.3% for a late entrant (100 − A2).**
- A2 is over its 5-point null at the DEV bar 2.97 on the day t (3.38) but not on the carry t (2.72), and far
  under its size bar. A2 − A1 = 1.67 points = the after-trip part of moves a held short rides through (A5).
- A3 levels: 3.02% of carried liquid names are on the list against 2.38% of the others (105 carried rows on the
  list in 261 sessions).

## 3. Descriptive rows on DEV (no gate; day t against 0 is not a test here and is left in the csv)

| row | what | sessions | mean | pooled | w/o best day | w/o top 2 | median | p90 | max |
|---|---|---|---|---|---|---|---|---|---|
| A4a | D950 ROWS restricted at the ideal entry, % | 280 | 4.99 | 4.99 | 4.77 | 4.67 | 4.00 | 12.0 | 66.7 |
| A4b | of them carried from yesterday | 280 | 1.54 | 1.53 | 1.31 | 1.24 | 0 | 4.2 | 66.7 |
| A4c | of them opened under the line | 280 | 1.47 | 1.47 | 1.42 | 1.37 | 0 | 4.2 | 16.0 |
| A4d | of them tripped earlier that day | 280 | 1.97 | 1.98 | 1.92 | 1.89 | 0 | 8.0 | 16.0 |
| A5 | rows not blocked that trip between decision and low, % of rows (their whole size 4.62% of list size; the part after the trip 1.67%) | 280 | 3.80 | 3.79 | 3.63 | 3.53 | 0 | 9.0 | 52.2 |
| A6a | CAT size in rows decided before 09:50 | 280 | 54.90 | 55.33 | 54.74 | 54.58 | 55.1 | 82.9 | 100 |
| A6b | CAT size still ahead at 09:50 (early rows keep 62.2% of their own size) | 280 | 79.33 | 79.60 | 79.26 | 79.18 | 79.6 | 91.7 | 100 |
| A6c | of that remaining size, in names restricted at 09:50 | 280 | 4.77 | 5.10 | 4.54 | 4.44 | 2.96 | 11.9 | 69.6 |
| A7a / A7b | CAT: BLK / RSIZE | 280 | 4.63 / 6.44 | 4.96 / 7.02 | 4.40 / 6.19 | 4.29 / 6.05 | 3.45 / 4.16 | 12.3 / 15.3 | 69.6 / 76.7 |
| A7c / A7d | D950pct: BLK / RSIZE | 280 | **18.62 / 22.18** | 18.54 / 22.52 | 18.37 / 21.93 | 18.13 / 21.68 | 14.4 / 17.5 | 38.7 / 43.6 | 87.2 / 92.7 |
| A7e / A7f | W950pct: BLK / RSIZE | 280 | **26.55 / 31.99** | 26.12 / 32.04 | 26.32 / 31.77 | 26.09 / 31.55 | 21.2 / 27.8 | 50.7 / 57.1 | 90.8 / 94.7 |
| A7g | DAYDN: RSIZE | 280 | 15.18 | 17.62 | 14.95 | 14.80 | 12.4 | 33.2 | 81.4 |
| A7h | DAYDNpct: RSIZE | 280 | **30.45** | 33.78 | 30.21 | 29.98 | 27.4 | 60.1 | 97.2 |
| A9a / A9b | A1 / A2 on `common` rows (5,313 rows) | 278 | 3.66 / 4.89 | 3.76 / 5.10 | 3.54 / 4.77 | 3.46 / 4.65 | 0 / 2.04 | 11.5 / 14.8 | 37.2 / 37.2 |
| A10a / A10b | A1 with the line at 0.995 x L / 1.005 x L | 280 | 4.35 / 5.60 | 4.68 / 5.87 | 4.15 / 5.37 | 4.05 / 5.27 | 3.22 / 3.76 | 11.8 / 14.3 | 60.7 / 69.6 |
| A11 | A1 with the OLD flag | 280 | 5.03 | 5.36 | 4.79 | 4.68 | 3.58 | 13.5 | 73.5 |
| A13 | list rows restricted (4.99%) minus all liquid names at 09:50 (2.20%) | 280 | +2.79 | +2.71 | +2.59 | +2.50 | 1.78 | 9.9 | 60.2 |
| A16a / A16b | control: A1 with the line at −8% / −12% | 280 | 7.97 / 3.26 | 8.30 / 3.51 | 7.69 / 3.12 | 7.48 / 3.03 | 4.96 / 0 | 19.7 / 8.5 | 84.7 / 42.5 |
| A16c | control: up list, size in the +10% mirror state (no rule there) | 280 | 13.26 | 13.31 | 13.04 | 12.89 | 11.7 | 26.8 | 76.2 |

Reading, in plain words (DEV, 2-year history bars, bar proxy):
- **By move definition the ceiling cut differs by a factor of five.** ATR-ranked liquid lists (D950, CAT): about
  5% blocked, 6-7% under restriction. The same liquid universe ranked in %: 19% / 22%. The wider universe ranked
  in %: 27% / 32%. Whole-day falls: 15% (ATR-ranked) and 30% (%-ranked) of size lies after the trip.
- The blocked rows split almost evenly three ways: carried 1.5%, opened under 1.5%, tripped earlier 2.0% of rows.
- 55% of the catalogue-definition size sits in rows decided before 09:50, but 79% of that list's size is still
  ahead at 09:50; under 5% of what is ahead is in names already restricted at 09:50.
- The ambiguous band moves A1 by −0.70 / +0.55 points. The old flag gives the same A1 (5.03): the two build
  faults cancel on the list (5 rows blocked only by the new state, 3 only by the old). In the liquid universe
  the trip minute differs on 1,037 of 4,889 trip name-sessions; 104 trips exist only in the new state, 63 only
  in the old; any-restriction differs on 325 of 293,560 name-sessions.
- The line is steep but not a cliff: −8% 7.97, −10% 5.05, −12% 3.26.
- The up mirror (13.3%) is more than twice A1: the up list holds more 10% movers than the down list, so A1 is
  not an artefact of "the list is made of 10% movers".

## 4. POST HOC rows (28, counted, none can be a finalist)

| row | what | sessions | mean | pooled | w/o best day | w/o top 2 |
|---|---|---|---|---|---|---|
| PH1-3 | A1 by state, size: carried / opened under / tripped earlier (sum = A1) | 280 | 1.51 / 1.57 / 1.97 | 1.71 / 1.62 / 2.01 | 1.27 / 1.50 / 1.93 | 1.20 / 1.43 / 1.88 |
| PH4-6 | A1 by the 09:50 state: up (82) / flat (115) / down (83) | | 5.78 / 4.69 / 4.84 | 6.87 / 4.71 / 4.75 | 4.99 / 4.54 / 4.46 | 4.71 / 4.39 / 4.15 |
| PH7-9 | A2 by the 09:50 state: up / flat / down | | 7.30 / 6.19 / 6.89 | 8.79 / 6.27 / 7.12 | 6.44 / 6.04 / 6.54 | 5.84 / 5.88 / 6.19 |
| PH10-11 | D950pct weighted by % size: BLK / RSIZE | 280 | 25.57 / 29.14 | 28.31 / 32.51 | 25.34 / 28.90 | 25.11 / 28.67 |
| PH12-13 | W950pct weighted by % size: BLK / RSIZE | 280 | 35.42 / 40.42 | 37.52 / 43.02 | 35.22 / 40.22 | 35.01 / 40.03 |
| PH14 | DAYDNpct weighted by % size: RSIZE | 280 | 33.97 | 39.59 | 33.74 | 33.52 |
| PH15 / PH16 | today's move only (no carry): down list A1 / up mirror | 280 | 3.54 / 7.18 | 3.63 / 7.33 | 3.44 / 7.10 | 3.35 / 7.03 |
| PH17 | A5 with not-blocked rows as the denominator | 280 | 4.25 | 3.99 | 4.01 | 3.80 |
| PH18 / PH19 | A1 on the first 100 / last 175 DEV sessions (KH-06's parts) | 100 / 175 | 6.04 / 4.59 | 6.90 / 4.64 | 5.39 / 4.46 | 5.09 / 4.34 |
| PH20-25 | A14a-f with the **2026-10-07 snapshot applied backward (NOT a dated flag, not a result)**: rows not easy-to-borrow 9.05%; by size 8.75%; both restricted and not easy-to-borrow 1.06%; **TAKE 87.26%** (pooled 86.46); unknown 2.23%; restricted minus unrestricted +9.81 points (164 sessions) | 280 | | | | |
| PH26 / PH27 | A1 / A2 without the 5 sessions with > 100 carried liquid names | 275 | 5.05 / 6.69 | 5.36 / 7.21 | 4.81 / 6.43 | 4.70 / 6.26 |
| PH28 | A1 upper bound: the 84 rows without a reference counted as blocked | 280 | 6.32 | 6.63 | | |

- The %-ranked lists are cut harder still when size is weighted in % (the unit they are ranked in).
- The 09:50 state does not move A1 beyond noise (5.8 / 4.7 / 4.8); the up-state mean is lifted by 2025-04-09.
- The backward borrow dry run says the easy-to-borrow flag, not the restriction, would be the larger cut on the
  liquid list (about 9 points against 5) and that the two overlap little (1 point). That is a lead for what the
  Live-tier rows A14a-f may show, nothing more: the flag is 5 to 18 months later than the sessions it is put on.

## 5. Checks run

- `blocked` and `S_after` of all 6,916 D950 rows recomputed from `names_dev` (`rfrom`, `t10`, `o_aft10`): 0
  differences, largest size difference 0.0.
- Every session has 23 to 25 D950 rows with a reference. PH1 + PH2 + PH3 = A1. A4b + A4c + A4d = A4a.
- `S_after` was empty on 13 DEV list rows (no bar at T + 1; none on D950 / CAT / D950pct): the first later bar
  (`S_after_any`) is used, as BUILD section 8 offers.

## 6. FROZEN — what the holdout script must use for lane A (nothing left to choose)

Use `code/analyst_a_ceiling.py` unchanged: `rows, counts, ps = A.score(li, nm, ses, label_tier=..., posthoc=False,
borrow_col=...)` once per tier. `li` = the holdout lists file filtered to one tier; `nm` = the holdout names
file, same tier, columns `NAME_COLS`; `ses` = `sessions.csv`.

1. **Sessions**: the scored HOLDOUT sessions, split by `tier`: `live` (53) = the primary tier for A1, A2, A3 and
   the tier of A4-A7, A9-A11, A13, A16; `2y` (88) = row A12 (A1) with every other row printed beside, labelled
   survivor-biased. Never pooled across tiers.
2. **Rows kept**: list rows with `ref_ok` true; the others are dropped from numerator and denominator and
   counted. No fallback to `pc_min`.
3. **Per-session value** = sum of the numerator over the session's rows / sum of the denominator; the cell =
   the mean over sessions; pooled = total numerator / total denominator, printed beside. Points = x 100.
4. **A1** = sum of `S` over rows with `blocked` / sum of `S`, list `D950`. Null 5, bar 10.
   **A2** = sum of `S_after` / sum of `S`, list `D950`, `S_after` empty -> `S_after_any` (else 0). Null 5, bar 15.
   **A3** = among names with `in_uliq` and `ref_ok`: share with `dn950_rank` in 1..25 among `carry` names minus
   the share among the other names, per session; only sessions with >= 3 carried names. Null 0, bar +3.
5. **A4a-d** = share of D950 rows with `blocked`; and `blocked` with `state` = CARRY / OPEN-UNDER / INTRADAY.
   **A5** = share of ALL D950 rows with not `blocked` and `trip_in_move`; beside it the sum of their `S` and of
   their `S_after` over the list's sum of `S`.
6. **A6** on list `CAT`: early = `t0` < 20. A6a = sum of `S` of early rows / sum of `S`. REM = for early rows
   max(0, (`c950` − `f_lo950w`) / `atr14`) (empty = 0, not capped at S), for the other rows `S`. A6b = sum of REM /
   sum of `S` (beside: early rows only). A6c = sum of REM over rows with `r950` / sum of REM.
7. **A7a-f** = BLK and RSIZE as in 4 on `CAT`, `D950pct`, `W950pct`, size in atr14 units (`S`). **A7g-h** =
   RSIZE on `DAYDN`, `DAYDNpct` (`S_after`, fallback `S_after_any`; never `S_after_fwd`).
8. **A9a-b** = A1, A2 on rows with `common` true (sessions without such a row are left out, counted).
   **A10a / A10b** = A1 with `blocked_b995` / `blocked_b1005`. **A11** = A1 with `blocked_old`, plus the counts
   of `a11_trigger_changes`. **A16a / A16b** = A1 with `blocked_0800` / `blocked_1200`. **A16c** = A1's formula on
   list `U950` with its `blocked` column (the builder's full mirror state, carried-up names included).
9. **A13** = per session, the share of D950 rows with `blocked` minus the share of names (`in_uliq`, `ref_ok`)
   with `r950`.
10. **A14a-f** (Live tier, `borrow_col="borrow_ok"`; sessions with a snapshot = 52; OK = `borrow_ok` and
    `borrow_known`, unknown counts as not OK): a = share of D950 rows not OK; b = the same by `S`; c = share of
    rows `blocked` and not OK; **d = TAKE = sum of `S` over rows not `blocked` and OK / sum of `S`**; e = share of
    rows with `borrow_known` false; f = per session (>= 1 blocked row) the not-OK share among blocked rows minus
    among the others. Printed beside: the 4 sessions whose snapshot was built at or after 09:50 left out
    (a split of a counted row, counted in NOTES).
11. **A8a-c** (`holdout_outcomes_plive.parquet`; label "Live list, Live session bars"): rows with `good_session`,
    `in_pack` and `pc` present, sets `all`, `tradable`, `lite-1m` (one row each; `lite-5m` not scored). Value =
    share of rows with `blocked`, per session then mean, pooled beside; inside each set the rows with
    `before_0950` true and false are shown apart. Rows without a reference counted.
12. **A15** (`holdout_outcomes_a15_shortvol.parquet`): rows with `good_session`, `in_pack`, `pc` present and
    `short_volume` > 0. Per session: E(group) = sum of `short_exempt_volume` / sum of `short_volume`; ratio =
    E(`proxy_restricted`) / E(others); sessions with >= 5 restricted names. A15 = the mean of the per-session
    ratios, with the pooled ratio and the median beside. Under 1.5 = "proxy unvalidated" (best lane verdict
    PROMISING).
13. **Statistics** = `stat_row` in the script: n rows, sessions, mean, pooled, w/o best day (the largest session
    value removed), w/o top 2, best-day share (largest excess over the null / summed excess; for A1-A3 also the
    share of the plain sum), day-clustered t against the null (`day_t` formula of `mcf/analytics/robust.py`),
    carry t (Newey-West, Bartlett, 5 session lags, date order), 95% interval = mean +/- 1.96 x sd / sqrt(sessions),
    median, p10-p90, max.
14. **Verdict inputs** (PREREG section 8): P1 = Live A1 >= 10 and day t >= 2.50 and carry t >= 2.50; P2 = Live A1
    w/o best day and w/o top 2 > 5 and best-day share (excess) < 50%; P3 = Live A10a >= 7.5; P4 = A12 (2y tier
    A1) > 5; P5 = A15 >= 1.5. A3 "holds" = Live >= +3, t >= 2.50, > 0 w/o best day and w/o top 2.
15. No POST HOC row of section 4 is re-scored on the holdout (`posthoc=False`).

## 7. Caveats carried with every number

The proxy reads 1-minute bar lows: it cannot see the second inside the trip minute, whether the low was a
qualifying print, the bid (a short above the bid stays legal: the ceiling is for MARKET shorts), halts, locates
or fees, ex-dividend references or bad ticks (band rows A10). A held short survives a trip, which is why both
BLK and RSIZE are shown. The 2-year tier is survivor-biased and misses a reference for about 10 names, both of
which understate the cut. Class is one undated snapshot. DEV has no dated borrow flag. Nothing here is a setup,
gate or filter; no trade form exists in this lane.
