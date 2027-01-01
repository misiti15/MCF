Educational only — not financial advice

# KH-16 BUILD — the short-sale restriction by minute: shared panel for lanes A, B, C and the holdout script

Built 2027-01-01 about 20:10-20:50 ET (market holiday) by the data builder (PREREG.md section 9 "Builder").
**Nothing was scored: configurations scored so far = 0.** Only counts, coverage and numerical differences were
printed: no restricted share of a list, no size share, no forward return, no R. Sources: **2-year history bars**
(`bars2y-2025-03` .. `bars2y-2026-10`, sessions to 2026-10-05) and **Live session bars** (`bars-2026-10` ..
`bars-2026-12`, from 2026-10-06), the 1min AND the 1day pack of every session, public release assets. This is a
bar study: not Live trades, not a 2-year backtest. **Alpaca requests: 0. MarcoFlow requests: 0.** The locked block
2024-11-01..2025-02-28 was not read (asserted in code: every pack's footer is checked before a row is read;
earliest bar stamp 2025-03-03 14:30 UTC; no `bars2y-2024-*` tag is used; no `1day` pack dated before 2025-05-20
was opened). Sessions from 2026-12-24 were not opened.

**In plain words (problems first).**
1. **No hard INFRA floor fails** (section 3).
2. **About 10 fixed names have no reference close on the whole 2-year tier.** The 2-year `1day` packs do not hold
   AGQ, EPD, ET, GS, KVUE, PSKY, QRVO, ROKU, UGL, WBD (and a few more on some dates). Their rows have
   `ref_ok = False`: no restriction state (PREREG 4a: "no reference = out, counted"). That is 3,608 of 399,235
   eligible name-sessions on that tier (0.9%; 6 to 13 names a session from 2025-05-20; 491 of the rows are earlier,
   where the shared daily pack holds only its own day's universe) and 84 DEV / 32 HOLDOUT rows of the primary
   down list. The Live tier has a reference for every eligible name. AGQ and UGL are leveraged funds that fall
   10% more often than most: the 2-year tier's restricted counts are understated a little more by this.
3. **The class file is thin outside the liquid universe.** 13.8% of liquid-universe rows have no class
   (unchanged from KH-06), but 82% of the wider-universe-only rows have none: "common stock" cannot be told there.
4. **The dated borrow flag is not always a pre-open reading.** 52 dated snapshots cover 52 of the 53 Live
   sessions (2026-10-06 has none; 10-13, 10-14, 10-23 use an earlier one, flagged stale). 7 snapshots were built
   after 09:30 ET and 4 of them at or after 09:50 (10-26 10:35, 12-03 10:00, 12-17 09:50, 12-18 09:51): for
   those sessions the flag is a few minutes LATER than the 09:51 entry it is applied to. Flagged per session.
5. **The two borrow sources are not independent.** Universe snapshot against borrow file: 28,252 of 28,252
   compared rows agree (15 sessions). Both read the same broker flag the same morning; it is a copy check.
6. **A15 was not computed here.** PREREG calls the short-exempt check a build step, but it is one of the 80
   counted rows, so the table is written (`holdout_outcomes_a15_shortvol.parquet`) and the ratio is left to the
   holdout script. 13 usable sessions (floor 10): 3 of the 16 borrow files refer to a half-day or short pack.
7. **Three pieces lane B needs are not tables:** the 09:50-state match (B19), the day-2 groups (B2, B14) and
   control-against-control (B27). Their inputs are columns; the matcher is importable (section 7).
8. Two names had their trade window cut by the disk pre-filter (TMQ, SATS: their daily-pack volume is 8x to 35x
   too low). Found by a count, fixed by keeping every window on those 15 sessions. 0 rows are affected now.
9. Checks passed: 12 sessions re-downloaded and rebuilt with separate code (57,910 names, 1,670 trips: 0
   differences in reference close, carry, trip minute, trip-bar open); the restriction state at 09:50, at each
   entry minute and at each list row's decision minute rebuilt from earlier bars only (45,150 rows: 0 differ);
   KH-06's universe and list reproduced to the row; LR8 equal to `mcf.costs`.
10. Rebuilt down list against the stored Live catalogue (names only): **88.9%** of stored down rows decided at or
    after 09:50 are in D950 (168 of 189, set `all`; bar 55%: pass). "The Live Move Hunt catalogue" wording is allowed.
11. Scratch is 2.9 GB (limit 4 GB); it peaked at 3.1 GB.

**Analysts: open only `*_dev.parquet` files (and `names_keys.parquet`, `sessions.csv`).** Every file named
`holdout_outcomes_*.parquet` holds HOLDOUT rows and is opened ONLY by `code/holdout_kh16.py`.

## 1. Files (scratch `/home/user/kh16-scratch/panel/`, not in git)

| file | rows | sha256 (first 12) | what |
|---|---|---|---|
| `sessions.csv` | 457 | `ac2989210df8` | one row per pack session: block, tier, good / scored, 09:50 state `S950`, the 1day pack used, borrow snapshot facts, coverage counts |
| `names_keys.parquet` | 786,622 | `99d9fe7c77c2` | every wider-universe name-session (DEV, HOLDOUT, warm-up 2, purge marked in `split`), 42 columns known BEFORE the open |
| `names_dev.parquet` / `holdout_outcomes_names.parquet` | 493,477 / 274,964 | `8cff9aa4409e` / `6e842b93bb0c` | the same name-sessions with everything: restriction facts, moves, ranks, entry / exit, trade form (302 columns) |
| `lists_dev.parquet` / `holdout_outcomes_lists.parquet` | 56,000 / 28,200 | `e867d5546672` / `3ad64f294069` | 8 lists x 25 rows a session with the restriction state at the decision minute (82 columns) |
| `events_dev.parquet` / `holdout_outcomes_events.parquet` | 461,494 / 306,806 | `14340a67d36d` / `8dde41e093fa` | first cross of each line per name, with forward prices (53 columns) |
| `pairs_dev.parquet` / `holdout_outcomes_pairs.parquet` | 31,792 / 20,980 | `0ee11d224ad4` / `4024eb34634f` | matched controls for four designs (14 columns) |
| `lowrec_dev.parquet` / `holdout_outcomes_lowrec.parquet` | 1,218,659 / 840,699 | `a0408e43522b` / `6b174b14213e` | every new session low at or under 0.97 x reference close: the trip minute for ANY line |
| `paths_dev.parquet` / `holdout_outcomes_paths.parquet` | 52,982 / 34,015 | `3859a810face` / `cc15a84811bd` | full-day minute O/H/L/C of names that fell 7%, rose 7% or were carried |
| `holdout_outcomes_plive.parquet` | 1,475 | `cceb372a412c` | stored Live catalogue down rows (37 sessions) with the restriction state at their decision minute |
| `holdout_outcomes_a15_shortvol.parquet` | 192,191 | `7964524ee6b7` | prior-session short / short-exempt volume per name with the proxy state of that session |
| `borrow_snapshots.parquet`, `borrow_snapshots.csv` | 261,142; 52 | `ff83fcf27535` | the dated universe flags; one line per snapshot (commit, build time) |
| `borrowfile_flags.parquet` | 192,191 | `e8264b122029` | the 16 borrow files to 2026-12-23 |
| `build_counts.json`, `check_build.json`, `carry_agreement.csv`, `basis_jumps.csv` | | `4e457a89a79d` (counts) | every count below; column lists under `columns` |

Kept in scratch for a re-assemble: `daily/ catraw/ r06/ spy/ win/` (KH-04 / KH-06 reduce), `r16/` (restriction
facts of EVERY pack name, 457 sessions, 94 columns), `cross/`, `lowrec/`, `meta/`, `gitdata/` (two blob-less clones).

In git (this run folder): `code/build_kh16.py` (sha256 `a8de88db98ff…`), `code/check_build16.py`
(`8b78121d4396…`), this file. Reused unchanged by import: `build_kh06.py` (reduce06, build_universe06),
`build_kh05.py` (cat_raw, add_half_spread), `build_kh04.py` (reduce_arrays, session table, daily features,
add_outcomes, add_costs_trades), `build_kh03.py` (download, footer check, grid loader, LR8 helpers). No new
simulator: the trade columns are KH-04's bar-return event study with costs (engine label "bar study").

Re-run (reduce 11 minutes in 4 shards, borrow 1 minute, assemble 6 minutes, seam check 12 minutes):
```
C=research/kestrel/runs/2027-01-01-KH-short-restriction-ceiling/code; S=/home/user/kh16-scratch; PY=$S/venv/bin/python
# venv: numpy 2.5.3, pandas 3.0.5, pyarrow 27.0.0, pyyaml.  $S/meta/assets.json = the release listing (GitHub API)
git clone --filter=blob:none --single-branch --no-checkout --branch mcf-data <repo> $S/gitdata/mcf-data          # and mcf-data-borrow
for i in 0 1 2 3; do $PY $C/build_kh16.py reduce --out $S --shard $i/4 & done; wait      # or --month YYYY-MM
$PY $C/build_kh16.py borrow --out $S && $PY $C/build_kh16.py assemble --out $S
$PY $C/build_kh16.py paths --out $S && $PY $C/build_kh16.py prune --out $S
$PY $C/check_build16.py --out $S --only counts,structure,seam
```

**How to load (DEV).**
```python
import sys, numpy as np, pandas as pd
P = "/home/user/kh16-scratch/panel/"
sys.path.insert(0, "research/kestrel/runs/2027-01-01-KH-short-restriction-ceiling/code"); import build_kh16 as K
ses = pd.read_csv(P + "sessions.csv", keep_default_na=False)       # S950, tier, borrow snapshot per session
nm = pd.read_parquet(P + "names_dev.parquet")                       # U-wide name-sessions; in_uliq marks U-liq
li = pd.read_parquet(P + "lists_dev.parquet"); d950 = li[(li.list == "D950") & li.ref_ok]
ev = pd.read_parquet(P + "events_dev.parquet"); pr = pd.read_parquet(P + "pairs_dev.parquet")
r1030 = K.restricted_at(nm, 60)                                     # state at any minute; same rule as lists.blocked
px = pd.read_parquet(P + "paths_dev.parquet"); L = np.stack(px.L.to_numpy())   # (rows, 390), minute 0 = 09:30
# HOLDOUT = P + "holdout_outcomes_<table>.parquet": opened only by code/holdout_kh16.py
```

## 2. Sessions (counts only)

| block | dates | good sessions | not good |
|---|---|---|---|
| warm-up 1 / 2 | 2025-03-03..03-28 / 03-31..04-04 | 20 / 5 | warm-up 2 rows only in `names_keys` |
| **DEV** | 2025-04-07..2026-05-21 | **280** (2-year history bars) | half-days 2025-07-03, 2025-11-28, 2025-12-24 |
| purge | 2026-05-22..05-29 | 5 | rows only in `names_keys` |
| **HOLDOUT** | 2026-06-01..2026-12-23 | **141 = 88** (2-year history bars) **+ 53** (Live session bars) | half-day 2026-11-27; short packs 2026-12-02, 2026-12-15 |

457 packs read, 451 good: the PREREG frame exactly. `S950` (SPY 09:30 open to the 09:49 close, +/-0.10%) up / flat
/ down: DEV 82 / 115 / 83; HOLDOUT 2-year 25 / 37 / 26; HOLDOUT Live 22 / 13 / 18 (KH-06's counts).

| per scored session, median (lowest-highest) | DEV | HOLDOUT 2-year | HOLDOUT Live |
|---|---|---|---|
| liquid universe U-liq names | 1,037.5 (lowest 860) | 1,167.5 (1,035) | 1,161 (1,086) |
| wider universe U-wide names | 1,758.5 (1,390) | 1,952.5 (1,769) | 1,929 (1,738) |
| pack names whose low reaches the 10% line (coverage figure) | 84 (22-599) | 117 (43-745) | 97 (32-802) |
| U-liq names whose low reaches it | 11 (highest 174) | 14 (206) | 14 (212) |
| U-liq names carried from yesterday | 11 (highest 264) | 14.5 (203) | 14 (212) |
| names with a stored minute path | 253 | 348 | 310 |

## 3. Counts against the INFRA floors (PREREG section 8)

| floor | value | limit | result |
|---|---|---|---|
| DEV / HOLDOUT / Live-tier good sessions | 280 / 141 / 53 | 270 / 130 / 50 | pass |
| earliest time stamp in any file read | 2025-03-03 | >= 2025-03-01 | pass |
| U-liq name-sessions with a reference close | 99.22% (457,510 of 461,119) | >= 97% | pass |
| carry from the session's own daily pack against the previous session's minute pack | 99.994% of 2,087,959 name-sessions (70 daily-only, 12 minute-only outside the two short packs) | >= 98% | pass |
| a restriction state that changes when later bars are removed | 0 of 45,150 rebuilt rows | 0 | pass |
| scored sessions without 25 D950 rows | 0 of 421 (all 8 lists: 25 rows on every session) | 0 | pass |
| dated borrow flag found for D950 rows, Live tier | 97.96% | >= 90% | pass |
| A15: usable borrow-file sessions | 13 | >= 10 | pass |
| A3: Live-tier sessions with >= 3 carried U-liq names | 52 | >= 35 | pass |
| B1: HOLDOUT trip events with a control / sessions / events without a control | 1,550 (862 + 688 by tier) / 130 / 164 of 1,714 (9.6%) | >= 300 / >= 60 / <= 30% | pass |
| B2: HOLDOUT sessions with >= 2 names in each group | 138 | >= 60 | pass |
| C1: sessions with a name in the denominator | not counted here (it needs the fall left after entry: an outcome) | >= 35 | **analyst C / holdout script** |
| trade rows dropped for a missing entry or exit bar | top 50 of RDN950: 9 of 14,000 DEV, 0 of 7,050 HOLDOUT | <= 10% | pass |
| stored-catalogue overlap (set `all`) | 88.9% | >= 55% | pass |

**Reproduction of KH-06 (same code, re-run).** U-liq rows 296,363 DEV / 164,756 HOLDOUT (102,872 + 61,884 by
tier): equal. D950 rows 7,000 / 3,525: equal. Rows "shortable by KH-06's definition with a valid trade": 135,474
DEV-score / 118,569 HOLDOUT: equal. Rows without a 09:51..09:55 entry bar: 131: equal.

**Other counts (no outcome used).** U-wide rows 493,477 DEV / 172,590 + 102,374 HOLDOUT by tier. U-liq rows
carried from yesterday 5,237 / 2,202 + 1,539; opened under the line (not carried) 595 / 263 + 185; tripped intraday
(not carried, not opened under) 3,543 / 1,495 + 1,096, of them 09:50..15:00 (lane B's event) 2,340 / 971 + 743;
day-2 re-trigger 751 / 392 + 325; day low within 0.5% of the line 1,462 / 538 + 358. Matched designs, X events
(without a control): main 2,340 (418) DEV, 1,714 (164) HOLDOUT; placebo 6,046 (538), 3,678 (237); mirror 2,757
(464), 1,423 (209); wider-universe-only 2,059 (455), 1,291 (161). B2 DEV sessions with 2 + 2 names: 269.

## 4. Definitions as built (PREREG section 4; minutes count from 09:30, stamps are bar STARTS)

- **Reference close `pc`** = close of the previous trading date's row (previous date with a SPY row) in the `1day`
  pack of the SAME session. Sessions before 2025-05-20 read `1day-2025-05-20` with rows after the session never
  loaded. 402 different daily packs were used. `pc_min` = KH-04's old reference (last minute bar of the prior good
  session).
- **`ref_ok`** = `pc` exists and not `basis_break` (pack close of day s more than 3% from the last minute bar,
  sessions before 2025-05-20 only: 2 rows, 1 in U-liq).
- **Line** L = 0.90 x pc. **`t10`** = start minute of the first bar whose LOW <= L (-1 none); `odn_1000` = that
  bar's open. **`carry`** = yesterday's daily low <= 0.90 x the close before it, both from the session's own
  daily pack (`carry_known`; unknown = not carried). **`open_under`** = not carried and the name's first bar opens
  at or under L. **`intraday`**, **`retrig`** (carried and trips again today), **`state`** (CARRY / OPEN-UNDER /
  INTRADAY / NONE / no_ref).
- **`rfrom`** = the minute from which a sale at a bar's OPEN is restricted: 0 for CARRY and OPEN-UNDER; else `t10`
  when the trip bar's own open is at or under L, else `t10` + 1; -1 never. **Restricted at minute m <=> `rfrom`
  >= 0 and m >= `rfrom`** (`build_kh16.restricted_at`). Prebuilt: `r950` (09:50 bar open), `r_e` (09:51..09:55
  entry bar), `r_e1030`; in the list files `blocked` (at the row's decision minute t0).
- **Variants** (same rule, carry at the same line): `rfrom_b995`, `rfrom_b1005` (line at 0.995 x L, 1.005 x L),
  `rfrom_0800`, `rfrom_1200` (-8%, -12%), `rfrom_old` (KH-04's flag: `ssr_prev` or a low before the minute at or
  under 0.90 x `pc_min`; no open rule, no re-trigger; `t_old` = its trip minute, -2 = reached but not recoverable,
  74 U-liq rows), `rfrom_up` (the +10% mirror: yesterday's high >= 1.10 x the close before, or opened at or over
  1.10 x pc, or the first high there; no rule exists on that side).
- **Ladder**: `tdn_<code>` / `odn_<code>` for -4.90, -5.25, -5.60, -5.95, -6.30, -6.65, -7.0 .. -9.5 (steps of
  0.5), -10, -11, -12 and the band (`b995`, `b1005`); `tup_<code>` / `oup_<code>` for +7.0 .. +10. Code = the line
  x 100 in 4 digits (`0950` = 9.5%).
- **After the trip** starts at the bar T + 1: `o_aft10` = open of the bar starting at `t10` + 1 (empty when no
  bar starts then), `o_aft10_any` / `m_aft10_any` = the first later bar, `lo_aft10` = lowest low after T.
- **Universes**: `in_uliq` = KH-04's E(s) = KH-06's E950 (unchanged code). `in_uwide` (every row) = >= 20 prior
  daily bars, `pc_min` >= $2, minute-built adv20 >= $20M, the same 1.5x price-break hold and 09:30-09:49 coverage.
- **Lists** (25 rows a session, `rank` 1-25; ties A-Z): `D950` (= KH-06 `D25_950`), `CAT` (09:35..15:00, ATR
  units, U-liq), `D950pct`, `W950pct` (U-wide), `DAYDN` / `DAYDNpct` (pc to the session low, U-liq names with a
  reference), `U950` (up list, control), `D1030` (for C3). Row fields: `t0`, `t1`, `dec_px`, `ext_px`, `eo`
  (open of the bar starting at t0 = the ideal entry), `S` (atr14 units), `S_pct`, `window_end`.
- **`S_after`** = S if `blocked`; else for a trip with t0 <= `t10` < t1: max(0, min(`dec_px`, `o_aft10`) −
  `ext_px`) / atr14; else 0. `trip_in_move` marks the middle case. `S_after_any` uses the first later bar when no
  bar starts at T + 1. Whole-day lists: S if CARRY or OPEN-UNDER, else max(0, min(pc, `o_aft10`) − session low) /
  atr14; `S_after_fwd` (whole-day lists only) measures to the lowest low AFTER T instead. `blocked` is always
  False on the whole-day lists (BLK is not defined there). On `U950`, `blocked` is the mirror state.
- **Borrow (Live tier)**: `borrow_known`, `b_shortable`, `b_etb`, `borrow_ok` (= both) from the universe file
  committed on the session day (`borrow_snap_date`, `borrow_stale`); `takeable_e` (names) / `takeable` (lists) =
  not restricted at the minute and `borrow_ok` and `ref_ok`; an unknown flag counts as NOT takeable.
  `bw_borrow_ok` = the 2026-10-07 snapshot applied backward (NOT a dated flag; for 2-year rows, labelled so).
  `bf_borrow_ok` = the borrow file of that day. `etb` = the undated class-file flag every earlier run used.
- **Events** (`events_*`): one row per name, side (`dn` / `up`) and line: `m` (first cross), `o_bar`, `x_bar` (the
  bar's low / high), `o_next` (open of the bar at m + 1; PREREG's entry price), `o_next_any`, `c5`, `c15`, `c30`,
  `c60` (close of the last bar starting <= m + h; empty when m + h is past 16:00), `ccl` (the 15:54 bar),
  `mc*` (minute of that bar), `nb5` and `possible_halt` (no bar in the 5 minutes after), `fall_atr` (line x pc /
  atr14), `open_cross`, plus the name's state columns. Outcome `c_h` = (`o_next` − `c{h}`) / atr14 on the down side.
- **Pairs** (`pairs_*`, `kind` = main / placebo / mirror / wide): `x_symbol`, `x_m`, `ctl_symbol`, `ctl_line`,
  `ctl_m`, `ctl_rank` 1-3 (0 = X without a control). Join both sides to `events` on session, symbol, side, line.
- **Lane C**: `rdn950_rk`, `rdn1030_rk`, `kh04f_rk` (0-based, top 50 = under 50; -1 outside), scores beside;
  `dn950_left_atr`, `dn1030_left_atr` (fall left after the entry open, x 4 = R); `m_e`, `p_e`, `px90`; trade
  form `ts_*` (short) and `tl_*` (long, drift check): `valid`, `stopped`, `gross_R`, `R_lr8`, `R_strict`,
  `R_quote`; costs `cost_lr8_bp` .. `cost_quote_R`, `hs_x_bp`; `shortable950` (KH-06's own definition, for C-T1);
  C6 / C7 scalars `c_me`, `c6_thr`, `c6_hi1`, `c6_mfill15`, `c6_lo_after_fill15`, `lo_after_me90`.
- **Clock facts**: `c950` (close of the last bar starting <= 09:49), `lo20` / `hi20` (09:30-09:49), `o950x` (open
  of the 09:50 bar), `c1019`, `c1554` (with `m_c1019`, `m_c1554`), `f_lo950w` (CAT rows decided before 09:50:
  lowest low from 09:50 to the row's window end).
- **Costs** (stated with every after-cost number): LR8 = entry 1 bp + market exit max($0.01, 1 bp) + SEC + TAF +
  CAT (`mcf/costs.py`, rates from `config/default.yaml` `costs.live_model`; both identical to the code branch
  `affd70e0`, asserted). LR8-strict = 2 x ($0.01 + 1 bp) + 1.4 bp. At the quote = LR8 + 2 x `hs_x_bp`. A stop
  pays max($0.02, 4 bp): in place of the exit slip under LR8, on top under LR8-strict.

## 5. Checks (`panel/check_build.json`)

| check | result |
|---|---|
| Separate-code rebuild | **PASS.** 12 sessions re-downloaded (2025-04-07, 05-19, 05-20, 07-07, 10-22, 2026-03-18, 06-01, 08-05, 10-06, 11-12, 11-30, 12-16; 4 on Live session bars; both sides of the shared-pack date, the tier seam, the sessions after a half-day and a short pack). From the raw long frames with pandas group-bys: reference close, carry, first-bar open, trip minute and trip-bar open at -7, -9.5, -10, -12 and the band, first +10% minute: **0 differences on 57,910 names (1,670 trips)** |
| Seam / look-ahead | **PASS.** Restriction state rebuilt from "carried, or a bar starting BEFORE m with low <= L, or bar m's own open <= L": 09:50 (21,841 rows), each name's entry minute (21,820), each list row's decision minute (1,489): **0 differ**. The reference close is unchanged when the session's own daily row is removed (0 of 57,910) |
| List sizes | `S` and `S_after` of 1,489 list rows recomputed from raw bars: largest difference 0.0 |
| Event prices | 2,788 events (-7, -9, -10): next-bar open, 30-minute close, 15:54 close, bars in 5 minutes: 0 differ |
| Structure | 0 duplicate rows; DEV files end 2026-05-21, holdout files start 2026-06-01; `names_keys` has no intraday column; 0 entries before 09:51 or after 09:55; 0 stops or exits outside entry..entry + 89; every list has 25 rows on each of 421 sessions; 0 list decisions before the anchor (09:50; 09:35 for CAT; 10:30 for D1030); 0 extremes outside the window; 0 `S_after` outside 0..S |
| Pairs | 0 controls equal to the event name, outside 30 minutes, outside 09:50..15:00, outside the 25% caliper, or tripping on their own crossing bar; never more than 3 controls |
| LR8 | helper against `mcf.costs.lot_costs`: largest gap 6e-17 a share; 600 unstopped shorts re-costed: 2e-15 R |
| KH-06 reproduction | section 3: four counts equal |
| Daily close against the last minute bar | over 25 bp on 4,024 of 461,119 U-liq rows (0.9%) |
| New against old reference | `pc` differs from `pc_min` by more than 25 bp on 9,868 of 457,510 U-liq rows (2.2%), more than 1% on 3,551, more than 3% on 908 |

## 6. Price basis, splits, the tier seam (`panel/basis_jumps.csv`)

- Inside one session everything the proxy compares (reference close, yesterday's low, today's minutes) comes from
  packs fetched together, so a split cannot fake a trip.
- Across packs the basis does move: this pack's reference close against the PREVIOUS pack's own daily close
  differs by 1.5x or more on 44 of 2,091,939 name-sessions (by more than 3% on 700, by more than 25 bp on 7,960).
  13 of the 44 sit at the tier seam 2026-10-06 (BITI, BITO, DUG, DXD, EET, QID, ROM, RWM, SENEA, SNDK, SSG, UBT,
  one more). The 54 sessions on the shared `1day-2025-05-20` pack: 0 at 1.5x.
- `atr14`, `adv20` and the moves in ATR units are minute-built across packs (KH-04), so they sit on the OLD basis
  for such a name. The 1.5x price-break hold (15 sessions) removes those names from both universes; a smaller
  basis change is not screened.
- Carry over the seam: 2026-10-05's trip is read from the 2026-10-06 pack's own daily rows (as PREREG asks).

## 7. Build choices (each a reading of PREREG, none a changed threshold)

1. **Previous date = previous date with a SPY row in the session's daily pack.** It equals the previous pack
   session on every session; half-days and short packs count, so the reference after an excluded session is one
   day old (KH-04's `pc_min` is two sessions old there).
2. **OPEN-UNDER uses the name's first bar of the day**, whatever its minute. U-wide needs 15 bars before 09:50, so
   the first bar is always before 09:50.
3. **Carry for a line variant uses the same variant line** on yesterday's low.
4. **Matcher** (`build_kh16.match_pairs`): X = first cross at 09:50..15:00 by a name of the universe with a
   reference, not carried, not an opening cross. Control = another name, same session, same universe, same class
   group (common / not), not carried, first cross of a control line within 30 minutes and inside 09:50..15:00,
   whose crossing bar does not reach its own 10% line; per name the line nearest in atr14 units; caliper 25%;
   the 3 nearest names, ties A-Z; with replacement across X. A control may have opened under or trip later.
   Placebo X must not trip on its own crossing bar. Mirror: "carried" = yesterday's high >= 1.10 x the close
   before it. `wide` = X and controls both from U-wide names outside U-liq.
5. **KH04F = KH-04's frozen nine-fact ranker `holdout.main.B`** (target: either side's list).
6. **RDN950 / RDN1030 keep the OLD restriction flag (`ssr_f`) as an input**: the rankers are frozen and unrefit.
7. **Forward closes past 16:00 are empty** (a 60-minute horizon after a 15:00 event ends at the last bar and is kept).
8. **P-live**: every stored down row dated to 2026-12-23 (sets `all` 550, `tradable` 561, `lite-1m` 350,
   `lite-5m` 14), state from `r16` (all pack names), `good_session` marks the 3 excluded sessions' rows.
9. **A15 table**: `session` = the borrow file's FINRA date; `proxy_restricted` = carried or day low at or under
   the line on that session; `in_pack` false for the 57% of listed names outside the bar packs.
10. **Minute paths are float32**: use the float64 columns of `names` / `events` for any test against a line.
11. **`win/` (trade windows) was trimmed at reduce time** to names with daily-pack dollar volume >= $30M and
    reference >= $4 (a superset of U-liq except TMQ and SATS, whose 15 sessions keep every window).
12. **Events, record lows and paths exist for names passing a loose pre-filter** (daily-pack dollar volume >=
    $10M, reference >= $1.80): 11 U-wide rows with a reference fail it and have none (their `names` columns are complete).

## 8. Known defects and things analysts must know

- **Holdout files.** Only `code/holdout_kh16.py` opens `holdout_outcomes_*`. `names_keys.parquet` shows HOLDOUT
  rows, but only pre-open facts (reference close, ATR, class, borrow flags, carry).
- **No reference on the 2-year tier for about 10 names** (plain-words item 2): use `ref_ok`; the count of such
  rows per list is in `build_counts.json` (`list_rows_without_reference_close`). A fallback to `pc_min` would be
  a deviation from PREREG 4a and must be declared if used.
- **Class**: one late-December snapshot, 1,226 names. U-liq: common 333,093, fund 46,670, leveraged / inverse
  17,863, unknown 63,493. U-wide only: common 40,376, fund 11,578, leveraged / inverse 2,981, **unknown 252,387**.
  The `wide` pairs therefore match mostly inside one "not common" group that is really "unknown".
- **Borrow**: section "plain words" 4 and 5. Flag found for 60,502 of 61,884 U-liq Live rows; missing = not
  takeable in the strict ceiling. Before 2026-10-07 no dated flag exists.
- **Halts**: a halt cannot be told from a gap in bars. `possible_halt` is 0 on all 4,805 U-liq trip crossings at
  09:50..15:00; 12 of them have no bar at the very next minute (`o_next` empty, `o_next_any` filled).
- **Bars missing at T + 1**: `S_after` is empty (and `S_after_missing_open` true) on 25 list rows (W950pct 9,
  DAYDN 5, DAYDNpct 11; none on D950, CAT, D950pct); `S_after_any` is filled.
- **Carry after the two short packs** (2026-12-03, 2026-12-16, `carry_from_partial`): the daily pack sees 14 and
  30 trips the short minute packs miss; the daily pack is what the panel uses.
- **Daily-pack volume is wrong for a few names** (TMQ, SATS found): it is used only for the two disk pre-filters.
- **Survivorship**: the 2-year tier misses delisted names and the 10 names above: both understate trips.
- **Ex-dividend references, bad ticks, odd lots, the bid, locates** are not visible (PREREG 4a); `amb_band` marks
  names whose day low is within 0.5% of the line.
- **`dn950_left_atr`, ranks, `t10`, `rfrom`, moves, entries, trade columns are NOT known at 09:50.** Known at
  09:50: the `names_keys` columns, `c950`, `lo20`, `hi20`, `o930`, `r950` (uses the 09:50 bar's open), the ranker scores.
- **`hs_x_bp` is the 11:21 sample** applied to 09:51: it understates the spread at that time.
- **Old flag columns** `ssr_prev`, `ssr_f`, `ssr950`, `shortable950` are kept only to reproduce KH-06's form
  (C-T1) and for row A11. The new state is `rfrom` / `r_e` / `takeable_e`.
- REGISTRY.md, KNOWLEDGE.md, the backlog, the ledger, every config and the shared repo settings were not touched.
  Nothing was committed.
