Educational only — not financial advice

# KM-02 — v2 dataset build checks (2026-12-30)

Data integrity and label description only: **no model was fitted, no score computed, no feature crossed with a label.** Source: **Live** lots (paper fills, run 1, ten journals incl. Graveyard as data, identical signals once, LR8 cost basis on `r`) + Alpaca SIP 5-minute / daily bars pulled 2026-12-30 (GET only, split-adjusted). Bar labels are excursions measured over each lot's own holding period, not a simulator. Window 2026-10-06..2026-12-24. Rule-change context: ARENA rules from session 2026-12-02 and LR8 costs (effective 2026-11-12, LR8 basis applied to every row) sit inside the window.

- Builder: `research/kestrel/model/v2_build_dataset.py`; checks: `build_checks.py` (this folder); dataset `/tmp/claude-0/-home-user-MCF/34cc748c-fa12-5b9f-b61c-db8f0f36d0f1/scratchpad/km02/ds_v2.parquet` (scratch, not in git).

## 1. Rows, identity, date fence

- **Lots 47,822; sessions 57; setups 306; families 61; symbols 2,380; dates 2026-10-06..2026-12-24.** PREREG expected 47,822 / 306 / 57.
- Closed run-1 paper lots loaded (SQL `date <= '2026-12-24'`) before de-duplication: 47,843 (PREREG: 47,843); with `mfe_r`: 46,549 (PREREG: 46,549); after the finite-R filter 47,843; after identical-signals-once 47,822.
- Dropped: `stop_dist` not finite or ≤ 0: **0**; price basis not settled: **0**. Rows in the dataset: **47,822**.
- Duplicate `lot_id`: 0; duplicate de-dup keys (strategy|symbol|date|HH:MM): 0; sorted by `entry_time`: True.
- v0 / v1 identity: the v0 / v1 parquet files are not in this container (scratch of an earlier session), so a row-for-row comparison was not possible. Matched against the v1 BUILD_CHECKS figures instead: rows 47,822 (here 47,822), setups 306, sessions 57; `stop_dist` mean +1.7645 / median +0.8342 (here +1.7645 / +0.8342); `hold_min` mean +112.5320 / median +77.4880 (here +112.5320 / +77.4880); avg LR8 R −0.139 (here -0.1388). The loader is v0's SQL and de-duplication with the date fence moved into SQL; the feature functions are imported from `build_dataset.py` unchanged. Bars were pulled again today, so split adjustments are as of 2026-12-30.
- SQL `trades.date` different from the ET date of `entry_time`: 0 (so the SQL fence and the ET fence select the same rows).
- **Date fence:** lots after 2026-12-24: **0**; 5-minute bar dates 2026-10-06..2026-12-24; daily bar dates 2026-08-17..2026-12-24; nothing after 2026-12-24 and nothing in the locked block 2024-11-01..2025-02-28 (True). Latest `exit_time` in the dataset: 2026-12-24 12:57:00.852220-05:00 (an exit stamp of a lot entered inside the window; lots exiting on a later date than they entered: 24; their label bars are the entry date's bars only).
- Lots per account (first account in BRANCHES order keeps an identical signal): graveyard 15,991, testing2 7,968, gen 6,036, testing 5,709, primary 2,348, testingf 2,193, testinge 2,172, testingd 2,047, explore1 1,764, livelab 1,594.

## 2. How the journal computes `mfe_r` (code read: `mcf/execution/runner.py`, `reconcile.py`, `cli.py`)

- `reconcile_day` (`mcf/execution/reconcile.py`) pairs Alpaca fills into closed lots and writes every row with `mfe_r = None`, `mae_r = None`.
- The live runner fills them in afterwards: `Runner.reconcile` calls `Runner._excursions(trades)` just before `journal.add_trades` (`runner.py` lines 2259-2269, 2328-2345). For each newly closed lot: `risk = |entry − stop|` (entry = the paper fill), bars = the runner's **in-memory 1-minute bars** for the symbol (`self.bars`, config feed `sip`, regular hours, fetched from 09:30 of the CURRENT session, raw / unadjusted), rows with index ≥ `floor(entry_time, 1 min)` and ≤ `exit_time`; `mfe_r = side × (max high − entry) / risk` for longs (min low for shorts), `mae_r` the mirror image.
- Consequences: (a) the entry minute's whole bar counts, including prices printed before the fill; (b) the exit minute's bar is included as far as it had been fetched when reconcile ran (it can be still forming or absent); (c) the value is not floored at 0 and not floored at the realised exit: it can be negative and it can sit below the lot's own gross R; (d) no bars, an empty segment, zero risk or any exception leave `mfe_r` empty (silent `continue`).
- **Not updated on every exit path.** `mfe_r` is written once, when the runner that holds the session's bars pairs the exit. It stays empty when the lot is paired by the stand-alone `mcf reconcile` CLI (`cli.py` lines 256-266, no `_excursions`), when the runner has no bars covering entry..exit (symbol not in the in-memory store, a lot recovered on a later session: the store starts at 09:30 of the current day), or for bars the runner had not fetched yet. One code path computes it for every exit reason (stop, target, time, flatten, …); the reason itself is not consulted.
- `_excursions` entered the runner with commit ce7a1879 (2026-10-13), so lots of the first five sessions (2026-10-06..2026-10-12) carry no `mfe_r` at all (section 3). Those sessions sit in every fold's training window only; under `nw_j` they add no labelled row.
- `mcf/report/brief.py` counts 'never worked' as `mfe_r.fillna(0) < 0.25`, so a missing value is counted as never-worked there. This dataset keeps missing as missing.

## 3. `mfe_r` missingness and the L-RULE decision

- Missing `mfe_r`: **1,284 of 47,822 = 2.68%** (L-RULE (i) needs ≤ 5%: **holds**).
- Of the missing, a twin account's row of the same signal holds a value on 0 (audit only; not used to fill).

| exit_reason | lots | missing | missing share | class ≥ 200 lots | over 10% |
|---|---|---|---|---|---|
| stop | 16,038 | 322 | 2.01% | yes | no |
| target | 15,110 | 438 | 2.90% | yes | no |
| flatten | 14,810 | 524 | 3.54% | yes | no |
| timestop | 1,446 | 0 | 0.00% | yes | no |
| scaled+breakeven | 186 | 0 | 0.00% | no | no |
| scaled+target | 145 | 0 | 0.00% | no | no |
| spy_exit | 86 | 0 | 0.00% | no | no |
| scaled+flatten | 1 | 0 | 0.00% | no | no |

- L-RULE (ii) (no class with ≥ 200 lots above 10% missing): **holds**.
- **Decision (applied once, from these counts only): primary label = `nw_j`.** Missing-`mfe_r` lots are left out of training and scoring for `nw_j`; one sensitivity fills them from `nw_bar`.

| account | lots | missing | share |
|---|---|---|---|
| primary | 2,348 | 200 | 8.52% |
| testing | 5,709 | 387 | 6.78% |
| testing2 | 7,968 | 466 | 5.85% |
| gen | 6,036 | 175 | 2.90% |
| graveyard | 15,991 | 49 | 0.31% |
| livelab | 1,594 | 1 | 0.06% |
| explore1 | 1,764 | 3 | 0.17% |
| testingd | 2,047 | 2 | 0.10% |
| testinge | 2,172 | 0 | 0.00% |
| testingf | 2,193 | 1 | 0.05% |

- By session: 37 of 57 sessions have a missing value; median share 0.23%, max 100.0%. Sessions above 5% missing: 2026-10-06 44/44 (100%), 2026-10-07 16/16 (100%), 2026-10-08 48/48 (100%), 2026-10-09 107/107 (100%), 2026-10-12 579/586 (99%), 2026-10-19 140/804 (17%), 2026-11-05 87/1276 (7%).
- Five sessions with the most missing: 2026-10-12 579/586, 2026-10-19 140/804, 2026-10-09 107/107, 2026-11-05 87/1276, 2026-10-08 48/48.
- Missing lots: next-day or later exit 1; holding time under 1 minute 100; median holding 105.2 min (all lots 77.5).

## 4. Label base rates (Live; description of the labels, no features)

| label | lots with a label | never-worked | rate (pooled) | per-session rate: mean | min..max | sd |
|---|---|---|---|---|---|---|
| `nw_j` journal `mfe_r` < 0.15 | 46,538 | 10,807 | **23.2%** | 23.1% | 12.7%..42.9% | 5.4 pts |
| `nw_bar` bar-rebuilt MFE < 0.15R | 47,822 | 12,606 | **26.4%** | 25.5% | 16.2%..37.2% | 5.2 pts |
| (audit) wide-bar MFE < 0.15R, upper bracket | 47,822 | 9,362 | **19.6%** | 19.2% | 10.1%..29.0% | 4.2 pts |
| `nw_pct` from the journal MFE (< +0.15% of price) | 46,538 | 9,825 | **21.1%** | 21.3% | 11.3%..29.5% | 4.7 pts |
| `nw_pct` from the bar MFE (< +0.15% of price) | 47,822 | 11,740 | **24.5%** | 24.3% | 12.5%..40.2% | 5.7 pts |

- `nw` (primary, `nw_j`): 46,538 labelled lots, rate **23.2%**; `nw_pct` as stored (from the primary label's MFE): 46,538 lots, 21.1%.
- Expected OOS window 2026-11-04..2026-12-24 (36 sessions, 34,811 lots): `nw_j` 24.1%, `nw_bar` 27.0%; first 21 sessions: `nw_j` 20.7%, `nw_bar` 24.7%. Before ARENA (< 2026-12-02) `nw_j` 23.5%, from ARENA 22.4% (different lot mix; a description).
- Threshold read (decides nothing): MFE < 0.10R: journal 16.8%, bar 21.2%.
- Threshold read (decides nothing): MFE < 0.25R: journal 34.5%, bar 36.3%.
- MarcoFlow reference: 39.7% of its book never went more than +0.15% in favour (MARCOFLOW_CONTEXT.md item 3).

| column | n | mean | p1 | p5 | p25 | p50 | p75 | p95 | p99 | min | max |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `mfe_r_j` | 46,538 | +0.529 | -0.062 | +0.000 | +0.165 | +0.395 | +0.720 | +1.497 | +2.642 | -3.291 | +18.767 |
| `mfe_bar_r` | 47,822 | +0.511 | +0.000 | +0.000 | +0.137 | +0.383 | +0.707 | +1.484 | +2.661 | +0.000 | +23.981 |
| `mfe_bar_wide_r` | 47,822 | +0.605 | +0.000 | +0.022 | +0.199 | +0.454 | +0.811 | +1.648 | +2.913 | +0.000 | +64.038 |
| `mae_r_j` | 46,538 | -0.593 | -1.276 | -1.101 | -0.967 | -0.569 | -0.237 | -0.071 | -0.029 | -8.866 | +3.469 |
| `mfe_pct_j` | 46,538 | +0.754 | -0.073 | +0.000 | +0.186 | +0.451 | +0.958 | +2.501 | +4.551 | -4.350 | +17.343 |
| `mfe_pct_bar` | 47,822 | +0.733 | +0.000 | +0.000 | +0.154 | +0.431 | +0.939 | +2.478 | +4.550 | +0.000 | +19.030 |
| `stop_pct` | 47,822 | +1.603 | +0.243 | +0.386 | +0.746 | +1.204 | +2.023 | +4.033 | +6.793 | +0.008 | +34.339 |
| `r_gross` | 47,822 | -0.091 | -1.245 | -1.108 | -1.011 | +0.005 | +0.490 | +1.177 | +2.181 | -5.855 | +16.824 |
| `r` | 47,822 | -0.139 | -1.408 | -1.220 | -1.067 | -0.017 | +0.459 | +1.140 | +2.139 | -12.381 | +16.632 |
| `hold_min` | 47,822 | +112.532 | +1.300 | +5.292 | +30.128 | +77.488 | +170.517 | +306.127 | +345.472 | +0.000 | +5705.731 |
| `n_label_bars` | 47,822 | +20.985 | +0.000 | +0.000 | +5.000 | +14.000 | +33.000 | +60.000 | +68.000 | +0.000 | +74.000 |

- Journal `mfe_r` below 0 (best price of the window worse than the fill): 1,771 lots (3.70%); journal `mfe_r` below the lot's own gross R by more than 0.02R: 4,092 lots (8.56%) — the exit fill was better than every 1-minute extreme the runner held (target / limit fills, exit-minute bar not fetched). The bar label is floored at max(0, gross R) by its definition.

## 5. Agreement of the journal label and the bar-rebuilt label

**All lots with both labels** — 46,538 lots, agreement **95.4%**

| | `nw_bar` = 1 (never worked) | `nw_bar` = 0 | total |
|---|---|---|---|
| `nw_j` = 1 (never worked) | 10,465 | 342 | 10,807 |
| `nw_j` = 0 | 1,811 | 33,920 | 35,731 |
| total | 12,276 | 34,262 | 46,538 |

**`n_label_bars` = 0 (in and out before one full 5-minute bar)** — 3,668 lots, agreement **76.7%**

| | `nw_bar` = 1 (never worked) | `nw_bar` = 0 | total |
|---|---|---|---|
| `nw_j` = 1 (never worked) | 966 | 156 | 1,122 |
| `nw_j` = 0 | 697 | 1,849 | 2,546 |
| total | 1,663 | 2,005 | 3,668 |

**`n_label_bars` ≥ 1** — 42,870 lots, agreement **97.0%**

| | `nw_bar` = 1 (never worked) | `nw_bar` = 0 | total |
|---|---|---|---|
| `nw_j` = 1 (never worked) | 9,499 | 186 | 9,685 |
| `nw_j` = 0 | 1,114 | 32,071 | 33,185 |
| total | 10,613 | 32,257 | 42,870 |

- Per-session agreement: mean 95.2%, min 71.4%, max 99.8%. PREREG calls out agreement under 85%: **not under 85%** (changes no verdict).
- Lots with no label bar: 3,915 (8.2%); their `mfe_bar_r` is max(0, gross R) from the exit price alone.
- Correlation of the two MFEs (R units, 46,538 lots): Pearson +0.961; Pearson with both clipped to [−1, 5] +0.967; Spearman +0.957. With the wide bars: Pearson (clipped) +0.953, Spearman +0.953.
- Journal minus bar MFE: median +0.000R, mean +0.019R (clipped ±5), |difference| ≤ 0.05R on 73.6%, ≤ 0.15R on 92.2%; journal higher on 32.4%, lower on 15.1%. Journal minus WIDE-bar MFE: median -0.000R; journal ≤ wide + 0.02R on 100.0%; journal inside the bracket [bar − 0.02, wide + 0.02] on 87.8%.
- Journal label vs the wide-bar label (upper bracket): agreement 96.5%; `nw_bar` vs wide: 93.2%.
- Split-repaired lots with both labels: 183; agreement 91.3% (the journal MFE is on the journal's own price basis; the bar MFE uses `px_factor`).

## 6. Share of the loss carried by never-worked lots (label description; LR8 R, Live)

Asked for by the run brief as a description of the label. PREREG section 11 says the builder does not cross the label with R, so this section is listed as a deviation for a dated addendum. Pooled, no feature, no setup, no score. Never-worked lots are losers nearly by construction, so this sizes the class; it is not evidence that the class can be seen coming.

**Label `nw_j` (primary)** — 46,538 lots, total -6,542.4R, avg -0.141R

| group | lots | sessions | total R | avg R | avg R w/o best day | best-day share | avg R w/o top 2 days | avg R w/o worst day | day-clustered t |
|---|---|---|---|---|---|---|---|---|---|
| never-worked | 10,807 | 53 | -8,617.2 | -0.797 | -0.797 | n/a (total -8,617R) | -0.797 | -0.785 | -28.66 |
| other lots | 35,731 | 53 | +2,074.8 | +0.058 | +0.052 | 15% | +0.047 | +0.073 | +3.72 |
| all labelled lots | 46,538 | 53 | -6,542.4 | -0.141 | -0.146 | n/a (total -6,542R) | -0.150 | -0.121 | -7.15 |

- Never-worked lots are 23.2% of lots and carry -8,617.2R against -6,542.4R for all lots = **1.32× the whole book's loss**; the other lots made +2,074.8R. Share of never-worked lots with R < 0 after costs: 89.7%; of other lots: 39.1%. Of the gross loss of all losing lots (-20,342.1R), never-worked lots are 43.0%. The other lots sum to a positive total in 39 of 53 sessions (all lots: 9). This uses the future: a size, not a strategy.

**Label `nw_bar`** — 47,822 lots, total -6,638.1R, avg -0.139R

| group | lots | sessions | total R | avg R | avg R w/o best day | best-day share | avg R w/o top 2 days | avg R w/o worst day | day-clustered t |
|---|---|---|---|---|---|---|---|---|---|
| never-worked | 12,606 | 57 | -10,702.9 | -0.849 | -0.849 | n/a (total -10,703R) | -0.850 | -0.840 | -37.67 |
| other lots | 35,216 | 57 | +4,064.8 | +0.115 | +0.110 | 9% | +0.106 | +0.129 | +6.57 |
| all labelled lots | 47,822 | 57 | -6,638.1 | -0.139 | -0.144 | n/a (total -6,638R) | -0.148 | -0.120 | -7.83 |

- Never-worked lots are 26.4% of lots and carry -10,702.9R against -6,638.1R for all lots = **1.61× the whole book's loss**; the other lots made +4,064.8R. Share of never-worked lots with R < 0 after costs: 91.1%; of other lots: 36.2%. Of the gross loss of all losing lots (-20,858.0R), never-worked lots are 51.7%. The other lots sum to a positive total in 51 of 57 sessions (all lots: 9). This uses the future: a size, not a strategy.

| group | lots | sessions | total R | avg R | avg R w/o best day | best-day share | avg R w/o top 2 days | avg R w/o worst day | day-clustered t |
|---|---|---|---|---|---|---|---|---|---|
| lots with `mfe_r` missing | 1,284 | 37 | -95.7 | -0.074 | -0.124 | n/a (total -96R) | -0.165 | -0.029 | -2.29 |
| lots with `mfe_r` present | 46,538 | 53 | -6,542.4 | -0.141 | -0.146 | n/a (total -6,542R) | -0.150 | -0.121 | -7.15 |

## 7. Price basis (v1 correction 3: checked on every lot)

- Lots with a 5-minute bar containing the entry: 47,800 of 47,822; without one: 22 (basis taken as the symbol's: 1.0 unless the symbol has a repaired split).
- Entry / bar mid before repair: within ±2% on 99.54% of lots; outside 0.8..1.25: 194.
- **Split-basis lots repaired: 195 (0.41%) in 17 symbols** (v1, bars pulled 2026-12-26: 195 lots, 17 symbols); in the OOS window (≥ 2026-11-04): 77.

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

- After repair, entry / (bar mid × px_factor): within ±2% on 99.94%, max deviation 4.0%; unsettled (outside 0.8..1.25, dropped): 0.
- `dist_vwap_atr` (bar basis) differs from v0's value on 195 lots, all split-repaired: True. On those lots |v0 value| median 40.3 ATR, corrected median 0.11 ATR; all other lots |value| median 0.13 ATR.
- Entry fill outside the traded range of its own 5-minute bar after repair: by more than max(1 cent, 5 bps) 1,862 of 47,800 lots (3.90%; v1's skeptic, same tolerance: 1,862 lots, 3.9%); by any amount 6,009 (12.57%). A paper-fill property, not a basis problem. The journal `mfe_r` is on the journal's own basis and needs no repair.

## 8. Feature missingness (30 inputs + NWFORM ingredients; no relation to any label computed)

| feature | missing | share | | feature | missing | share |
|---|---|---|---|---|---|---|
| `side` | 0 | 0.00% | | `fam_n_prior` | 0 | 0.00% |
| `mins_from_open` | 0 | 0.00% | | `fam_avg_prior` | 253 | 0.53% |
| `stop_pct` | 0 | 0.00% | | `gap_pct` | 2 | 0.00% |
| `stop_atr` | 2 | 0.00% | | `gap_atr` | 2 | 0.00% |
| `tgt_r` | 11,093 | 23.20% | | `atr_pct_prior` | 2 | 0.00% |
| `log_price` | 0 | 0.00% | | `log_adv` | 2 | 0.00% |
| `spread_bps` | 3 | 0.01% | | `ret5d_prior` | 2 | 0.00% |
| `stop_cost_r` | 29,459 | 61.60% | | `dist_vwap_atr` | 2 | 0.00% |
| `day_lots_before` | 0 | 0.00% | | `from_open_atr` | 2 | 0.00% |
| `setup_lots_today_before` | 0 | 0.00% | | `range_pos` | 0 | 0.00% |
| `sym_lots_today_before` | 0 | 0.00% | | `range_so_far_atr` | 2 | 0.00% |
| `setup_n_prior` | 0 | 0.00% | | `or_pos` | 5 | 0.01% |
| `setup_avg_prior` | 1,469 | 3.07% | | `rvol_so_far` | 2 | 0.00% |
| `setup_last10_prior` | 1,469 | 3.07% | | `spy_vs_open` | 0 | 0.00% |
| `setup_shrunk_prior` | 0 | 0.00% | | `spy_vs_0950` | 0 | 0.00% |

- Expected by construction: `spy_vs_0950` is empty before 09:50 (entries in the first 20 minutes: 0); `or_pos` before 09:45; `tgt_r` on lots with no target (11,093); `setup_avg_prior` / `setup_last10_prior` / `fam_avg_prior` on a setup's / family's first lots; `spread_bps` / `stop_cost_r` where the signals row has no such field. `stop_cost_r` is date-dependent: missing on 100% of lots before 2026-10-30 (the field did not exist), 78% from 2026-10-30 to 2026-11-13 and 37% from 2026-11-16; in the expected OOS window 49%. Its missingness flag carries a date and (within a session) whatever decides that the runner writes the field: the PREREG section 9.1 missingness audit should look at it.
- Features with any infinite value: none.
- NWFORM ingredients (stored for all three labels; rate is made per fold in `v2_train.py`): `setup_nw_n_prior_j` median 121, max 1982; `setup_nw_k_prior_j` median 26, max 407; `setup_nw_n_prior_bar` median 131, max 2038; `setup_nw_k_prior_bar` median 32, max 483; `setup_nw_n_prior_pct` median 121, max 1982; `setup_nw_k_prior_pct` median 24, max 546. `setup_nw_n_prior_bar` ≤ `setup_n_prior` on every lot: True; k ≤ n on every lot and label: True.

## 9. Point-in-time audit and spot check

- Every row: feature bar end − entry: max **-0.1 s** (must be ≤ 0; rows with a feature bar 47,822); first label bar start − entry: min **0.1 s** (must be ≥ 0; rows with a label bar 43,907). Asserted in the builder. The bar that contains the entry is used by neither the features nor `mfe_bar_r` (it is inside `mfe_bar_wide_r`, audit only).
- `mfe_bar_r` ≤ `mfe_bar_wide_r` on every lot: True; `mfe_bar_r` ≥ max(0, `r_gross`): True.
- Independent recomputation on 3,000 random lots (`default_rng(0)`, plain per-lot loop over the raw bar caches; features from bars that END at or before the entry and daily bars dated before the lot's date): largest difference, relative to max(1, |value|): `mfe_bar_r` 0.0e+00, `mfe_bar_wide_r` 0.0e+00, `atr_pct_prior` 5.8e-16, `gap_pct` 0.0e+00, `dist_vwap_atr` 2.2e-16, `from_open_atr` 3.3e-16, `range_pos` 3.0e-08, `range_so_far_atr` 3.3e-16, `rvol_so_far` 0.0e+00; `n_label_bars` mismatches 0.
- `r_gross` vs side × (exit − entry) / |entry − stop|: max abs diff 0.0e+00; `stop_pct` vs `stop_dist` / entry × 100: 0.0e+00; `mfe_pct_j` = `mfe_r_j` × `stop_pct`: 0.0e+00.

**Spot check, 20 random lots (`default_rng(20261230)`).** `feat end` = end of the last bar the features use; `label start` = start of the first label bar; `Δ` = dataset minus an independent recomputation.

| lot | setup | symbol | side | entry time (ET) | feat end | label start | exit time | signal ts ≤ entry | spread_bps = signals.info | `mfe_r` = journal | Δ dist_vwap_atr | Δ range_pos | Δ rvol | Δ mfe_bar_r | label bars | NWFORM n/k (bar) = recount |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| testing:3457 | heat_fade_short-FD | KEYS | -1 | 2026-10-16 13:26:50 | 13:25 | 13:30 | 10-16 14:24:22 | yes | yes | yes | +0.0e+00 | +3.4e-09 | +0.0e+00 | +0.0e+00 | 10 | 225/55 yes |
| testing:5128 | CWT14-failbrk-pdh-p05-lowvol-short | APLD | -1 | 2026-10-21 10:15:33 | 10:15 | 10:20 | 10-21 10:46:20 | yes | yes | yes | +0.0e+00 | +2.1e-12 | +0.0e+00 | +0.0e+00 | 5 | 199/60 yes |
| graveyard:1445 | CWT14-failbrk-orl-p05-long | EW | +1 | 2026-10-23 10:10:47 | 10:10 | — | 10-23 10:18:59 | yes | yes | yes | +0.0e+00 | +5.5e-09 | +0.0e+00 | +0.0e+00 | 0 | 508/138 yes |
| graveyard:1541 | CWT14-failbrk-orl-p05-lowvol-long | SO | +1 | 2026-10-23 10:11:14 | 10:10 | 10:15 | 10-23 11:03:24 | yes | yes | yes | +0.0e+00 | -2.7e-09 | +0.0e+00 | +0.0e+00 | 9 | 443/122 yes |
| gen:1585 | GEN-261020-07-RSIslopege19-LowWickge0p33-ATRdge4p4-AM-BRvwgt0p7-hold-long | SNDQ | +1 | 2026-11-03 10:46:40 | 10:45 | 10:50 | 11-03 15:56:06 | yes | yes | yes | +0.0e+00 | +9.3e-09 | +0.0e+00 | +0.0e+00 | 61 | 66/18 yes |
| testing2:8548 | CWT04-backside-lh-a15-short | NXT | -1 | 2026-11-04 10:36:18 | 10:35 | 10:40 | 11-04 10:49:46 | yes | yes | yes | +5.6e-17 | +3.4e-10 | +0.0e+00 | +0.0e+00 | 1 | 2/0 yes |
| gen:9254 | GEN-261022-09-Ret15mATRlem0p16-BarRngATRge0p11-ADX7ge64-AM-BRvwlt0p3-hold-short | SNAP | -1 | 2026-11-17 10:57:12 | 10:55 | — | 11-17 11:02:25 | yes | yes | yes | +0.0e+00 | -1.8e-09 | +0.0e+00 | +0.0e+00 | 0 | 67/9 yes |
| testing2:13848 | GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short | BROS | -1 | 2026-11-20 13:20:34 | 13:20 | 13:25 | 11-20 15:55:57 | yes | yes | yes | +0.0e+00 | -3.6e-09 | +0.0e+00 | +0.0e+00 | 30 | 159/16 yes |
| testinge:1549 | ULT-05-withgap-cont-long | VOYG | +1 | 2026-11-23 12:01:32 | 12:00 | 12:05 | 11-23 12:47:39 | yes | yes | yes | +0.0e+00 | +7.6e-09 | +0.0e+00 | +0.0e+00 | 8 | 103/47 yes |
| testing2:14561 | MF4-h40-open-flowsell | CB | -1 | 2026-11-24 10:40:41 | 10:40 | 10:45 | 11-24 11:45:32 | yes | yes | yes | -5.6e-17 | -2.0e-08 | +0.0e+00 | +0.0e+00 | 12 | 79/13 yes |
| graveyard:45665 | GEN-261027-06-ORBfailUp-BarsSinceLODle5-MID-BRoplt0p35-holdtr-long | BTI | +1 | 2026-12-07 12:10:40 | 12:10 | 12:15 | 12-07 12:25:01 | yes | yes | yes | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | 2 | 208/61 yes |
| graveyard:46259 | GEN-261027-06-ORBfailUp-BarsSinceLODle5-MID-BRoplt0p35-holdtr-long | SCHB | +1 | 2026-12-08 11:02:10 | 11:00 | 11:05 | 12-08 15:55:54 | yes | yes | yes | +0.0e+00 | -6.6e-10 | +0.0e+00 | +0.0e+00 | 58 | 239/64 yes |
| testing2:18542 | ULT-07-pm-volatile-dip-long | W | +1 | 2026-12-08 14:02:05 | 14:00 | 14:05 | 12-08 14:47:32 | yes | yes | yes | +0.0e+00 | -3.2e-09 | +0.0e+00 | +0.0e+00 | 8 | 24/11 yes |
| testinge:5114 | GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-BRvwgt0p7-holdtr-short | DUOL | -1 | 2026-12-08 14:05:56 | 14:05 | 14:10 | 12-08 15:53:53 | yes | yes | yes | +0.0e+00 | +3.7e-09 | +0.0e+00 | +0.0e+00 | 20 | 82/4 yes |
| graveyard:46891 | GEN-261022-08-EMAdChglem0p094-Flow3ge1-RVolDayle0p59-AM-SPYgt0p25-holdtr-short | ALB | -1 | 2026-12-09 10:55:26 | 10:55 | 11:00 | 12-09 14:39:33 | yes | yes | yes | +0.0e+00 | -6.0e-09 | +0.0e+00 | +0.0e+00 | 43 | 121/22 yes |
| testingd:5711 | CWT14-failbrk-orl-p10-long-WB5 | EBAY | +1 | 2026-12-14 10:20:45 | 10:20 | 10:25 | 12-14 11:56:44 | yes | yes | yes | +0.0e+00 | -6.3e-09 | +0.0e+00 | +0.0e+00 | 18 | 349/84 yes |
| testingd:5755 | RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 | JNJ | -1 | 2026-12-14 10:45:53 | 10:45 | 10:50 | 12-14 15:55:55 | yes | yes | yes | -1.1e-16 | +6.6e-09 | +0.0e+00 | +0.0e+00 | 61 | 77/16 yes |
| livelab:4791 | SR-R9D-inplay-sectorstrength-1130 | PRM | +1 | 2026-12-14 11:30:40 | 11:30 | 11:35 | 12-14 12:39:22 | yes | yes | yes | +0.0e+00 | -2.3e-08 | +0.0e+00 | +0.0e+00 | 12 | 15/4 yes |
| testingd:5725 | GEN-261019-09-EMAdChgge0p15-Since950ATRge0p6-PM-SPYltm0p5-t05s1-short | BTSG | -1 | 2026-12-14 14:10:45 | 14:10 | 14:15 | 12-14 15:13:40 | yes | yes | yes | +0.0e+00 | -2.3e-08 | +0.0e+00 | +0.0e+00 | 11 | 16/7 yes |
| testinge:5845 | GEN-261205-16-VWAPxDn-Ret15mlem0p19-SMA50dlem1p7-LATE-BRvwlt0p5-t1s1-long | BMNZ | +1 | 2026-12-14 14:45:39 | 14:45 | 14:50 | 12-14 15:27:54 | yes | yes | yes | -3.5e-18 | -7.5e-10 | +0.0e+00 | +0.0e+00 | 7 | 22/2 yes |

- All 20 lots pass every column: **True**. (Signal time = `signals.ts` of the same broker order; the quote fields are read from `signals.info`, never `trades.meta`.)

## 10. Deviations from PREREG (for a dated addendum)

1. **Section 6 of this file crosses the label with LR8 R** (pooled loss share and avg R of never-worked vs other lots). PREREG section 11 says the builder does not; the run brief asked for it as a label description. No feature, setup or score is involved.
2. **Row identity with v0 was checked against the v1 BUILD_CHECKS figures, not row for row**: the v0 / v1 parquet files were not available in this container.
3. **Bars were pulled again (2026-12-30)**, the cache folder being empty; PREREG allows a pull. Split adjustments are therefore as of 2026-12-30 (section 7 lists the repaired lots).
4. Extra audit columns beyond the PREREG list, none an input: `basis_f` (entry / bar mid before repair), `mfe_j_twin` (journal MFE of a twin account's row), `mfe_pct_j`, `mfe_pct_bar` (both forms of the % excursion; `mfe_pct` is the registered one).
5. 'Basis cannot be settled' was given a number before any label existed: entry / (bar mid × `px_factor`) outside 0.8..1.25 (v1's off-basis band).
6. `mfe_bar_wide_r` carries the same floor as `mfe_bar_r` (max(0, gross R)), so it is an upper bracket on every lot. PREREG does not spell this out.

No model was fitted. Nothing here changes an order, filter, gate, exit, size, setup or config.
