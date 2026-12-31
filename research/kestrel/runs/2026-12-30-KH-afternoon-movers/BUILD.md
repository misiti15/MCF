Educational only — not financial advice

# KH-05 BUILD — afternoon movers from the 12:00 state: universe, lists, 12:00 facts, forward outcomes

Built 2026-12-30 about 20:50-21:16 ET (market closed) by the data builder (PREREG.md section 9 "Builder").
**Nothing was scored: configurations scored so far = 0.** Only counts, shares of missing data and numerical
differences were printed. No recall, no membership rate by any feature or flag, no mean of a move or of an R was
computed or read. Sources: **2-year history bars** (`bars2y-2025-03` .. `bars2y-2026-10`, sessions to 2026-10-05)
and **Live session bars** (`bars-2026-10` .. `bars-2026-12`, from 2026-10-06), public release assets. This is a
bar study: not Live trades, not a 2-year backtest. **Alpaca requests: 0. MarcoFlow requests: 0.**

**In plain words (problems first).**
1. **Two PREREG items could not be built exactly as written; the nearest honest thing was built and is flagged.**
   (a) The lane B / C floors count events in the top 50 of the 12:00 ranker. That list does not exist at build
   time, so the drop shares below are for ALL eligible names (0.4%) and analysts B and C must re-count on their
   top 50. (b) The matched controls are left to analyst B, as PREREG says; the matching bins are in the file.
2. **Price basis changes at the tier seam.** On 2026-10-06, the first Live session, 4 eligible names open 50% or
   more away from the prior close of the 2-year history tier (BITO, QID, RWM, SNDK): the two tiers are not on the
   same split basis. The registered price-break hold removes each of them for 15 sessions. No eligible name opens
   10% or more away from its prior close that day, so nothing smaller slipped through (section 6).
3. `hist_gap` rows (names in the packs only on some days) are 1.2% of DEV and 1.4% of HOLDOUT rows, kept and
   flagged as in KH-04.
4. Everything else PREREG asks for exists: 4 tables, each as a full file plus a dev-only and a holdout-only copy.
5. Sessions match PREREG exactly: 25 warm-up, **280 DEV** (100 fit / 5 inner purge / 175 score), 5 purge,
   **141 HOLDOUT** (88 + 53 by tier). KH-04's eligible rows before the 12:00 rule are reproduced to the row:
   296,363 DEV / 164,756 HOLDOUT / 472,227 in all.
6. **Every INFRA floor that can be checked at build passes** (section 3). The 12:00 coverage rule drops 4.0% of
   KH-04-eligible rows (limit 10%). Eligible names a session: median 996 DEV / 1,118 HOLDOUT (floor 800).
7. Checks passed: seam / look-ahead (0 of 1,806,266 feature cells changed), 18 rows recomputed with separate code
   (largest relative difference 7e-15), 20 rebuilt lists identical, LR8 equal to `mcf.costs`.
8. Rebuilt afternoon list against the stored Live Move Hunt catalogue (names only): **85.4%** of stored rows
   decided at or after 12:00 are in the rebuilt top 25 of that side (bar 55%: pass).

**Analysts: open only the `*_dev.parquet` files before the freeze.** The un-suffixed files and `*_holdout.parquet`
hold HOLDOUT targets and outcomes. Warm-up 2 and purge rows are in the un-suffixed files only.

## 1. Files (scratch `/home/user/kh05-scratch`, not in git; 2.9 GB + 0.5 GB venv, limit 4 GB)

| file | rows (dev / holdout; warm-up 2 + purge only in the full file) | sha256 (first 12): full / dev / holdout | what |
|---|---|---|---|
| `universe12*.parquet` | 453,130 (284,377 / 158,076; 4,760 + 5,917) | `82f9b17d506e` / `eaf07117814b` / `f87bd89f6d81` | one row per eligible name-session E12(s), 316 columns |
| `aftlist*.parquet` | 43,100 (28,000 / 14,100) | `fa692f686f3f` / `351f10c5408d` / `9ef0df6e6948` | afternoon list AFT, ranks 1-50 per session and side; `top25` = the target |
| `amlist*.parquet` | 43,100 (28,000 / 14,100) | `2be7f9e895e7` / `bc4929d0d218` / `0198900daa07` | morning list AM (known at 12:00), ranks 1-50 |
| `daylist*.parquet` | 43,100 (28,000 / 14,100) | `3942c34b4af5` / `478925799ebc` / `fcc9b376bb8a` | whole-day list DAY (09:50..15:30), ranks 1-50 |
| `sessions.csv` | 457 | `3fa9cb5f0d90` (identical to KH-04's) | block, dev part, tier, FULL-test inputs, exclusion, `good`, `scored`, `gidx` |
| `daily/`, `catraw/`, `spy/`, `noon/`, `win12/`, `meta/` | 457 sessions (`win12/`: 431) | | reduced packs: KH-04's daily bar and 09:50 facts; KH-04's 09:50-anchored moves; SPY minute grid; the 12:00 facts, entries, exits and AFT / AM / DAY moves of every pack symbol; O/H/L of 12:01-15:54 for eligible names; session facts |

In git (this run folder):
- `code/build_kh05.py` sha256 `f3f346fa95ebe286ee1e5c1f6ca6276118ec77da67d453508a0723deac2fca66`
- `code/check_build05.py` sha256 `0dbd40b01f0d5432900469069471367c880657c4ad8aeb206598635806b7e1c0`
- `build/check_build.json` (every check and count below), `build/sessions.csv`, `build/build_counts.json`
  (`feature_cols`: the 154 columns known at 12:00; `F9`, `F12`, the FOMC list, the price-break list).
- Reused unchanged by import: `../2026-12-30-KH-repeat-movers/code/build_kh04.py` (`1424a119b049`: reduce of the
  09:50 facts, session table, daily features, beta, KH-04's universe E(s), `add_outcomes`, `add_earnings`,
  `rank_desc`, `pct_rank`, `write_split`) and `../2026-12-28-KH-crypto-equity-lead/code/build_kh03.py`
  (`098fa8d2e2b9`: asset listing, download, footer check, grid loader, LR8 helpers). New code: `cat_raw` (KH-04's
  `catalogue_raw` with the decision window and the cap as parameters; with KH-04's window it returns KH-04's
  values exactly, checked on 11 sessions), `reduce_noon`, `add_costs_trades12` (KH-04's trade form with the window
  moved to 12:01..CLOSE). No new simulator.

Re-run (reduce 7 minutes in 4 shards, second pass 4 minutes, assemble 1 minute, checks 5 minutes):
```
C=research/kestrel/runs/2026-12-30-KH-afternoon-movers/code; S=/home/user/kh05-scratch
python3 -m venv $S/venv && $S/venv/bin/pip install numpy pandas pyarrow pyyaml scikit-learn scipy; PY=$S/venv/bin/python
$PY $C/build_kh05.py list --out $S
for i in 0 1 2 3; do $PY $C/build_kh05.py reduce --out $S --shard $i/4 & done; wait
for i in 0 1 2 3; do $PY $C/build_kh05.py win --out $S --shard $i/4 & done; wait   # stop needs atr14: second pass
$PY $C/build_kh05.py assemble --out $S
$PY $C/check_build05.py --out $S        # re-downloads 135 packs for the seam and independent checks
```
Load: `pd.read_parquet("/home/user/kh05-scratch/universe12_dev.parquet")`; feature list
`json.load(open("build/build_counts.json"))["feature_cols"]`.

## 2. Sessions

| block | dates | pack sessions | good | not good |
|---|---|---|---|---|
| warm-up 1 | 2025-03-03..03-28 | 20 | 20 | no rows |
| warm-up 2 | 2025-03-31..04-04 | 5 | 5 | rows in the full file only, never scored |
| **DEV** | 2025-04-07..2026-05-21 | 283 | **280** | half-days 2025-07-03, 2025-11-28, 2025-12-24 |
| - fit / inner purge / score | to 08-29 / 09-02..09-08 / from 09-09 | | 100 / 5 / 175 | column `dev_part` |
| purge | 2026-05-22..05-29 | 5 | 5 | rows in the full file only |
| **HOLDOUT** | 2026-06-01..2026-12-23 | 144 | **141** (88 + 53 by tier) | half-day 2026-11-27; short packs 2026-12-02, 2026-12-15 |

- 457 packs read, 451 good. The 2026-12-24 pack and every later one were not opened. No session fails the FULL
  test outside the fixed list.
- Earliest time stamp in any pack: 2025-03-03 14:30 UTC (footer checked before every read). No `1day` pack, no
  `bars2y-2024-*` tag, nothing dated 2024-11-01..2025-02-28 was opened.
- Flags: `shock` = 2025-04-07..04-11 (5 sessions, all in DEV-fit). `fomc` = the fixed list: 3 in DEV-fit
  (2025-05-07, 06-18, 07-30), 6 in DEV-score, 5 in HOLDOUT.

## 3. Counts against the INFRA floors (PREREG section 8)

| floor | value | limit | result |
|---|---|---|---|
| DEV-fit / DEV-score / HOLDOUT good sessions | 100 / 175 / 141 | 90 / 150 / 120 | pass |
| eligible names a session, median (lowest) | DEV 996 (803); HOLDOUT 1,118 (977) | >= 800 | pass |
| scored sessions with 25 up + 25 down AFT names | 421 of 421 (also the % list, the net list, the $95M list, AM, DAY) | all | pass |
| KH-04-eligible rows lost to the 12:00 coverage rule | DEV 11,986 of 296,363 (4.04%); HOLDOUT 6,680 of 164,756 (4.05%) | <= 10% | pass |
| A5: sessions with >= 5 fresh movers | DEV-score 175 of 175; HOLDOUT 141 of 141 | >= 120 / 100 | pass |
| lane B / C events | at most 50 a session = 8,750 DEV-score / 7,050 HOLDOUT | >= 6,000 / 5,000 | reachable; **analyst B counts** |
| lane B / C: dropped for no entry / no exit / zero side | ALL eligible rows: DEV-score 0.43% (37 / 3 / 768 of 190,012); HOLDOUT 0.42% (24 / 2 / 637 of 158,076) | <= 10% of the top 50 | pass on all rows; **analyst B re-counts on the top 50** |
| lane B / C: without a matched control | not built here. Smallest matching cell (session x `rng_am` quintile x ATR tercile) holds 27 valid names (DEV-score) / 32 (HOLDOUT) | <= 20% | **analyst B counts** |
| earliest time stamp | 2025-03-03 | >= 2025-03-01 | pass |
| a feature changes when bars from 12:00, or later sessions, are removed | 0 cells | 0 | pass |

**Other facts (no outcome used).**
- Rows: DEV 284,377 (fit 89,915 / inner purge 4,450 / score 190,012); HOLDOUT 158,076 (98,363 on 2-year history
  bars + 59,713 on Live session bars). 2,011 distinct names. $95M universe: median 881 / 991 names.
- Dropped rows: of 472,227 KH-04-eligible rows, 19,097 (4.0%) fail the 12:00 rule: 19,058 have fewer than 120
  bars from 09:30 to 11:59, 39 have no bar starting 11:55..11:59. KH-04's own funnel is unchanged (508,687 pass
  the price / ATR / dollar-volume floors; 1,846 dropped by the price-break hold; 34,614 for 09:50 coverage).
- Distinct afternoon movers a session: 32 to 50 (a name on both sides counts once).
- Entry minute, scored rows: 12:01 on 427,871; 12:02 11,970; 12:03 1,918; 12:04 477; 12:05 141; none 76.
- Missing feature cells: 0 in all 21 features (F9 and F12). Beta set to 1.0: 11,266 scored rows.
- Fund class not in `classes.csv`: 59,554 scored rows (13%). Leveraged / inverse (`lev`): 10,598 DEV / 7,023
  HOLDOUT rows. `etb`: 231,139 / 134,551. `ssr12`: 8,016 / 5,971.
- Earnings window: 139 DEV rows, 3,500 HOLDOUT rows (the calendar starts 2026-04-29).
- Half-spread: 0 rows without a value. Rows by dollar-volume third (low / mid / high): DEV 99,484 / 88,445 /
  96,448; HOLDOUT 52,599 / 49,263 / 56,214.

## 4. Columns of `universe12*.parquet` (one row = one eligible name on one session)

Minutes count from 09:30 (`m` 150 = the 12:00 bar, 151 = 12:01, 384 = 15:54). Bar stamps are bar STARTS.
ATR units = divided by `atr14` (dollars). `_signed` = with its sign; the plain name is the absolute value.

**Keys and flags.** `session`, `symbol`, `gidx`, `split` (`warmup2` / `dev` / `purge` / `holdout`), `dev_part`
(`fit` / `inner_purge` / `score`), `tier` (`2y` = 2-year history bars, `live` = Live session bars), `shock`,
`fomc`, `hist_gap`, `lev` (= `lev_inv`: `kind` LEVLONG or INVERSE), `etb`, `kind`, `class_known`, `elig95`
(adv20 >= $95M minute-built).

**Known at 12:00:00 (the 154 columns of `feature_cols`; the seam check covers exactly these).**
- Prior daily bars (KH-04, unchanged): `n_daily`, `prev_close`, `prev_gidx`, `prev_is_lag1`, `span20`, `atr14`
  ($), `adv20` ($, minute-built), `tr_prev`, `tr5_prev`, `dv_prev`, `vol20_mean20`, `low_prev`, `close_prev2`,
  `beta`, `beta_n`, `one_r` (= 0.25 x atr14, $), `ssr_prev`.
- The 09:30-09:49 bars (KH-04): `n20`, `has_late5`, `o930` (first open), `hi20`, `lo20`, `vol20`, `c950` (last
  close before 09:50), `gap_signed`, `fo20_signed`.
- The 09:30-11:59 bars: `n150` (bars), `has_late5_12`, `hi_am`, `lo_am` ($), `vol_am` (shares), `tpv_am`,
  `vwap_am` ($; typical price (H+L+C)/3 weighted by volume, as `mcf.features.vwap`), `hi60`, `lo60`, `vol60`
  (11:00-11:59), `hi30`, `lo30` (11:30-11:59), **`c1159`** (close of the last bar starting <= 11:59; `m_c1159`
  its minute, never older than 11:55), norms `norm_rng_am` ($), `norm_vol_am`, `norm_vol60` (shares).
- **F9** raw: `atr_pct`, `ladv`, `prng`, `rr5`, `pdv`, `gap`, `or20`, `rvol20`, `fo20` (KH-04's values).
- **F12** raw: `rng_am`, `rng_60`, `rng_30` (ATR); `rrng_am`, `rvol_am`, `rvol_60` (ratio to the norm);
  `vshare_60` (0-1); `mv_open`, `mv_950`, `mv_pc`, `dist_ext`, `vwap_dist` (ATR). Signed: `mv_open_signed`,
  `mv_950_signed`, `mv_pc_signed`, `vwap_dist_signed`.
- **Ranker inputs: `<f>_pr`** for the 21 features = percentile in (0, 1) among E12(s) of that session
  ((average rank − 0.5) / n; missing -> 0.5), and `<f>_miss`. **F9 percentiles are re-ranked among E12(s)**,
  so they differ slightly from KH-04's file (DA3 applies KH-04's frozen weights to these).
- **`side12`** = sign(`c1159` − `c950`): +1 morning up, −1 morning down, 0 = dropped by lane B (1,405 rows in DEV-score + HOLDOUT).
- Matching bins for analyst B: `rng_am_q5` (0-4, floor(5 x percentile)), `atr_t3` (0-2); match on `mv_950`.
- Morning list AM (decision points 09:50..11:30, windows capped at the 11:59 bar, top 25 a side among E12):
  `am_up`, `am_dn`, `am_y`, `am_side` (both sides -> the larger ATR move), `am_rank_u/d`, `am_mv_u/d` ($),
  `am_mv_u/d_atr`, `am_mv_u/d_pct`, `am_mdec_*`, `am_mext_*`, `am_decpx_*`, `am_extpx_*`. Known at 12:00, but
  registered for "fresh vs carried" only: **not a ranker feature**.
- `ssr_am` (prior-session trigger, or the low to 11:59 <= 0.90 x prior close), `n_E12`, `n_E12_95`, `n_E_kh04`.

**NOT known at 12:00 — targets.**
- **`y`**, `y_up`, `y_dn` = the registered target (AFT top 25 a side, ATR units). `aft_rank_u/d` (0 = unranked),
  `aft_mv_u/d` ($), `aft_mv_u/d_atr`, `aft_mv_u/d_pct` (the ATR-best move as a fraction of its decision price),
  `aft_mdec_*` (decision minute, 150..360), `aft_mext_*` (minute of the extreme), `aft_decpx_*`, `aft_extpx_*`.
- `y_pct*` (A4): top 25 a side by `aft_pmv_u/d` = the best move as a FRACTION of the decision price (0.02 = 2%);
  ranks `aft_prank_u/d`.
- `y_net*` (DA14): top 25 a side by `net_atr` = (`c_net` − `c1159`) / atr14, `c_net` = the last close at or
  before 15:54 (`m_net` its minute); ranks `net_rank_u/d`.
- `y95*` (DA18): AFT ranked among `elig95` names only; ranks `aft_rank95_u/d`.
- `carried` = `y` and `am_y`; `fresh` = `y` and not `am_y`.
- Whole-day list DAY (09:50..15:30): `wd_y`, `wd_up`, `wd_dn`, `wd_rank_u/d`, `wd_mv_u/d_atr`, `wd_mv_u/d_pct`,
  `wd_mdec_*`, `wd_mext_*`.
- KH-04's 09:50-anchored list, today's (09:50..15:00, ranked among KH-04's E(s)): `k4_y`, `k4_up`, `k4_dn`,
  `k4_rank_u/d`, `k4_mv_u/d_atr`, `k4_mdec_*`. For DA6 only.

**NOT known at 12:00 — outcomes.**
- Today's daily bar: `today_open/high/low/close/volume/dv/n_bars`.
- Entry: `m_e`, `p_e` (open of the first bar starting 12:01..12:05; −1 / empty = dropped), `lo_pre_e`, `spy_e`;
  DB10 entry `m_e_5`, `p_e_5`, `spy_e_5` (first bar starting 12:05..12:09).
- Per horizon key **`cl`** (12:01 entry to CLOSE = the last bar starting <= 15:54, which must start 15:50 or
  later), `90` (DB2), `60` (spare, not registered), `cl_5` (DB10), `90_5` (spare): `valid<key>`, `px<key>`,
  `mx<key>`, `lr<key>`, `spy_lr<key>`, `raw<key>`, **`adj<key>`** (SPY-beta-adjusted, ATR units).
  **These are UNSIGNED (long direction): multiply by `side12`** (B1: `side12 x adjcl`; a control takes the
  EVENT's side).
- `ssr12` (the registered flag: prior-session trigger, or today's low before the entry bar <= 0.90 x prior close).
- Costs at the entry price: `cost_lr8_bp`, `cost_strict_bp`, `cost_quote_bp` (= LR8 + 2 x `hs_x_bp`), the same
  in R (`cost_*_R`); `hs_x_bp` = the 11:21 half-spread of the row's `px_bucket` (by `prev_close`) x `adv_t`
  (0 / 1 / 2 = KH-04 skeptic's dollar-volume thirds), DEV rows from the DEV table, HOLDOUT rows from the HOLDOUT
  table. A cost input extrapolated from 11:21 to 12:01 and to the exit: say so with every use.
- Trade form (engine label **"KH-04 bar-return event study with costs", 12:01 entry**; not the MCF backtest
  engine, not Live): long `tl_*`, short `ts_*`: `valid`, `stopped`, `gross_R`, `R_lr8`, `R_strict`, `R_quote`,
  `stop_min`, `fill`. 1R = 0.25 x atr14; 1R stop on 1-minute lows / highs from the entry bar to 15:54, stop
  first, gap through -> the bar open; no target; time exit at CLOSE. T-CONT = `tl_*` where `side12` = +1 and
  `ts_*` where −1; T-REV the opposite. Shorts count only with `etb` and not `ssr12`.
- Descriptive, never features: `earn_today`, `earn_prev`, `earn_win`, `earn_cal_covered` (DA15);
  `in_last20_packs` (DA17: the symbol is in at least one of the last 20 good packs; uses LATER data).

**List files** (`aftlist`, `amlist`, `daylist`): `split, session, tier, symbol, side` (`up` / `down`), `rank`
(1-50), `top25`, `move_atr`, `move_pct` (fraction), `m_dec`, `m_ext`, `dec_px`, `ext_px`, `atr14`, `adv20`,
`n_E12`; `aftlist` adds `rank_pct`, `rank95`, `on_am_list`, `wd_rank` (rank on DAY, same side; 0 = none);
`daylist` adds `aft_rank`.

Costs, stated with every after-cost number: **LR8** = entry 1 bp + market exit max($0.01, 1 bp) + SEC + TAF +
CAT (`mcf/costs.py` formulas, dated rates from `config/default.yaml` `costs.live_model`). **LR8-strict** =
2 x ($0.01 + 1 bp) + 1.4 bp. **At the quote** = LR8 + 2 x `hs_x_bp`. A stopped trade pays max($0.02, 4 bp of
the fill): in place of the market-exit slip under LR8, on top under LR8-strict.

## 5. Checks (`build/check_build.json`)

| check | result |
|---|---|
| Seam / look-ahead | **PASS.** 11 sessions re-downloaded (6 DEV, 5 HOLDOUT, 3 of them on Live session bars; incl. the first Live session and an FOMC day). (a) Every bar starting at or after 12:00 removed: 0 changed cells in the 12:00 facts and in the 09:50 facts, no name lost, no label left. (b) Bars from 12:00 removed for half of the names and changed for the other half (prices x 0.5-1.5, volume, 10% deleted), every later session removed, whole universe rebuilt: **0 of 1,806,266 feature cells changed** (154 columns), while 64-77 target rows a session did change (the perturbation bites); 0 cells changed in the earlier rows (features and targets). (c) Every bar starting before 12:00 removed except the decision reference (its close kept, the rest scrambled): 0 changed cells among all labels, entries and exits. The stored reduce files reproduce exactly from the fresh downloads. |
| Independent recomputation | **PASS.** 18 rows (9 on 2025-10-22, 2-year history bars; 9 on 2026-11-12, Live session bars; fresh, carried, morning-list-only, leveraged, stopped and unstopped), 59 fields each (prior close, ATR14 via `mcf.features.atr`, ADV20, the three norms, all twelve F12 facts, `c1159`, side, list memberships, afternoon moves in ATR and %, net move, beta, both entries, raw and adjusted moves at CLOSE and 90 minutes, both trade forms gross / LR8 / strict / quote, costs via `mcf.costs`, `ssr12`) from 124 re-downloaded packs with separate pandas / loop code: largest relative difference 6.7e-15. The eligible set and all ten top-25 lists (AFT, AFT %, AM, DAY, net; up and down) of both sessions were rebuilt for the whole universe: **0 names differ** among the names the separate code can see (22 + 38 names with a pack-gap history reach beyond its 62-session window and are left out). |
| INFRA floors | PASS for every floor checkable at build (section 3); three lane B / C counts are the analysts'. |
| Structure | 0 duplicate rows; 0 rows in excluded or warm-up 1 sessions; last session 2026-12-23; every dev copy ends 2026-05-21, every holdout copy starts 2026-06-01. |
| Clock | Entries 12:01..12:05 only, 0 before 12:01; 0 exits or stops before the entry bar or after 15:54; CLOSE exits 15:50..15:54; SPY has a bar at every entry minute. AFT decisions 12:00..15:30, extremes never before 12:00 nor after 15:54; AM extremes never after 11:59. |
| Percentiles, half-spread lookup, quote formula | recomputed with separate code (scipy ranks on 12 sessions; a table merge): largest gap 0. |
| LR8 against `mcf.costs.lot_costs` | PASS, largest gap 6e-17 a share; 300 unstopped trades re-costed through `mcf.costs`: 9e-16 R. LR8-strict: 0 gap. |
| KH-04 rows before the 12:00 rule | 296,363 DEV / 164,756 HOLDOUT / 472,227 in all: equal to KH-04's BUILD. `sessions.csv` has KH-04's sha256. |
| Stored catalogue (names only; rows after 2026-12-23 skipped unread) | Set `all` (20 common sessions, 2026-10-29..12-01): 89 stored rows decided at or after 12:00; 76 are in the rebuilt AFT top 25 of that side = **85.4%** (bar 55%: pass). The 13 misses are all names outside E12(s); every stored name that is eligible is on the list. Set `lite-1m` (13 sessions to 12-23): 70 of 83 = 84.3%. Both together: 146 of 172 = 84.9%. Set `tradable`: 59 of 72 = 81.9%. |
| Dead tickers | 1,280 names were eligible in the first 60 scored sessions; 17 (1.3%) are absent from every pack of the last 60 (list with last-seen dates in the json). 123 of the 2,011 ever-eligible names are absent from the last 20 good packs (`in_last20_packs` false: 6,537 DEV rows, 1,551 HOLDOUT rows). Names never pulled into the packs are invisible: the 2-year history tier is survivor-biased. |

## 6. Tier seam: 2-year history bars -> Live session bars at 2026-10-06

| | last 10 sessions on 2-year history bars | first 10 sessions on Live session bars |
|---|---|---|
| pack symbols a session | 4,868-4,956 | 4,778-4,915 |
| eligible names E12 a session | 1,028-1,104 | 1,027-1,123 |
| lost to the 12:00 coverage rule | 2.3%-4.9% | 2.4%-6.6% |
| `hist_gap` rows a session | 3-13 | 4-10 |
| eligible rows opening 10% or more from the prior close | 0-7 | 0-16 |

- Names eligible in the 5 sessions before / after the seam: 1,179 / 1,188; 1,128 in both, 51 only before, 60
  only after.
- HOLDOUT by tier: lost to 12:00 coverage 4.4% (2-year history bars) vs 3.5% (Live session bars); missing
  feature cells 0 and 0; no entry bar 16 and 8 rows; median bars 09:30-11:59 = 150 on both.
- **Price basis.** On 2026-10-06 four eligible names open at 0.50x (BITO, RWM), 0.25x (QID) and 7.98x (SNDK) of
  the 2-year tier's prior close: the tiers differ in split adjustment for names that split after the 2-year pull.
  The price-break hold drops each for 15 sessions. That day 0 eligible rows open 10% or more from the prior
  close, so no smaller basis jump is left in E12. A basis change below 10% (a dividend adjustment) would not be
  seen; it would touch `gap`, `mv_pc` and `prev_close` on 2026-10-06 only.
- ATR14, ADV20, the norms and beta of the first 14-60 Live sessions reach back across the seam.

## 7. Build choices (each one a reading of PREREG, none a change of a threshold)

1. **Decision reference** `c1159` = the close of the last bar starting <= 11:59. The coverage rule guarantees a
   bar starting 11:55..11:59, so the reference is at most 4 minutes old.
2. **Norms** = mean over the symbol's own prior 20 daily rows on good sessions (as KH-04's `rvol20`). Volume: a
   row without bars counts as 0, all 20 needed. Range: the 09:30-11:59 high − low in dollars, rows without a
   morning bar skipped, >= 15 of the 20 needed. 0 missing cells resulted.
3. **`rrng_am`** = today's dollar range / the mean dollar range (not a ratio of ATR-scaled ranges).
4. **VWAP** uses the typical price (H+L+C)/3, as `mcf.features.vwap`.
5. **F9 percentiles** are recomputed among E12(s), as PREREG section 5 says ("among E12(s) that session").
6. **AM, DAY, AFT ranks** are among E12(s); a list name needs a finite move (decision price and >= 5 bars in the
   window); ties A-Z. The % label takes the best % move over decision points.
7. **`y_net`** needs at least one bar starting at or after 12:00; the end price is the last close at or before
   15:54 even when that bar is earlier than 15:50 (the trade-form CLOSE exit is stricter: 15:50..15:54).
8. **At the quote** = LR8 + 2 x `hs_x_bp` on every trade, stopped or not (PREREG's formula read literally; KH-04's
   skeptic charged no exit half-spread on a stop, so this line is slightly more conservative). Cells of the
   half-spread table with n < 15 take the price bucket's n-weighted mean, as the skeptic did. Dollar-volume
   thirds = terciles of `adv20` over KH-04's repeat-flag rows of the same block (the skeptic's cuts).
9. **Trade form** is valid only where the CLOSE exit is valid, also when the stop came first. A stop on the entry
   bar is allowed. Costs at the entry price.
10. **Two passes over the packs.** The stop needs `atr14`, known only after all sessions are reduced; minute
    windows of eligible names are stored in a second download pass (`win12/`, 0.7 GB) instead of all symbols.
11. **SPY leg, exit validity, beta, break hold, eligibility floors**: KH-04's code, unchanged.
12. **`fomc`** is also set on the 3 DEV-fit dates of the late-day list (PREREG lists the scored ones only).

## 8. Problems and things analysts must know

- **Lane B / C floors are not final** (section 3): count events, drops and unmatched events on your own top 50.
- **The full file holds the holdout.** DEV work reads `*_dev.parquet` only.
- **Use `feature_cols`.** Everything from `y` on, `k4_*`, `wd_*`, `aft_*`, `net_*`, `today_*`, `m_e` onward,
  `carried`, `fresh`, `ssr12`, `earn_*`, `in_last20_packs` is an outcome or uses later data.
- **`am_*` is known at 12:00 but is not a registered ranker feature** (fresh vs carried only).
- **No catalogue-history column is in the file** (KH-04's `REP5`, `CNT5`, `H`, lag flags were dropped on purpose).
- **`adj*` and `raw*` are unsigned**; the trade forms are per direction (`tl`, `ts`).
- **`hist_gap`** (3,281 DEV rows, 2,281 HOLDOUT rows; 171 names such as IVV, VOO, RSP): ATR14, ADV20, prior
  close and the three norms mix non-consecutive sessions. 111 DEV and 116 HOLDOUT of these rows are on the
  afternoon list. DA12 is the registered cut.
- **Borrow flag and fund class are a December 2026 snapshot**; 13% of rows are names not in the file (`etb`
  false, `lev` false). Leveraged twins are not paired.
- **`hs_x_bp` is the 11:21 sample of KH-04's repeat names**, applied to 12:01 and to the exit of every eligible
  name: an extrapolation in time and in population. HOLDOUT rows use the HOLDOUT table.
- **Survivorship**: section 5. The Live session tier (last 53 HOLDOUT sessions) is the cleaner universe.
- **Stale ATR**: `y_pct` and `aft_mv_*_pct` are in the file for the % view (A4).
- **Short-sale restriction**: `ssr12` is a price-rule proxy from bars, not the exchange's list.
- REGISTRY.md, KNOWLEDGE.md, the backlog, the ledger and every config were not touched by this stage.
