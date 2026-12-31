Educational only — not financial advice

# KQ-08 BUILD — the panel for the mutual-information triage (nothing scored)

Run 2026-12-31-10 KQ, step 1 (Builder). Bar study on **2-year history bars** (to 2026-10-05) and **Live session
bars** (from 2026-10-06). Research only: 0 Alpaca requests, 0 journal reads, 0 orders, no config or rule touched.
**0 configurations scored.** No number in this file joins a real feature to an outcome. The only outcome figures
are counts, the spread of the 60-minute move per clock on DEV (PREREG section 8 asks for it) and the planted
controls against `side` (noise columns, PREREG section 3).

## 1. Failures and warnings first

1. **Two sessions carry truncated prior-day levels: 2026-12-03 and 2026-12-16** (the sessions after the short
   packs 12-02 and 12-15). `gap`, `dist_pdh_atr`, `dist_pdl_atr` there use a prior "day" that ends at 12:02 /
   10:43 ET. Flag `prev_short` = 1 (26,633 holdout rows, 1.8%; a few names carry it 1-3 sessions longer because
   they were absent in between). On the same two sessions the 5% price-basis guard fires falsely on 187 name-days
   (carried close at noon vs the real close), which blanks most family-A features on 359 rows. Skeptics should
   check that no result leans on these two sessions.
2. **The PREREG "in money" conversion used a move spread that is too small.** Measured on DEV (2-year history
   bars, 291 sessions, 3.49M rows), the 60-minute move has a standard deviation of 1.24R at 09:50, 0.97R at
   10:30, 0.74R at 11:30, 0.66R at 13:00 and 0.66R at 14:30 (raw; 1.13 / 0.86 / 0.66 / 0.57 / 0.58R for the
   target `y`). PREREG section 9 assumed 0.8R / 0.36R. Freeze must restate the minimum detectable effect in R.
3. **The 14:30-only planted control holds its nominal size only in the by-clock form (F1).** In the pooled F0
   table it is 5x smaller (0.00004 / 0.00010 / 0.00036 nats), because a pooled table dilutes a one-clock effect
   by the square of the clock's share. Gate 0 (iii) must read the clock plant in F1, as PREREG says.
4. **Panel is 4.99M rows, not "about 3.5M"** (2,380 names x 5 times x 406 sessions; the PREREG arithmetic was
   low). Nothing was cut; no liquidity subsample was needed.
5. **`cost_lr8_r` leaves out regulatory fees** (up to 0.0033R on the 12 rows checked against
   `mcf.costs.lot_costs`) and prices the exit leg at the entry print. Borrow is not modelled. The cents-based
   cost columns are off on the roughly 5% of 2-year rows that sit on a re-based price (KNOWLEDGE section 8); not
   corrected, only the 1.5x guard (E7) applies.
6. **The intermediate reductions (`s5/`, 2.0 GB) were deleted** to keep scratch under 4 GB (now 2.0 GB with the
   venv). The look-ahead and row checks need them: `build_kq08.py reduce` rebuilds them in 10 minutes and the
   check showed a re-download reproduces the stored arrays exactly (0 of 6 sessions differ).

## 2. What was built

Scratch `/home/user/kq08-scratch/` (not in git). Loader: `code/kq08_load.py` (checks sha256 on every load).

| file | rows | columns | content |
|---|---|---|---|
| `panel_dev.parquet` | 3,498,552 | 95 | DEV-FIT + DEV-VAL: keys, 49 features, 2 negative controls, outcomes, `fut30` |
| `panel_dev_plants.parquet` | 3,498,552 | 10 | `rid` + the 9 planted controls (same row order as `panel_dev`) |
| `panel_hold_x.parquet` | 1,494,764 | 76 | HOLDOUT: keys, 49 features, 2 negative controls. No outcome column |
| `locked/panel_hold_y.parquet` | 1,494,764 | 20 | HOLDOUT outcomes + `fut30`, keyed by `rid`. `load_hold_y()` refuses without `KQ08_HOLDOUT=1` |
| `sessions.csv` (copy in `build/`) | 457 | | every pack day: full flag, block, D1-D5, purge flag |

One row = name x session x decision time (09:50, 10:30, 11:30, 13:00, 14:30 ET; `ti` 0-4, `m_t` 20 / 60 / 120 /
210 / 300). `rid` = cell x 10,000 + symbol index; `cell` = `k_idx` x 5 + `ti`. `session` loads as a date.

**Sessions (the Builder's calendar equals the PREREG table exactly).** 457 pack days, 451 full.

| block | dates | full sessions | rows |
|---|---|---|---|
| warm-up | 2025-03-03..04-21 | 35 | 0 (state only) |
| DEV-FIT | 2025-04-22..12-31 | 173 | 1,955,410 |
| purge | 2026-01-02..01-08 | 5 | 0 (state only, not written) |
| DEV-VAL | 2026-01-09..06-30 | 118 | 1,543,142 |
| purge | 2026-07-01..07-08 | 5 | 0 (state only, not written) |
| HOLDOUT | 2026-07-09..12-23 | 115 = 62 2-year tier (805,368 rows) + 53 Live tier (689,396 rows) | 1,494,764 |

DEV blocks: D1 2025-04-22..07-16 (58), D2 07-17..10-07 (58), D3 10-08..2026-01-09 (58), D4 01-12..04-06 (58),
D5 04-07..06-30 (59); `dpurge` = 1 on the first 5 sessions of D2-D5. Not full, excluded: 2025-07-03, 11-28,
12-24, 2026-11-27 (half-days), 2026-12-02, 12-15 (short packs). Rows per session 10,459-13,922 (DEV, median
11,891) and 12,199-13,759 (holdout); rows per cell 2,026-2,807; 1,455 + 575 cells, none under 200, none dropped.
Daily bars: own `1day` pack on 402 days, donor `1day-2025-05-20` (rows from 2025-03-03) on the 55 days before it.

**Columns.**
- Keys: `rid, symbol, session, k_idx, ti, m_t, cell, block, dblock, dpurge, tier, n_cell`.
- Helpers known at the decision: `p0` (last actual close in the 5 minutes before), `atr14`, `prev_close`,
  `dv_med20`, `beta`, `beta_fit`, `or20_3` (size state: third of `or20` in the cell), `liq_rank` (rank of
  `dv_med20` in the cell, 1 = most liquid), `ssr` (bar proxy: low <= 90% of the prior close today before the
  decision, or the same test on the previous day), `prev_short`, `basis_break`, `n_bars_sofar`, `atr_d5`.
- Features: the 49 of PREREG section 4 (`kq08_load.FEATS`; pairs in `PAIRS`). Controls `neg_shuf`, `neg_noise`.
- Outcomes (bars at or after `m_t` only): `p1` (open of the first 1-minute bar in `m_t..m_t+4`), `m1`,
  `r_raw_bp`, `r_spy_bp`, `r_adj_bp` (= raw − beta x SPY), `r_raw_R`, `r_adj_R` (the simplest trade form before
  costs: long = +, short = −), `y` (market-adjusted, minus the cell median, in R, capped ±20), `abs_y`, `side`,
  `size3`, `rng60_bp`, `rng60_R` (high − low of the 60 minutes), `n_bars_60`, `fut30` (future-built control),
  `one_r_bp` (1R = 0.25 x ATR14 / `p1`), and three cost columns in R per round trip: `cost_lr8_r` (1 bp entry +
  max(1 cent, 1 bp) market exit), `cost_strict_r` (2 x (1 cent + 1 bp) + 1.4 bp), `cost_quote_r` (21 bp at
  09:50, 12 bp otherwise).
- DEV cost levels (mean / median R): LR8 0.059 / 0.044, LR8-strict 0.133 / 0.103, at the quote 0.282 / 0.250 at
  09:50 and 0.161 / 0.143 at the other times. Median 1R = 84 bp.

## 3. Checks

| check | result |
|---|---|
| Look-ahead: all bars from `m_t` on changed (prices x 1.37, volume x 7), 6 sessions x 5 times, rows rebuilt | **0 of 16,353,864** key / feature / control cells changed; outcomes at `m_t` changed on 99.6% of rows (the rest have no entry print); later-time features changed on 100% of rows |
| Seam: the 6 sessions rebuilt from a 32-session window vs the full build (incl. the tier seam 2026-10-06, the day after a half-day, the day after a short pack) | 0 cells differ |
| Re-download vs stored reduction | 0 arrays differ in 6 sessions |
| Session's own daily bar | 4,031-5,182 rows dated on or after the session sit in each `1day` pack; the builder drops them: daily facts identical with those rows physically removed (0 cells) |
| 20 rows by separate code (`check_rows.py`: long-format pandas on the raw pack, the ORIGINAL `heat_frame` / `extra_features` / `derive`, trading-code ATR, `np.cov` beta) | 56 feature / helper columns on 20 rows and 15 outcome columns on 12 DEV rows: largest relative difference 2e-7 (float32 storage); `cost_lr8_r` 0.4% (exit priced at the entry print). Holdout outcomes were not opened: the 8 holdout rows were checked on features only |
| Live frame vs a 16-session continuous frame | only the EMA items move: `emaDiff` up to 0.0012, `macdPct` 0.0057, `heat` 0.12 (20 rows) |
| Locked block | no pack before 2025-03-03 listed or fetched; `1day` packs before 2025-05-20 never opened; `assert_unlocked` on every date |
| Outcome rows missing (no entry print) | DEV 0.32%, holdout 0.32% (count only) |
| `side` balance on DEV | 1,743,232 down / 1,743,215 up / 12,105 none; `size3` thirds equal within 0.1%; 13 rows at the ±20R cap |
| Eligible rows lost (Gate 0: <= 5%) | 0.7% of DEV rows and 0.9% of holdout rows lack one or more of the 49 features |

**Missing values.** Every feature is under 1% missing, so by PREREG those rows are dropped for that feature (no
"missing" bin): `upper_wick` / `lower_wick` 0.6% (bar with high = low), the five `dist_*_atr` + `dayRangePos`
0.01% DEV / 0.17% holdout, `rv_d` 0.1%, all others under 0.03%.

**Ties inside the cell (share of rows whose value is shared in the cell).** Over the 5% line that skips a
feature in the KSG cross-check: `zero1_so` 99.9% (21% of rows are exactly 0), `upper_wick` 57%, `lower_wick`
57% (a third are 0), `flow3` 22% (11% at −1), `rsi5` 21%, `pricePosition` 13%, `lprice` 10%, `dayRangePos`
8%, and the three flags (`vwapReclaim` 0 on 79%, `bear_div` 95%, `bull_div` 95%). All others under 4%.

**Planted controls (DEV, 3,486,447 rows with a side; plant decile in the cell x side, Miller-Madow).**

| plant | effect | target nats | pooled table | by-clock tables |
|---|---|---|---|---|
| `plant_mono_0002 / 0005 / 0020` | z + k x side, k 0.0204 / 0.0323 / 0.0646 | 0.0002 / 0.0005 / 0.002 | 0.000206 / 0.000509 / 0.001978 | same |
| `plant_ushape_0002 / 0005 / 0020` | z x exp(k x side), k 0.0167 / 0.0264 / 0.0529 | same | 0.000185 / 0.000513 / 0.001922 | same |
| `plant_clock_0002 / 0005 / 0020` | z + k x side at 14:30 only, k 0.0457 / 0.0723 / 0.1446 | same | 0.000037 / 0.000104 / 0.000364 | 0.000196 / 0.000536 / 0.001926 |

Sizes were set on synthetic data (8M rows), then checked on the real `side`. Seeds 11-19; `neg_shuf` seed
(1, cell), `neg_noise` seed (2, cell).

**Parity with `metric_map.json` (feature quantiles only).** 35 sessions 2026-06-30..08-25, 463,856 rows. Share
of my rows below their decile cuts, largest gap from the nominal share over the 10 / 30 / 50 / 70 / 90% cuts:
15 of 29 metrics within 0.03; worst `volumeSurge` 0.15, `atrPct` 0.11, `flow3` and both wicks 0.10 (point
masses), `volumeRatio` 0.09. Without my 09:50 rows (their frame is every 5 minutes 09:50-15:00, mine is 20%
09:50) the worst are the same point-mass items at 0.10, `volumeRatio` 0.08, `atrPct` 0.055; 20 of 29 within
0.02. Rough by design: their universe is 1,226 names, mine about 2,400.

## 4. How it was built, and the data traps

Code: `code/build_kq08.py` (`reduce`: 3 workers, 9.5 minutes, each pack deleted after use; `build`: one process
in date order, 10.5 minutes), `code/finalize.py`, `code/check_lookahead.py`, `code/check_rows.py`,
`code/kq08_load.py`. Download, calendar, minute grid and ATR helpers are imported from the KQ-04 builder.

- **Calendar K**: SPY >= 385 bars, first at 09:30, last at or after 15:58, >= 2,000 names with a bar after 15:00.
- **Eligibility E1-E7** as KQ-04: full session; >= 21 daily bars; prior close and `p0` >= $2; median 20-day
  dollar volume >= $5M; ATR14 / prior close >= 1%; first bar by 09:34 and half the minutes present; >= 15 valid
  of the previous 20 full sessions; price-basis guard.
- **Trailing state** is read before the session in hand updates it: last 60 five-minute bars, previous-session
  high / low / close, 14 daily true ranges, and 20-session rings (valid days, volume to each clock, 60-minute
  range at each clock, 5-minute return sums for beta).
- **Beta**: slope of 5-minute returns on SPY over the previous 20 full sessions (with intercept, >= 150
  returns), half-shrunk to the prior from `mcf/analytics/madj.py ETF_BETA` (else 1.0), bounded −4..+4. Every
  panel row has a fitted beta.
- **Half-days and short packs**: never a panel session; their bars feed the 60-bar tail only up to 13:00 ET
  (42 bars; 30 and 14 on the two short packs).
- **Price basis**: E7 uses the daily prior close AND the carried last 5-minute close (1.5x, 14-session hold). A carried
  close more than 5% from the daily prior close resets that name's carried bars (813 name-days in all packs;
  420 panel rows flagged `basis_break`).
- **Missing minute bars** are flat bars with zero volume, never a halt; a row needs half the minutes so far.
- **Volatility-screened packs, survivor bias, class-file gaps**: not fixable here. No class file is used;
  leveraged single-stock products missing from `ETF_BETA` get a prior of 1.0.

## 5. Deviations from PREREG / the task

1. Family A is a wide (all names at once) transcription of the code-branch functions, not a per-symbol call
   (about an hour saved). Proven equal to the original functions on 20 rows (section 3).
2. The frame is the prior 60 five-minute bars + today (the live frame), so EMAs start 60 bars back; `gap`,
   prior-day high / low and the 5-minute daily ATR are carried from whole prior sessions, as a continuous
   frame gives them.
3. Five-minute bars come from the filled 1-minute grid (KQ-04 convention); a vendor frame omits empty bars.
4. E7 is wider than registered (adds the carried close), and the 5% basis reset is new. Both use only prices
   known before the open.
5. The 10 purge sessions are not written to any panel file (they still feed trailing state).
6. File names follow PREREG section 8, not the `*_holdout_features` pattern; the plants sit in their own file.
7. `ladv` and `pdv` use daily-bar dollar volume (KH-04 used minute-built volume, 0.79 of it).
8. Trailing means (`wr_mean20`, `rvol20`, `rvol_sofar`) need 10 of the prior 20 sessions.
9. Live lots (P2) are not registered, so not built.
10. Commit trailer: the session's attribution lines, not the single line the task text names.

## 6. Open problems for the next steps

- Trailing volume means are not corrected across a split; `prev_gap_days` (stale daily bar) is not in the panel.
- `ssr` is a bar proxy (3.0% of DEV rows, 3.6% of holdout rows); borrow is not modelled.
- PREREG session counts and blocks are confirmed; the row count per cell is about 2,380, so analysts should
  size KSG subsamples (200 rows a cell) from `n_cell`.
- Skeptics: re-run `check_lookahead.py` after `reduce` if any code changes; `build/hashes.json` pins every file.

## 7. Hashes (sha256; full list in `build/hashes.json`)

| file | sha256 |
|---|---|
| `panel_dev.parquet` | 5f30d09dc7b397cf31703d35eaf6d1f68da83296ee32fce69a285b53163b342d |
| `panel_dev_plants.parquet` | 07ee0c6cf1aa9c167de8bcd20e17d0dd2982411486235b23d56d3a520e549ef0 |
| `panel_hold_x.parquet` | 113dfa44175db3a8f8f41cc1d735294ae4f757a36fd0ca1d1c75c49909690736 |
| `locked/panel_hold_y.parquet` | 853a6f5384766150aecb2006df702f05ea8afd8b0daee39ecb83bdf58efaa356 |
| `sessions.csv` | 2a6db12b7c4262b8b88c70a0b3c568697afb291655953d16c1f14d297d641623 |
| `code/build_kq08.py` | 484698bb2a3c2d1c46e7e6f9f122fc283c7ade59840f57c11681a4711a9c61ec |
| `code/finalize.py` | 03a618c271bb9692f460d67ea8367b770f8b7d8b16e388dc67020bc567975ba6 |
| `code/check_lookahead.py` | 9391ab02aa2b962d87c2dabc3bd291635266bc572533c9cb941b081af5dea662 |
| `code/check_rows.py` | 74f2c2a61b7f28e35b9da13ecb4d7d7a6004662038b9be8f38a4616ae1ab02c9 |
| `code/kq08_load.py` | 60932dd56d47923d616fa7fd867f07c07157036315521c9abad6d6bfd7d2a052 |
| KQ-04 `build_panel.py` (imported) | 0dbf871ef876196bdb88a9bf8619ebbc50e787e386c59efddbfee8e8a393d1a6 |

Detail: `build/build_report.json` (counts, missing values, ties, plants, parity), `build/lookahead.json`,
`build/check_rows.json`, `build/sessions.csv`.
