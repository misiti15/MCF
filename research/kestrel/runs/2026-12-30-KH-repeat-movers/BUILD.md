Educational only — not financial advice

# KH-04 BUILD — repeat movers: universe, rebuilt catalogue, repeat flags, 09:50 state, forward outcomes

Built 2026-12-30 about 14:50-15:30 ET by the data builder (stage 1 of PREREG.md, section 8 "Builder").
**Nothing was scored: configurations scored so far = 0.** Only counts, shares of missing data and numerical
differences were printed. No repeat rate, no membership rate by flag, no mean of any move or R was computed or read.
Sources: **2-year history bars** (`bars2y-2025-03` .. `bars2y-2026-10`, sessions to 2026-10-05) and **Live session
bars** (`bars-2026-10` .. `bars-2026-12`, from 2026-10-06), public release assets. This is a bar study, not Live
trades and not a 2-year backtest. **Alpaca requests: 0. MarcoFlow requests: 0.** The market was open during the
build; only GitHub release assets were downloaded.

**In plain words.**
1. Every table PREREG asks the builder for exists, each as a full file plus a dev-only and a holdout-only copy.
2. Sessions match PREREG exactly: 20 + 5 warm-up, **280 DEV** (100 fit / 5 inner purge / 175 score), 5 purge,
   **141 HOLDOUT** (88 on 2-year history bars + 53 on Live session bars).
3. **Every INFRA floor passes.** Eligible names a session: median 1,038 DEV / 1,163 HOLDOUT (floor 800). Names with
   a repeat flag a session: median 185 / 190 (floor 40). P0-WAY events: 51,385 DEV / 26,640 HOLDOUT (floors 10,000
   / 5,000). Dropped for a missing entry or exit bar: 0.06% / 0.07% (limit 10%). Without a matched control: 0.
4. Rebuilt catalogue against the stored one (names only): **59.9%** shared (bar 55%: pass), so "rebuilt
   catalogue" claims may be related to the Live Move Hunt catalogue, with that overlap stated.
5. Checks passed: no look-ahead (0 of 1,186,050 feature cells changed), 14 rows recomputed with separate code
   (largest relative difference 3e-16), rebuilt lists of 12 sessions identical, LR8 formula equal to `mcf.costs`.
6. **One data problem found and flagged, not fixed:** 1.2% of rows belong to names that are in the packs only on
   some days (mostly broad index funds). Their ATR14 / ADV20 come from non-consecutive sessions. Column `hist_gap`
   marks them (section 7).

**Analysts: open only the `*_dev.parquet` files before the freeze.** The un-suffixed files and `*_holdout.parquet`
hold HOLDOUT targets and outcomes. Warm-up 2 and purge rows are in the un-suffixed files only.

## 1. Files (scratch `/home/user/kh04-scratch`, not in git; 2.2 GB of the 5 GB limit, plus a 0.5 GB venv)

| file | rows (dev / holdout; warm-up 2 + purge only in the full file) | sha256 (first 12): full / dev / holdout | what |
|---|---|---|---|
| `universe*.parquet` | 472,227 (296,363 / 164,756; 4,891 + 6,217) | `a479cfe6b2c4` / `628d4279ee2c` / `2217fbc3c10c` | one row per eligible name-session E(s), 290 columns: features, flags, targets, outcomes, costs, trade forms, control means |
| `controls*.parquet` | 4,719,450 (2,961,680 / 1,646,735) | `b5168073816e` / `d1146583ea6c` / `d233d28527ca` | the matched-control pairs (up to 5 per row) for the 90-minute and CLOSE horizons |
| `catalogue*.parquet` | 43,100 (28,000 / 14,100) | `9043b87a3f3c` / `44c73a2a1d75` / `c713847e2925` | CAT75 in long form: ranks 1-50 per session and side; `top25` = the catalogue |
| `sessions.csv` | 457 | `3fa9cb5f0d90` | block, dev part, tier, FULL-test inputs, exclusion reason, `good`, `scored`, `gidx` |
| `daily/`, `catraw/`, `win/`, `spy/`, `meta/` | 457 sessions | | reduced pack data: daily bar + 09:30-09:49 facts + entry / exit prices of every pack symbol; best 90-minute moves (3 variants); O/H/L of 09:51-11:28 for names with coverage; SPY's minute grid; session facts |

In git (run folder `research/kestrel/runs/2026-12-30-KH-repeat-movers`):
- `code/build_kh04.py` sha256 `1424a119b04903d6a0c445c9b703332555e972c0ade9d61262d0595e8cea537e`
- `code/check_build.py` sha256 `95ef9225245439313c154ce45eed5191e88a5d000c7e280d67cc884d10291a0d`
- `build/check_build.json` (every check and count below), `build/sessions.csv`, `build/build_counts.json`
  (the feature-column list, the price-break list).
- The builder imports pack listing / download / footer check / grid loader / LR8 helpers from
  `research/kestrel/runs/2026-12-28-KH-crypto-equity-lead/code/build_kh03.py` (unchanged).

Re-run (packs 6 minutes in 4 shards, assemble 1 minute, checks 6 minutes):
```
C=research/kestrel/runs/2026-12-30-KH-repeat-movers/code; S=/home/user/kh04-scratch
python3 -m venv $S/venv && $S/venv/bin/pip install numpy pandas pyarrow pyyaml scikit-learn; PY=$S/venv/bin/python
$PY $C/build_kh04.py list --out $S
for i in 0 1 2 3; do $PY $C/build_kh04.py reduce --out $S --shard $i/4 & done; wait
$PY $C/build_kh04.py assemble --out $S
$PY $C/check_build.py --out $S          # re-downloads 131 packs for the look-ahead and independent checks
```

## 2. Sessions

| block | dates | pack sessions | good | not good |
|---|---|---|---|---|
| warm-up 1 | 2025-03-03..03-28 | 20 | 20 | — (ATR14, ADV20, volume means; no rows) |
| warm-up 2 | 2025-03-31..04-04 | 5 | 5 | — (first 5 catalogue sessions; rows in the full file only) |
| **DEV** | 2025-04-07..2026-05-21 | 283 | **280** | half-days 2025-07-03, 2025-11-28, 2025-12-24 |
| - fit / inner purge / score | to 08-29 / 09-02..09-08 / from 09-09 | | 100 / 5 / 175 | column `dev_part` |
| purge | 2026-05-22..05-29 | 5 | 5 | rows in the full file only |
| **HOLDOUT** | 2026-06-01..2026-12-23 | 144 | **141** (88 + 53 by tier) | half-day 2026-11-27; short packs 2026-12-02, 2026-12-15 |

- 457 packs read (PREREG counted 458 with the 2026-12-24 half-day, which is after the last block and was not
  opened); 451 good, as registered. No session fails the FULL test outside the fixed list.
- Earliest time stamp in any pack: 2025-03-03 14:30 UTC (footer checked before every read). No `1day` pack, no
  `bars2y-2024-*` tag, nothing dated 2024-11-01..2025-02-28 was opened.
- Lags and every trailing window count good sessions only (`gidx` = good-session index).
- The 5 shock sessions 2025-04-07..04-11 are in DEV: column `shock`.

## 3. Counts against the INFRA floors (PREREG section 7): all pass

| floor | value | limit |
|---|---|---|
| scored DEV sessions | 280 | >= 250 |
| DEV-score sessions | 175 | >= 150 |
| HOLDOUT sessions | 141 | >= 120 |
| eligible names a session, median (lowest) | DEV 1,037.5 (860); HOLDOUT 1,163 (1,035) | >= 800 |
| REP5 names a session, median (lowest) | DEV 185 (141); HOLDOUT 190 (163) | >= 40 |
| P0-WAY events (REP5, valid entry and 90-minute exit, matched) | DEV 51,385; HOLDOUT 26,640 | >= 10,000 / 5,000 |
| REP5 names dropped: no entry bar / no valid 90-minute exit | DEV 3 / 26 of 51,414 (0.06%); HOLDOUT 9 / 9 of 26,658 (0.07%) | <= 10% |
| REP5 names without a matched control | 0 (and none with fewer than 5 controls) | <= 20% |
| REP5 names outside a matchable A6 cell | DEV 4.0%; HOLDOUT 1.8% | <= 20% |
| every other gated B cell, DEV events / sessions | smallest B10: 2,469 / 280 | >= 2,000 on 150 |
| earliest time stamp | 2025-03-03 | >= 2025-03-01 |
| a feature changes when later sessions are removed | 0 cells | 0 |

**Gated WHICH WAY cells, events at 90 minutes (name-sessions / sessions).**

| cell | DEV | HOLDOUT |
|---|---|---|
| B1 / B2 all repeats | 51,385 / 280 | 26,640 / 141 |
| B3 / B4 lag 1 | 12,225 / 280 | 6,334 / 141 |
| B5 lag 2-5 | 39,160 / 280 | 20,306 / 141 |
| B6 prior up | 24,896 / 280 | 13,027 / 141 |
| B7 prior down | 26,489 / 280 | 13,613 / 141 |
| B8 lag-1 up | 6,083 / 280 | 3,161 / 141 |
| B9 lag-1 down | 6,142 / 280 | 3,173 / 141 |
| B10 same side each time | 2,469 / 280 | 1,511 / 141 |
| B11 both sides (MIXED) | 4,654 / 280 | 2,317 / 141 |
| B12 early move agrees | 25,158 / 280 | 13,183 / 141 |

CLOSE-horizon counts are within a few rows of these (`build/check_build.json`, `counts.B_cells`).

**Other facts (no outcome used).**
- Rows: DEV 296,363; HOLDOUT 164,756 (102,872 on 2-year history bars + 61,884 on Live session bars). 2,033
  distinct names were eligible at least once. CAT95 universe: median 907.5 / 1,020 names.
- Eligibility funnel (all good sessions from warm-up 2): 508,687 name-sessions pass the price / ATR / dollar-volume
  / 20-bar floors; 1,846 dropped by the price-break hold; 34,614 dropped for 09:50 coverage; 472,227 kept.
- Price breaks (open against the prior close by 50% or more): 1,659 among all pack symbols; 72 hit a name that
  met the floors (list in `build/build_counts.json`: BITO x3, AZN 2026-02-02, CTVA, DD, HON, the NVDA funds on
  2026-11-23, ...). Each drops the name that session and the next 14.
- Every scored session has 25 up + 25 down catalogue names; distinct movers a session range 31-50 (a name on both
  sides counts once).
- DEV rows by CNT5: 0 = 244,949; 1 = 44,286; 2 = 6,001; 3 = 945; 4 = 148; 5 = 34. By `lag_last`: 12,232 / 10,738 /
  9,983 / 9,450 / 9,011 for lags 1..5. Pattern: SAME 2,469, MIXED 4,659; FLIP 3,556; `both_day` 5,080.
- Entry minute, DEV: 09:51 on 288,452 rows, 09:52 6,215, 09:53 1,204, 09:54 300, 09:55 104, none 88.
- Trade form on REP5 rows: DEV 51,385 valid; LR8-strict cost tier low (<= 10 bp) 41,527; short side easy to borrow
  and not under the short-sale restriction 41,046; restricted 2,071. HOLDOUT: 26,640 / 21,805 / 22,553 / 998.
- Fund class (DEV rows): STOCK 211,057; not in `classes.csv` 45,519 (15%); PLAIN fund 24,084; LEVLONG 7,046;
  COMBOND 5,010; INVERSE 3,647.
- Baseline features missing: 0 cells in all nine. Beta set to 1.0 (fewer than 30 return pairs): 11,542 scored rows.
- Earnings flag: 141 DEV rows (the calendar only covers DEV from 2026-05-13) and 3,535 HOLDOUT rows.

## 4. Columns of `universe*.parquet` (one row = one eligible name on one session)

Minutes count from 09:30 (`m` 20 = the 09:50 bar; 21 = 09:51). Bar stamps are bar STARTS.

**Keys.** `session`, `symbol`, `gidx`, `split` (`warmup2` / `dev` / `purge` / `holdout`), `dev_part` (`fit` /
`inner_purge` / `score`), `tier` (`2y` = 2-year history bars, `live` = Live session bars), `shock`.

**Known at 09:50:00 (the 150 columns listed in `build/build_counts.json` `feature_cols`; the look-ahead check
covers exactly these).**
- Prior daily bars: `n_daily`, `prev_close`, `prev_gidx`, `prev_is_lag1`, `span20`, `hist_gap`, `atr14`, `adv20`,
  `tr_prev`, `tr5_prev`, `dv_prev`, `vol20_mean20`, `low_prev`, `close_prev2`, `beta`, `beta_n`, `one_r`
  (= 0.25 x atr14), `elig95` (adv20 >= $95M), `n_E`, `n_E95`.
- The 09:30-09:49 bars: `n20` (bars), `has_late5`, `o930` (open of the first bar; `m_o930`), `hi20`, `lo20`,
  `vol20`, `c950` (last close before 09:50).
- The nine baseline features, raw: `atr_pct`, `ladv`, `prng`, `rr5`, `pdv`, `gap`, `or20`, `rvol20`, `fo20`;
  per-session percentile `<f>_pr` (the ranker inputs) and `<f>_miss`; signed versions `gap_signed`,
  `fo20_signed`; matching bins `rr5_q5`, `or20_q5`, `atr_t3`.
- Repeat flags, per lag k = 1..5: `elig_k`, `mem_k`, `mem_up_k`, `mem_dn_k`, `side_k` (+1 up, −1 down; both
  sides -> the larger ATR move), `mv_up_k`, `mv_dn_k` (the name's best 90-minute moves on that session, ATR units
  of that session; filled for every name eligible there, member or not), `rank_up_k`, `rank_dn_k`, `bside_k`
  (the larger of its own two moves: the DB8 side rule), `mem95_k` (CAT95), `memfull_k` (CATFULL).
- Summaries: `REP5`, `CNT5`, `lag_last`, `last_side` (= `side_sign`), `both_day`, `last_rank`, `last_move_atr`,
  `pattern` (`SAME` / `MIXED` / empty), `flip`, `H`, `H_k`, `H_n`, `H_pr`; CAT95 / CATFULL versions `REP5_95`,
  `CNT5_95`, `REP5_full`, `CNT5_full`.
- Short-side and class: `ssr_prev`, `etb`, `kind`, `class_known`, `lev_inv`.

**NOT known at 09:50 — targets.** `y`, `y_up`, `y_dn` (CAT75, the registered target); `y_pct*` (% label, cell
A4); `y95*` (CAT95; ranks among `elig95` names); `yfull*` (CATFULL). Ranks `rank_u/d`, `prank_u/d`, `rank95_u/d`,
`frank_u/d` (0 = unranked). Today's best 90-minute moves: `mv_u`, `mv_d` (price units, from 09:50), `mv_u_atr`,
`mv_d_atr`, `mv_u_pct`, `mv_d_pct` (the ATR-best move in %), `pmv_u`, `pmv_d` (the %-best move, a fraction),
`fmv_u/d`, `fmv_u/d_atr` (from 09:35), with `mdec_*`, `mext_*`, `decpx_*`, `extpx_*`.

**NOT known at 09:50 — outcomes.**
- Today's own daily bar: `day_open`, `day_high`, `day_low`, `day_close`, `day_volume`, `day_dv`, `day_n_bars`.
- Entry: `m_e`, `p_e` (open of the first bar starting 09:51..09:55; −1 / empty = dropped), `lo_pre_e`, `spy_e`,
  `spy_e_is_open`; the 09:55 entry (DB9) `m_e_5`, `p_e_5`, `spy_e_5` (first bar starting 09:55..09:59).
- Per horizon key `60`, `90`, `cl` (entry 09:51+) and `90_5`, `cl_5` (entry 09:55+): `valid<key>`, `px<key>`,
  `mx<key>` (exit price and its bar), `lr<key>` (the name's log return), `spy_lr<key>`, `raw<key>`, **`adj<key>`**
  (SPY-beta-adjusted move in ATR units). **These are UNSIGNED (long direction): multiply by `side_sign`.**
- Matched control: `ctrl_n<key>`, `ctrl_adj<key>`, `ctrl_raw<key>` (mean of the controls' unsigned moves), built
  for every row, not only repeats; CAT95 version `ctrl95_n90`, `ctrl95_adj90`, `ctrl95_raw90`.
- **`e90`, `ecl`, `e60`, `e90_5`, `ecl_5`** = `side_sign x (adj − ctrl_adj)`: the registered excess, already signed
  by `last_side`; empty on rows without REP5. Positive = continuation.
- Short-sale restriction: `ssr_today` (low before the entry bar <= 0.90 x prior close), `ssr` (= prev or today).
- Costs at the entry price: `cost_lr8_bp`, `cost_strict_bp`, `cost_lr8_R`, `cost_strict_R`, `cost_tier`.
- Trade form (engine label **"KH-04 bar-return event study with costs"**; not the MCF backtest engine, not Live):
  long `tl_*` and short `ts_*`: `valid`, `stopped`, `gross_R`, `R_lr8`, `R_strict`, `stop_min`, `fill`. T-CONT =
  `tl_*` where `last_side` = +1 and `ts_*` where −1; T-REV the opposite.
- Earnings (descriptive, holdout pass): `earn_cal_covered`, `earn_today`, `earn_prev`, `earn_win`.

**`controls*.parquet`**: `split, session, key` (`90` / `cl`), `pool` (`CNT5`), `symbol`, `ctrl_rank` (1 = nearest),
`ctrl_symbol`, `d_or20`. For the control-vs-control placebo (MDE line) join `ctrl_symbol` back to `universe`.
**`catalogue*.parquet`**: `session, symbol, side` (`up` / `down`), `rank`, `top25`, `move_atr`, `move_pct`,
`m_dec`, `m_ext`, `dec_px`, `ext_px`, `atr14`, `adv20`, `rank95`, `rank_pct`, `rank_full`, `n_E`.

Costs, stated with every after-cost number: **LR8** = entry 1 bp + market exit max($0.01, 1 bp) + SEC + TAF + CAT
(`mcf/costs.py` formulas, dated rates from `config/default.yaml` `costs.live_model`; the file and the cost block
are identical to the code branch `claude/intraday-trading-system-witis4`). **LR8-strict** = 2 x ($0.01 + 1 bp) +
1.4 bp. A stopped trade pays max($0.02, 4 bp of the fill): in place of the market-exit slip under LR8, on top
under LR8-strict.

## 5. Checks (`build/check_build.json`)

| check | result |
|---|---|
| Look-ahead, perturbation + cut | **PASS.** 7 sessions (3 DEV, 4 HOLDOUT incl. 2 on Live session bars). The pack was downloaded again, every bar from 09:50 on was changed (prices x 0.5-1.5, volume, 10% deleted) and every later session removed, then the whole assemble was re-run: **0 of 1,186,050 feature cells changed** (150 columns), 0 of the 09:30-09:49 reduce cells, while 4,159-5,224 closes and 70-77 target rows a session did change (the perturbation bites). With later sessions cut, 0 cells changed in 1,937,006 earlier rows (features, targets and ranks). The stored reduce files reproduce exactly from the fresh downloads. |
| Independent recomputation | **PASS.** 14 rows (7 on 2025-10-22, 2-year history bars; 7 on 2026-11-12, Live session bars; repeats and non-repeats, stopped and unstopped trades, leveraged funds), 42-43 fields each (prior close, ATR14 via `mcf.features.atr`, ADV20, all nine baseline features, beta, the five lag flags, CNT5, `lag_last`, `last_side`, the prior move's size, target, today's best moves, entry, raw and adjusted moves at 60 / 90 / CLOSE, both trade forms gross / LR8 / strict, costs via `mcf.costs`) from 124 re-downloaded packs with separate pandas / loop code: largest relative difference 3.3e-16. The eligible set and both top-25 lists of the 12 sessions involved (targets and their 5 lags) were rebuilt for the whole universe: **0 names differ** among the names the separate code can see (334 name-sessions with a pack-gap history reach back beyond its 62-session window and are left out; 9 of them are catalogue members). `H` recomputed by loop on 300 rows: 0 off. |
| INFRA floors | PASS, all (section 3). |
| Structure | 0 duplicate rows; 0 rows in excluded or warm-up 1 sessions; dev copies end 2026-05-21, holdout copies start 2026-06-01; 0 REP5 rows whose lag session is before warm-up 2. |
| Clock | Entries 09:51..09:55 only; 0 before 09:51; 0 exits or stops before the entry bar; SPY has a bar at every entry minute (0 fallbacks). |
| LR8 formula against `mcf.costs.lot_costs` | PASS, largest gap 6e-17 a share. LR8-strict formula: 0 gap. |
| Dead tickers | 1,301 names were eligible in the first 60 scored sessions; **19 (1.5%) are absent from every pack of the last 60** (AES, CHAI, CRVO, DNB, GPUS, HTZ, JBLU, KIDZ, LCID, LNTH, MKTX, PEN, RXRX, SERV, SOC, STLA, TECH, TLH, TXNM; last-seen dates in the json); 12 of the 19 carried a repeat flag in those first sessions. 126 of the 2,033 ever-eligible names have their last pack before the final 20 sessions. So bars of names that later vanished ARE in the build while they traded. What is missing: names never pulled into the packs at all. The round-9 list (13,210 symbols incl. delisted) was not found as a symbol file in the repo; its trade files were not opened (they may hold locked-block dates). KNOWLEDGE (2026-12-27) already rates the 2-year tier survivor-biased. |
| Catalogue against `moves.csv` (names only) | **59.9%** of rebuilt CAT75 top-25 names are in the stored `all` set on the 20 shared sessions (lowest session 48%, median 58%); 86.8% of stored names decided from 09:50 are in the rebuilt list. **Above the 55% bar.** CAT95: 55.7%. CATFULL (from 09:35): 86.0%. The stored file has 22 sessions in its `all` set, not 36; 62% of its rows were decided before 09:50. No stored repeat rate was read. |

## 6. Build choices (each one a reading of PREREG, none a change of a threshold)

1. **Daily bars and "prior" values** come from the symbol's own earlier rows on good sessions (as KH-02 / KH-03).
   For a name missing from some packs they are not consecutive sessions: see `hist_gap` (section 7).
2. **Price-break screen** uses the first bar of the session against the symbol's own prior close; a name with no
   bar before 09:50 fails coverage anyway.
3. **Percentile rank** = (average rank − 0.5) / n among the session's eligible names; missing -> 0.5 (0 cases).
   Bins: quintile = floor(5 x percentile), tercile = floor(3 x percentile).
4. **rvol20** = today's 09:30-09:49 volume over the mean of the same window on the symbol's prior 20 daily rows
   (a session with no early bar counts as 0 volume).
5. **Beta**: returns need closes on two consecutive good sessions; prior 60 good sessions; OLS with intercept.
6. **Catalogue membership** needs a finite move (a decision price and >= 5 bars in the window); ties A-Z.
   The % label takes the best % move over decision points (not the ATR-best move restated in %).
7. **Pattern**: a session where the name was on both sides makes the pattern MIXED; `flip` compares the member
   sides of the two most recent appearances.
8. **SPY leg**: SPY's open at the name's entry minute; SPY's close at the minute of the name's actual exit bar.
9. **Exit validity**: the name's last bar must lie in the last 5 minutes of the window (CLOSE: 15:50..15:54).
10. **Matched controls** are built for every row with a valid entry and exit at that horizon (repeats and
    non-repeats), pool = other names with CNT5 = 0 valid at the same horizon; a name is never its own control.
    This serves B1-B12, DB8 and the control-vs-control placebo from one table. Pair lists are stored for 90 minutes
    and CLOSE; the other horizons carry the control mean only.
11. **09:55 entry (DB9)** = the open of the first bar starting 09:55..09:59, with its own exits and controls.
12. **Trade form** is valid only where the 90-minute exit is valid, also when the stop came first. Stop on the
    entry bar is allowed (fill = the stop). Costs at the entry price.
13. **ssr** uses the low of today's bars before the entry bar (not the 09:50 cut), as registered.
14. **Earnings flag**: calendar date of `event_ts_et` = this session or the prior good session; filled from
    2026-05-13 only; an intraday headline dated today may come after 09:50, so it is descriptive only.
15. **CAT95 flags and controls** (`*_95`, `ctrl95_*`) rank and match inside the $95M universe only.
16. Asset list from the public GitHub API with curl, as in KH-03.

## 7. Problems and things analysts must know

- **`hist_gap` (5,788 scored rows = 1.3%; 172 names).** Names such as IVV, VOO, RSP, SCHD, DFAC, QYLD, SH are in
  the packs only on some days. Their last 20 daily bars span more than 20 sessions (`span20`, median 45), so
  ATR14, ADV20, prior close, `prng`, `rr5` mix non-consecutive days. They are eligible under the registered rule
  ("at least 20 prior daily bars") and were kept. 200 of them are catalogue members (DEV 89, HOLDOUT 111) and 632
  carry a repeat flag; on 2026-11-05 six such funds sit in the top-25 down list. Heaviest months: 2025-10,
  2026-02, 2026-03, 2026-06, 2026-11. Why the packs hold them only on some days is not known to this build.
  **Recommended: show every primary also without `hist_gap` rows** (a post-hoc cut: label and count it).
- **The full file holds the holdout.** `universe.parquet`, `controls.parquet`, `catalogue.parquet` and the
  `*_holdout` copies carry targets and outcomes for 2026-06-01 on. DEV work reads `*_dev.parquet` only.
- **`day_*`, `y*`, `rank*`, `mv_*`, `pmv_*`, `fmv_*`, `m_e` onward are outcomes**, never features. Use the
  `feature_cols` list.
- **`adj*`, `raw*`, `ctrl_*` are unsigned**; only `e*` is signed. The trade forms are per direction (`tl`, `ts`).
- **Borrow flag and fund class are a December 2026 snapshot**, and 14% of rows are names not in the file
  (`class_known` false, `etb` false, `kind` UNKNOWN, `lev_inv` false). DA9 / DB11 therefore miss leveraged funds
  outside the 1,226-name file.
- **Leveraged / inverse funds**: 17,863 scored rows flagged; mirrors (an up move in one is a down move in its
  twin) are not paired by this build.
- **Survivorship** (section 5): 1.5% of early eligible names vanish from the late packs; names never pulled are
  invisible. The Live session tier (last 53 holdout sessions) is the cleaner universe.
- **Controls share names**: one CNT5 = 0 name can be the control of several events in a session (the session is
  the cluster in every statistic, as registered).
- **Break hold** removes a name for 15 sessions after a 50% overnight move, real or an adjustment; AZN 2026-02-02,
  CTVA 2026-10-01, DD 2025-11-03, HON 2026-06-29 look like corporate actions, BYND / MP / NBIS / MRNA like real moves.
- No spread data: packs have no quotes. Cost tiers come from the LR8-strict formula at the entry price.
- REGISTRY.md and KNOWLEDGE.md were not edited by this stage.
