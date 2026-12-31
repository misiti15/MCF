Educational only — not financial advice

# KH-06 BUILD — big DOWN moves, 09:50 and 10:30 decision times: universe, lists, facts, forward outcomes

Built 2026-12-31 about 02:50-03:20 ET (market closed) by the data builder (PREREG.md section 9 "Builder").
**Nothing was scored: configurations scored so far = 0.** Only counts, shares of missing data and numerical
differences were printed. No recall, no membership rate by any feature or fact, no mean of a move or of an R was
computed or read. Sources: **2-year history bars** (`bars2y-2025-03` .. `bars2y-2026-10`, sessions to 2026-10-05)
and **Live session bars** (`bars-2026-10` .. `bars-2026-12`, from 2026-10-06), public release assets. This is a
bar study: not Live trades, not a 2-year backtest. **Alpaca requests: 2,697, all GET, news only** (02:55-03:16 ET,
at most 130 a minute, 0 rate-limit answers). **MarcoFlow requests: 0.** The locked block 2024-11-01..2025-02-28 was
not read (asserted in code: earliest bar stamp 2025-03-03 14:30 UTC, no `bars2y-2024-*` tag listed, no calendar
or news row dated before 2026-04-29).

**In plain words (problems first).**
1. **No hard INFRA floor fails** (section 3). infra_fail = false.
2. **Fewer ex-post up days in the HOLDOUT than PREREG estimated: 32 of 141, not about 41** (15 of them on Live
   session bars, as estimated). DEV-score has 54 of 175 (estimate 51). Ex-post up-day rows on the HOLDOUT are
   therefore thinner than planned; they are description only, so no verdict depends on them.
3. **Up-state mornings (the registered split `S950`) are as planned:** 52 DEV-score and 47 HOLDOUT sessions
   (floors 35 / 30). In the HOLDOUT only 11 of those 47 up-state mornings ended as an ex-post up day (counts in
   `build/daystate_counts.json`): the decision-time state and the ex-post type are different things, as PREREG
   says. Whether a state forecasts the close is KQ-14's question and is not answered here.
4. **Three things PREREG lists were not built as columns; the nearest honest thing is in the file and flagged.**
   (a) Lane C's floors count events in the top 50 of RDN950. That list does not exist at build time: the counts
   below are for ALL eligible rows, and analyst C must re-count on the list. (b) Matched controls (lane B) and
   the matched random short (lane C) are left to the analysts; the matching bins are in the file. (c) The
   "shadow fills B" line is not a column; LR8, LR8-strict and at-the-quote are.
5. **News stamps are only partly live.** Headline fact F3 exists for all 141 HOLDOUT sessions, but only 44
   sessions (from 2026-10-19) count as live-ingested (floor 35: pass). The 2026-10-19 session's window starts
   Friday 2026-10-16 16:00, so its weekend part was still back-filled. 99.3% of stamps sit on a half-hourly
   sweep grid. **The earnings calendar is built from the same feed**, so F1 on the 97 earlier sessions also
   rests on back-filled stamps.
6. **Price basis changes at the tier seam** (as in KH-04 / KH-05): on 2026-10-06 four eligible names open 50% or
   more away from the 2-year tier's prior close (BITO, QID, RWM, SNDK) and are held out for 15 sessions. The 17
   sector funds and SPY open within 1.1% of their prior close that day: the sector legs are not affected.
7. Sector map: 76.3% of DEV and 78.4% of HOLDOUT name-sessions have a sector fund (floor 60%: pass); among
   common stocks 93.9% / 91.9%. Funds and names outside the 1,156-name map are unmapped: `rs_sec` and `sec_mv`
   are missing there (ranked 0.5, as PREREG says).
8. Sessions match PREREG exactly: 25 warm-up, **280 DEV** (100 fit / 5 inner purge / 175 score), 5 purge,
   **141 HOLDOUT** (88 + 53 by tier). KH-04's eligible rows are reproduced to the row: 296,363 DEV / 164,756
   HOLDOUT / 472,227 in all.
9. Checks passed: seam / look-ahead at both decision times (0 of 4,326,721 feature cells changed), 22 rows
   recomputed with separate code (largest relative difference 7e-15), 10 rebuilt lists identical, LR8 equal to
   `mcf.costs`, every calendar and news row stamped before the decision it is attached to.
10. Rebuilt down list against the stored Live Move Hunt catalogue (names only): **88.9%** of stored down rows
    decided at or after 09:50 are in the rebuilt D25_950 (bar 55%: pass).
11. Housekeeping: the scratch folder stood at 4.1 GB for about 3 minutes before the window files were trimmed
    (now 3.5 GB, limit 4 GB). One check process was killed for memory and re-run alone; no data file was touched
    by it.

**Analysts: open only the `*_dev.parquet` files before the freeze.** The un-suffixed files, `*_holdout.parquet`,
`catalyst06_holdout.parquet` and `build/daytype_holdout.csv` hold HOLDOUT targets, outcomes and day types.
`build/daytype_holdout.csv` is opened ONLY by the holdout script. Warm-up 2 and purge rows are in the
un-suffixed files only.

## 1. Files (scratch `/home/user/kh06-scratch`, not in git; 3.5 GB including a 0.5 GB venv)

| file | rows (dev / holdout; warm-up 2 + purge only in the full file) | sha256 (first 12): full / dev / holdout | what |
|---|---|---|---|
| `universe06*.parquet` | 472,227 (296,363 / 164,756; 4,891 + 6,217) | `71df7052d70a` / `d07b84f4e027` / `3b2509b09961` | one row per eligible name-session E950(s), 360 columns |
| `dnlist950*.parquet` | 10,775 (7,000 / 3,525) | `853e26bfc18e` / `2feacf78dd16` / `56b8fc672185` | D25_950: ranks 1-25 per session |
| `dnlist1030*.parquet` | 10,775 (7,000 / 3,525) | `6c1ee8a7ceba` / `7b5f6b91f986` / `236e9ae01639` | D25_1030 |
| `uplist950*.parquet` | 10,775 (7,000 / 3,525) | `0960de3c35f5` / `f186c4f366d3` / `b049703e2ee8` | U25_950 (negative control) |
| `uplist1030*.parquet` | 10,775 (7,000 / 3,525) | `1cd949aae38a` / `48f119b9909f` / `7cb203f95491` | U25_1030 |
| `catalyst06_holdout.parquet` | 164,756 (HOLDOUT only) | `cd7b98177db6` | F1, F2, F3, earnings marks, placebo P1 inputs |
| `news_all.parquet` | 132,519 items | `e52195a14671` | Alpaca news 2026-04-29..12-24 for 1,783 names (all HOLDOUT E950 names) |
| `daily/`, `catraw/`, `spy/`, `r06/`, `win/`, `w1030/win12/`, `meta/` | 457 sessions | | reduced packs (KH-04's reduce + the 10:29 facts, anchored moves, minute windows for both entries) |

In git (this run folder):
- `code/build_kh06.py` sha256 `cbeab42ae28911720b95a2a51a283247f00f0eb2c872a39227e548896fb320e9`
- `code/check_build06.py` sha256 `9de406774536800f12a55bdf9849c06ff75f05900e6d97cbe2f41d7770636dd5`
- `build/sessions.csv` (457 rows; KH-05's 14 columns unchanged + `spy_ret_950`, `spy_ret_1030`, `S950`, `S1030`,
  `ORH1030`, `br950_share`, `BR950` for all good sessions; `expost_ret`, `expost_type` for DEV sessions ONLY)
- `build/daytype_holdout.csv` (141 rows: `session, tier, expost_ret, expost_type`; **holdout script only**)
- `build/daystate_counts.json` (session COUNTS: decision-time state against ex-post type, by block and tier)
- `build/sector_coverage.json`, `build/build_counts.json` (`feature_cols`: `at950` 129 columns, `at1030_extra`
  95 columns, and the four ranker input lists `RSF950`, `RDN950`, `RSF1030`, `RDN1030`), `build/catalyst_counts.json`,
  `build/check_build.json` (every check and count below).
- Reused unchanged by import: `build_kh05.py` (`f3f346fa95eb`: `cat_raw`, `add_half_spread`,
  `add_costs_trades12`, `add_survival`), `build_kh04.py` (`1424a119b049`: reduce of the 09:50 facts, session
  table, daily features, beta, E(s), `add_outcomes`, `add_costs_trades`, ranks, `write_split`), `build_kh03.py`
  (`098fa8d2e2b9`: listing, download, footer check, grid loader, LR8 helpers), KH-02's `build_news.py`
  (`64fc951ec8a1`: the GET-only news pull). No new simulator.

Re-run (reduce 8 minutes in 4 shards, assemble 1.5 minutes, news 21 minutes, checks about 15 minutes):
```
C=research/kestrel/runs/2026-12-31-KH-down-moves-up-days/code; S=/home/user/kh06-scratch
N=research/kestrel/runs/2026-12-28-KH-midsession-news/code
python3 -m venv $S/venv && $S/venv/bin/pip install numpy pandas pyarrow pyyaml scikit-learn scipy requests; PY=$S/venv/bin/python
$PY $C/build_kh06.py list --out $S
for i in 0 1 2 3; do $PY $C/build_kh06.py reduce --out $S --shard $i/4 & done; wait
$PY $C/build_kh06.py assemble --out $S && $PY $C/build_kh06.py prune --out $S
# news: ONLY outside 09:25-16:05 ET. extra_symbols.txt = the HOLDOUT E950 names; then write
# news_raw/pulled_symbols.json = the 1,021 lab names + news_raw/x_symbols.json
$PY $N/build_news.py pull --out $S --extra $S/meta/extra_symbols.txt && $PY $N/build_news.py split --out $S
$PY $C/build_kh06.py catalyst --out $S
$PY $C/check_build06.py --out $S --only counts,structure,dead,overlap,catalyst,indep
$PY $C/check_build06.py --out $S --only seam --shard 0/2; $PY $C/check_build06.py --out $S --only seam --shard 1/2   # one at a time: 7 GB each
```
Environment: Python 3 venv, pandas 3.1.2, numpy 2.6.0, pyarrow 27.0.0.
Load: `pd.read_parquet("/home/user/kh06-scratch/universe06_dev.parquet")`; feature lists
`json.load(open("build/build_counts.json"))["feature_cols"]`.

## 2. Sessions and day states (counts only)

| block | dates | good sessions | not good |
|---|---|---|---|
| warm-up 1 / 2 | 2025-03-03..03-28 / 03-31..04-04 | 20 / 5 | warm-up 2 rows in the full file only |
| **DEV** fit / inner purge / score | 2025-04-07..2026-05-21 | **280** = 100 / 5 / 175 | half-days 2025-07-03, 2025-11-28, 2025-12-24 |
| purge | 2026-05-22..05-29 | 5 | rows in the full file only |
| **HOLDOUT** | 2026-06-01..2026-12-23 | **141** (88 + 53 by tier) | half-day 2026-11-27; short packs 2026-12-02, 2026-12-15 |

457 packs read, 451 good. The 2026-12-24 pack and every later one were not opened.

**Session counts by state (rows) and block.** Ex-post type is known only at 16:00 and is description.

| block | sessions | ex-post up / flat / down | `S950` up / flat / down | `S1030` up / flat / down | `BR950` true | `ORH1030` true |
|---|---|---|---|---|---|---|
| DEV-fit | 100 | 34 / 42 / 24 | 29 / 42 / 29 | 37 / 37 / 26 | 35 | 34 |
| DEV-score | 175 | 54 / 86 / 35 | 52 / 69 / 54 | 67 / 59 / 49 | 64 | 62 |
| HOLDOUT | 141 | 32 / 70 / 39 | 47 / 50 / 44 | 42 / 55 / 44 | 46 | 32 |
| - 2-year history bars | 88 | 17 / 47 / 24 | 25 / 37 / 26 | 25 / 36 / 27 | 27 | 22 |
| - Live session bars | 53 | 15 / 23 / 15 | 22 / 13 / 18 | 17 / 19 / 17 | 19 | 10 |

Up-state mornings that ended as an ex-post up day: `S950` 19 of 52 (DEV-score), 11 of 47 (HOLDOUT); `S1030` 36 of
67, 16 of 42. Full cross-tables: `build/daystate_counts.json`.

## 3. Counts against the INFRA floors (PREREG section 8)

| floor | value | limit | result |
|---|---|---|---|
| DEV-fit / DEV-score / HOLDOUT good sessions | 100 / 175 / 141 | 90 / 150 / 120 | pass |
| eligible names E950 a session, median (lowest) | DEV 1,037.5 (860); HOLDOUT 1,163 (1,035) | >= 800 | pass |
| scored sessions with 25 + 25 list names | 421 of 421 at 09:50 and at 10:30 (also the % list and DAYDN) | all | pass |
| E950 rows lost to the 10:30 coverage rule | DEV 3,964 of 296,363 (1.34%); HOLDOUT 1,979 of 164,756 (1.20%) | <= 10% | pass |
| earliest time stamp | 2025-03-03 | >= 2025-03-01 | pass |
| a feature changes when later bars or sessions are removed | 0 cells | 0 | pass |
| A3 / W6: up-state (`S950`) sessions | DEV-score 52; HOLDOUT 47 (25 + 22 by tier) | >= 35 / 30 | pass |
| sector-mapped share of E950 name-sessions | DEV 76.3%; HOLDOUT 78.4% | >= 60% | pass |
| any of the 17 funds missing | 0 of 431 sessions for every fund, both decision times | <= 5% | pass |
| B1: HOLDOUT sessions with >= 3 bad-earnings marks | 66 (38 + 28 by tier) | >= 60 | pass (thin margin) |
| B1: marked name-sessions | 836 (779 in the 66 sessions) | >= 600 | pass |
| F1 / F2: HOLDOUT sessions inside the calendar's range | 141 | >= 100 | pass |
| F3: live-ingested sessions | 44 (from 2026-10-19) | >= 35 | pass |
| lane C: shortable events | all eligible rows: 135,474 DEV-score / 118,569 HOLDOUT shortable rows with a valid trade; C1 takes at most 50 a session = 8,750 / 7,050 | >= 2,000 / 1,500 | reachable; **analyst C counts on the top 50** |
| lane C: dropped for no entry / no exit | all eligible rows: 0.10% DEV-score, 0.07% HOLDOUT (09:51); 0.05% / 0.06% (10:31) | <= 10% of the top 50 | pass on all rows; **analyst C re-counts** |
| lane C: without a matched control | not built here | <= 20% | **analyst C counts** |
| overlap with the stored catalogue | 88.9% | >= 55% | pass |

**Other facts (no outcome used).**
- Rows: DEV 296,363 (fit 94,088 / inner purge 4,678 / score 197,597); HOLDOUT 164,756 (102,872 on 2-year history
  bars + 61,884 on Live session bars). 2,033 distinct names. E1030 a session: median 1,022 DEV / 1,150 HOLDOUT.
- Distinct names on the two 09:50 lists together: 31 to 50 a session (a name can be on both sides).
- Entry minute, scored rows: 09:51 on 448,661; 09:52 9,796; 09:53 1,870; 09:54 494; 09:55 167; none 131.
  10:31 on 448,006; 10:32 10,354; 10:33 1,908; 10:34 532; 10:35 182; none 137.
- Missing feature cells: 0 in F9, T3 and 9 of the 11 ranked side facts; `rs_sec` and `sec_mv` are missing on the
  105,947 unmapped scored rows (23.0%). Beta set to 1.0: 11,542 scored rows.
- Class not in `classes.csv`: 63,493 scored rows (13.8%). Common stock: 211,057 DEV / 122,036 HOLDOUT. Leveraged
  / inverse: 10,693 / 7,170. Easy to borrow: 240,484 / 139,517. Restricted at 09:50 (`ssr_f`): 6,735 / 4,939; at
  the 09:51 entry: 6,755 / 4,953; at 10:30: 7,303 / 5,440; at the 10:31 entry: 7,317 / 5,448.
- Name-sessions with each fact at 09:50 (scored rows): F4 7,931; F5 8,979; F6 11,597; F7 14,692; F8 67,150; F9
  33,441; F10 228,880; F11 129,671; F12 128,026; F13 17,863; F14 11,674; F15 81,118.
- HOLDOUT catalyst rows at 09:50: F1 1,714 (BMO 744, AMC 775, INTRADAY 184, NONTRADING 11) on 120 sessions; bad
  marks 836, good marks 877; F2 16,974 (peer-map grouping 13,788); F3 42,750, of them 13,570 on live-ingested
  sessions. Placebo P1 marks (calendar shifted 5 sessions): 877.
- Half-spread: 0 rows without a value.

## 4. Columns of `universe06*.parquet` (one row = one eligible name on one session)

Minutes count from 09:30 (`m` 20 = the 09:50 bar, 21 = 09:51, 60 = 10:30, 61 = 10:31, 384 = 15:54). Bar stamps are
bar STARTS. ATR units = divided by `atr14` (dollars). `c` = `c950` (the 09:49 close) or `c1029`; pc = `prev_close`.

**Keys and flags.** `session`, `symbol`, `gidx`, `split` (`warmup2` / `dev` / `purge` / `holdout`), `dev_part`
(`fit` / `inner_purge` / `score`), `tier` (`2y` = 2-year history bars, `live` = Live session bars), `shock`,
`hist_gap`, `kind`, `class_known`, **`common`** (`kind` = STOCK), `lev_inv` (LEVLONG or INVERSE), `etb`,
`elig95`, `sector` (one of 17 funds or `unmapped`), `sec_mapped`. Flags are never filters.

**Known at 09:50:00 (`feature_cols.at950`, 129 columns; the seam check covers exactly these).**
- Prior daily rows (KH-04): `n_daily`, `prev_close`, `prev_gidx`, `prev_is_lag1`, `span20`, `atr14`, `adv20`,
  `tr_prev`, `tr5_prev`, `dv_prev`, `vol20_mean20`, `low_prev`, `close_prev2`, `beta`, `beta_n`, `one_r`
  (= 0.25 x atr14), `ssr_prev`; new: `close_prev6`, `vol_prev`, `volm20_prev`, `pd_vr` (= `vol_prev` / `volm20_prev`).
- The 09:30-09:49 bars: `n20`, `has_late5`, `m_o930`, `o930`, `hi20`, `lo20`, `vol20`, `tpv20`, `c950`, `vwap`,
  `gap_signed`, `fo20_signed`, `ret_pc` (= ln(c950 / pc)), `sec_ret` (the mapped fund's ln(c950 / its prior
  close)), `spy_ret` (SPY's the same).
  **`spy_ret` is from the prior close; the day state `S950` in `sessions.csv` is from the 09:30 open.**
- **F9** raw: `atr_pct`, `ladv`, `prng`, `rr5`, `pdv`, `gap`, `or20`, `rvol20`, `fo20` (KH-04's values).
- **S12** raw: `gap_s`, `mo_s`, `rs_spy`, `rs_sec`, `sec_mv` (%), `tide`, `pd_ret`, `pd_drop`, `ru5`, `vw_s`,
  `lo_d` (PREREG section 5 formulas), and binary **`ssr_f`** (not ranked).
- **Ranker inputs at 09:50: `<f>_pr`** for the 20 ranked features = percentile in (0, 1) among E950(s)
  ((average rank − 0.5) / n; missing -> 0.5), and `<f>_miss`. Signed features keep their order: a low rank = weak.
- **Facts F4-F15 at 09:50: `F4_950` .. `F15_950`** (booleans; False where an input is missing).
- Matching bins: `or20_q5` (0-4), `atr_t3`, `ladv_t3` (0-2), all floor(k x percentile); `n_E950`.

**Known at 10:30:00 (`feature_cols.at1030_extra`, 95 more columns).**
- `in_e1030` (>= 45 bars 09:30..10:29 and a bar starting 10:25..10:29), `n_E1030`, `n60`, `has_late5_60`,
  `hi60`, `lo60` (09:30..10:29), `hi40`, `lo40` (09:50..10:29), `vol60`, `tpv60`, `c1029`, `m_c1029`,
  `vwap_1030`, `norm_vol60`, `ret_pc_1030`, `sec_ret_1030`, `spy_ret_1030`.
- S12 at 10:29: `mo_s_1030`, `rs_spy_1030`, `rs_sec_1030`, `sec_mv_1030`, `tide_1030`, `vw_s_1030`,
  `lo_d_1030`, `ssr_f_1030` (`gap_s`, `pd_ret`, `pd_drop`, `ru5` do not change).
- **T3**: `rng_1030`, `rng_40`, `rvol_1030`; the two extra signed facts `mv950_s`, `orl_s`.
- **Ranker inputs at 10:30: `<f>_pr1030`** for F9, T3, the 11 ranked side facts and `mv950_s`, `orl_s` =
  percentile among **E1030(s)** (empty outside E1030); `<f>_miss1030`. For a side fact that changes during the
  morning, `<f>_pr1030` ranks the `<f>_1030` value.
- `F4_1030` .. `F15_1030`; bins `or20_q5_1030`, `atr_t3_1030`, `ladv_t3_1030` (−1 outside E1030).

**Ranker column lists** (`build/build_counts.json` `feature_cols`): `RSF950` = 9 columns; `RDN950` = 21 (9 + 11
ranked + `ssr_f`); `RSF1030` = 12; `RDN1030` = 26 (12 + 11 + 2 + `ssr_f_1030`).

**NOT known at the decision — targets.**
- **`y_dn950`**, `y_up950` (top 25 among E950, decision points 09:50..15:30), **`y_dn1030`**, `y_up1030` (top 25
  among E1030, 10:30..15:30), `y_dn950_pct`, `y_up950_pct` (ranked by the best move as a fraction of the decision
  price). Ranks `dn950_rank`, `up950_rank`, `dn1030_rank`, `up1030_rank`, `dn950p_rank`, `up950p_rank` (0 =
  unranked). Moves: `a950_mv_u/d` ($), `a950_mv_u/d_atr`, `a950_mv_u/d_pct`, `a950_mdec_*` (decision minute),
  `a950_mext_*` (minute of the extreme), `a950_decpx_*`, `a950_extpx_*`; the same with `a1030_`; `a950p_mv_u/d`.
- **DAYDN** (description): `daydn_atr` = (`o930` − `today_low`) / atr14, `daydn_rank`, `y_daydn`, `m_daylow`.
  Share of that fall already made: `dd_made950`, `dd_made1030` (at the 09:49 / 10:29 close: the registered
  reading) and `dd_made950_lo`, `dd_made1030_lo` (at the low so far).
- `dn950_left_atr`, `dn1030_left_atr` (BT, K2) = (entry open − the label's low) / atr14 when that low is at or
  after the entry bar, 0 when the label's low came before the entry bar, empty without an entry. In R: x 4.

**NOT known at the decision — outcomes.**
- Today's daily bar: `today_open/high/low/close/volume/dv/n_bars`.
- 09:51 entry: `m_e`, `p_e` (open of the first bar starting 09:51..09:55; −1 / empty = dropped), `lo_pre_e`,
  `px90`, `mx90` (close and minute of the last bar starting <= entry + 89, which must start within the last 5
  minutes of that window), `spy_e`, `valid90`, `lr90`, `spy_lr90`, `raw90`, `adj90` (SPY-beta-adjusted, ATR
  units, UNSIGNED = long direction). 10:31 entry: the same names with `_1030`.
- Entry-time restriction flags: `ssr950` (prior-session trigger, or today's low before the 09:51 entry bar
  <= 0.90 x pc: uses the 09:50 bar, so it is NOT a 09:50 feature), `ssr1030`. **`shortable950`**,
  **`shortable1030`** = `common` and `etb` and not restricted at that entry.
- Costs at the entry price: `cost_lr8_bp`, `cost_strict_bp`, `cost_quote_bp` (= LR8 + 2 x `hs_x_bp`), the same in
  R (`cost_*_R`); `hs_x_bp`, `px_bucket`, `adv_t` (KH-04 skeptic's 11:21 half-spread table). `_1030` versions.
- Trade form (engine label **"KH-04 bar-return event study with costs"**; not the MCF backtest engine, not
  Live): short `ts_*`, long `tl_*` (drift check): `valid`, `stopped`, `gross_R`, `R_lr8`, `R_strict`, `R_quote`,
  `stop_min`, `fill`; `_1030` versions for the 10:31 entry. 1R = 0.25 x atr14; 1R stop on 1-minute highs / lows
  from the entry bar, stop first, gap through -> the bar open; no target; exit at 90 minutes. Only this exit is
  in the file.
- `in_last20_packs` (DA14; uses LATER packs: never a feature).

**List files**: `split, session, tier, symbol, side, rank` (1-25), `move_atr`, `move_pct` (fraction), `m_dec`,
`m_ext`, `dec_px`, `ext_px`, `atr14`, `adv20`, `kind`, `common`, `lev_inv`, `n_E`.

**`catalyst06_holdout.parquet`** (HOLDOUT only, key `session, symbol`; windows = [prior pack session 16:00 ET,
the decision)): `earn_cal_covered`; `F1_950`, `F1_1030`, `f1_ts_*` (latest event stamp in the window);
`earn_bad_950` (F1 and c950 < pc), `earn_good_950`, `earn_bad_1030`, `earn_good_1030` (E1030 rows only);
`F1_*_shift5`, `earn_bad_*_shift5`, `earn_good_*_shift5` (placebo P1: the name's F1 of 5 good sessions earlier with
today's price side); `F2_950`, `F2_1030` (no F1, sector-mapped, and at least one E950 / E1030 name of the same
`sector` has F1 and trades >= 1 atr14 under its prior close), `F2_*_npeers`; `F2pm_950`, `F2pm_1030`,
`F2pm_*_npeers` (the same with the peer map's fund as the group: **one descriptive row only**), `peer_grp`;
`F3_950`, `F3_1030`, `f3_n_*` (items), `f3_ts_*`, `news_live` (session >= 2026-10-19), `news_pulled` (true on
every row).

Costs, stated with every after-cost number: **LR8** = entry 1 bp + market exit max($0.01, 1 bp) + SEC + TAF +
CAT (`mcf/costs.py` formulas, dated rates from `config/default.yaml` `costs.live_model`). **LR8-strict** =
2 x ($0.01 + 1 bp) + 1.4 bp. **At the quote** = LR8 + 2 x `hs_x_bp`. A stopped trade pays max($0.02, 4 bp of the
fill): in place of the market-exit slip under LR8, on top under LR8-strict.

## 5. Checks (`build/check_build.json`)

| check | result |
|---|---|
| Seam / look-ahead, 09:49 / 09:50 and 10:29 / 10:30 | **PASS.** 11 sessions re-downloaded (6 DEV, 5 HOLDOUT, 3 on Live session bars, incl. 2025-04-07 and the first Live session). At EACH decision time: (a) every bar starting at or after the decision removed: 0 changed fact cells, 0 label cells left. (b) Later bars removed for half of the names and changed for the other half, every later session removed, whole universe rebuilt: **0 of 4,326,721 feature cells changed** (129 columns at 09:50, 224 at 10:30), while 46-50 target rows a session did change; 0 cells changed in earlier rows (features and targets). (c) Every bar before the anchor removed except the decision reference: 0 label cells changed; 09:51 and 10:31 entries and exits unchanged. The stored reduce files reproduce exactly; `cat_raw` with KH-04's window equals KH-04's catalogue. |
| Independent recomputation | **PASS.** 22 rows (11 on 2025-10-22, 2-year history bars; 11 on 2026-11-12, Live session bars; down-list, up-list, leveraged, unmapped, restricted, stopped and unstopped rows), 77 fields each (prior close, ATR14, the prior-row facts, every S12 fact at both times, T3, six facts, moves at both anchors in ATR and %, DAYDN, both entries, exits, short and long trade form gross / LR8 / strict / quote) with separate pandas / loop code: largest relative difference 7.3e-15. All ten top-25 lists of both sessions rebuilt for the whole universe: **0 names differ**. Beta and the eligible set are KH-04's code and were taken as given. |
| INFRA floors | PASS for every floor checkable at build (section 3); three lane-C counts are the analyst's. |
| Structure | 0 duplicate rows; 0 rows in excluded or warm-up 1 sessions; 0 rows before 2025-03-03; last session 2026-12-23; every dev copy ends 2026-05-21, every holdout copy starts 2026-06-01; no ex-post column in any parquet; `sessions.csv` has no ex-post type outside DEV. |
| Clock | Entries 09:51..09:55 and 10:31..10:35 only; 0 exits or stops outside entry..entry + 89; SPY has a bar at every entry minute. List decisions 09:50..15:30 (10:30..15:30), 0 extremes before the anchor or after 15:54; the 10:29 reference is never older than 10:25. |
| Percentiles (scipy, 12 sessions, both rank sets), quote formula | largest gap 0. |
| LR8 against `mcf.costs.lot_costs` | PASS, largest gap 6e-17 a share; 600 unstopped shorts re-costed through `mcf.costs`: 9e-16 R. LR8-strict: 0 gap. |
| E950 rows against KH-04's BUILD | 296,363 DEV / 164,756 HOLDOUT / 472,227 in all: equal. `sessions.csv` keeps KH-05's 14 columns unchanged. |
| Catalyst stamps (separate code, all 164,756 rows) | **PASS.** F1 and F3 re-derived per session from the raw stamps: 0 rows differ; 0 attached stamps at or after the decision; marks and F2 re-derived: 0 rows differ. 0 calendar rows in the locked block; 0 news rows before 2026-04-29 UTC. |
| Stored catalogue (names only; rows after 2026-12-23 skipped unread) | Set `all` (20 common sessions, 2026-10-29..12-01): 189 stored down rows decided at or after 09:50; 168 are in D25_950 = **88.9%** (the 21 misses are all names outside E950). At 10:30: 96 of 108 = 88.9%. Set `lite-1m`: 103 of 118 = 87.3%. Both together: 271 of 307 = 88.3%. Set `tradable`: 133 of 196 = 67.9%. |
| Dead tickers | 1,301 names were eligible in the first 60 scored sessions; 19 (1.5%) are absent from every pack of the last 60. 126 ever-eligible names are absent from the last 20 good packs (6,621 DEV rows, 1,582 HOLDOUT rows). The 2-year history tier is survivor-biased, which likely UNDERSTATES down-moves. |

## 6. Tier seam: 2-year history bars -> Live session bars at 2026-10-06

| | last 10 sessions on 2-year history bars | first 10 sessions on Live session bars |
|---|---|---|
| pack symbols a session | 4,868-4,956 | 4,778-4,915 |
| eligible names E950 (E1030) a session | 1,070-1,140 (1,061-1,130) | 1,086-1,150 (1,077-1,143) |
| sector-mapped share | 83.8%-84.5% | 81.8%-84.2% |
| `hist_gap` rows a session | 4-13 | 4-12 |
| eligible rows opening 10% or more from the prior close | 0-8 | 0-18 |

Price-break names on 2026-10-06: BITO 0.50x, RWM 0.50x, QID 0.25x, SNDK 7.98x of the prior close; each is held
out for 15 sessions. The 17 sector funds and SPY open at 0.993x-1.011x of their prior close that day. A basis
change below 10% (a dividend adjustment) would not be seen; it would touch `gap_s`, `rs_spy`, `rs_sec`, `pd_ret`
on 2026-10-06 only. ATR14, ADV20, beta and the volume norms of the first 14-60 Live sessions reach back across
the seam.

## 7. Build choices (each one a reading of PREREG, none a change of a threshold)

1. **Decision references**: `c950` = close of the last bar starting <= 09:49 (never older than 09:45); `c1029`
   the same for 10:29 (never older than 10:25 inside E1030).
2. **"Prior session" facts use the symbol's own prior daily rows** on good sessions (as KH-04 does): `pd_ret` =
   (pc − `close_prev2`) / atr14; `ru5` = (pc − the close 5 rows before the prior one) / atr14. For a name with no
   pack gap these are the prior sessions; `hist_gap` rows (1.1% DEV, 1.5% HOLDOUT) mix non-consecutive sessions.
3. **`pd_drop` volume ratio**: prior row's volume / the mean volume of the 20 rows before it (>= 15 needed; 0
   missing cells resulted).
4. **VWAP** uses the typical price (H+L+C)/3, as `mcf.features.vwap`.
5. **Fund legs** = ln(fund close at the decision / fund prior close); a fund session with a price break would be
   set missing (none occurred).
6. **`rvol_1030` norm** = mean 09:30-10:29 volume over the symbol's prior 20 daily rows (KH-05's noon rule).
7. **`ssr_f` / `ssr_f_1030`** use only bars before the decision. The entry-time flags `ssr950` / `ssr1030`
   also use the 09:50 / 10:30 bar and are not features.
8. **Facts are False where an input is missing** (F8, F9 on unmapped names): use `sec_mapped` to restrict.
9. **F2 peers are E950 (E1030) names of the same session and `sector`**; a name with its own F1 is never F2.
10. **Catalyst windows start at 16:00 of the prior PACK session**, good or not (after the 2026-11-27 half-day
    the window still starts at 16:00).
11. **S950 / S1030** use simple returns from SPY's 09:30 open; `BR950` = share of E950 names with `c950` above
    `o930`, above 55%. Thresholds as registered.
12. **DAYDN** uses the first open of 09:30..09:49 and the low of the whole session.
13. **10:31 trade form** = `build_kh05.add_costs_trades12` on stored windows 10:31..12:04 whose cells after
    entry + 89 minutes are blanked, with the 90-minute exit price in the place of the CLOSE exit; the 09:51 form
    = `build_kh04.add_costs_trades`. The separate-code check covers both.
14. **At the quote** = LR8 + 2 x `hs_x_bp` on every trade, stopped or not (as KH-05).
15. **List files hold ranks 1-25 only** (PREREG); deeper ranks are in the universe file.

## 8. Problems and things analysts must know

- **The full file holds the holdout.** DEV work reads `*_dev.parquet` only. `catalyst06_holdout.parquet` and
  `build/daytype_holdout.csv` are for the one holdout script.
- **`build/daystate_counts.json` shows HOLDOUT session counts by ex-post type** (PREREG asked for them before any
  score). They are counts of SPY sessions, not of any target.
- **Use `feature_cols`.** Everything from `today_*` on in section 4's "NOT known" lists is an outcome or uses
  later data, including `ssr950`, `ssr1030`, `shortable*`, `in_last20_packs`, `dd_made*`, `dn*_left_atr`.
- **The 10:30 leg must be restricted to `in_e1030` rows** and use the `_pr1030` columns.
- **Lane C floors are not final** (section 3): count events, drops and unmatched events on your own top 50.
- **`adj90` and `raw90` are unsigned**; the trade forms are per direction (`ts`, `tl`).
- **Shadow fills B is not a column.** KH-05's costs skeptic formula (quote + max($0.02, 2.0 x 3.6 bp) at the
  entry + 3 bp of the fill more on a stop) can be applied to `ts_R_quote`.
- **Borrow flag and fund class are a December 2026 snapshot**; 13.8% of rows are names not in the file (`etb`
  false, `common` false, `lev_inv` false). The same snapshot defines F12, F13, F15.
- **`hs_x_bp` is the 11:21 sample of KH-04's repeat names**, applied to 09:51 and 10:31: it understates the
  spread at those times. HOLDOUT rows use the HOLDOUT table.
- **Sector map**: 23% of rows unmapped (funds, newer listings, names outside the 1,156-name fit). The map's
  window 2023-10..2024-09 is before every session used and before the locked block.
- **Earnings calendar**: 82.5% of dates found (its own note); stamps come from the news sweep. INTRADAY events
  (184 F1 rows at 09:50) are in a window only when stamped before the decision.
- **News**: all items are from one source, single-symbol; items stamped after 2026-12-23 16:00 are in
  `news_all.parquet` (the pull's fixed end is 2026-12-24) but are attached to no session.
- **Survivorship**: section 5. The Live session tier (last 53 HOLDOUT sessions) is the cleaner universe.
- **Short-sale restriction** flags are a price-rule proxy from bars, not the exchange's list.
- REGISTRY.md, KNOWLEDGE.md, the backlog, the ledger and every config were not touched by this stage.
