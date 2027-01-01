Educational only — not financial advice

# KH-15 BUILD — a group fund's shock as a "this group is in play" tag (data builder, run 2027-01-01-09 KH)

Research only. **Nothing is scored here**: counts, missing-data shares and numerical self-checks only. No hit rate,
lift, R or t was computed or printed. Sources: **2-year history bars** (`bars2y-2025-03` .. `bars2y-2026-10`,
sessions to 2026-10-05) and **Live session bars** (`bars-2026-10` .. `bars-2026-12`, from 2026-10-06). A bar study,
not Live trades, not a 2-year backtest, not a Session replay. PREREG.md unchanged (sha256 `c18fccf5aa87` = PREREG.sha256).

## 1. Problems first

1. **The rotated-map placebo PB2 misses its own floor in both blocks (cell-level INFRA, PREREG sections 8-9).**
   PB2 leaves out events where the tagged group's own fund has a 3-sigma shock within 30 minutes. That rule removes
   59% (DEV-score) and 64% (HOLDOUT) of the rotated units, because fund shocks of different groups cluster in time
   even on non-SPY-jolt minutes.
   - DEV-score: 9,760 PB2 units against a floor of 15,542 (half of P0's 31,083).
   - HOLDOUT: 8,496 against 14,131 (half of P0's 28,262).
   - Consequence by the PREREG's own wording ("no verdict for the cells concerned"): **row 5 (PB2) and condition
     H4 have no verdict**. P0, A1, B2 and every other row are buildable and pass their floors.
   - For information only, NOT applied: if "within 30 minutes" were read as the prior 30 minutes only (t − 30 .. t)
     the kept rotated units would be 18,402 / 17,544 over all groups (15,078 / 14,590 with both groups kept). The
     files carry the symmetric reading (|difference| <= 30 minutes), which is what the text says.
2. **CHINA (KWEB) is dropped** before any score, as the PREREG expected: 4-8 mapped members a month, median 5 tagged
   members a shock (floor 8), 6 DEV-score and 0 HOLDOUT events. Not replaced. **7 of 8 groups left** (floor 5).
3. **HOME (XHB) is kept on the literal reading, and that reading needs a ruling.** The presence floor (median bar
   count of the prior 20 sessions >= 350 of 365) is met on 273 of 316 scored sessions = **86.4%** (floor 80%: kept),
   but on only 107 of 141 HOLDOUT sessions = **75.9%** (DEV-score 166 of 175 = 94.9%). The PREREG says "< 80% of
   scored sessions", not "in either block", so HOME stays. If the floor is read per block, HOME drops and the
   pooled counts become 962 events / 25,583 units (DEV-score) and 760 / 24,034 (HOLDOUT): every run-level floor
   still passes with 6 groups. On sessions where the floor is not met XHB has no shocks (counted: 9 + 34 sessions).
4. **Fund-only shocks are the minority.** 59% of the pooled funds' 3-sigma minutes are also SPY 2-sigma minutes
   (at t or t − 1): DEV-score 1,904 joint against 1,281 fund-only; HOLDOUT 1,365 against 992. SEMI is 80% joint,
   ENER 41%. The primary still has 1,120 / 872 events (floors 500 / 400).
5. **The member is often the shock.** 24% of P0 units have an own shock-minute move of 3 sigma or more (`z1` bin
   3+), 26% are under 1 sigma. Quiet-member units for B2 (`z1` < 1 and `rng_30` below the minute's median):
   3,829 on 170 DEV-score sessions, 3,312 on 138 HOLDOUT sessions.
6. **Clock clustering is strong.** 28% of DEV-score and 34% of HOLDOUT fund-only events sit in 09:50-09:59
   (318 of 1,120; 294 of 872); 10:00-10:05 holds 101 / 71; 14:00-14:05 holds 12 / 9.
7. **Trade-form side before 10:00 (deviation).** The side rule looks back 30 minutes; for shocks at 09:50-09:59
   that reaches before the open. The builder uses the move from the 09:30 open there and marks it
   (`tf_side_src` = `open`; 9,198 of 31,083 DEV-score P0 units, 9,855 of 28,262 HOLDOUT). Read strictly ("missing
   -> dropped"), lane C keeps only `tf_side_src` = `c_t30`. Lane C must say which it used.
8. **Day list overlap with the stored catalogue is 59.9%** (set `all`, 599 of 1,000 stored rows on 20 common
   sessions; bar 55%: pass, but thin). Set `lite-1m` 55.9%; set `tradable` 43.2% (not the registered set).
9. Two of KH-03's 18 bitcoin-group names (BLSH, SBET) are not `STOCK` in the class file, so they are never units.
   The class file is an undated December 2026 snapshot (PREREG caveat): 13.8% of E(s) rows have no class and are
   neither members nor controls.
10. `vol/` (1.1 GB of per-minute volume, needed for the clock norms) was deleted after pass 2 to stay under 4 GB.
    Re-running `rows` or `check_build15.py packs` needs `reduce` again (6 minutes).

## 2. Files (scratch `/home/user/kh15-scratch`, 3.3 GB with the venv; nothing in git)

Minute columns are bar starts counted from 09:30 (`t` = 20 is 09:50, 294 is 14:24).

| file | rows | cols | sha256 (first 12) | content | who may open it before the freeze |
|---|---|---|---|---|---|
| `members15.parquet` | 4,539 | 13 | `8febc1411f32` | monthly map 2025-09..2026-12: month, group, symbol, best fund, residual correlation, rank, returns used, fit window; plus the fixed BTC list each month | all |
| `plan/assign15.parquet` | 16,136 | 13 | — | every STOCK's best fund each month (members and non-members, `over_cap`) | all |
| `shocks15_dev.parquet` | 3,612 | 29 | `b8b584f1f4cf` | one row per fund shock (9 funds): session, fund, group, t, side, z, return, sigma, SPY z at t and t − 1, `joint`, `tag_kind`, fund volume t − 2..t and its clock norm, mapped / in-E / tagged members, `is_event` (>= 8 tagged), `rot_excl`, `n_hits_t`, control-minute count, `event_id` | analysts |
| `units15_dev.parquet` | 114,546 | 114 | `aeea468bf2ad` | one row per tagged member; `tag_kind` = fund_only 31,924 / joint 46,093 / btc 6,597 / rot 29,932; ids, 16 facts raw + `_pr`, `m0`, `z1_bin` / `rng30_t3` / `rvol_t3` / `bin`, `y` / `y_up` / `y_dn`, `up_atr` / `dn_atr`, `m_ext_u` / `m_ext_d`, `shr2_*` / `shr6_*`, trade form (`tf_*`), costs (LR8 / strict / quote, at the entry and at the reference), `etb`, `hs_x_bp`, `n_cand` | analysts |
| `pool15_dev.parquet` | 2,163,950 | 99 | `2ff9e8d75055` | every ranked class-known STOCK at each of the 2,723 event minutes, same columns, own `group`, `pool_ok` (1,887,652 rows), `pool_ok_strict`, `n_ranked`, `n_y1` | analysts |
| `ctrlmin15_dev.parquet` | 19,254 | 17 | `42f2058bc772` | per event and lane-A control minute: tagged members ranked there, their hit count, the minute's ranked names and positives | analysts |
| `daycat15_dev.parquet` | 8,750 | 14 | `0e980b1d6f1b` | the day's 25 + 25 (among E(s)): side, rank, move in ATR, `m_dec`, `m_ext`, kind, group | analysts |
| `ctrl15_dev.parquet` (extra) | 543,629 | 9 | `71356b21ba64` | the matched-control pairs from `stage2_kh15.match_units` (unit, control symbol, rank, M0 distance): a convenience, analysts may rebuild | analysts |
| `m0fit_devfit.parquet` | 940,870 | 20 | `627ca71b9811` | DEV-fit grid rows (100 sessions x 10 minutes): 16 percentile facts + y | builder / freeze only |
| `locked/shocks15_holdout.parquet` | 2,744 | 29 | `e808fe6254f6` | as DEV | **only `code/holdout.py` after the freeze** |
| `locked/units15_holdout.parquet` | 105,367 | 114 | `f0faadea3930` | as DEV; `m0` empty | same |
| `locked/pool15_holdout.parquet` | 1,801,952 | 99 | `ee3e8d53200a` | as DEV (2,076 event minutes); `m0` empty | same |
| `locked/ctrlmin15_holdout.parquet` | 15,238 | 17 | `5353187212a5` | as DEV | same |
| `locked/daycat15_holdout.parquet` | 7,050 | 14 | `b42c542accf9` | as DEV | same |
| `locked/m0fit_devscore.parquet` | 2,022,739 | 21 | `dddd32f81443` | grid rows of the inner purge (5) + DEV-score (175) sessions, for the refit on all 280 DEV sessions | same |
| `plan/`, `rows15/`, `daily/`, `catraw/`, `day/`, `sym15/`, `fund/`, `spy/`, `meta/` | — | — | — | intermediate (E(s), sigma, shocks, rank minutes, per-session rows, reduced packs) | builder |

Repo files (this folder): `build/sessions.csv`, `build/build_counts.json`, `build/member_counts.csv`,
`build/check_build.json`, `frozen/m0_devfit.json`, `code/build_kh15.py`, `code/stage2_kh15.py`,
`code/check_build15.py`, `code/check_plan15.py`.

Columns an analyst needs to know:
- `group` in units = the TAGGED group; `src_group` = the shocking fund's group (differs only for `tag_kind` = rot).
  `group` in pool = the name's own group that month ("" = none).
- P0 units = `tag_kind == "fund_only"` and `is_event` and `group` in the kept groups. PB2 = `tag_kind == "rot"`,
  `is_event`, not `rot_excl`.
- Matched control: `match_units(units, pool)` in `code/stage2_kh15.py` (pool rows with `pool_ok`, own `group` not
  the unit's tagged group, same `bin`, 5 nearest by `m0`, ties A-Z). `n_cand` = candidates in the cell (0 = no
  control). For the HOLDOUT the pairs are built after the freeze, once `m0` exists.
- `pool_ok` = own sigma available and not a member of any group (BTC included) whose fund had a shock at
  t − 30 .. t. `pool_ok_strict` (extra, not registered) also bars groups with ANY fund |z| >= 3 minute there.
- `y` is the label; `n_y1` / `n_ranked` give the minute's base rate (positives 38-50 a minute: a name on both
  sides counts once). Everything from `n_fwd` to `tf_R_quote` is an outcome.

## 3. Sessions

KH-05's table reproduced to the row: 457 packs, 451 good, same sessions, blocks and flags.

| block | dates | good sessions | use here |
|---|---|---|---|
| warm-up | 2025-03-03..04-04 | 25 | norms only |
| DEV-fit | 2025-04-07..08-29 | 100 | M0 grid rows, first member maps; no shock built |
| inner purge | 2025-09-02..09-08 | 5 | grid rows for the freeze refit only |
| DEV-score | 2025-09-09..2026-05-21 | 175 | all files `*_dev` |
| purge | 2026-05-22..05-29 | 5 | nothing |
| HOLDOUT | 2026-06-01..2026-12-23 | 141 (88 + 53 by tier) | `locked/` |

E(s): 472,227 rows = KH-05's count exactly (DEV 296,363, HOLDOUT 164,756). Median names a session 1,141 DEV-score,
1,163 HOLDOUT (floor 800; lowest session 860).

## 4. INFRA floors (PREREG section 9), counts only

| floor | DEV-score | HOLDOUT | bar | result |
|---|---|---|---|---|
| good sessions | 175 | 141 | 160 / 130 | pass |
| sessions with >= 1 event | 171 | 139 | 120 / 100 | pass |
| fund-only events (7 groups, >= 8 tagged) | 1,120 | 872 | 500 / 400 | pass |
| P0 units | 31,083 | 28,262 | — / 10,000 | pass |
| median E(s) | 1,141 | 1,163 | 800 | pass |
| event minutes with < 25 names on a side | 0 of 2,723 | 0 of 2,076 | <= 1% | pass |
| groups left | 7 of 8 (CHINA out) | same | >= 5 | pass |
| months without a map / map using month M or later / member not STOCK | 0 / 0 / 0 | same | 0 | pass |
| P0 units without a matched control | 2.83% | 2.10% | <= 20% | pass |
| **PB2 units against half of P0's** | **9,760 vs 15,542** | **8,496 vs 14,131** | >= half | **FAIL (PB2 / H4 only)** |
| seams (section 5 below) | 0 changed cells | same | 0 | pass |
| day list overlap with the stored catalogue | — | 59.9% | >= 55% | pass |

Run-level INFRA: **none**. Cell-level INFRA: **PB2 (row 5) and H4**.

By group, fund-only events (>= 8 tagged) / median tagged members a fund-only shock / P0 units / units with no
control:

| group (fund) | DEV-score | HOLDOUT | joint share of its shocks (DEV / HOLDOUT) |
|---|---|---|---|
| SEMI (SMH) | 90 / 40 / 3,512 / 39 | 61 / 48 / 2,909 / 28 | 80% / 81% |
| BIO (XBI) | 143 / 16 / 2,461 / 33 | 130 / 24 / 3,105 / 29 | 61% / 56% |
| GOLD (GDX) | 213 / 17 / 3,512 / 208 | 128 / 17 / 2,181 / 139 | 49% / 59% |
| ENER (XLE) | 221 / 41 / 9,062 / 446 | 171 / 47 / 7,962 / 270 | 42% / 40% |
| BANK (KRE) | 173 / 24 / 4,002 / 65 | 153 / 19 / 2,822 / 37 | 54% / 49% |
| CHINA (KWEB) — dropped | 6 / 5 / 48 / 1 | 0 / 5 / 0 / 0 | 63% / 57% |
| HOME (XHB) | 158 / 35 / 5,500 / 51 | 112 / 38 / 4,228 / 42 | 54% / 52% |
| SOFT (IGV) | 122 / 19.5 / 3,034 / 39 | 117 / 44 / 5,055 / 48 | 71% / 64% |
| BTC (IBIT), apart | 214 / 15 / 3,295 / 49 | 219 / 16 / 3,402 / 32 | 50% / 43% |

Other counts: P0 units a session (median) 167 / 196; events a session (median) 6 / 6. HOLDOUT P0 units by tier:
18,299 on 2-year history bars (88 sessions), 9,963 on Live session bars (51 sessions with an event). Joint (J1)
units in events 44,760 / 40,737. Dose (D1, fund |z| >= 4): 242 events / 7,077 units on 116 sessions, 192 / 6,415
on 99. Lane-A control minutes: 6 for most events; fund-only events with none: 32 DEV-score, 4 HOLDOUT (GOLD 18 of
them in DEV).

Member map (`build/member_counts.csv`): members a month SEMI 41-50, ENER 44-50, HOME 41-50, BANK 18-50, BIO
25-40, GOLD 19-20, SOFT 8-50 (8-9 in 2025-11..2026-01), CHINA 4-8. The 2025-09 map against the stored
`peermap.csv`: 824 of 991 common stocks have the same best fund.

Missing data: own sigma missing on 1.35% of E(s) rows (not a unit, not a control; 226 DEV-score and 2 HOLDOUT
member rows dropped); daily-volume norm missing on 1.24%; missing fact cells at event and grid minutes 235,318
(DEV) / 117,273 (HOLDOUT), set to percentile 0.5 as registered. E(s) names not ranked at an event minute (fewer
than 5 forward bars): 12 of 5,516,975. Shocks with fund volume under 10% of its clock norm: 2 / 3. Shocks with a
missing SPY z: 0. Trade form: side zero or missing 184 / 182 P0 units; valid 30,723 / 27,914; `etb` 30,862 /
28,091; half-spread missing 0.

M0 (`frozen/m0_devfit.json`): 940,870 rows, 100 sessions, 49,634 positives, 60 iterations, sklearn 1.10.0.

## 5. Checks (`build/check_build.json`; all pass)

| check | result |
|---|---|
| Look-ahead, bars (12 sessions re-downloaded: 2 DEV-fit, 5 DEV-score, 5 HOLDOUT; 44 minutes) | bars after t removed for half the names and changed for the rest: **0 of 793,712** fact cells and 0 of 793,712 percentile cells changed; shock lists 0 of 179 changed |
| Label seam | every bar at or before t removed except the reference close: **0 of 496,070** label cells changed |
| Stored rows against a fresh computation | 0 of 1,129,888 cells differ |
| Separate code (long frame, pandas group-bys) | labels 0 of 49,607 rows differ; the 7 so-far facts 0 of 347,249 cells off; trade form 0 of 750 trades off; fund grids against the raw pack 0 of 159,120 cells off |
| Look-ahead, sessions (12 sessions) | later sessions' sigma inputs scrambled: 0 of 197,376 sigma / presence cells, 0 of 248 shock rows, 0 of 1,349 control-minute rows changed |
| Map look-ahead (4 months) | closes of month M and later scrambled: 0 of 4,028 map rows changed |
| E(s) with later sessions removed (2 cut points, 6 sessions) | 0 of 162,384 cells changed, no row lost or added (half-spread cell not compared: block-wide thirds, as KH-05) |
| One month's map by separate code (2026-03) | 1,007 stocks, 0 best-fund differences, 261 members identical |
| Shocks by separate code (40 fund-sessions) | 69 shocks, 0 list or joint-flag differences |
| SPY 3-sigma shocks with KH-03's finder on its DEV window | **826 events on 232 sessions = KH-03's count** |
| E(s) rows against KH-05 | 472,227 = 472,227 |
| File structure | blocks never mixed; shock minutes 09:50..14:23; smallest gap between a fund's shocks 31; smallest \|z\| 3.000004; stale-guard, unit-in-pool, STOCK-only, own-group-in-pool, `n_tagged` violations all 0; HOLDOUT `m0` all empty |
| Matched controls rebuilt by brute force (400 DEV units) and M0 scores from the json | 0 off |
| Window | 457 packs, earliest time stamp 2025-03-03 14:30 UTC, latest session 2026-12-23, no `bars2y-2024-*` tag, no raw pack left on disk |
| Secrets | 13 credential values from the environment searched in 28 files: 0 hits |

## 6. Deviations from PREREG / the builder spec

1. Code is four files, not two: `stage2_kh15.py` (plan / rows / assemble) and `check_plan15.py` were split off.
2. Extra files: `ctrl15_dev.parquet`, `plan/assign15.parquet`; extra columns `pool_ok_strict`, `n_cand_strict`,
   `tf_side_src`, signed facts (`z1_signed`, `mv_open_signed`, `ret30`, `ret_open`), costs at the reference price.
3. Trade-form side before 10:00 uses the move from the open (problem 7).
4. The day list is ranked among E(s) as the PREREG text says; KH-05's own file ranked among its 12:00-covered
   names. Same `cat_raw` call.
5. Lane-A control minutes: "no shock of that fund within 30 minutes" uses a shock search continued to 14:54, so a
   late shock just after the registered window cannot sit next to a control minute.
6. Own sigma needs all 20 prior good sessions (KH-03's rule); the clock-volume norms need the name in all 20
   prior packs; otherwise the fact is missing.
7. Map returns: simple close-to-close returns between consecutive good sessions inside the 120-session window
   (119 at most); pairwise-common dates, at least 60.
8. Time exit of the trade form = close of the last bar starting <= t + 90 at or after the entry bar (KH-04's
   extra "within the last 5 minutes" rule is not applied; the PREREG does not ask for it).
9. `locked/m0fit_devscore.parquet` holds the 5 inner-purge sessions too (needed for "all 280 DEV sessions").
10. Half-spread cells use block-wide dollar-volume thirds (KH-05's table, a cost input).
11. The names-only overlap check read `locked/daycat15_holdout.parquet` (symbols and sides only): the stored
    catalogue starts 2026-10-29, inside the HOLDOUT.
12. The builder fitted M0 on DEV-fit and wrote its coefficients (in the spec). No outcome statistic was printed.

## 7. Requests

GitHub REST 44 (asset listing of 23 release tags). Release asset downloads 890 (457 pass 1, 421 pass 2, 12
checks), each deleted after its reduce. Alpaca 0. MarcoFlow 0. Locked block 2024-11-01..2025-02-28 not read;
`bars2y-2024-*` not opened; no session after 2026-12-23 opened. Configurations scored: 0.

## 8. How to re-run

```
V=/home/user/kh15-scratch/venv/bin/python; O=/home/user/kh15-scratch; export PYTHONPATH=/home/user/kwt
$V code/build_kh15.py list --out $O
$V code/build_kh15.py reduce --out $O --shard i/4     # i = 0..3, 6 minutes
$V code/build_kh15.py plan --out $O
$V code/build_kh15.py rows --out $O --shard i/4       # 4 minutes
$V code/check_build15.py packs --out $O               # needs vol/
$V code/build_kh15.py assemble --out $O
$V code/check_build15.py plan --out $O; $V code/check_build15.py files --out $O
```
