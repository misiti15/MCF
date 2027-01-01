Educational only — not financial advice

# KH-16 ANALYST C — restriction- and borrow-aware capture of the research short lists (DEV only)

Written 2027-01-01 (market holiday). Independent of analysts A and B (their files were not read). **Source of
every number here: bar study on 2-year history bars, DEV block, 280 sessions 2025-04-07..2026-05-21
(survivor-biased: understates trips).** Engine label of every R: "bar study" (KH-04 bar-return event study with
costs, builder columns `ts_*`; no simulator). Not Live trades, not the 2-year backtest, not a 2-year screen.
No holdout file was opened; 0 Alpaca / MarcoFlow requests; nothing committed.

Code: `code/analyst_c_capture.py` (sha256 `6ccc573d7ee2…`), `code/analyst_c_posthoc.py` (`5fff1062e98e…`).
Tables: `analyst_c/dev_rows.csv`, `dev_trade_rows.csv`, `dev_posthoc_rows.csv`, `dev_configs.csv`, `dev_counts.json`.

## 1. Failures and limits first

1. **DEV cannot score the primary cell as registered.** C1 needs the dated borrow flag, which exists only on the
   53 Live-tier holdout sessions. DEV has the restriction-only form (PREREG K3's form) and two borrow stand-ins
   that are NOT dated flags. The stand-ins disagree with each other by 8 points (23.7 against 15.7): the borrow
   part of C1 cannot be guessed from DEV.
2. **The frozen rankers are in-sample on DEV** (fitted on all 280 sessions). List membership, the funnel and every
   R below are in-sample for the ranker.
3. **M4 cannot be read from C-T2 − C-T1 on DEV.** KH-06's form (C-T1) already drops old-flag rows, so the new
   proxy removes only 9 more trades; the other 74 of the 83 dropped rows are the ~10 names with no reference
   close on the 2-year tier (GS, ROKU, WBD…), a data defect, not a restriction. C-T3 on DEV is therefore not
   "the restricted rows". The restricted rows are shown post hoc (PH1).
4. **Every short form is negative after costs** (the honest prior): C-T1 −0.080R LR8, −0.150R LR8-strict,
   −0.284R at the quote. Nothing here is a setup, a gate or a proposal.
5. **C7 rests on 68 unfilled names in 43 sessions**: thin.
6. **The restriction is a bar proxy** (not checked against an exchange list; A15 not scored yet). It cannot see
   the second inside the trip minute, the bid, halts, locates or fees. A short above the bid stays legal: all
   "lost" counts are for MARKET shorts.
7. 25 of the 2,199 list rows have no reference close and are out of C1 and the funnel (counted).
8. The 11:21 half-spread understates the 09:51 spread: "at the quote" is still optimistic.

## 2. Primary cell on DEV: C1, restriction-only form

Measured MDE printed before the mean: **1.90 points** (2.49 × sd 12.65 / √276).

| row | names | sessions | mean of sessions | pooled | w/o best day | w/o top 2 | best-day share (over null 5) | day t vs 5 | carry t | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|
| **C1 restriction only** (restricted at the entry; borrow ignored) | 1,891 | 276 | **9.26 points** | 11.32 | 9.07 | 8.92 | 4.9% | **5.60** | 4.65 | 7.77 .. 10.76 |
| C1 + undated `etb` (stand-in, not a dated flag) | 1,891 | 276 | 23.69 | 25.01 | 23.41 | 23.13 | 1.8% | 14.76 | 12.47 | 21.21 .. 26.17 |
| C1 + 2026-10-07 snapshot applied backward (POST HOC, not dated) | 1,891 | 276 | 15.72 | 17.56 | 15.41 | 15.13 | 3.2% | 9.77 | 8.64 | 13.57 .. 17.87 |

- Restriction alone removes 214 of 1,891 movers that were flagged, on the down list and had >= 1R left: 48
  carried from yesterday, 80 opened under the line, 86 tripped before the entry minute.
- It is clearly over the 5-point null (DEV bar 2.97 cleared) but the per-session mean sits just UNDER the 10-point
  size bar; the pooled value is over it. The median session loses 0 names (155 of 276 sessions lose none): the cut
  is concentrated in busy sessions. 4 sessions have no name in the denominator (INFRA floor 35: pass at 276).
- K3's DEV reading (restriction-only over the null on 2-year history bars): holds on DEV.

## 3. The funnel: how many of the 25 remain flagged, shortable and with room left (names a session, 280 sessions)

| step | RDN950 at 09:51 (C2) | RDN1030 at 10:31 (C3) | KH04F at 09:51 (C4) |
|---|---|---|---|
| of the 25 down-moves, in the ranker's top 50 (no outcome) | 7.85 | 8.28 | 7.85 |
| a. with a reference and >= 1R of fall left after the entry open | **6.75** (C2a) | 7.07 | 6.70 |
| b. and not restricted at the entry | **5.99** (C2b) | 6.11 | 6.01 |
| c. and borrow ok: undated `etb` / 2026-10-07 snapshot backward (post hoc) | **5.06** / 5.57 (C2c) | 5.12 / 5.64 | 5.08 / 5.60 |
| d. and common stock (final count) | **4.86** / 4.87 (C2d) | **4.86** / 4.86 (C3) | **4.94** / 4.95 (C4) |
| final count with borrow ignored (restriction + common only) | 4.89 | 4.88 | 4.98 |

Day t of every count is 26 to 34 (counts, not tests); w/o best day and top 2 move each by under 0.1. Reading: of
25 catalogue down-moves a frozen list flags about 8, about 6.8 still have 1R left at the entry, the restriction
takes 0.77 of them (11%), and about 4.9 are left as takeable common stocks: **about one in five of the day's 25**.
The borrow step and the class step overlap heavily (most non-`etb` rows are funds or unclassified names), so the
final count barely depends on which borrow stand-in is used.

## 4. Trade form after costs (C-T1..T3; bar study; borrow = undated `etb`; rankers in-sample)

One short per event at the first bar open 09:51..09:55, stop 1R (0.25 × atr14), time exit at +89 minutes. Costs per
trade: LR8 3.17 bp = 0.043R; LR8-strict 0.098R; at the quote 0.247R. 9 of 14,000 top-50 events have no valid trade.

| row | cost | n | sessions | avg R | mean of sessions | avg R w/o best day | w/o top 2 | best-day share | day t | carry t | stop rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **C-T1** KH-06 form | LR8 | 10,581 | 280 | **−0.080** | −0.088 | −0.087 | −0.093 | n/a (total < 0) | −2.87 | −2.79 | 57.4% |
| | LR8-strict | | | −0.150 | −0.158 | −0.157 | −0.164 | n/a | −5.13 | −5.05 | |
| | at the quote | | | −0.284 | −0.290 | −0.291 | −0.297 | n/a | −9.45 | −9.25 | |
| **C-T2** takeable rows only | LR8 | 10,498 | 280 | **−0.079** | −0.087 | −0.086 | −0.092 | n/a | −2.84 | −2.75 | 57.4% |
| | LR8-strict | | | −0.149 | −0.157 | −0.156 | −0.162 | n/a | −5.08 | −4.99 | |
| | at the quote | | | −0.283 | −0.289 | −0.290 | −0.296 | n/a | −9.42 | −9.19 | |
| **C-T3** rows dropped (74 no reference, 9 restricted) | LR8 | 83 | 71 | −0.179 | −0.191 | −0.235 | −0.286 | n/a | −1.23 | −1.17 | 55.4% |
| | LR8-strict | | | −0.290 | −0.303 | −0.348 | −0.398 | n/a | −1.90 | −1.81 | |
| | at the quote | | | −0.369 | −0.388 | −0.424 | −0.475 | n/a | −2.48 | −2.31 | |

By 09:50 state (LR8 / LR8-strict avg R; a split of the counted rows): C-T1 up −0.092 / −0.160 (3,073 trades, 82
sessions), flat −0.078 / −0.152 (4,462; 115), down −0.071 / −0.137 (3,046; 83). C-T2 up −0.093 / −0.161, flat
−0.076 / −0.150, down −0.069 / −0.136. No state is positive. Green sessions (LR8): 36%.

**M4 (C-T2 − C-T1 per session): +0.001R (LR8), day t 1.02, 280 sessions — not shown on DEV**, and not measurable
here (limit 3). Gross of costs the form is −0.009R: there is no edge before costs either.

## 5. Other descriptive rows

| row | n | sessions | mean of sessions | pooled | w/o best | w/o top 2 | day t | 95% interval |
|---|---|---|---|---|---|---|---|---|
| **C5** C-T2 events whose name trips during the 90-minute hold | 10,498 (110 trips) | 280 | 1.08% | 1.05% | 1.02% | 0.97% | 8.05 | 0.82 .. 1.34 |
| **C6a** restricted top-50 names: resting sell at the entry bar's close traded through within 1 minute | 1,171 | 251 | 79.7% | 79.6% | 79.6% | 79.6% | — | 76.6 .. 82.9 |
| **C6b** the same within 15 minutes | 1,171 | 251 | 94.7% | 94.2% | 94.7% | 94.7% | — | 92.8 .. 96.6 |
| **C7** fall left, filled − unfilled (atr14) | 1,103 filled, 68 unfilled | 43 with both | **−0.300** | −0.320 | −0.317 | −0.331 | −3.77 (carry −4.22) | −0.456 .. −0.144 |

- C6: 1,171 restricted top-50 names (426 tripped before the entry, 384 carried, 361 opened under; 771 common).
  A resting sell at the last close is traded through almost every time: on this bar proxy the restriction
  changes HOW a short gets in, not whether. **Bound only (rule 26 fence): no entry rule, no proposal.** A through
  print is not a fill guarantee; the up-tick price test, queue and borrow are unseen.
- C7: filled names have 0.41 atr14 of fall left after the fill against 0.73 for the unfilled: the fills pick the
  bounces (adverse selection), as registered. Thin (limit 5).

## 6. POST HOC (counted, never finalists)

**PH1 / PH2 — paper R of the restricted rows themselves** (top-50 RDN950, common, undated `etb`, valid trade,
split by the new proxy at the entry; bar study, DEV):

| row | cost | n | sessions | avg R | mean of sessions | w/o best day | w/o top 2 | day t | carry t | stop rate |
|---|---|---|---|---|---|---|---|---|---|---|
| PH1 restricted at the entry (paper only) | LR8 | 769 | 223 | −0.099 | −0.175 | −0.118 | −0.134 | −2.62 | −2.62 | 65.1% |
| | LR8-strict | | | −0.147 | −0.223 | −0.166 | −0.182 | −3.33 | −3.33 | |
| | at the quote | | | −0.220 | −0.295 | −0.238 | −0.254 | −4.41 | −4.47 | |
| PH2 not restricted | LR8 | 10,507 | 280 | −0.079 | −0.087 | −0.086 | −0.092 | −2.84 | −2.76 | 57.4% |
| PH1 − PH2 per session | LR8 | 769 | 223 | — | −0.097 | −0.114 | −0.129 | −1.42 | −1.27 | |

Reading: on DEV the restricted rows are NOT where the paper short looks best; they are a little worse (inside
noise, t −1.4). **M4 leans "not shown"**: dropping untakeable rows does not lower this list's R. Best-day share
n/a (totals negative).

**2026-10-07 snapshot applied backward** (8 rows: C1, C2c, C2d, C3, C4, C-T2, C-T3, C5): in sections 2-3; C-T2
10,471 trades −0.079R LR8 (day t −2.83), C-T3 110 trades −0.162R (t −1.15), C5 1.07%.

## 7. Configurations scored

- PREREG lane-C rows: **14** (C1, C2a-d, C3, C4, C-T1, C-T2, C-T3, C5, C6a, C6b, C7), scored on DEV in **18
  forms** (C1, C2d, C3, C4 both restriction-only and with the undated `etb` stand-in).
- M4 per-session difference: 1 (part of the trade rows, counted).
- **Post hoc: 11** (8 rows with the 2026-10-07 snapshot backward; PH1, PH2, PH1 − PH2).
- **Total statistic rows scored by analyst C: 30.** Splits printed beside counted rows: 09:50 state × 3 trade
  rows (9, listed in PREREG; 6 more for the backward-snapshot C-T2 / C-T3); cost levels are columns of a row.
- No definition was changed after a DEV number was seen. One bug fixed before any number printed (session filter
  `block == "dev"`, lower case; the first run scored 0 rows).

## 8. FROZEN — what the holdout script must use for lane C (nothing left to choose)

Call `analyst_c_capture.score_lane_c(nm, ses, borrow_col, tag)` (file hash above) on frames it loads itself with
`analyst_c_capture.COLS` from `holdout_outcomes_names.parquet`, rows `in_uliq` only, `ses` = `sessions.csv`
indexed by session. (`analyst_c_capture.load` refuses holdout files on purpose.) Three calls:

| call | sessions | `borrow_col` | rows it delivers |
|---|---|---|---|
| **L** (primary) | Live tier, scored, with a dated snapshot = 52 (2026-10-06 out) | `"borrow_ok"` | **C1**, C2a-d, C3, C4, C-T1, C-T2, C-T3, M4, C5 |
| **R** (K3) | the 88 holdout sessions on 2-year history bars | `None` | C1 restriction-only (K3), funnel without the borrow step |
| **P** (bound) | all 141 holdout sessions, printed by tier and together | `None` | C6a, C6b, C7 |

Shown beside, labelled, no verdict: call L with `borrow_col=None` (restriction-only on the Live tier) and the 88
2-year sessions with `borrow_col="etb"` for the trade rows (undated flag).

Definitions (as coded):
- Universe: `in_uliq`. Lists: `top50` = 0 <= `rdn950_rk` < 50; 10:30 leg = `in_e1030` and 0 <= `rdn1030_rk` < 50;
  KH04F = 0 <= `kh04f_rk` < 50. Down list: 1 <= `dn950_rank` <= 25 (10:30 leg: `dn1030_rank`).
- Room left: `dn950_left_atr` >= 0.25 (10:30: `dn1030_left_atr`); missing (no entry bar) = not in the denominator.
- Restricted at the entry = `r_e` (09:51..09:55 entry bar open; 10:30 leg `r_e1030`). `TAKEABLE` = `ref_ok` and
  not restricted and `borrow_col` true (unknown / missing flag = not takeable). No reference = out of the C1
  denominator and the funnel, counted.
- **C1** per session = 100 × (denominator names not `TAKEABLE`) / (denominator names), denominator = `top50` and
  D950 and `ref_ok` and room left; sessions with an empty denominator dropped (floor 35). Value = mean of
  sessions; day t and carry t (Newey-West, 5 lags) against the 5-point null; best-day share = largest session's
  excess over 5 / summed excess; pooled beside. K1: >= 10 points and t >= 2.50. K2: w/o best day and w/o top 2
  over 5; best-day share < 50%. K3: call R mean > 5.
- **C2a-d** = mean names a session (sessions with zero included) of: denominator / and not restricted / and
  borrow / and `common`. **C3**, **C4** = step d for their list (steps a-c printed as parts of the row).
- **C-T1** = `top50` and `shortable950` and `ts_valid`; **C-T2** = C-T1 and `common` and `TAKEABLE`; **C-T3** =
  the rest of C-T1, with its reasons counted (restricted / no reference / borrow). R columns `ts_R_lr8` (headline),
  `ts_R_strict`, `ts_R_quote`; `ts_gross_R` for scale only. Per row: n, sessions, avg R, mean of sessions, avg R
  w/o best day and w/o top 2 (sessions ranked by total R), best-day share (n/a when the total is <= 0), day t,
  carry t, stop rate; split by `S950`. M4 = mean over sessions of (C-T2 session mean − C-T1 session mean),
  "holds" only if < 0 with |day t| >= 2.50, else "not shown".
- **C5** = per session share of C-T2 events with `m_e` <= `t10` <= `m_e` + 89.
- **C6** base = `top50` and `ref_ok` and `m_e` >= 0 and `r_e` (all classes; borrow not used). C6a filled =
  `c6_hi1` >= `c6_thr` (missing bar = not filled); C6b filled = `c6_mfill15` >= 0. Per-session fill rate, pooled beside.
- **C7** = per session mean of (`c_me` − `c6_lo_after_fill15`) / `atr14` over C6b-filled names minus mean of
  (`c_me` − `lo_after_me90`) / `atr14` over unfilled names; signed, not clipped; sessions with both groups only.
- Post hoc rows of section 6 are not re-scored on the holdout.

## 9. Caveats for the orchestrator

- DEV says the restriction-only cut is about 9 points (interval 7.8-10.8) on 2-year history bars, which
  understate trips; the Live-tier C1 adds the dated borrow flag and will be larger. The verdict hinges on the
  Live-tier K1 (52 sessions, MDE there will be several points: DEV sd 12.65 gives about 4.4 points at 52 sessions).
- The dated flag is one broker's morning reading; 4 snapshots were built at or after 09:50.
- C6 / C7 touch rule 26 ("limit-entry projects" are ask-first): description only.
