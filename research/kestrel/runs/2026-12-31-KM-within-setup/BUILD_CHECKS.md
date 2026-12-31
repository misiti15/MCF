Educational only — not financial advice

# KM-03 — v3 dataset build checks (2026-12-31)

Data integrity and counts only: **no model was fitted, no score computed, no outcome crossed with a feature, a setup or a cell.** Source: **Live** lots (paper fills, run 1, ten journals incl. Graveyard as data, identical signals once, LR8 cost basis on `r`) + Alpaca SIP 5-minute / daily bars pulled 2026-12-31 (GET only, split-adjusted). Window 2026-10-06..2026-12-24; sessions from 2026-12-28 were not read. Rule-change context: ARENA rules from session 2026-12-02 and LR8 costs (effective 2026-11-12; the LR8 basis is applied to every row) sit inside the window. Report only: nothing here is a live per-setup filter (rule 26, STOP2).

- Builder: `research/kestrel/model/v3_build_dataset.py`; checks: `build_checks.py` (this folder); dataset `/tmp/claude-0/-home-user-MCF/7797cdf6-46b3-5937-af25-612b7766e19a/scratchpad/km03/ds_v3.parquet` (scratch, not in git), 47,822 rows × 71 columns.

## 1. Rows, identity, date fence

- **Lots 47,822; sessions 57; setups 306; families 61; symbols 2,380; dates 2026-10-06..2026-12-24.** v2 / PREREG: 47,822 lots / 306 setups / 57 sessions: **match**.
- Closed run-1 paper lots loaded (SQL `date <= '2026-12-24'`) before de-duplication: 47,843 (v2: 47,843); after the finite-R filter 47,843 (finite on the v3 basis but not v2's: 0; the reverse: 0); after identical-signals-once 47,822.
- Dropped: `stop_dist` not finite or ≤ 0: **0**; price basis not settled: **0**. Rows in the dataset: **47,822**.
- Same lots as `v2_build_dataset.load_trades` on these journals (set of `lot_id`): **True** (47,822 v2 rows); `r_v2basis` equals v2's `r` on every lot (1e-12): **True**.
- Duplicate `lot_id`: 0; duplicate de-dup keys (strategy|symbol|date|HH:MM): 0; sorted by `entry_time`: True.
- Pooled identity against v2's published BUILD_CHECKS figures (window-wide, no grouping): `r_v2basis` mean -0.139 / median -0.017 / min -12.381 / max +16.632 (v2: −0.139 / −0.017 / −12.381 / +16.632); `r_gross` mean -0.091 / median +0.005 (v2: −0.091 / +0.005); `stop_pct` mean +1.603 / median +1.204 (v2: +1.603 / +1.204); `hold_min` median 77.488 (v2: 77.488).
- SQL `trades.date` different from the ET date of `entry_time`: 0.
- **Date fence:** lots after 2026-12-24: **0**; latest `entry_time` 2026-12-24 12:52:03.452015-05:00; latest `exit_time` 2026-12-24 12:57:00.852220-05:00; exits dated after 2026-12-24: 0; latest `sig_ts` 2026-12-24 12:50:16.272514-05:00; 5-minute bar dates 2026-10-06..2026-12-24; daily bar dates 2026-08-17..2026-12-24; anything in the locked block 2024-11-01..2025-02-28: **False**.
- Lots per account (first account in BRANCHES order keeps an identical signal): graveyard 15,991, testing2 7,968, gen 6,036, testing 5,709, primary 2,348, testingf 2,193, testinge 2,172, testingd 2,047, explore1 1,764, livelab 1,594.
- **Bar pull (market open, GET only):** 24 daily requests + 57 session files of 5-minute bars = at least 293 request pages (v2: 293), log 15:00:04..15:52:11 UTC (52.1 min, 5.6 pages / minute on average; limit 23), sleep 2.6 s after every page, retries / errors logged: 0. No 1-minute pull. Rows: daily 218,061, 5-minute 1,889,002.

## 2. Cost basis audit (v2 correction: `r` costed from parsed `trades.meta`)

- Lots whose `trades.meta` carries `exit_parts=` (multi-part exit): **397** (114 before 2026-11-12, 283 from it).
- **`r` differs from `r_v2basis` on 114 lots** (PREREG expected 114); all of them multi-part exits: True; all before 2026-11-12: True; multi-part exits before 2026-11-12 with NO difference: 0. Rows on / after 2026-11-12 keep the booked `pnl_adj` on both bases (difference there: 0).
- Size of the correction (v3 − v2 basis, R, cost only): median -0.0009, min -0.1015, max +0.0710, largest |difference| 0.101R (published: 0.10R); v3 lower on 59, higher on 55.
- By `exit_reason`: scaled+breakeven 50, scaled+target 44, target 10, flatten 9, stop 1; sessions 2026-10-14..2026-11-11 (18 sessions); setups touched 16.
- In the expected OOS window (from 2026-11-04): **65 differing lots** (PREREG section 9.3 expected none or few; they sit in 6 sessions up to 2026-11-11, 0.19% of OOS lots); in the sessions before it (training only): 49.
- The six running-record columns (`setup_*_prior`, `fam_*_prior`) are built on the v3 `r`, so they differ slightly from v2's after the first re-costed lot of a setup / family. They feed the W6 baseline only.

## 3. Entry-time fields (from the `signals` row / `signals.info`, never `trades.meta`)

- Lots with no `signals` row for their broker order: **3**; `ref_price` missing (decision-time geometry then uses the fill): **3**; `spread_bps` missing 3; `sig_ts` missing 3.
- Signal time after the entry fill time: **0** lots (must be 0); entry − signal time: median 56.3 s, p99 213.7 s.
- The lot's journal `stop` differs from the signal row's `stop` on **0** lots (0.00%); `target` differs (or is present on one side only) on **0** (0.00%). The registered `*_dec` formulas use the journal's `stop` / `target` with the decision's `ref_price` (as skeptic_leak.py); `sig_stop` / `sig_target` are stored for the skeptic (audit).
- `slip_r` = side × (fill − ref) / `stop_dist` (audit only, never an input): present on 47,819 lots; exactly 0 on 1,518; p1 / p5 / p25 / p50 / p75 / p95 / p99: -0.767 / -0.257 / -0.036 / +0.037 / +0.103 / +0.224 / +0.314. Not crossed with `r` here.
- **Fill-built inputs (flagged):** `stop_pct`, `stop_atr`, `tgt_r`, `log_price`, `dist_vwap_atr`. Each has a decision-time twin (`*_dec`). How far the pair is apart (fill version − decision version):

| fill-built | decision-time | lots where they differ | median abs difference | p95 abs difference |
|---|---|---|---|---|
| `stop_pct` | `stop_pct_dec` | 46,301 (96.8%) | 0.0950 | 0.4829 |
| `stop_atr` | `stop_atr_dec` | 46,299 (96.8%) | 0.0213 | 0.0834 |
| `tgt_r` | `tgt_r_dec` | 35,571 (74.4%) | 0.1427 | 0.6020 |
| `log_price` | `log_price_dec` | 46,301 (96.8%) | 0.0010 | 0.0048 |
| `dist_vwap_atr` | `dist_vwap_atr_dec` | 46,299 (96.8%) | 0.0211 | 0.0825 |

- W1 / W2 / W3 / W4 / W7 and the nulls use GEOD (8) + STATE (16) = the 24 columns of PREREG section 5; none of them is fill-built, a running record, a setup id, a family code or an account (asserted in the builder).

## 4. Price basis (v1 correction, checked on every lot)

- Lots with a 5-minute bar containing the entry: 47,800 of 47,822 (v2: 47,800); without one: 22.
- Entry / bar mid before repair: within ±2% on 99.58% of lots; outside 0.8..1.25: 194 (v2: 194).
- **Split-basis lots repaired: 195 (0.41%) in 17 symbols** (v2, bars pulled 2026-12-30: 195 lots, 17 symbols); in the expected OOS window: 77 (v2: 77).

| symbol | px_factor | lots | first..last date |
|---|---|---|---|
| AAOX | 0.0625 | 3 | 2026-10-12..2026-10-29 |
| BITI | 0.5 | 2 | 2026-11-06..2026-11-09 |
| BITO | 0.5 | 25 | 2026-10-19..2026-11-17 |
| COHX | 0.25 | 1 | 2026-11-20..2026-11-20 |
| EFG | 3 | 4 | 2026-10-13..2026-10-21 |
| EMBJ | 4 | 13 | 2026-10-13..2026-10-27 |
| GLTR | 10 | 1 | 2026-11-25..2026-11-25 |
| ITA | 3 | 13 | 2026-10-12..2026-11-04 |
| MTUM | 4 | 14 | 2026-10-09..2026-11-04 |
| QID | 0.25 | 16 | 2026-10-21..2026-11-12 |
| ROM | 3 | 2 | 2026-11-12..2026-11-12 |
| RWM | 0.5 | 16 | 2026-10-16..2026-11-18 |
| SITM | 3 | 10 | 2026-10-09..2026-11-30 |
| SNDK | 8 | 24 | 2026-10-09..2026-11-18 |
| SNXX | 0.125 | 16 | 2026-10-12..2026-11-04 |
| SOXX | 3 | 31 | 2026-10-12..2026-11-04 |
| WDCX | 0.25 | 4 | 2026-10-28..2026-11-10 |

- After repair, entry / (bar mid × px_factor): within ±2% on 99.99%, max deviation 4.0%; unsettled (outside 0.8..1.25, dropped): 0.
- `dist_vwap_atr` (bar basis) differs from v0's value on 195 lots, all split-repaired: True. `ref_price` is on the journal's basis like the fill, so `*_dec` needs no further repair (`dist_vwap_atr_dec` divides the fill-to-ref step by `px_factor`).

## 5. Missingness by column (no relation to any outcome computed)

| column | role | missing | share | missing in expected OOS | v2 missing |
|---|---|---|---|---|---|
| `side` | GEOD | 0 | 0.00% | 0 (0.00%) | 0 |
| `mins_from_open` | GEOD | 0 | 0.00% | 0 (0.00%) | 0 |
| `stop_pct` | fill-built (W5 / W6) | 0 | 0.00% | 0 (0.00%) | 0 |
| `stop_atr` | fill-built (W5 / W6) | 2 | 0.00% | 0 (0.00%) | 2 |
| `tgt_r` | fill-built (W5 / W6) | 11,093 | 23.20% | 10,220 (29.36%) | 11,093 |
| `log_price` | fill-built (W5 / W6) | 0 | 0.00% | 0 (0.00%) | 0 |
| `spread_bps` | GEOD | 3 | 0.01% | 0 (0.00%) | 3 |
| `stop_cost_r` | GEOD | 29,459 | 61.60% | 16,914 (48.59%) | 29,459 |
| `day_lots_before` | STATE | 0 | 0.00% | 0 (0.00%) | 0 |
| `setup_lots_today_before` | STATE | 0 | 0.00% | 0 (0.00%) | 0 |
| `sym_lots_today_before` | STATE | 0 | 0.00% | 0 (0.00%) | 0 |
| `setup_n_prior` | W6 only (running record) | 0 | 0.00% | 0 (0.00%) | 0 |
| `setup_avg_prior` | W6 only (running record) | 1,469 | 3.07% | 642 (1.84%) | 1,469 |
| `setup_last10_prior` | W6 only (running record) | 1,469 | 3.07% | 642 (1.84%) | 1,469 |
| `setup_shrunk_prior` | W6 only (running record) | 0 | 0.00% | 0 (0.00%) | 0 |
| `fam_n_prior` | W6 only (running record) | 0 | 0.00% | 0 (0.00%) | 0 |
| `fam_avg_prior` | W6 only (running record) | 253 | 0.53% | 46 (0.13%) | 253 |
| `gap_pct` | STATE | 2 | 0.00% | 0 (0.00%) | 2 |
| `gap_atr` | STATE | 2 | 0.00% | 0 (0.00%) | 2 |
| `atr_pct_prior` | STATE | 2 | 0.00% | 0 (0.00%) | 2 |
| `log_adv` | STATE | 2 | 0.00% | 0 (0.00%) | 2 |
| `ret5d_prior` | STATE | 2 | 0.00% | 0 (0.00%) | 2 |
| `dist_vwap_atr` | fill-built (W5 / W6) | 2 | 0.00% | 0 (0.00%) | 2 |
| `from_open_atr` | STATE | 2 | 0.00% | 0 (0.00%) | 2 |
| `range_pos` | STATE | 0 | 0.00% | 0 (0.00%) | 0 |
| `range_so_far_atr` | STATE | 2 | 0.00% | 0 (0.00%) | 2 |
| `or_pos` | STATE | 5 | 0.01% | 5 (0.01%) | 5 |
| `rvol_so_far` | STATE | 2 | 0.00% | 0 (0.00%) | 2 |
| `spy_vs_open` | STATE | 0 | 0.00% | 0 (0.00%) | 0 |
| `spy_vs_0950` | STATE | 0 | 0.00% | 0 (0.00%) | 0 |
| `stop_pct_dec` | GEOD | 0 | 0.00% | 0 (0.00%) | — |
| `stop_atr_dec` | GEOD | 2 | 0.00% | 0 (0.00%) | — |
| `tgt_r_dec` | GEOD | 11,093 | 23.20% | 10,220 (29.36%) | — |
| `log_price_dec` | GEOD | 0 | 0.00% | 0 (0.00%) | — |
| `dist_vwap_atr_dec` | STATE | 2 | 0.00% | 0 (0.00%) | — |

- Missing counts of the 30 v0 / v2 inputs identical to v2's BUILD_CHECKS table: **True**. Columns with an infinite value: none.
- `stop_cost_r` is date-dependent (the field did not exist before 2026-10-30): missing on 100% of lots before 2026-10-30, 78% from 2026-10-30 to 2026-11-13, 37% from 2026-11-16. Its missing flag carries a date; inside one (setup, session) cell it is whatever decides the field is written (GEOD input: the skeptic's permutation audit covers it).
- `tgt_r_dec` is missing exactly where the lot has no target: True (11,093 lots).
- Outcome / audit columns with any missing value: `target` 11,093, `ref_price` 3, `sig_ts` 3, `slip_r` 3, `prev_close` 2, `dist_vwap_atr_v0` 2, `sig_stop` 3, `sig_target` 11,096, `basis_f` 22.

## 6. Point-in-time audit

- Every row: feature bar end − entry: max **-0.1 s** (must be ≤ 0; rows with a feature bar 47,822). Asserted in the builder. The bar that contains the entry is used by no feature.
- `day_lots_before`, `setup_lots_today_before`, `sym_lots_today_before` count lots ENTERED earlier that session (cumulative counts in entry order; they rise through a cell: PREREG Addendum A1 handles this in scoring). Lots sharing an entry timestamp to the microsecond with another lot of the same session: 0.
- Recomputed from the stored audit columns, largest abs difference: `r_gross` 0.0e+00, `stop_pct` 0.0e+00, `stop_pct_dec (ref present)` 0.0e+00, `log_price_dec` 0.0e+00.

**Spot check, 20 random lots (`default_rng(20261231)`), entry-time fields against the raw `signals` rows.**

| lot | setup | symbol | side | entry time (ET) | feat end | signal ts ≤ entry | ref_price = signals | spread_bps = signals.info | stop_cost_r = signals.info | twin_n | sym_seq |
|---|---|---|---|---|---|---|---|---|---|---|---|
| testing:1306 | RW7-gapdn-bounce-early-short-FD | FICO | -1 | 2026-10-14 11:25:56 | 11:25 | yes | yes | yes | yes | 1 | 0 |
| testing2:3220 | CWT14-failbrk-orl-p05-lowvol-long | KLAC | +1 | 2026-10-15 10:16:48 | 10:15 | yes | yes | yes | yes | 2 | 0 |
| testing:5154 | CWT12-coil-k6-long | XLE | +1 | 2026-10-21 11:16:30 | 11:15 | yes | yes | yes | yes | 1 | 0 |
| gen:415 | GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short | TECL | -1 | 2026-10-29 10:52:14 | 10:50 | yes | yes | yes | yes | 1 | 0 |
| gen:467 | GEN-261027-10-FlowShiftlem1p2-MACDhge0p079-SMA20dge0p59-LUNCH-BRopgt0p65-holdtr-long | CRWV | +1 | 2026-10-29 11:50:56 | 11:50 | yes | yes | yes | yes | 1 | 0 |
| gen:1202 | GEN-261021-02-BarRngATRge0p14-PDLdistlem0p045-OPEN-SPYgt0p5-t1s1-long | RWM | +1 | 2026-11-02 10:27:25 | 10:25 | yes | yes | yes | yes | 1 | 0 |
| gen:1858 | GEN-261022-08-EMAdChglem0p094-Flow3ge1-RVolDayle0p59-AM-SPYgt0p25-holdtr-short | ROST | -1 | 2026-11-04 10:26:47 | 10:25 | yes | yes | yes | yes | 1 | 0 |
| gen:1861 | GEN-261026-05-Ret15mATRge0p042-FromPCATRge0p28-ORHdistlem0p38-OPEN-BRopgt0p5-hold-short | NEE | -1 | 2026-11-04 10:31:46 | 10:30 | yes | yes | yes | yes | 1 | 0 |
| testinge:54 | RW3S-gapdn-flowsell-short-FD | ROK | -1 | 2026-11-12 10:55:54 | 10:55 | yes | yes | yes | yes | 2 | 0 |
| graveyard:23980 | CWT14-failbrk-orl-p05-long | OKE | +1 | 2026-11-16 10:11:47 | 10:10 | yes | yes | yes | yes | 1 | 0 |
| testing2:12505 | MF5-flowsell-vwapup-rsi5hi | RIO | -1 | 2026-11-18 12:31:40 | 12:30 | yes | yes | yes | yes | 3 | 0 |
| graveyard:31206 | RW3S-gapdn-flowsell-short-FD | SNY | -1 | 2026-11-19 11:16:36 | 11:15 | yes | yes | yes | yes | 1 | 0 |
| testing2:13884 | GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short | SCI | -1 | 2026-11-20 13:41:16 | 13:40 | yes | yes | yes | yes | 1 | 0 |
| explore1:1773 | GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistlem0p38-PM-BRoplt0p35-holdtr-short | SNDK | -1 | 2026-11-20 14:03:18 | 14:00 | yes | yes | yes | yes | 1 | 0 |
| testing2:14376 | NS3V1-am-widestop-short | ARM | -1 | 2026-11-23 10:10:30 | 10:10 | yes | yes | yes | yes | 4 | 0 |
| graveyard:35914 | CWT14-failbrk-pdl-p05-R2A-short | MAR | -1 | 2026-11-24 10:56:58 | 10:55 | yes | yes | yes | yes | 1 | 0 |
| graveyard:43195 | CWT14-failbrk-orl-p05-long | AXON | +1 | 2026-12-03 10:10:33 | 10:10 | yes | yes | yes | yes | 1 | 0 |
| testingd:4364 | CWT14-failbrk-orl-p10-long-WB5 | VST | +1 | 2026-12-03 10:21:39 | 10:20 | yes | yes | yes | yes | 1 | 0 |
| graveyard:45737 | RW6G1-ns2-up3-vwap2sd-short-FD | CELH | -1 | 2026-12-07 14:15:48 | 14:15 | yes | yes | yes | yes | 2 | 0 |
| testing:18427 | GEN-261220-04-Ret5mge0p063-SMA50dlem0p56-BarsSinceHODle0-AM-BRopgt0p65-holdtr-long | UVXY | +1 | 2026-12-24 10:21:25 | 10:20 | yes | yes | yes | yes | 1 | 0 |

- All 20 lots pass every column: **True**.

## 7. Twin groups (`twin_key` = symbol | date | side | entry minute)

- Lots with a twin: **13,108 of 47,822 = 27.4%** (whole window); in the expected OOS window 23.3% (published for v2's scored OOS lots: 23.3%). Twin groups (size ≥ 2): 5,696; distinct `twin_key` values (= rows after collapsing twins): **40,410** (84.5% of lots).
- Lots by group size: 1: 34,714, 2: 8,642, 3: 3,360, 4: 772, 5: 230, 6: 54, 7: 42, 8: 8.
- Every twin group has as many setups as lots (twins are always in DIFFERENT setups, so they never share a (setup, session) cell): **True**. Twin groups spanning 2+ accounts: 46.2%.
- `sym_seq` (order of the lot within setup, symbol, session): 0 on 46,377 lots (97.0%), 1 on 1,022, ≥ 2 on 423 (max 9).

## 8. Lots per setup and per family (counts only)

- Lots per setup, whole window (306 setups): min 1, p25 19, median 70, p75 202, p90 376, max 2,100. Setups with ≥ 30 lots: 207; ≥ 100: 130 (published: 130); ≥ 300: 52; ≥ 1,000: 5.
- The ten largest setups hold 11,232 lots = 23.5% (published: about 20%); the 50 largest 58.9%.
- Expected OOS window: 34,811 lots in 297 setups; setups with ≥ 30 OOS lots 201, ≥ 100: 109; ten largest 19.4%.
- Sessions traded per setup: median 13, p25 6, p75 23, max 52; setups traded in ≥ 15 sessions: 134.
- Families: 61; lots per family median 212, max 14,725; families with ≥ 30 lots 46; the largest five: GEN 14,725, CWT14 11,619, L3 2,901, RW7 1,722, heat_fade_short 1,441.
- Sides: long 25,546, short 22,276; entries at or after 15:00: 444; early-close sessions (2026-11-27, 2026-12-24): 968 lots; Graveyard-journal lots: 15,991 (12,627 in OOS).

## 9. Walk-forward folds and (setup, session) cells (counts only; nothing scored)

- Folds (20 training sessions, 1-session purge, 5-session blocks, expanding): **8**; OOS sessions **36**, 2026-11-04..2026-12-24 (PREREG expected 36 sessions 2026-11-04..2026-12-24, 8 folds); OOS lots **34,811**. Before ARENA (2026-12-02): 19 sessions / 23,889 lots; from ARENA: 17 sessions / 10,922 lots.

| fold | training sessions | training lots | training setups | purged session | test sessions | test lots | test setups | test lots whose setup has 0 training lots | ... 1-29 training lots | ... ≥ 30 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 20 (2026-10-06..2026-11-02) | 12,274 | 171 | 2026-11-03 | 5 (2026-11-04..2026-11-10) | 5,846 | 167 | 515 | 1,477 | 3,854 |
| 2 | 25 (2026-10-06..2026-11-09) | 17,563 | 193 | 2026-11-10 | 5 (2026-11-11..2026-11-17) | 7,043 | 179 | 162 | 740 | 6,141 |
| 3 | 30 (2026-10-06..2026-11-16) | 24,348 | 199 | 2026-11-17 | 5 (2026-11-18..2026-11-24) | 6,169 | 200 | 1,090 | 821 | 4,258 |
| 4 | 35 (2026-10-06..2026-11-23) | 30,796 | 239 | 2026-11-24 | 5 (2026-11-25..2026-12-02) | 5,571 | 167 | 232 | 1,605 | 3,734 |
| 5 | 40 (2026-10-06..2026-12-01) | 36,900 | 249 | 2026-12-02 | 5 (2026-12-03..2026-12-09) | 3,482 | 191 | 285 | 451 | 2,746 |
| 6 | 45 (2026-10-06..2026-12-08) | 40,306 | 269 | 2026-12-09 | 5 (2026-12-10..2026-12-16) | 3,242 | 193 | 220 | 447 | 2,575 |
| 7 | 50 (2026-10-06..2026-12-15) | 43,596 | 283 | 2026-12-16 | 5 (2026-12-17..2026-12-23) | 3,162 | 191 | 241 | 374 | 2,547 |
| 8 | 55 (2026-10-06..2026-12-22) | 47,077 | 301 | 2026-12-23 | 1 (2026-12-24..2026-12-24) | 296 | 49 | 6 | 21 | 269 |

- A test lot whose setup has no training lot gets m(setup) = the all-training mean (shrink weight 20) and, in W2, family or all-rows statistics; the counts above are what those fallbacks apply to.

**OOS cells** (one setup in one session): 3,350 cells from 297 setups over 36 sessions.

| lots in the cell | cells | lots | share of OOS lots |
|---|---|---|---|
| 1 | 791 | 791 | 2.3% |
| 2-4 | 983 | 2,719 | 7.8% |
| 5-9 | 634 | 4,243 | 12.2% |
| 10-19 | 448 | 6,096 | 17.5% |
| 20-49 | 380 | 11,441 | 32.9% |
| 50-99 | 90 | 5,928 | 17.0% |
| 100+ | 24 | 3,593 | 10.3% |

- Cell size (lots): median 4, p75 11, p90 27, max 311. Cells with ≥ 5 lots: 1,576; of those with a constant `r` (not eligible): 0.
- **Eligible cells (≥ 5 lots, non-constant `r`): 1,576, holding 31,301 lots.** Eligible sessions (≥ 3 eligible cells with ≥ 30 lots together): **36 of 36** (coverage guard needs ≥ 20). Not eligible: none.
- **Covered: 31,301 of 34,811 OOS lots = 89.9%**, in 1,576 cells from 243 of 297 OOS setups. Per eligible session: covered lots median 748 (min 220, max 2693), eligible cells median 48 (min 13, max 65). The pre-scoring review's synthetic MDE assumed about 790 covered lots in about 58 cells a session.
- Setups with ≥ 30 covered OOS lots (the per-setup reading and the PASS setup-share condition): **169**; ≥ 100: 93; families among them: 39.
- P-GAP top group size k = floor(n/4 + 0.5): total top lots 8,018 (25.6% of covered lots); cells with k = 1: 164.
- ARENA halves: before 2026-12-02: 19 eligible sessions, 22,074 covered lots, 942 cells; from 2026-12-02: 17 eligible sessions, 9,227 covered lots, 634 cells.

| OOS session | lots | cells | eligible cells | covered lots | share | eligible |
|---|---|---|---|---|---|---|
| 2026-11-04 | 979 | 82 | 51 | 911 | 93.1% | yes |
| 2026-11-05 | 1,276 | 102 | 57 | 1,180 | 92.5% | yes |
| 2026-11-06 | 1,331 | 103 | 59 | 1,246 | 93.6% | yes |
| 2026-11-09 | 966 | 90 | 46 | 858 | 88.8% | yes |
| 2026-11-10 | 1,294 | 95 | 54 | 1,211 | 93.6% | yes |
| 2026-11-11 | 761 | 84 | 38 | 669 | 87.9% | yes |
| 2026-11-12 | 1,793 | 107 | 58 | 1,691 | 94.3% | yes |
| 2026-11-13 | 1,434 | 97 | 51 | 1,348 | 94.0% | yes |
| 2026-11-16 | 1,503 | 112 | 65 | 1,407 | 93.6% | yes |
| 2026-11-17 | 1,552 | 116 | 61 | 1,445 | 93.1% | yes |
| 2026-11-18 | 1,131 | 113 | 55 | 1,015 | 89.7% | yes |
| 2026-11-19 | 1,066 | 98 | 52 | 966 | 90.6% | yes |
| 2026-11-20 | 1,467 | 103 | 59 | 1,378 | 93.9% | yes |
| 2026-11-23 | 1,232 | 101 | 42 | 1,111 | 90.2% | yes |
| 2026-11-24 | 1,273 | 107 | 51 | 1,151 | 90.4% | yes |
| 2026-11-25 | 2,778 | 107 | 58 | 2,693 | 96.9% | yes |
| 2026-11-27 (early close) | 672 | 63 | 26 | 601 | 89.4% | yes |
| 2026-11-30 | 592 | 73 | 26 | 507 | 85.6% | yes |
| 2026-12-01 | 789 | 88 | 33 | 686 | 86.9% | yes |
| 2026-12-02 | 740 | 78 | 33 | 642 | 86.8% | yes |
| 2026-12-03 | 936 | 92 | 49 | 851 | 90.9% | yes |
| 2026-12-04 | 691 | 95 | 32 | 560 | 81.0% | yes |
| 2026-12-07 | 592 | 93 | 43 | 491 | 82.9% | yes |
| 2026-12-08 | 447 | 86 | 27 | 338 | 75.6% | yes |
| 2026-12-09 | 816 | 94 | 56 | 745 | 91.3% | yes |
| 2026-12-10 | 562 | 75 | 35 | 487 | 86.7% | yes |
| 2026-12-11 | 703 | 88 | 41 | 604 | 85.9% | yes |
| 2026-12-14 | 634 | 104 | 39 | 509 | 80.3% | yes |
| 2026-12-15 | 575 | 90 | 30 | 442 | 76.9% | yes |
| 2026-12-16 | 768 | 113 | 49 | 644 | 83.9% | yes |
| 2026-12-17 | 990 | 108 | 51 | 883 | 89.2% | yes |
| 2026-12-18 | 838 | 104 | 56 | 751 | 89.6% | yes |
| 2026-12-21 | 334 | 83 | 21 | 220 | 65.9% | yes |
| 2026-12-22 | 551 | 77 | 30 | 460 | 83.5% | yes |
| 2026-12-23 | 449 | 80 | 29 | 371 | 82.6% | yes |
| 2026-12-24 (early close) | 296 | 49 | 13 | 229 | 77.4% | yes |

**Coverage of the pre-listed secondary and robustness lines (same rules, counts only):**

| line | lots kept | eligible cells | eligible sessions | covered lots | setups with ≥ 30 covered lots |
|---|---|---|---|---|---|
| primary (cells ≥ 5 lots) | 34,811 | 1,576 | 36 | 31,301 | 169 |
| S1: cells ≥ 10 lots | 34,811 | 942 | 36 | 27,058 | 143 |
| S1: cells ≥ 20 lots | 34,811 | 494 | 36 | 20,962 | 107 |
| twins collapsed (smallest md5 of `lot_id` per `twin_key`) | 30,216 | 1,410 | 36 | 26,657 | 155 |
| first lot per (setup, symbol, session) (`sym_seq` = 0) | 33,654 | 1,532 | 36 | 30,102 | 167 |
| before ARENA | 23,889 | 942 | 19 | 22,074 | 131 |
| from ARENA | 10,922 | 634 | 17 | 9,227 | 83 |
| longs | 18,071 | 730 | 36 | 16,393 | 85 |
| shorts | 16,740 | 845 | 36 | 14,902 | 83 |
| Graveyard-journal lots dropped | 22,184 | 1,028 | 36 | 19,394 | 129 |
| entries at or after 15:00 dropped | 34,505 | 1,566 | 36 | 31,058 | 169 |
| early-close sessions dropped | 33,843 | 1,537 | 34 | 30,471 | 166 |
| split-repaired lots dropped | 34,734 | 1,573 | 36 | 31,218 | 169 |
| ten largest OOS setups dropped | 28,059 | 1,417 | 36 | 24,602 | 159 |

- S3 block cells ((setup, 5-session test block) with ≥ 20 lots): 468 cells holding 29,358 lots, in 8 blocks.
- Same-setup share of within-session lot pairs (OOS): 3.5% (742,299 same-setup pairs; published for v2's scored lots: 3.3%, 254,128 pairs).

## 10. Deviations from v2 and from PREREG

1. **Bars were pulled again (2026-12-31)**: the scratch cache was empty. Same requests as v2's builder (`v2_build_dataset.pull`, imported unchanged), so split adjustments are as of 2026-12-31 (section 4).
2. **Journals were fetched with `git fetch --depth 1 origin <branch>`** and read with `git show FETCH_HEAD:journal.db` (the worktree's repository is shallow; a full-history fetch of a data branch did not finish in 5 minutes). Same file content as `origin/<branch>:journal.db` at the fetch time; the journals also hold sessions after 2026-12-24, which the SQL fence leaves unread (section 1).
3. **`mcf.research.meta.entry_meta` does not exist in this tree** (named in the dispatch brief). `r` is costed by `mcf.costs.cost_r_lr8` on a frame whose `meta` is `trades.meta`; `cost_r_lr8` parses `exit_parts=` itself (`mcf.costs.parts_from_row`). As PREREG section 3.
4. **Extra audit columns beyond PREREG section 10, none an input:** `sig_stop`, `sig_target` (the signal row's own levels), `sig_missing`, `basis_f` (entry / bar mid before repair), `shares`.
5. **v2's label columns are not built** (`mfe_*`, `nw_*`, NWFORM): KM-03 has no never-worked label. `r_gross`, `hold_min`, `stop_dist` are computed with v2's formulas.
6. **`*_dec` use the journal's `stop` / `target`** (PREREG formula, as skeptic_leak.py). Section 3 compares them with the signal row's own levels (`sig_stop` / `sig_target`).
7. **Cost-basis differences inside the OOS window are not 'none or few'** (PREREG section 9.3): see section 2. The one-line check of W1 on the v2 basis is already pre-listed there.
8. The six running-record columns are built on the v3 `r` (PREREG section 10), so they are not bit-identical to v2's. W6 only.

No model was fitted and no score exists. Nothing here changes an order, filter, gate, exit, size, setup or config, and nothing here is or may be read as a live per-setup filter.
