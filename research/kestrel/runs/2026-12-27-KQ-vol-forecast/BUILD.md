Educational only — not financial advice

# KQ-01 BUILD — panel for the volatility-forecast study (stage 1 of PREREG.md)

Built 2026-12-28 ~04:00-04:20Z by the panel builder. Nothing was scored: configurations scored so far = 0.
Sources: **2-year history bars** (release `bars2y-*`, sessions to 2026-10-05) and **Live session bars** (`bars-*`, from
2026-10-06). No trade, no R, no simulator. Not committed (per the task); scratch is not in git.

**In plain words (5 lines).**
1. The panel is built exactly as PREREG sections 2-5 and 12 say: 63 columns, one row per (symbol, session, decision time).
2. Dev file (Apr 2025 - Jun 2026): 4,723,206 rows, 310 full sessions, about 3,050 stocks per decision time, of which
   about 2,350 (77%) are eligible. Holdout file: 2,014,685 rows, 120 full sessions (only counted, not looked at).
3. No pack is missing. 7 sessions are not full days (5 half-days + the two known short packs) and carry no rows.
4. The no-look-ahead check passed on 3 random rows recomputed from re-downloaded packs with separate code
   (largest difference 6e-8), and changing every bar after the decision time changed no feature.
5. One thing to rule on: the formula self-test misses the pre-registered -6% band by a hair at 1,000 sub-steps
   (Rogers-Satchell 0.9399 vs 0.94). It converges with finer steps, so it is the test's step size, not the formulas.

## 1. Files

| file | what |
|---|---|
| `/home/user/kq01-scratch/panel_dev.parquet` | FIT + VALIDATION, 2025-04-01..2026-06-30, 4,723,206 rows x 63 cols, 832 MB. sha256 `781323a4...353bd` |
| `/home/user/kq01-scratch/panel_holdout.parquet` | HOLDOUT, 2026-07-01..2026-12-23 (last FULL session), 2,014,685 rows x 63 cols, 351 MB. sha256 `9360160c...4aff0`. **Not to be opened before stage 5.** |
| `/home/user/kq01-scratch/panel_live_x.parquet` | 2026-10-06..2026-12-24, every symbol with p0 defined, 1,181,987 rows x 54 cols (no target columns), 152 MB. sha256 `cbe2eae0...3dfb` |
| `/home/user/kq01-scratch/sessions.csv` | one row per session with a pack (458) |
| `/home/user/kq01-scratch/BUILD_LOG.md` | packs read, footer checks, donor sessions, self-test, row counts, non-FULL sessions |
| `/home/user/kq01-scratch/daily/<day>.parquet` | per-symbol daily features per target session (kept: 128 MB, prior-day data only) |
| `/home/user/kq01-scratch/meta/` | `assets.json` (release listing), `<day>.json` per session, `selftest.json`, `lookahead_check.json` |
| run folder `code/build_panel.py` | the builder (stages `list`, `selftest`, `reduce`, `assemble`). sha256 `054a7e63...eb70` |
| run folder `code/check_lookahead.py` | the independent recomputation + perturbation check. sha256 `df77d6b5...38c4` |
| run folder `build/` | copies of `BUILD_LOG.md`, `sessions.csv`, `selftest.json`, `lookahead_check.json` |

Run folder = `/home/user/MCF-research/research/kestrel/runs/2026-12-27-KQ-vol-forecast`.

Re-run (about 6 minutes for reduce with 3 workers, 75 s for assemble):
```
B=<run folder>/code/build_panel.py; S=/home/user/kq01-scratch
python3 $B list --out $S; python3 $B selftest --out $S
for i in 0 1 2; do nohup python3 $B reduce --out $S --shard $i/3 > $S/logs/reduce_$i.log 2>&1 & done
python3 $B assemble --out $S        # after the three workers finish
python3 <run folder>/code/check_lookahead.py --out $S
```
`reduce` also takes `--days 2025-06-02,2025-06-03` or `--from / --to`, and `--force`. A finished session
(`meta/<day>.json` exists) is skipped.

## 2. How it was built

- **reduce** (per session, 3 parallel processes): download the 1min pack to `raw/`, reduce it to one row per
  (symbol, decision time) with today's features and the targets, plus a per-symbol session summary
  (bars, first minute, 5-min realised variance); download the 1day pack it may use, run the footer check, compute
  the daily features; delete the raw packs. 458 sessions, 6.62 GB downloaded, 528,120,605 one-minute bars.
- **assemble** (one process): calendar K, trailing features from the previous K-sessions only, eligibility,
  per-month panel files, then the three final files, `sessions.csv`, `BUILD_LOG.md`.
- The intermediate folders `red/`, `sym/` and `panel/` (per-month files) were **deleted** after the checks: they are
  duplicates of the final files, and `red/` held holdout targets in loose files. A fix needs a full re-run (6 min).
- Locked block: asserted in code (`assert_unlocked`, the release-tag list, the footer check, and after each load).
  No pack before 2025-03-03 was downloaded. The 1day packs of sessions before 2025-05-20 were never downloaded.

## 3. Sessions

| block | sessions with a pack | FULL (in K) | not FULL | purge | daily source |
|---|---|---|---|---|---|
| warm-up 2025-03-03..03-31 | 21 | 21 | 0 | 0 | none (1min packs only) |
| FIT 2025-04-01..12-31 | 190 | 187 | 3 (1.6%) | 0 | 34 donor (`1day-2025-05-20`), 156 own |
| VALIDATION 2026-01-02..06-30 | 123 | 123 | 0 | 5 | own |
| HOLDOUT 2026-07-01..12-24 | 124 | 120 | 4 (3.2%) | 5 | own (67 "2y" + 57 "live" tier; 53 live FULL) |

- **Missing packs: none.** The 16 weekdays without a pack are all market holidays (2025-04-18, 05-26, 06-19, 07-04,
  09-01, 11-27, 12-25; 2026-01-01, 01-19, 02-16, 04-03, 05-25, 06-19, 07-03, 09-07, 11-26).
- **Not FULL, removed from K (no rows in dev / holdout, skipped by every "previous N sessions" feature):**
  2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27, 2026-12-24 (half-days: fewer than 2,000 symbols with a bar after
  15:00) and 2026-12-02 (SPY 153 bars, pack ends 12:02), 2026-12-15 (SPY 74 bars, pack ends 10:43).
- **Purge (flag `purge` = 1, as expected in the prereg):** 2026-01-02, 01-05, 01-06, 01-07, 01-08 and 2026-07-01,
  07-02, 07-06, 07-07, 07-08.
- Scored holdout sessions available: 120 - 5 purge = 115 (INFRA floor 90). Not-FULL share per block is at most 3.2%
  (INFRA limit 10%).
- Footer checks: 437 done (403 own packs + the donor pack once per donor session), 0 failed. Earliest `ts` in any
  accepted 1day pack: 2025-03-03 (the donor pack). Duplicated (symbol, ts) bars: 0. Bars outside 09:30-15:59: 0.
- Median symbol has 274 of 390 minutes with a bar; 27.2% of actual bars have H = L (the prereg saw 280 / 28% on one day).

## 4. Deviations and things to know (read before using the panel)

1. **Half-days.** The task text said "drop decision times whose 60-min window passes the early close". The committed
   PREREG says half-days fail the FULL test and leave K entirely. The PREREG was followed: half-days have no rows
   in dev / holdout. In `panel_live_x` the 4 non-FULL live sessions are present (for Live lots traded those days)
   with `k_idx = -1`, `elig = 0`, trailing features from the K-sessions before them; on 2026-12-02 only 09:50-11:30
   exist and on 2026-12-15 only 09:50 and 10:30 (the packs stop).
2. **Per-month files.** The builder is two-pass (trailing features need the calendar first), so `reduce` writes
   per-session files and `assemble` writes the per-month panel files; both were deleted after the final files were
   written (section 2).
3. **Formula self-test: pre-registered band narrowly missed.** Mean per-bar estimate / true variance:

   | case | PK 1m | GK 1m | RS 1m | PK 5m | GK 5m | RS 5m |
   |---|---|---|---|---|---|---|
   | driftless, 1,000 sub-steps, 200 paths (pre-registered) | 0.9596 | 0.9415 | **0.9399** | 0.9859 | 0.9731 | 0.9709 |
   | drift 2 sd per minute, 1,000 sub-steps (pre-registered "strong drift"; the level was my choice) | 2.43 | 1.43 | **0.9152** | 8.24 | 3.30 | **0.9240** |
   | drift 0.5 sd per minute, 1,000 sub-steps (diagnostic) | 1.055 | 0.977 | 0.9420 | 1.458 | 1.143 | 0.9687 |
   | driftless, 8,000 sub-steps, 60 paths (diagnostic) | 0.9838 | 0.9768 | 0.9762 | 0.9897 | 0.9928 | 0.9947 |
   | drift 2 sd per minute, 8,000 sub-steps (diagnostic) | 2.47 | 1.49 | 0.9674 | 8.32 | 3.36 | 0.9676 |

   Band = 0.94..1.02. RS 1-min is 0.9399 without drift and 0.915 / 0.924 with the 2-sd drift, so the test as written
   FAILS. The shortfall shrinks towards 1 with finer steps and PK / GK rise with drift while RS does not, which is
   what correct formulas do under discrete sampling. I did not change the band or the step count to make it pass;
   the skeptic (item 12) should rule on it and cross-check the formulas against TTR. Yang-Zhang: mean estimate /
   true = 0.945 (gap included) and 0.923 (open-to-close part) on simulated days of 390 steps (same downward bias).
4. **ATR14.** The numpy ATR equals a literal transcription of `mcf/features.py atr()` on 300 random daily frames
   (max abs difference 0.0), and the look-ahead check recomputed `atr14` with that transcription on 3 real rows.
   The Live-lot reproduction (skeptic item 11) is still to do: this build does not settle the INFRA condition
   "ATR14 cannot be reproduced".
5. **Eligibility is 77%, not the ~85% in the prereg's estimate.** The prereg number was the static filter + E5 on
   one day. E5 (bars so far) drops 13.1% of panel rows; the trailing-history rule E6 drops a further 9.9% that pass
   E5 (thin names rarely have 195 bars a day, so their past sessions are not "valid"). About 2,350 eligible
   symbols per decision time instead of 2,400-2,470. No rule was changed.
6. **Zeros in the estimator columns.** No `v_*` value is negative among eligible dev rows, but some are exactly 0
   (every bar in the window flat, or Rogers-Satchell on bars that close at an extreme): `v_rs_1m_w30` 42,782 rows
   (1.2%), `v_rs_1m_w60` 11,711, `v_rs_1m_so` 5,465, `v_rs_5m_w30` 2,682, `v_pk_1m_w30` / `v_gk_1m_w30` 505 each.
   The x floor `0.01 / p0` of the prereg handles them; analysts must apply it before taking logs.
7. **`rv_d`, `rv_w`, `rv_m`, `rv_today` are stored raw**, not floored. The prereg floor `(0.01 / p0)^2` is applied by
   the analyst before logs (`rv_today` = 0 on 13 eligible dev rows).
8. **Bad prints.** 8 eligible dev rows have y_range above 50% (max 102%). Left in, as pre-registered (skeptic item 10).
9. **Donor sessions.** 34 sessions (2025-04-01..05-19) take daily bars from `1day-2025-05-20` (rows dated
   2025-03-03 or later and before the session). Rows per session there (13,936) are in line with the following
   weeks (13,718), so the donor rule did not visibly thin the universe. Not verified and not used: the release
   listing shows the March-2025 1day packs growing from 120 KB, which suggests they already start at 2025-03-03;
   they were not downloaded.
10. `session` and `tau` are strings ("2026-01-23", "11:30"). `k_idx` counts FULL sessions from 2025-03-03 = 0.
11. `panel_live_x`: 4 rows have no `atr14` (symbol without daily bars); 943,528 of 1,181,987 rows pass the static filter.

## 5. Columns dictionary (63; `panel_live_x` has the 54 without the target group)

**Keys (8)**
- `symbol` string. `session` string YYYY-MM-DD. `tau` string "09:50" / "10:30" / "11:30" / "13:00" / "14:30".
- `m_t` int16: minutes from 09:30 to tau (20, 60, 120, 210, 300). `k_idx` int16: index in calendar K (-1 = not FULL,
  live_x only). `block` FIT / VAL / HOLD. `purge` int8. `tier` "2y" (2-year history bars) / "live" (Live session bars).

**Eligibility (12)**
- `n_daily` int16: daily bars before the session in g (last 30; at most 21..30 on donor sessions).
- `prev_close` float64: close of the last daily bar before the session.
- `dv_med20` float32: median close x volume of the last 20 daily bars (dollars).
- `atr14` float64: the system's ATR14 in dollars (simple mean of the last 14 true ranges), fixed for the session.
- `atr_pct_prev` float32 = atr14 / prev_close.
- `m_first` int16: minute of the symbol's first bar today. `n_bars_sofar` int16: actual bars with m < m_t (data-quality
  flag "bars present so far"). `m_last` int16: last actual bar before m_t.
- `p0` float64: close of the last actual bar with m_t - 5 <= m <= m_t - 1.
- `adj_ok` int8: |ln(p0 / prev_close)| <= ln 3 (E7). `elig_static` int8: E2-E4 (always 1 in dev / holdout).
- `elig` int8: E1-E7 all hold. Purge is NOT part of `elig`: fit and score on `elig == 1 & purge == 0`.

**Targets (9; bars with m >= m_t only)**
- `n_bars_60` int16: actual bars in m_t..m_t+59 (data-quality flag "bars present in the target window").
- `hi60`, `lo60` float64: max high / min low of those bars (NaN when the window has no bar).
- `y_range` float32 = max(hi60 - lo60, 0.01) / p0 (primary target). `y_floor` int8: the one-tick floor binds.
- `y_env` = max(max(hi60, p0) - min(lo60, p0), 0.01) / p0. `y_exc` = max(hi60 - p0, p0 - lo60, 0.01) / p0.
- `y_range120`: as y_range over m_t..min(m_t + 119, 389). `y_rangeclose`: over m_t..389.

**Baseline inputs (5)**
- `x_b0` = atr14 / p0. `wr_prev`: y_range of the same window at the previous K-session (NaN if that symbol-session
  is not valid). `wr_mean20`: mean of the valid ones over the previous 20 K-sessions; `wr_n20` int8: how many.
- `or20` = max(range of actual bars 09:30-09:49, 0.01) / p0.

**Intraday estimators (18, mean per-bar variance term on the filled grid, bars m <= m_t - 1)**
- `v_{pk|gk|rs}_{1m|5m}_{w30|w60|so}`: Parkinson / Garman-Klass / Rogers-Satchell; 1-min or 5-min bars; last 30 min,
  last 60 min, since the open. NaN when m_first > 4. Raw 60-min range: x = max(1.5958 x sqrt(v x 60 / b), 0.01 / p0).

**Diagnostic (1)**
- `zero1_so`: share of the m_t filled 1-min bars with H = L (data-quality flag "zero-range bar share").

**Daily Yang-Zhang (4, variance per day)**
- `v_yz_d10`, `v_yz_d20` (gap included), `v_yzrth_d10`, `v_yzrth_d20` (open-to-close part).
  x = max(1.5958 x sqrt(v x 60 / 390), 0.01 / p0).

**HAR (6)**
- `rv_d`: 5-min close-to-close realised variance of the previous K-session; `rv_w` / `rv_m`: mean of the valid ones
  over the previous 5 / 20 K-sessions; `rv_w_n`, `rv_m_n` int8: how many; `rv_today`: today so far (complete 5-min
  bars before m_t). Raw (unfloored).

`sessions.csv`: session, tier, release_tag, full, reason, spy_bars, n_symbols, k_idx, block (WARM / FIT / VAL / HOLD),
purge, daily_source (none / own / donor 1day-2025-05-20), n_rows, n_elig.

## 6. Sanity statistics — DEV FILE ONLY (source: 2-year history bars, 2025-04-01..2026-06-30)

- Rows 4,723,206; sessions 310 (FIT 187, VAL 123); distinct symbols 4,578; duplicate keys 0.
- FIT 2,684,890 rows / 2,068,006 eligible. VAL 2,038,316 rows / 1,568,825 eligible (74,519 rows in the 5 purge sessions).
- Symbols per (session, decision time): static filter mean 3,047 (min 2,637, max 3,620); eligible mean 2,346
  (min 1,964, max 2,750). The universe grows over time (about 2,810 rows per time in Apr 2025, about 3,480 in Jun 2026).

| decision time | panel rows per session | eligible per session | eligible rows (dev) |
|---|---|---|---|
| 09:50 | 3,068 | 2,318 | 718,434 |
| 10:30 | 3,057 | 2,356 | 730,442 |
| 11:30 | 3,047 | 2,364 | 732,760 |
| 13:00 | 3,018 | 2,343 | 726,260 |
| 14:30 | 3,046 | 2,351 | 728,935 |

**Target `y_range` (next-60-minute high-low range, % of price), eligible dev rows:**

| decision time | mean | 1% | 5% | 25% | median | 75% | 95% | 99% | max | median y / x_b0 |
|---|---|---|---|---|---|---|---|---|---|---|
| 09:50 | 1.893 | 0.304 | 0.473 | 0.889 | 1.408 | 2.298 | 4.898 | 8.691 | 81.0 | 0.403 |
| 10:30 | 1.463 | 0.242 | 0.371 | 0.682 | 1.078 | 1.771 | 3.828 | 6.654 | 102.0 | 0.310 |
| 11:30 | 1.122 | 0.188 | 0.287 | 0.523 | 0.825 | 1.361 | 2.916 | 5.080 | 50.2 | 0.239 |
| 13:00 | 1.019 | 0.155 | 0.240 | 0.454 | 0.722 | 1.208 | 2.688 | 5.064 | 47.0 | 0.209 |
| 14:30 | 0.975 | 0.143 | 0.233 | 0.448 | 0.711 | 1.180 | 2.575 | 4.532 | 49.7 | 0.204 |

The last column is the median next-hour range as a fraction of ATR14 (descriptive: the clock shape; the system's
1R = 0.25 x ATR14 sits between the 10:30 and 11:30 medians). Median y_range by block: FIT 1.30 / 0.99 / 0.78 / 0.68 /
0.66 %, VAL 1.57 / 1.20 / 0.89 / 0.78 / 0.79 % (validation is a wider-range period than fit).

**Share of panel rows (static filter passed, p0 defined) failing each quality / eligibility flag, %:**

| flag | 09:50 | 10:30 | 11:30 | 13:00 | 14:30 | all |
|---|---|---|---|---|---|---|
| E5 first bar after 09:34 | 0.09 | 0.09 | 0.08 | 0.08 | 0.09 | 0.09 |
| E5 bars so far < 50% of minutes | 12.40 | 12.20 | 12.63 | 13.58 | 14.78 | 13.12 |
| E6 same window yesterday not valid | 14.12 | 13.75 | 13.56 | 13.36 | 13.65 | 13.69 |
| E6 fewer than 15 of 20 valid windows | 19.50 | 19.13 | 18.95 | 18.68 | 19.00 | 19.06 |
| E6 yesterday's realised variance not valid | 13.63 | 13.33 | 13.12 | 12.65 | 13.16 | 13.18 |
| E6 fewer than 4 of 5 valid days | 16.76 | 16.45 | 16.22 | 15.71 | 16.25 | 16.28 |
| E6 fewer than 15 of 20 valid days | 19.02 | 18.72 | 18.50 | 17.99 | 18.53 | 18.55 |
| E7 adjustment guard | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| **not eligible (any)** | 24.46 | 22.93 | 22.43 | 22.37 | 22.80 | 23.00 |

**Among eligible dev rows:**
- y floor binds on 0.03% of rows (0.003% at 09:50 up to 0.058% at 14:30); INFRA limit is 2% (holdout not looked at).
- Bars in the target window: mean 53.4 of 60; fewer than 30 bars on 1.81% of rows; no bar at all on 1 row.
- Bars so far / minutes so far: 5th percentile 0.61, median 0.96; 79.6% of rows have at least 0.8 (sensitivity S2).
- Zero-range share of the filled 1-min bars so far: 20.6% at 09:50 rising to 28.0% at 14:30.
- Raw Parkinson 1-min W30 forecast sits on its x floor on 0.06% of rows.
- No NaN in any feature column (only `hi60` / `lo60` on the 1 row with no bar in the window).
- Price buckets by p0: [2, 10) 9.3%, [10, 30) 29.2%, [30, 100) 38.6%, [100, inf) 22.9%.
- dv_med20 terciles on eligible FIT rows, descriptive only (`cuts.json` is the analyst's to freeze): about $37.1M and $137.3M.

**Holdout file: counts only.** 2,014,685 rows, 120 sessions (2026-07-01..2026-12-23), 67 sessions / 1,116,567 rows
in the "2y" tier and 53 sessions / 898,118 rows in the "live" tier; 1,530,793 eligible rows; 88,148 rows in the 5
purge sessions; schema identical to dev; duplicate keys 0; NaN count in feature columns among eligible rows = 0.
No target column of the holdout file was read after it was written.

## 7. No-look-ahead unit check (`code/check_lookahead.py`, seed 20261228) — PASS

3 random eligible dev rows; for each the session pack, the 20 previous K-session packs and the 1day pack were
downloaded again and all 53 non-key columns recomputed with separate code (plain loops per minute; features from a
bar table cut to m <= m_t - 1 before any arithmetic; targets from bars m >= m_t only; ATR from the transcribed
system function):

| row | largest relative difference over 53 columns | column |
|---|---|---|
| HCA 2026-01-23 11:30 | 4.0e-8 | v_pk_1m_w60 |
| STZ 2025-11-18 09:50 | 5.6e-8 | rv_w |
| PTCT 2026-06-29 11:30 | 4.7e-8 | dv_med20 |

Differences are float32 storage rounding. Perturbation test on the same 3 (session, time) pairs with the builder's
own code: multiplying every bar at m >= m_t by 3 left all 28 same-day feature columns bit-identical for every
symbol (4,178 / 4,151 / 4,515 rows) and changed the target on 99.6-99.8% of rows.
The check does not cover: the holdout file, the DST weeks specifically, or survivorship (skeptic items 1, 3).

## 8. Disk

`/home/user/kq01-scratch` = 1.5 GB after cleanup (peak 4.0 GB): panel_dev 832 MB, panel_holdout 351 MB,
panel_live_x 152 MB, daily/ 128 MB, recon/ 25 MB (the prereg agent's), meta/ 2 MB. `raw/` is empty.
