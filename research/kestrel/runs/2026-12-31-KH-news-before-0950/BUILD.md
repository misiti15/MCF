Educational only — not financial advice

# KH-10 BUILD — news before 09:50 as a "who is in play" tag: universe, mover lists, headline facts

Built 2026-12-31 about 20:50-21:20 ET (market closed) by the data builder (PREREG.md section 9 "Builder").
**Nothing was scored: configurations scored so far = 0.** Only counts, shares of missing data and numerical
differences were printed. No recall, no mover rate by any fact, no mean of a move was computed or read.
Sources: **2-year history bars** (`bars2y-2025-03` .. `bars2y-2026-10`, sessions to 2026-10-05, warm-up and the
pre-live fit only) and **Live session bars** (`bars-2026-10` .. `bars-2026-12`), public release assets; **Alpaca
news, live-ingested stamps only**. This is a bar study: not Live trades, not a 2-year backtest, not a Session
replay. No trade form is built, so no R and no cost line appears (LR8 applies to any trade number added later).
**Alpaca requests: 828, all GET, news only** (21:01-21:07 ET, limit 130 a minute, 0 rate-limit answers).
**MarcoFlow requests: 0.** GitHub: 46 REST calls listing release assets, 457 pack downloads, 24 pack re-downloads
for the seam check. The locked block 2024-11-01..2025-02-28 was not read (asserted in code: earliest bar stamp
2025-03-03 14:30 UTC, no `bars2y-2024-*` tag listed). No session after 2026-12-23 was opened (asserted: the
asset NAMES of 2026-12-24..12-31 are in the listing, no such file was downloaded).

**In plain words (problems first).**
1. **One INFRA floor fails as it is written; every other floor passes.** PREREG section 8: "any scored session
   with fewer than 40 target names". DEV session **2026-10-30 has 39** (its two lists are full, 25 up + 25 down,
   but 11 names are on both and a name counts once). The 24 HOLDOUT sessions have 41 to 50; the other 15 DEV
   sessions 40 to 50. The builder does not re-read a registered floor: **infra_fail = true on the wording**, the
   data itself is complete. Two ways out that need no new number, for the orchestrator to choose before any
   score: (a) read the floor as "both lists complete" (true on all 43 sessions); (b) drop 2026-10-30 from DEV
   (15 DEV sessions, floor 14). Nothing in the HOLDOUT is touched either way.
2. **PREREG section 4 contradicts itself on the target, by 9 rows.** It says "KH-04's CAT75 membership,
   unchanged" and then "decision points 09:50..15:30". KH-04's catalogue stops at **15:00**; 15:30 is KH-06's
   form. Built: **`y` = KH-04's label (to 15:00)**, the one the frozen s9 weights were fitted on, as the
   primary; **`y1530`** = KH-06's lists (to 15:30) beside it. They differ on 2 DEV, 2 purge and 5 HOLDOUT
   name-sessions of 50,658. The freeze must name `y`; a second read on `y1530` would be a disclosed check.
3. **The session split is PREREG's 43 sessions, not "through 2026-12-31".** The dispatcher's note asks to
   extend to the latest packs; PREREG (committed) reserves 2026-12-28..12-31 and asserts max session
   2026-12-23. PREREG wins: 16 DEV / 3 purge / 24 HOLDOUT, all live-ingested. 2026-10-19 is kept only in a
   separate locked file for the reproduction row DB8 and carries no headline fact.
4. **Thin rows, known before any score (counts only).** Results headlines: 749 DEV name-sessions, **154
   HOLDOUT** (season shift, as PREREG warned: 13.6% of headline rows in DEV, 2.2% in the HOLDOUT). `hl_fresh`:
   496 DEV (11 sessions from 2026-10-27), 901 HOLDOUT. First-item kinds under 200 HOLDOUT units ("thin", no
   t): FDA 174, OFFER 145, LEGAL 109. C1's floor (1,500 HOLDOUT units) is met: 6,752 `hl_other` rows.
5. **The 09:30 batch is the whole "first 20 minutes" window.** All 4,019 attached items stamped 09:30..09:49
   sit at 09:30-09:35. Rows whose ONLY item is in that batch: 977 DEV, 1,245 HOLDOUT (`hl_any` and not
   `hl_strict`). Whether such a stamp was visible by 09:50 is the leak skeptic's item 1.
6. **A last-bit difference was found and fixed during the checks.** The first seam run showed 1-2 changed cells
   on 6 of 12 sessions: `s9` computed as one matrix product gave a different last bit when the frame was
   shorter. `s9` is now summed column by column; the re-run shows 0 changed cells of 1,187,928.
7. **The spread-gate row U6 is "not done"** unless the costs skeptic pulls a paced quote sample (PREREG
   section 10): no per-name 09:51 quote sample exists in git and the builder pulled none.
8. **U1's width counts are visible in this build** (headline names a session: 164 to 414, median 313). They
   are INFRA counts with no outcome in them; the INFRA floor needs them.
9. Good news on reproduction: KH-06's six 09:50 list files are rebuilt **byte for byte** (same sha256), the
   eligible-row counts equal KH-06's to the row, KH-04's published weights are reproduced to 4e-7, and the
   re-pulled news gives KH-06's headline count exactly (13,570 of 13,570 on the same 44 sessions).

**Analysts: open only `universe10_dev.parquet`, `movers10_dev.parquet`, `news10_dev.parquet` before the freeze.**
Everything under `locked/` is for `code/holdout.py` after the freeze. `universe10_purge.parquet` is opened by
nobody. `work/`, `kh06lists/`, `news_all.parquet`, `news/`, `news_raw/`, `daily/`, `catraw/`, `prelive_fit.parquet`
are builder / check files (they hold HOLDOUT rows or pre-live labels).

## 1. Files (scratch `/home/user/kh10-scratch`, not in git; 1.5 GB including a 0.5 GB venv)

| file | rows | columns | sha256 (first 12) | what |
|---|---|---|---|---|
| `universe10_dev.parquet` | 18,607 | 106 | `4d201b942c7b` | E(s) name-sessions, 16 DEV sessions 2026-10-20..11-10 |
| `movers10_dev.parquet` | 1,600 | 17 | `37d6cbb6eb3d` | 25 up + 25 down a session, both targets (`kh04_1500`, `kh06_1530`) |
| `news10_dev.parquet` | 21,656 | 10 | `25aac7800549` | raw items stamped before 2026-11-10 16:00 ET (8,425 flagged `backfilled`) |
| `universe10_purge.parquet` | 3,615 | 106 | `852e9805156c` | 3 purge sessions (nobody opens it) |
| `locked/universe10_holdout.parquet` | 28,436 | 106 | `587b47fa84a1` | 24 HOLDOUT sessions 2026-11-16..12-23 |
| `locked/movers10_holdout.parquet` | 2,400 | 17 | `cf209cfa5b39` | HOLDOUT lists |
| `locked/news10_holdout.parquet` | 18,715 | 10 | `9ea25fc41a20` | raw items 2026-11-10 16:00 .. 2026-12-23 09:50 ET |
| `locked/universe10_repro1019.parquet` | 1,125 | 106 | `ef227e511711` | 2026-10-19 only: DB8's reproduction row (`f3_kh06`); headline facts all False |
| `prelive_fit.parquet` | 296,363 | 27 | `b11716c04f71` | nine facts + y, 280 sessions 2025-04-07..2026-05-21 (builder only: t9, s9 check) |
| `news_all.parquet` | 40,696 | 10 | `22657881bcb2` | the whole pull 2026-10-01..12-24, 1,566 names (builder / check only) |

In git (this run folder):
- `code/build_kh10.py` sha256 first 12 `90534abe8fbb`; `code/check_build10.py` `f866fe2192aa`.
- `build/sessions.csv` (457 pack sessions; for sessions from 2026-10-19: `block10`, `w0_et`, `live_ingested`,
  `n_E`, distinct target names `n_y` / `n_y1530`, headline-name counts), `build/build_counts.json`
  (`feature_cols`, all counts, the pull log), `build/check_build.json` (every check below),
  `build/match_pool_counts.json` (matching-cell pool sizes).
- Reused unchanged by import: `build_kh04.py` (reduce of the 09:50 facts, session table, E(s), the nine facts,
  y, ranks), `build_kh05.py` (`cat_raw`), `build_kh06.py` (`to_session`, `list_frame`), `build_kh03.py`
  (listing, download, footer check, grid loader), KH-02 `build_news.py` (the GET-only pull; months limited to
  2026-10..12 here), KH-02 `build_events.py` (`CLASSES`), the regex lines of
  `research/earnings_cal_1222/build_calendar.py` (read from the source text). Nothing was copied. No simulator.

Re-run (reduce 6 minutes in 4 shards, universe 0.5 minute, news 7 minutes, assemble 10 seconds, checks 5 minutes):
```
C=research/kestrel/runs/2026-12-31-KH-news-before-0950/code; S=/home/user/kh10-scratch
python3 -m venv $S/venv && $S/venv/bin/pip install numpy pandas pyarrow pyyaml scikit-learn scipy requests; PY=$S/venv/bin/python
$PY $C/build_kh10.py list --out $S
for i in 0 1 2 3; do $PY $C/build_kh10.py reduce --out $S --shard $i/4 & done; wait
$PY $C/build_kh10.py universe --out $S
$PY $C/build_kh10.py news --out $S          # ONLY outside 09:25-16:05 ET (asserted)
$PY $C/build_kh10.py assemble --out $S
$PY $C/check_build10.py --out $S
```
Environment: Python 3.13 venv, pandas 3.1.2, numpy 2.6.0, pyarrow 27.0.0, scikit-learn 1.10.0.
Load: `pd.read_parquet("/home/user/kh10-scratch/universe10_dev.parquet")`; column lists
`json.load(open("build/build_counts.json"))["feature_cols"]`.

## 2. Sessions (counts only)

| block | dates | good sessions | rows E(s) | E(s) a session, median (lowest) |
|---|---|---|---|---|
| pre-live | 2025-03-03..2026-10-16 | 410 (warm-up + KH-04's 280 fit sessions + the rest) | 420,444 | not scored |
| reproduction only | 2026-10-19 | 1 | 1,125 | window starts 2026-10-16 16:00: back-filled, no fact |
| **DEV** | 2026-10-20..2026-11-10 | **16** | **18,607** | 1,150.5 (1,118) |
| purge | 2026-11-11..2026-11-13 | 3 | 3,615 | — |
| **HOLDOUT** | 2026-11-16..2026-12-23 | **24** | **28,436** | 1,193.5 (1,094) |
| reserved | from 2026-12-28 | not opened | — | — |

457 packs read, 451 good. Not good inside the span: 2026-11-27 (half-day), 2026-12-02 and 2026-12-15 (short
packs); their news windows are not used and they are not among the "5 good sessions" of the shifted flags.
The window of 2026-11-30 starts 2026-11-27 13:00 (11 more headline rows than KH-06's 16:00 start).

## 3. Counts against the INFRA floors (PREREG section 8)

| floor | value | limit | result |
|---|---|---|---|
| live-ingested good sessions | 43 | >= 35 | pass |
| DEV / HOLDOUT good sessions | 16 / 24 | >= 14 / >= 20 | pass |
| scored sessions without a full Live session pack | 0 of 40 | 0 | pass |
| median E(s) | 1,150.5 DEV; 1,193.5 HOLDOUT | >= 800 | pass |
| **scored sessions with fewer than 40 target names** | **DEV 2026-10-30: 39**; HOLDOUT none (41-50) | none | **FAIL as written** (problem 1) |
| baseline file sha256 | `96fc00cb3c4a2aae...` | `96fc00cb3c4a2aae` | pass |
| E(s) rows against KH-06's BUILD (DEV / HOLDOUT / all / live-tier HOLDOUT of KH-04's split) | 296,363 / 164,756 / 472,227 / 61,884 | equal (0.5% allowed) | pass, identical |
| a feature changes when bars from 09:50 or later sessions are removed | 0 of 1,187,928 cells, 12 sessions | 0 | pass |
| news pull | 3 months, 27 units, 0 errors, 0 rate-limit answers, 21:01-21:07 ET | outside market hours, no error month | pass |
| headline name-sessions against KH-06 (its F3 form, 44 sessions from 2026-10-19) | 13,570 | 13,570 +/- 3% | pass, identical |
| attached item stamped at or after 09:50:00, or before 2026-10-18 21:00 ET, or in the back-fill id block | 0 / 0 / 0 of 21,677 | 0 | pass |
| sessions with fewer than 100 headline names | 0 (lowest 164, on 2026-12-23) | <= 3 | pass |
| DEV sessions from 2026-10-27 (`hl_fresh`, DA8, PB2) | 11 | >= 10 | pass (margin 1) |
| lane B / C: units without a matched control | 0 of 5,500 DEV; 0 of 6,906 HOLDOUT have an empty pool (43 / 34 have fewer than 5) | <= 20% | pass on pool sizes; analyst B re-counts with the matcher |
| C1: HOLDOUT units | 6,752 `hl_other` rows | >= 1,500 | pass |

**Other counts (no outcome used).**
- Headline name-sessions, DEV / purge / HOLDOUT: `hl_any` 5,500 / 848 / 6,906 (29.6% / 23.5% / 24.3% of E(s));
  `hl_strict` 4,523 / 718 / 5,661; `hl_on` 2,539 / 356 / 3,123; `hl_pm` 2,663 / 452 / 3,342; `hl_open` 1,636 /
  220 / 1,906; `hl_res` 749 / 35 / 154; `hl_other` 4,751 / 813 / 6,752; `hl_fresh` 496 / 97 / 901;
  shifted-day flag 3,665 / 1,046 / 7,243. With the purge rows: 13,254 on 43 sessions.
- `hl_n` (0 / 1 / 2 / 3+): DEV 13,107 / 3,764 / 1,215 / 521; HOLDOUT 21,530 / 5,024 / 1,301 / 581.
- Kind of the first item, DEV: OTHER 1,839, ANALYST 1,447, EARN 1,093, DEAL 615, MNA 209, FDA 121, OFFER 107,
  LEGAL 69. HOLDOUT: OTHER 2,926, ANALYST 1,840, DEAL 854, EARN 507, MNA 351, FDA 174, OFFER 145, LEGAL 109.
- News pull: 40,696 items, one source (fiscal.ai), every item single-symbol, `updated_at` = `created_at` on
  all, 99.9% of stamps on the half-hourly sweep grid. 8,425 items are stamped before 2026-10-18 21:00 ET and
  ALL of them (and only they) sit in the back-fill id block 122,197,089..122,438,048: none is attached.
  Attached to the 43 sessions: 21,677 item rows, 18,853 on eligible names (overnight 7,105, pre-market 7,729,
  first 20 minutes 4,019); 966 results items. All 50,658 name-sessions are on pulled symbols.
- Missing cells in the nine facts: 0 in DEV and HOLDOUT (no 0.5 fill was needed).
- Flags, DEV / HOLDOUT rows: common stock 14,106 / 20,316; class known 16,980 / 24,549; leveraged or inverse
  855 / 1,020; easy to borrow 16,124 / 23,549; history gap 293 / 712.
- Next-session label (DA9): 17,376 DEV rows and 27,342 HOLDOUT rows have a next session inside their own
  block (16,798 / 26,155 eligible there). The last session of each block has none: `next_in_block` = False.
- t9: one tree fit (300 trees, rate 0.05, 15 leaves, min leaf 200, L2 1.0, seed 0; inputs = KH-04 skeptic's
  `G_B`: the nine percentiles + the nine raw values, volume ratio in logs) on 296,363 rows, 280 sessions
  2025-04-07..2026-05-21. Fitting a baseline is not a scored configuration; no score of it was printed.

## 4. Columns of `universe10_*.parquet` (one row = one eligible name on one session)

**Known at 09:50:00 — bars (`feature_cols.at_0950_bars`, 62).** `session`, `gidx`, `symbol`, `block10`, `tier`,
`n_E`; flags `kind`, `common`, `class_known`, `lev_inv`, `etb`, `hist_gap`, `elig95` (never filters); prior
daily rows `n_daily`, `prev_close`, `atr14`, `adv20`, `vol20_mean20`; the 09:30-09:49 bars `n20`, `o930`,
`hi20`, `lo20`, `vol20`, `c950`, `gap_signed`, `fo20_signed`; the nine facts raw (`atr_pct`, `ladv`, `prng`,
`rr5`, `pdv`, `gap`, `or20`, `rvol20`, `fo20`), their per-session percentiles `<f>_pr` and `<f>_miss`; matching
bins `or20_q5` (0-4), `gap_t3`, `rvol_t3` (0-2) (= floor(k x percentile)); KH-06's bins `atr_t3`, `ladv_t3`
(for DB2 and DB8); **`s9`** (the frozen logit) and `s9_rank` (1 = highest, ties A-Z); **`t9`**, `t9_rank`.

**Known at 09:50:00 — news (`feature_cols.at_0950_news`, 23).** `hl_any` (H1), `hl_strict` (H2), `hl_on` (H3),
`hl_pm` (H4), `hl_open` (H5), `hl_n` (H6, 0-3) and the raw `n_items`, `n_on`, `n_pm`, `n_open`; `hl_res`,
`hl_other` (H7), `n_res`; `hl_fresh` (H8) with `fresh_defined`; `hl_any_shift5` with `shift5_defined` and
`session_shift5` (the session 5 good sessions earlier); `hl_kind` (kind of the first item; empty without one),
`hl_first_ts`, `hl_last_ts` (ET); `news_pulled`; `f3_kh06`, `f3_n_kh06` (KH-06's F3: window from 16:00 even
after the half-day, back-filled stamps included: **reproduction row DB8 only**).
- `hl_fresh` and `hl_any_shift5` are False where not defined (sessions before 2026-10-27): filter on the
  `*_defined` columns. They are built from the news windows alone, so a name need not have been eligible on
  the earlier sessions.

**NOT known at 09:50 (`feature_cols.labels_NOT_known_at_0950`, 20).** `y` (primary), `y_up`, `y_dn`, `y_pct`,
`rank_u`, `rank_d`, `mv_u_atr`, `mv_d_atr`; `y1530`, `y1530_up`, `y1530_dn`, `y1530_pct`, `dn950_rank`,
`up950_rank`, `a950_mv_u_atr`, `a950_mv_d_atr`; `y_next`, `y1530_next` (missing when not eligible next
session), `elig_next`, `next_in_block`.

`movers10_*`: `target`, `block10`, `session`, `symbol`, `side`, `rank`, `move_atr`, `move_pct`, `m_dec`, `m_ext`
(minutes from 09:30; 20 = 09:50), `dec_px`, `ext_px`, `atr14`, `adv20`, `kind`, `common`, `n_E`.
`news10_*`: `id`, `created_at`, `updated_at` (UTC), `ts_et`, `symbol`, `n_symbols`, `headline`, `url`, `source`,
`backfilled`.

## 5. Checks (`build/check_build.json`)

| check | result |
|---|---|
| KH-06's list files rebuilt (D25_950 and U25_950: full, DEV, HOLDOUT of KH-04's split; 10,775 rows each) | 6 of 6 identical sha256 |
| Seam, 12 sessions (5 DEV, 1 purge, 6 HOLDOUT; pack re-downloaded) | stored reduce reproduced 12 of 12 |
| (a) pack cut at 09:50: the 09:30-09:49 facts / label cells left | 0 changed / 0 filled |
| (b) bars from 09:50 removed or changed AND every later session removed: bar features of the session | 0 of 60 columns x 14,142 rows changed (the labels did change: 67-76 rows a session) |
| (b) same, earlier sessions back to 2026-09-01 | 0 cells changed in 730,840 rows |
| (b) news stamped at or after 09:50 of the session removed: the 24 headline columns | 0 cells changed |
| (c) bars before 09:50 scrambled except the decision reference: label cells | 0 changed (label prices come only from bars starting at or after 09:50) |
| t9 recomputed from the cut world (first session) | gap 0.0 |
| Headline facts of all 50,658 rows with separate code (per-session time masks on the raw pull) | 0 disagreements in 11 columns |
| Every attached stamp inside [W0, 09:50) and after the back-fill cut; back-fill ids attached | yes; 0 |
| s9 against the frozen weights on separately computed percentiles (51,783 rows) | largest gap 3.6e-15; rank identical |
| KH-04's published weights refitted on the 280 sessions | largest coefficient gap 4.4e-7 |
| Structure: duplicates, block date ranges per file, mover rows a side, decision minute >= 09:50 | 0; exact; 25; 20 |
| Locked block / reserved block | earliest bar 2025-03-03; max session 2026-12-23 |

## 6. Notes for the next stages

- **Target**: use `y` unless the orchestrator rules otherwise (problem 2). `y_pct` is KH-04's % label.
- **DA9 / next-session rows**: use `next_in_block`; the DEV block's last session would otherwise read a purge
  label.
- **DB8**: concatenate DEV + HOLDOUT + `locked/universe10_repro1019.parquet` and use `f3_kh06` with the bins
  `or20_q5` x `atr_t3` x `ladv_t3`; holdout script only.
- **Re-pull risk (leak skeptic item 4)**: this pull and KH-06's pull of 2026-12-31 give the same headline
  count on the 44 shared sessions. That bounds changes between the two pulls, not changes between each
  session and the first pull.
- **Survivorship / classes**: as in KH-04 / KH-06 (`classes.csv` is a December 2026 snapshot; flags only).
- REGISTRY.md, KNOWLEDGE.md, the backlog, the ledger, the inbox and every config were not touched.

## 7. Rebuild (2026-12-31 21:24-21:44 ET, after PREREG Amendment 1; configurations scored so far = 0 of 69)

The scratch folder had been deleted after the first pass. It was rebuilt from the committed
`code/build_kh10.py` (unchanged, sha256 first 12 `90534abe8fbb`) with the re-run commands of section 1, AFTER
PREREG Amendment 1 was committed and pushed (commit `e1702428`). Counts, hashes and numerical differences only:
no recall, precision, mover rate or any other outcome by any feature was computed or read. The HOLDOUT files
were written by the builder and read by the check script for counts and hashes only.

**In plain words.**
1. **The rebuild is identical to the first build.** All 10 scratch parquet files have the same sha256 and the
   same rows x columns as the table in section 1 (`universe10_dev` `4d201b942c7b` 18,607 x 106; `movers10_dev`
   `37d6cbb6eb3d` 1,600 x 17; `news10_dev` `25aac7800549` 21,656 x 10; `universe10_purge` `852e9805156c`;
   `locked/universe10_holdout` `587b47fa84a1` 28,436 x 106; `locked/movers10_holdout` `cf209cfa5b39` 2,400 x 17;
   `locked/news10_holdout` `9ea25fc41a20` 18,715 x 10; `locked/universe10_repro1019` `ef227e511711`;
   `prelive_fit` `b11716c04f71` 296,363 x 27; `news_all` `22657881bcb2` 40,696 x 10).
2. **The news re-pull returned the same items**: 40,696 items, not one added or removed against the first pull
   35 minutes earlier (a difference of a few items was possible; there is none). `build/sessions.csv` is
   byte-identical. `build/build_counts.json` differs in 3 of 372 values, all of them the pull clock times
   (21:32-21:39 ET instead of 21:01-21:07 ET).
3. **The amended INFRA floor passes; every INFRA floor now passes (12 of 12, `infra_all_pass` = true).**
   "Either list (up 25 / down 25) incomplete in a scored session": 0 of 40 scored sessions (16 DEV + 24
   HOLDOUT); every session has exactly 25 up and 25 down on `y` (and on `y1530`; the 3 purge sessions too).
   For the record, the old count is still printed: DEV 2026-10-30 has 39 distinct names (11 on both lists).
4. **The only code change** is the amended floor check in `code/check_build10.py` (`check_counts`: the floor
   now counts `y_up` / `y_dn` per scored session; new sha256 first 12 `a4cfd8ffbadc`). `build/check_build.json`
   differs from the first build in that one floor row and in `infra_all_pass` (6 of 396 values); structure,
   news, s9 and seam checks are unchanged (seam: 12 of 12 sessions reproduced, 0 changed cells).
5. `build/match_pool_counts.json` was not re-made (no committed script writes it); its inputs are the
   byte-identical universe files, so the committed copy stands.
6. Problems 1 and 2 at the top of this file are closed by Amendment 1: 2026-10-30 stays in DEV; the gated
   target is `y` (KH-04's label, decision points to 15:00); `y1530` is a descriptive side check only.

**Requests in the rebuild.** Alpaca: **828, all GET, news only** (21:32-21:39 ET, market closed, limit 130 a
minute, 0 rate-limit answers). MarcoFlow: 0. GitHub: release-asset listings and 457 pack downloads + 24 pack
re-downloads for the seam check, as in the first build. Run total for KH-10: 1,656 Alpaca GET. Locked block
not read (earliest bar 2025-03-03); no session after 2026-12-23 opened. Scratch size 1.5 GB (0.5 GB venv).

**Who opens what (unchanged).** Analysts before the freeze: `universe10_dev.parquet`, `movers10_dev.parquet`,
`news10_dev.parquet` only. `locked/*` only by `code/holdout.py` after the freeze. `universe10_purge.parquet`:
nobody. `prelive_fit.parquet`, `news_all.parquet`, `work/`, `kh06lists/`, `news/`, `news_raw/`, `daily/`,
`catraw/`: builder / check files (they hold HOLDOUT rows or pre-live labels).
