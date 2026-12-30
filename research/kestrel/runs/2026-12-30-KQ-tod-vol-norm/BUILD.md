Educational only — not financial advice

# KQ-04 BUILD — panel for the time-of-day volatility-normalisation study (stage 1 of PREREG.md)

Built 2026-12-30 22:16-22:33Z by the panel builder. **Nothing was scored: configurations scored so far = 0.**
Sources: **2-year history bars** (release `bars2y-*`, sessions to 2026-10-05) and **Live session bars** (`bars-*`,
from 2026-10-06); the lot table is **Live** (9 arena journals). No trade simulated, no setup / config touched.

**In plain words (7 lines).**
1. The panel is built as PREREG section 11 says: 40 columns, one row per eligible (stock, session, ten-minute
   decision time 09:50..14:50). No size fallback was needed (projection 2.28 GB, limit 3.0).
2. DEV (Apr 2025 - Jun 2026): 23,083,938 rows, 310 full sessions, about 2,400 eligible stocks per decision time.
   HOLDOUT (Jul - Dec 23, 2026): 9,726,686 rows, 120 full sessions (115 after the purge). The holdout was written,
   counted and hashed, never looked at; its outcomes sit in a separate file.
3. No pack is missing. 6 sessions are not full days (3 half-days in 2025, the 2026-11-27 half-day, the short packs
   2026-12-02 and 2026-12-15) and carry no panel rows. Nothing after 2026-12-23 was downloaded.
4. Clock shapes exist for every fitted / scored row (0 missing). First session with 20 earlier shape sessions:
   2025-04-22, as the design review expected; the 14 FIT sessions before it are flagged `purge = 2`.
5. The look-ahead check passed: 3 random rows recomputed from re-downloaded packs with separate code match to
   6e-8 (float32 rounding), including the full clock-shape vectors; changing every bar after the decision minute
   changes no feature; changing every bar of a session changes none of that session's shapes or trailing inputs.
6. Live-lot table built (31,685 lots after counting identical signals once; 30,938 usable), not scored.
7. Things to rule on are in section 5 (11 interpretations, 1 check not done: the FOMC dates could not be checked
   against the Fed's site from this machine).

## 1. Files

Scratch `/home/user/kq04-scratch/` (not in git; 2.5 GB after cleanup, peak about 2.9 GB, limit 4 GB).

| file | what | rows | size | sha256 |
|---|---|---|---|---|
| `panel_dev.parquet/` (15 monthly parts `part-YYYY-MM.parquet`) | FIT + VALIDATION, 2025-04-01..2026-06-30, x and y columns (40) | 23,083,938 | 1,582 MB | dataset `680dbd9e42d2f457964e4c2ffe1a6fef04b020bad0691911f99e7c734312d11f` |
| `panel_hold_x.parquet/` (6 parts) | HOLDOUT features (33 columns). **Stage 5 only.** | 9,726,686 | 513 MB | dataset `30cc78181911f66edc05abb5681dbd5f1f57d4beec9087bb788b1074b7e34ee6` |
| `panel_hold_y.parquet/` (6 parts) | HOLDOUT outcomes (8 keys + 7 outcome columns), same row order. **Stage 5 only.** | 9,726,686 | 160 MB | dataset `3196e4ffcccbd27ec941dc243f3edb6358f1ffd21de0b72c8339beac2fc254e0` |
| `shapes_dev.parquet` | pooled shapes P1 / P3, sessions 2025-04-22..2026-06-30 (296 sessions) | 309,024 | 3.2 MB | `39fabc73b41d28792434b18c23569ef32927da35c160a167fd1d28574fe344cd` |
| `shapes_hold.parquet` | the same for holdout sessions (incl. `abs60` = holdout outcome averages). **Closed until the freeze.** | 128,412 | 1.4 MB | `0963eeac9f7b92fbb8144e728c45620545cbbc0cacbf9314dcf64b1f0ace9894` |
| `live_x.parquet` | features only, 2026-10-06..12-23 (56 sessions), 63 closes, 17,540 symbol-sessions with a Live lot (31 columns) | 1,078,324 | 52 MB | `ea17ce06aadb10fd64d3b8b408bf449fac1791bf94122f7e862cd4abef279349` |
| `live_b5.parquet` | 5-minute low / high of the lot symbols (price-basis check only) | 1,368,354 | 7.7 MB | `32015c7c0aa83dc1a1b9f8d8ad47f18c44f7248c2cb1988329db7a41f3fcbf3e` |
| `live_lots.parquet` | Live closed lots, safe fields, R after LR8 costs, decision-bar features joined (62 columns). Built, not scored | 31,685 | 6.4 MB | `5cc9153bc41783437b608347eb188cc37def570f79e7926348aa70f8dcd774fe` |
| `symday.parquet` | per symbol-session daily / eligibility inputs (features only), all 457 sessions | 2,149,142 | 50 MB | `fb40df8dea3aee2e26cb83146d5e0bfc2e4008f7d52bc1743302b8854ed8f5b6` |
| `sessions.csv` | one row per session with a pack (457) | 457 | | `fa0fe5752ef9184d7d47f42830b82d4c070687e9d50c7901df077d33efc25170` |
| `symx/<day>.parquet`, `meta/` | builder intermediates (features only) and logs | | 94 MB | |

"dataset" sha256 = sha256 of the text made of one line `<sha256 of the part>  <part name>` per part, in name order;
every part's own hash is in `build/hashes.json`. Run-folder copies (`build/`): `BUILD_LOG.md`, `sessions.csv`,
`hashes.json`, `mid.json` (calendar K, purge flags, liquidity cuts), `pass2.json`, `lookahead_check.json`,
`live_lots_counts.json`, `atr_check.json`, `build.log`, `check.log`.

Code (run folder `code/`): `build_panel.py` sha256 `0dbf871ef876196bdb88a9bf8619ebbc50e787e386c59efddbfee8e8a393d1a6`,
`check_lookahead.py` `f76239af2e9bfbe148782bee614a9195901d8c4c2a9e899bb3d928ad93c280f8`, `kq04_load.py`
`22b17f17db140ec9dca122eed26924a707bec2b6c854a43d2792fe81a012a0c2`.

## 2. How analysts load DEV only

```python
import sys; sys.path[:0] = ["/home/user/kq04-scratch/pylib",            # pyarrow 27
    "/home/user/MCF-research/research/kestrel/runs/2026-12-30-KQ-tod-vol-norm/code"]
import kq04_load as L
cols = ["symbol", "session", "k5", "bucket", "block", "liq", "q1_ret15", "g2_ret15", "fwd60_r"]
dev = L.load_dev(cols)                      # purge == 0 rows only (173 FIT + 118 VAL sessions), asserts <= 2026-06-30
fit = dev[dev.block == "FIT"]; val = dev[dev.block == "VAL"]
shapes = L.load_shapes_dev()                # session, liq, k5, q, shape_p1, shape_p3, n_sessions
dev = L.with_u2(dev, shapes, "ret15")       # adds u2p1_ret15, u2p3_ret15, u2p2_ret15
symday = L.load_symday_dev()
```
- Always pass a column subset (the whole DEV panel is about 3.7 GB in RAM); `months=["2025-06", ...]` reads parts.
- `load_dev(..., fit_score_only=False)` also returns the purge sessions (they feed trailing profiles only).
- Do NOT open `panel_hold_x.parquet`, `panel_hold_y.parquet` or `shapes_hold.parquet` before the freeze.
  `L.load_holdout(freeze_sha256)` refuses to run until `FREEZE.md` holds that hash. `live_x` / `live_lots` hold no
  bar outcome and no `wr20`, but the Live read-out still runs only after stage 3 (it needs `shapes_hold`).
- `session` is a `datetime.date`; `symbol`, `block`, `tier` are categoricals; `abs60` = `fwd60_r.abs()`; UQ, UT,
  `fwdadj`, thresholds, baseline and sigma_q are the analysts' to compute (PREREG sections 4-7).

## 3. Sessions and row counts (counts only)

| block | sessions with a pack | FULL (in K) | not FULL | purge | fitted / scored | panel rows | daily source |
|---|---|---|---|---|---|---|---|
| warm-up 2025-03-03..03-31 | 21 | 21 | 0 | | 0 | 0 | donor `1day-2025-05-20` |
| FIT 2025-04-01..12-31 | 190 | 187 | 3 (1.6%) | 14 (`purge = 2`) | 173 | 13,131,681 (12,149,525 with purge 0) | 34 donor, 156 own |
| VALIDATION 2026-01-02..06-30 | 123 | 123 | 0 | 5 (`purge = 1`) | 118 | 9,952,257 (9,581,625) | own |
| HOLDOUT 2026-07-01..12-23 | 123 | 120 | 3 (2.4%) | 5 (`purge = 1`) | 115 | 9,726,686 (9,293,484) | own |

- HOLDOUT by tier: "2y" 67 sessions (62 scored), 5,433,474 rows; "live" 53 sessions, 4,293,212 rows.
- **Missing packs: none.** The 16 weekdays without a pack are market holidays (list in `build/BUILD_LOG.md`).
- **Not FULL (no panel rows, skipped by every "previous N sessions" window):** 2025-07-03, 2025-11-28, 2025-12-24,
  2026-11-27 (half-days), 2026-12-02 (pack ends 12:02), 2026-12-15 (pack ends 10:43). 2026-12-24 and everything
  later were never downloaded (`LAST_DAY = 2026-12-23`, asserted on every date and after every load).
- `purge = 1`: 2026-01-02, 05, 06, 07, 08 and 2026-07-01, 02, 06, 07, 08. `purge = 2`: the 14 FIT sessions
  2025-04-01..04-21 (fewer than 20 earlier shape sessions; rows present, `g2_*` empty, no shape rows).
- First shape session 2025-03-24 (ATR14 with 15 daily bars); first fitted session **2025-04-22** (20 earlier shape
  sessions). Shape window length `n_sessions`: 20 on 2025-04-22, 60 from 2025-06-18.
- INFRA conditions of PREREG section 9 that the build can test: scored holdout sessions 115 (floor 90); not-FULL
  share at most 2.4% (limit 10%); U2 shape missing on 0 of the fitted / scored rows (limit 5%); look-ahead check
  passed; scratch peak about 2.9 GB (limit 4), build about 10 minutes + 5.5 for the check (limit 40); ATR14 equals
  the system function's transcription (section 4). None is tripped.
- 1-minute bars read: 527,454,047 per pass (6.62 GB, read twice); duplicated (symbol, ts) 0; bars outside
  09:30-15:59 ET 0; non-positive prices 0. Footer checks 457, failed 0; earliest daily bar in any pack 2025-03-03.

**Eligibility (DEV, counts only).** About 4,625 symbols a session in the packs; 68.7% of symbol-sessions pass the
static filter E2-E4 (21 daily bars, price >= $2, dv_med20 >= $5M, ATR14 >= 1%). Of those: first bar after 09:34
0.15%; fewer than 15 valid sessions in the last 20 (E6) 21.4%; price-basis guard E7 0.28% (0.26% from the previous
14 sessions, the rest today's open gap). Rows passing static + E5 -> `elig`: FIT 14,355,566 -> 13,131,681; VAL
10,968,708 -> 9,952,257; HOLD 10,654,189 -> 9,726,686. Eligible stocks per (session, decision time) on DEV: mean
2,402, min 2,026, max 2,812 (KQ-01 had about 2,350). 31 decision times, `k5` = 0, 2, ..., 60; rows per bucket on
DEV: B1 2.96M, B2 4.49M, B3 4.49M, B4 4.46M, B5 4.46M, B6 2.23M. Duplicate keys 0.

**Liquidity cut points (R1; `dv_med20`, FIT `elig` rows of fitted sessions, 31 closes): $35,902,731 and
$133,950,365** (thirds are 33.3% each on those rows). To be copied unchanged into `SPEC.json`. Over all FIT `elig`
rows including the 14 `purge = 2` sessions they would be $35,848,631 / $133,871,304 (not used).

**NaN counts on DEV rows with purge 0 (21,731,150):** `p1` / `fwd30_r` / `fwd60_r` 79,442 (0.37%: no print in the
5 minutes after the decision; not scored by design), `fwd60s_r` 82,834, `wr20` 9,694 (fewer than 15 valid windows;
needed only for the INFO baseline). Every other column 0. `n_own` < 20 (P2 falls back to P1) on 0.56% of rows.

## 4. Look-ahead and hygiene checks (`code/check_lookahead.py`, seed 20261230) — PASS

DEV sessions only; the holdout files were not opened. Full output: `build/lookahead_check.json`.

| PREREG check | what was done | result |
|---|---|---|
| 1 (bars after the decision) | builder's own code on 3 random (session, time): 2026-04-24 14:20, 2025-07-29 14:20, 2026-04-28 11:10; every bar with m >= m_t x 3, volume x 7 | all feature arrays of every close up to that time bit-identical for all 4,138-4,974 symbols; 99.8-99.9% of outcome rows changed; 94-96% of later readings changed |
| 1, 8 (the session's own bars) | two full mini builds of 31 sessions (2026-04-09..05-21), one with EVERY bar of 2026-05-20 changed by a time-varying factor | for 2026-05-20: 1,044 shape values (P1 / P3, all 6 quantities), `g2_*`, `n_own`, `wr20`, `wr_n20`, `liq`, `atr14`, `prev_close`, `dv_med20`, `n_valid20`, previous-14 gap flag, static flags identical on all 82,130 rows; today's readings changed on 99.8-100% of rows; all 1,105,860 earlier rows identical; the next session's shapes and `g2` changed (the test has power) |
| 2, 3 (independent recomputation) | 3 random `elig` rows; the session's pack and the packs of its previous 60 K-sessions (1min + 1day, 61 x 2 packs a row) downloaded again; 34 panel columns and the 696 P1 / P3 values of that session and liquidity third recomputed with separate code (pandas wide tables, per-minute loops, sessions strictly before d only) | CVS 2025-06-18 11:10: max relative difference 5.5e-8 (columns), 5.9e-8 (shapes); BBVA 2025-11-18 14:20: 5.2e-8 / 5.8e-8; SBAC 2026-04-10 13:10: 5.0e-8 / 5.8e-8. All float32 rounding. E6 / E7 recomputed = eligible; `n_sessions` = 60 matched |
| 3 (own daily bar excluded) | daily rows are cut to date < session before any feature (asserted); covered by the recomputation | pass |
| 4 (bar starts, DST) | every bar must be dated the session in New York time (asserted); the first bar is 13:xx UTC in summer time and 14:xx in winter time on each side of 2025-03-09, 2025-11-02, 2026-03-08, 2026-11-01; SPY first bar is m = 0 on all 457 sessions; two recomputed rows have windows spanning a clock change | pass; duplicated (symbol, ts) 0 |
| 5 (ATR14, dates) | numpy ATR vs a literal transcription of `mcf/features.py atr()` on 500 random frames: max difference 0.0; the recomputation used the pandas transcription on real rows; locked-block / `LAST_DAY` asserts on every date, after each load and on the journals; footer check before each 1day pack | pass |
| 6 (holdout closed, R8) | holdout outcomes only in `panel_hold_y`; holdout `wr20` only in `panel_hold_x`; holdout shapes only in `shapes_hold`; `live_x` has no `wr20` | done |
| 7 | thresholds, baseline, sigma_q not built; liquidity cuts built from features only | done |

Not covered by the check: a recomputed row on the Live tier or in the holdout (by design), a window shorter than 60
sessions (the earliest row drawn, 2025-06-18, already has 60; its window does run through the donor weeks), the
liquidity cut points (taken from the build, features only), and the Live-lot ATR reproduction (KQ-01 skeptic item).

The first run of part 1 printed "identical = False". That was the check, not the builder: it compared the first
print of symbols whose first bar comes AFTER the decision time (7 symbols on 2026-04-28; such a symbol has no row
and no reading). The check now compares the first print on symbols that can have a row and separately asserts
that the others have no reading; the builder was not changed. Both runs are in `build/check.log`.

## 5. Deviations from PREREG and readings I had to choose (rule on these)

1. **Panels are folders of monthly parts**, not single files (R9 asks for per-month parts; a single-file copy would
   have doubled the disk use). `pandas.read_parquet(folder)` / `pyarrow.dataset` read them as one table.
2. **Panels hold `elig` = 1 rows only** (PREREG: "eligible rows"); the `elig` column is constant 1 there and varies
   only in `live_x`. UQ and `fwdadj` need only eligible rows.
3. **`purge` = 2** marks the 14 FIT sessions before 2025-04-22 (R1: "count as warm-up"). The schema said int8
   without values; fit / score on `purge == 0`.
4. **Liquidity cuts** use FIT `elig` rows of the fitted sessions (purge 0). The alternative reading (all FIT `elig`
   rows) moves them by 0.15% / 0.06%.
5. **E7** is read as "in the previous 14 K-sessions, wherever the stock traded" (not "the stock's last 14 traded
   sessions"). **ATR14 "defined"** for shape rows = 15 or more daily bars (the system function already returns a
   value at 14). `dv_med20` is the median of the last up to 20 daily bars.
6. **P2 own values** come from the filled 5-minute grid of the stock's valid sessions (first bar by 09:34, >= 195
   bars, ATR14 defined), each capped at 5 x that session's P1 cross-section mean of the stock's third on that day;
   `wr20` uses the same valid sessions. P1 / P3 "usable" sessions are K-sessions with a cross-section.
7. **`r5` shape rows also exist at `k5` = -2 and -1** (09:40, 09:45; same normalisation over 09:50..15:00, rows of
   the 09:50 close) so S5 can be computed at 09:50. Additive; `abs60` rows exist at the 31 scored closes only.
8. **`fwd60s_r` (S4)** shifts the whole window by one minute: first actual open in m_t+1..m_t+5, last actual close
   at or before m_t+60. **`rng60_r`** with no bar in the window is the one-tick floor (`y_floor` = 1), as in KQ-01.
9. **`live_x` has 31 columns**: no `wr20` / `wr_n20` (R8: they are trailing averages of holdout outcomes). Rows only
   for symbols whose first bar is by 09:34 (builder rule). Shapes for the three non-FULL Live sessions (2026-11-27,
   12-02, 12-15) are written to `shapes_hold` for the Live read-out; those sessions never enter any trailing window.
   `live_b5.parquet` is an extra file (price-basis check).
10. **`symday.parquet` has 6 extra columns** (`adj_prev_ok`, `shape_static`, `liq`, `n_daily`, `m_first`, `n_bars`).
    Its `atr14` also shows the 14-bar value on sessions with exactly 14 daily bars.
11. **Commit trailer**: the session attribution lines were used (as by the prereg and review commits), not the bare
    "Co-Authored-By: Claude" line of the task text.
12. **NOT DONE: FOMC dates were not checked against a public calendar.** `www.federalreserve.gov` does not resolve
    from this session (host not on the allowed list). `sessions.csv` column `fomc` carries the 14 PREREG dates as
    written (all are FULL sessions with a pack). Someone with web access should confirm them before stage 2 uses S3.

No size fallback was applied: after April and May 2025 the projection was 2.28 GB (64 bytes a row with zstd +
byte-stream-split float32); the three panels came to 2.26 GB. All 40 columns are present.

**What I looked at, for the record.** A test build over 2025-03-03..05-08 (FIT) printed three rows of one stock
(A, 2025-05-08, including their outcome values) and summary statistics of `g2_*`, `n_own`, `wr20`, `wr_n20`, `liq`,
`purge`; DEV NaN counts and row counts were printed; `lookahead_check.json` holds got / expected values of the three
recomputed DEV rows. No statistic of any outcome by trigger, unit or clock was computed. Of the holdout: row counts
from parquet footers and the bytes hashed for sha256, nothing else. `FOMC` in `build_panel.py` was trimmed to the
PREREG list while pass 1 was running (pass 1 does not use it); the committed file is the one that ran every later stage.

## 6. Live-lot table (`live_lots.parquet`; built, NOT scored)

Source: **Live**, run kind 'paper' (run_id 1), journals fetched read-only by branch name on 2026-12-30 (heads
`mcf-data` 171c6c46, `-testing` 44d7265e, `-testing2` 31c8a906, `-explore1` 81647247, `-livelab` 7cb4404b,
`-testingd` 1ed08266, `-testinge` f9f954b1, `-testingf` 6661f687, `-gen` 40de9897; Graveyard not read), SQL-limited
to 2026-10-06..2026-12-23 and asserted. The journal copies were deleted from scratch after the build.

- 31,709 closed lots on 56 sessions -> 24 identical signals dropped (key strategy | symbol | date | signal HH:MM,
  first branch in the PREREG order keeps it) -> **31,685 lots**: 24,862 before 2026-12-02, 6,823 from 2026-12-02
  (`regime`; never to be pooled).
- `drop_reason` (lot kept in the file, flagged): "" 30,938 usable; `no_bar_row` 616 (584 of them on 2026-12-02 /
  12-15 after the packs end); `signal_after_1500` 75 (no 5-minute close after 15:00 exists in `live_x`; PREREG R11
  gives such lots the 14:50 `abs60` shape value: the analyst may keep them for L1 only); `off_basis` 56 (entry fill
  more than 3% outside the low-high of the 5-minute bar holding the entry minute, KM-01's rule). 451 usable lots
  were signalled after 14:50 (`after_1450` = 1). 782 usable lots sit on non-FULL sessions (`full` = 0: 490 on the
  2026-11-27 half-day, 226 on 12-02, 66 on 12-15): PREREG does not say to drop them, the flag is there.
- Columns: the 15 safe journal fields; `r_lr8` (R after LR8 costs, `mcf.costs.with_cost_r`, code read from
  `/home/user/MCF`; `trades.meta` used only inside that call and then dropped; `mae_r` / `mfe_r` never read), `r_raw`,
  `branch`, `key`, `m_sig`, `m_entry`, `m_t`, `k5` (decision bar = last complete 5-minute bar at `signal_time`),
  `regime`, `risk`, `full`; the `live_x` features at (symbol, session, k5): `p0`, `atr14`, `atr_pct`, `liq`,
  `dv_med20`, `n_bars_sofar`, `elig`, `q0_*`, `q1_*`, `g2_*`, `n_own`, `or20_r`, `cost_*`, `bucket`, `tier`; and
  `has_row`, `low5`, `high5`, `has_bar`, `basis_ok`, `ebar_missing`, `after_1450`, `drop_reason`.
- 29,179 usable lots are on `elig` = 1 rows. The P1 / P3 and `abs60` shapes for L1-L3 come from `shapes_hold`
  (after the freeze), joined on (session, liq, k5, q).
- Rule changes inside the window (to be listed beside any figure): 10-23 ST-A, 10-29 -2R latch, 10-30 cost filter,
  11-12 LR8, 11-17 half-size testing lots, 11-23 burst brake, 12-02 ARENA-U2, 12-03 HALT-SCALE.

## 7. Schema (as PREREG section 11; float32 unless said)

- Keys (8): `symbol` (dictionary), `session` (date), `k5` (int8; 0, 2, ..., 60 in the panels, 0..62 in `live_x`),
  `m_t` (int16, = 20 + 5 x k5 minutes after 09:30), `bucket` (int8, 1..6), `block` (FIT / VAL / HOLD), `purge`
  (int8: 0, 1, 2), `tier` ("2y" / "live").
- Eligibility (7): `p0`, `atr14`, `atr_pct` (= atr14 / p0), `liq` (int8, 0..2), `dv_med20`, `n_bars_sofar` (int16),
  `elig` (int8).
- Triggers (8): `q0_fo`, `q0_ret15`, `q0_vwapd`, `q0_brange` (U0, fraction of price), `q1_*` (U1, ATR14 units).
- Per-stock shapes (5): `g2_fo`, `g2_ret15`, `g2_vwapd`, `g2_brange` (final shrunk P2 shape; = P1 when `n_own` < 20),
  `n_own` (int8).
- Baseline inputs (3): `wr20`, `wr_n20` (int8), `or20_r`. Cost yardstick (2): `cost_stop_r`, `cost_mkt_r`.
- Outcomes (7; `panel_dev` and `panel_hold_y`): `p1`, `fwd30_r`, `fwd60_r`, `fwd60s_r`, `rng60_r`, `n_bars_60`
  (int16), `y_floor` (int8). Rows are sorted by session, symbol, k5.
- U2-P1 / U2-P3 = `q1_*` / `shape_p1` / `shape_p3` of `shapes_*.parquet` on (session, liq, k5, q); U2-P2 = `q1_*` /
  `g2_*`. `sessions.csv`: session, tier, release_tag, full, reason, spy_bars, n_symbols, k_idx, block, purge, fomc,
  daily_source, n_rows (static + E5 rows), n_elig.

## 8. Re-run

```
S=/home/user/kq04-scratch; R=/home/user/MCF-research/research/kestrel/runs/2026-12-30-KQ-tod-vol-norm
pip install -q --target $S/pylib pyarrow; export PYTHONPATH=$S/pylib
B=$R/code/build_panel.py
python3 $B list --out $S                     # release listing (gh api, read-only)
python3 $B pass1 --out $S --workers 4        # 4.3 min: per-session symbol facts + daily features
python3 $B mid --out $S                      # calendar, E6 / E7, liquidity cuts, purge flags, symday, sessions.csv
# Live lots only: copy the 9 arena journals (read-only) to $S/journals/<branch>.db, e.g. for each branch
#   git -C /home/user/MCF-research fetch -q --depth 1 origin <branch> && git show FETCH_HEAD:journal.db > $S/journals/<branch>.db
python3 $B lotlist --out $S                  # (symbol, date) of closed lots, for live_x
python3 $B pass2 --out $S --workers 3        # 5 min: panels, shapes, live_x (parent consumes sessions in date order)
python3 $B lots --out $S --mcf-root /home/user/MCF
python3 $B finalize --out $S                 # hashes, BUILD_LOG.md
python3 $R/code/check_lookahead.py --out $S  # 5.5 min; --parts A,B,C
```
A journal re-fetched later holds later sessions too; the SQL date limit and the asserts keep the table at
2026-12-23, but the lot count can differ if the journals were amended. `pass1` skips finished sessions
(`meta/<day>.json`); delete `sym/`, `symx/` and `meta/20*.json` for a clean rebuild (`sym/` was removed after the build).
