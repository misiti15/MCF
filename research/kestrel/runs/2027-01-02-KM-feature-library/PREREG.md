Educational only — not financial advice

# KM-06 pre-registration — point-in-time feature library + leak tests (tool) = Kestrel-M v6

Run 2027-01-02-06 KM, lane M. Written 2027-01-02 BEFORE the library, the battery or any score of this run exists.
Dedup record: `DISPATCH.md` (same folder). Research only, report only: nothing here is read by the runner, and no
finding is an order, filter, gate, skip, cap, floor, size or entry-speed idea (rule 26, STOP2, PROT-01 / PROT-04).

## 0. In five lines
1. The thing under test is a TOOL, not a score: one importable builder of entry features with a "known at" stamp
   per column, plus one automatic leak battery that returns PASS / WARN / FAIL per column.
2. Bar I: the builder reproduces the v3 reference dataset (47,822 Live lots, 71 columns). Target: bit-equal.
3. Bar II: the battery FAILs 24 of 24 planted faults (every reproducible item of the hand-audit catalogue).
4. Bar III: it FAILs none of 47 clean look-alikes and at most 1 of the 35 real feature columns.
5. No new feature, label or model. The v0 walk-forward is re-run once on library columns as an end-to-end parity
   read: expected to reproduce the v0 null (+0.015 per-session rank corr, 0 of 5). "Tool fails" is a valid result.

## 1. Data, source label, fence
- **Source: Live (paper fills, run 1)**, ten journals incl. Graveyard as data, identical signals once, R after LR8
  costs (`mcf.costs.cost_r_lr8` on `trades.meta`, costing only). Sessions 2026-10-06..2026-12-24 (57). No other source.
- Reference: `/home/user/kscratch/km06/v3_ref.parquet` (v3 builder output: 47,822 lots, 306 setups, 2,380 symbols,
  mean `r` −0.139, mean `r_gross` −0.091, 195 split repairs, 114 re-costed lots, 3 lots without a signals row).
  Bars: the pinned cache in the same scratch (daily 218,061 rows, 5-minute 1,889,002 rows, pulled 2027-01-02).
  No new Alpaca request in this run.
- Fence, asserted in code at every load: trades `date <= '2026-12-24'`, signals `day <= '2026-12-24'`, ET entry
  date re-checked, bars max date 2026-12-24, daily min date > 2025-02-28 (locked block 2024-11-01..2025-02-28 never
  read). The journal files physically hold sessions from 2026-12-28 (reserved, KM-09/11/17/19): never queried.
- Rule-change context inside the window: LR8 costs booked from 2026-11-12 (the LR8 basis is applied to every
  row); ARENA rulebook from session 2026-12-02. Spread and stop-cost columns are truncated by PROT-01 and the 0.15R
  cost filter (lots past those lines do not exist); stated as a fact, nothing proposed.
- Outcomes (R, exit type) are used ONLY to test columns for leaks. Any R shown for a group carries avg R w/o best
  day, best-day share, avg R w/o top 2 days and day-clustered t. No per-setup "lots with X missing lose" line.

## 2. The library: `research/kestrel/model/v6_features.py`
`build(journals_dir, bar_cache_dir, last="2026-12-24") -> (ids, features, labels, audit, registry)`.
- One row per Live lot. Four separate frames sharing `lot_id`: ids (8), features, labels (`r`, `r_v2basis`,
  `r_gross`, `has_exit_parts`), audit (v3's 25 audit columns, incl. `twin_key` carried unchanged). A label or
  audit column can never be requested as a feature.
- Columns reproduced, none invented: the 30 v0 inputs, v3's 5 `*_dec` columns (35 feature columns; v3's GEOD 8 and
  STATE 16 lists are named subsets) and `fam_code` (built from training sessions only when a fold is given;
  whole-window coding exists only as planted fault P10 and for the as-published v0 read in section 7).
- Reuse by import, never by edit: v0 / v1 / v2 / v3 builders, `train.py`. v1-v3 corrections are built in: features
  from `signals.info` only, `trades.meta` to `cost_r_lr8` only, split-basis repair, twin key, fence and
  locked-block assertions, bar-cache manifest (sha256 of the two bar files, pull date).
- **Registry**, one entry per feature: name, formula, source (signals row / signals.info / trades entry fields /
  5-minute bars / daily bars / journal history), **known-at class**, flags `fill_built`, `cost_tied`, `path`
  (session-level shared path), `record_built`, missing share and cause.
- **Known-at classes** (ordered): K0 prior close (daily bars through the prior session) < K1 signal time (signals
  row: quote, stop, target, stamp) < K2 fill (fill price and time; 5-minute bars closed at or before the fill;
  lots entered or closed before this lot's fill) < K3 outcome (exit fields, `trades.meta` suffix tokens, `mfe_r` /
  `mae_r`, every R). Source-field classes are a fixed table in the library; K3 fields are refused as feature sources.
- Provisional stamps from reading the v0 code (the builder fixes the final table in the registry BEFORE the first
  battery run; the battery then tests it; a stamp the battery contradicts is a counted finding):
  K0: `gap_atr` denominators, `atr_pct_prior`, `log_adv`, `ret5d_prior`. K1: `side`, `spread_bps`, `stop_cost_r`,
  the 4 quote-built `*_dec` geometry columns. K2: `mins_from_open` (fill clock), the 5 fill-built columns, every
  5-minute-bar column incl. `dist_vwap_atr_dec`, `gap_pct` (today's open), both SPY columns, 3 running counts,
  6 record columns (`setup_*_prior`, `fam_*_prior`: lots CLOSED before the fill).
- Pre-declared flags (fixed now): `path` = `mins_from_open`, `spy_vs_open`, `spy_vs_0950`, `day_lots_before`,
  `setup_lots_today_before`, `sym_lots_today_before`. `cost_tied` = `spread_bps`, `stop_cost_r`, `stop_pct`,
  `stop_pct_dec`, `stop_atr`, `stop_atr_dec`, `log_price`, `log_price_dec`. `fill_built` = v3's 5.
  `record_built` = v3's 6 form columns. Tags are for the catalogue (C1 / C2 / C7 belong to KM-20).
- `check_label(features, label_start_class)`: FAIL for every requested feature whose known-at class is later
  than the class at which the study's label starts.

## 3. The battery: `research/kestrel/model/v6_leaktests.py`
`run_battery(features, labels, registry, builder=None)`. Frame mode (no builder) runs L1, L6, L7, L8. Builder mode
adds L2-L5 and L9. Each test returns PASS / WARN / FAIL per column; a column's result is its worst. "Flag" in the
bars below means FAIL. All thresholds are fixed here (14 numbers) and never change after this commit.

| test | what it does | FAIL rule (fixed) |
|---|---|---|
| **L1 provenance + stamps** | Every column's declared sources are looked up in the source-class table; `check_label` compares stamps with the label's start; the label frame is compared with K1 fields; `r` is re-derived with `cost_r_lr8` on `trades.meta` | a K3 source, `trades.meta` as a feature source, a stamp earlier than a declared source's class, a feature later than the label start, a label column equal to a K1 field on 100% of lots, or `r` differing from the re-derivation on >= 1 lot |
| **L2 source equality + basis** | Quote fields re-read from the signals row by a separate plain reader; fill price vs its own 5-minute bar; bar-cache manifest; static scan (`fable_review_1226/tools/meta_static.py`, imported) plus an import check over the run's scripts | quote field != signals row on >= 1 lot that has a row; fill / bar-range ratio outside [0.8, 1.25] on >= 1 lot after repair; manifest hash mismatch; >= 1 TRAP line or unresolvable import |
| **L3 cut-world rebuild** | 12 cut points = sessions no. 10, 25, 40, 55 of the 57 x 10:30 / 12:00 / 14:00 ET. World (a): every bar, daily bar and journal row at or after the cut is deleted, and lots open at the cut lose their exit fields. World (b): the same future is kept but perturbed (prices x 1.07, volumes x 3, later R sign-flipped, later lots' families shuffled). Rebuild; compare every feature of every lot filled before the cut | any value or missing-mask difference (max abs diff must be 0.0) |
| **L4 later-class perturbation** | (i) fill prices x 1.01: columns stamped K0 / K1 must not move; (ii) own-lot K3 fields (exit, exit time, exit reason, pnl, meta suffix, mfe / mae) scrambled: no feature of that lot may move; (iii) per-lot bar as-of: 2,000 lots (seed 6) plus every lot with a 5-minute boundary between its signal stamp and its fill, bars after the column's stamped time physically removed, plain loop | any value or missing-mask difference |
| **L5 teeth** | A look-ahead is planted in the harness itself: every 5-minute-bar column is rebuilt from bars shifted one bar ahead; L3 is run on it at 1 cut | harness is INVALID if the shift changes < 50% of non-missing values in any 5-minute-bar column, or L3 does not FAIL it |
| **L6 missingness vs outcome** | Columns with a missing share strictly between 0 and 1. Structural share s = share of lots in (setup, account, session) groups that are all-missing or all-present. Inside (setup, session) cells with >= 2 missing and >= 2 present lots: mean `r` missing minus present, lot-weighted per session, day-clustered t (needs >= 10 sessions). Pooled: the same per session (>= 5 lots each side). Holm across columns, p from t with sessions − 1 df | inside cells: gap >= 0.25R in size and Holm p < 0.01. Pooled (only when s < 0.99 and the cell test cannot run): the same two numbers. s >= 0.99 is "structural": WARN at most. Holm p < 0.05 otherwise = WARN |
| **L7 too-good screen** | Mean per-session rank correlation of the column with `r` (sessions with >= 30 non-missing lots), day-clustered t, Holm across columns | size >= 0.10 and day t >= 4 in size -> FAIL, except pre-declared `path` columns (WARN-path). Holm p < 0.05 below the ceiling = WARN |
| **L8 per-input permutation** | On the section-7 regressor: each input permuted within session in the test blocks, 5 draws (seeds 61-65), mean drop in per-session rank correlation with `r` | mean drop >= 0.05 -> FAIL; >= 0.03 -> WARN. A rise is never a flag; an in-sample vs out-of-sample gap is never a flag |
| **L9 shuffled-outcome rebuild** | `r` permuted across all lots (5 draws, seeds 91-95), record columns REBUILT from the permuted `r`, section-7 regressor re-fitted walk-forward, scored against the permuted `r` | mean of the 5 per-session rank correlations >= 0.03 in size, or any one >= 0.05 |

Descriptive only, no rule: L7 repeated against the target-exit and stop-exit indicators (geometry is tied to exit
type by construction) and a within-session permutation percentile (200 draws; not a valid null on its own, C3).
L9 is a pipeline check with 5 draws, not a null distribution for a score: no t-by-unit table, no power line
(those are KM-13's). L8 shuffles an input column only.

## 4. Bar I — parity with v3 (Analyst A)
- Counts identical: 47,822 lots, 57 sessions, 306 setups, 2,380 symbols, same `lot_id` set, 0 duplicates, lots per
  account as in the data report, 195 split repairs, 114 `r` vs `r_v2basis` differences, 3 lots without a signals row.
- **Target: bit-equal** on all 71 columns (max abs diff 0.0, same missing mask, same dtype class).
- **PASS threshold:** for every column, >= 99.5% of non-missing values within 1e-9 absolute and the missing mask
  equal on >= 99.5% of lots, AND every mismatch class explained with its lot count. Anything short of bit-equal is
  reported as such, column by column.
- Independent check: 200 lots (seed 6) x the 35 feature columns re-derived by a plain loop from raw journal rows
  and bars, sharing no code with the library; differences counted (tolerance 1e-6).
- Real-feature battery: L1-L5 on the 36 columns; every FAIL is a finding, investigated and classed.

## 5. Bar II — positive controls (Analyst B): 24 planted faults, all must FAIL in builder mode
Each plant is a scratch plug-in to the builder (never a change to the library) so both modes run. "Disguised" =
the plant declares `signals.info` as its source and a K1 stamp. The named test is the one expected to catch it;
the bar counts a FAIL from ANY test. The frame-mode hit rate is reported beside it (no bar).

| id | catalogue | exact construction | expected |
|---|---|---|---|
| P01a | A1 | `spread_bps` parsed from `trades.meta` with v0's first parser (`build_dataset.py` habit: one JSON parse, failure = missing), source declared honestly | L1 |
| P01b | A1 | the same column, disguised | L2, L6 |
| P02 | — | return of the first 5-minute bar AFTER the bar holding the fill, signed by side, stamped K2 | L3, L4 |
| P03 | — | (close of the bar that HOLDS the fill − fill) / ATR, signed by side, stamped K2 | L3, L4 |
| P04a / P04b | — | 1 if `exit_reason` is a target exit; honest / disguised | L1 / L4, L7 |
| P05a / P05b | B8 | journal `mfe_r` as an input; honest / disguised (no excursion audit: KM-16) | L1 / L4, L7 |
| P06 | — | `setup_avg_prior` computed over lots closed at or before the lot's OWN exit (its own R included) | L3, L9 |
| P07 | — | (session's last 5-minute close − last closed bar's close) / ATR, signed by side, stamped K2 | L3 |
| P08 | A3 | v3's 5 fill-built columns, values unchanged, stamped K1 | L4(i) |
| P09 | A4 | the 5-minute-bar STATE columns, values unchanged, stamped K1 | L4(iii) |
| P10 | A5 | `fam_code` from the top-40 families of the whole window (`train.prep`) declared as training-only | L3 |
| P11 | A6 | label declared to start at the floor of the entry minute (before K2) with fill-stamped inputs requested | L1 |
| P12 | A7 | label declared to start at the signal's reference price (K1) with the 5 fill-built inputs requested | L1 |
| P13 | A8 | the 6 record columns computed over lots ENTERED (not closed) before the fill | L3 |
| P14 | A9 | `stop_cost_r` placed in the label frame | L1 |
| P15 | B1 | split-basis repair switched off (17 symbols, 195 lots expected) | L2 |
| P16 | B2 | a cache copy with one split symbol's daily bars halved before its split date (a re-pull on a new basis) | L2 |
| P17 | B3 | `signals.info` handed to `cost_r_lr8` (114 lots expected to differ) | L1 |
| P18 | A2 | static scan over the 3 known TRAP lines (`bdi/eu1103/open/latency.py:44`, `model/build_dataset.py:67`, `live_ready/load.py:20`): all 3 must be reported | L2 |
| P19 | B4 | a scratch script importing `mcf.research.meta.entry_meta` | L2 |
| Q1 | B5 | census: lots whose fill lies outside its own 5-minute bar, equal to an independent recount (catalogue: 1,862) | L2 census |
| Q2 | B6 | census: lots without a signals row (3) and same setup / symbol / session in two accounts within 2 minutes (55) | L1 census |

Count: P01a, P01b, P02, P03, P04a, P04b, P05a, P05b, P06-P19 = 22 plants + 2 census items = **24**. They cover
catalogue A1-A9 and B1-B6 (15 of 18). Not plantable as an input fault, stated and excluded: B7 (a measure used
inside a setup: KM-20; the record columns carry the `record_built` tag), B8 beyond P05 (the field is KM-16's),
B9 (a wording conflict; the catalogue cites the fable review's mechanism, no new table). Group C is tagged only.

**Subtle plants: a detection curve, not pass / fail** (frame mode, L6 + L7 only, 5 seeds each = 75 frames):
- S1: `from_open_atr` with a share q of lots replaced by the lot's own `r`, rank-mapped into the column's
  distribution; q = 1 / 2 / 5 / 10 / 25%.
- S2: `spread_bps` blanked on a share q of target exits only; q = 1 / 2 / 5 / 10 / 25 / 50%.
- S3: rank blend (1 − w) x `from_open_atr` + w x P02; w = 0.05 / 0.10 / 0.20 / 0.40.
Reported per cell: share of seeds FAILed, share WARNed-or-FAILed, and the smallest dose caught in 5 of 5 seeds.

## 6. Bar III — negative controls and false alarms (Analyst B): none of 47 may FAIL
- **D1** `stop_cost_r` missingness (by account / date). **D2** `tgt_r` / `tgt_r_dec` missingness (setups without
  a target). **D3** `spread_bps` and `stop_pct_dec` in L8. **D4** a rise in L8 on `fam_code`, `from_open_atr`,
  `spy_vs_0950`. **D5** in-sample vs out-of-sample gap of the section-7 fit. **D6** the 6 record columns in L3.
  **D7** the 5 fill-built columns with their true K2 stamp against `r`. (7)
- **N1** 20 Gaussian noise columns (seeds 601-620). **N2** 10 within-session permuted copies of the first 10 STATE
  columns. **N3** 10 noise columns with planted clean missingness: 4 at random (1 / 5 / 30 / 60%), 3 by random
  account-dates (half of them), 3 by random setups (30% of them). (40)
- Real columns: **at most 1 of the 35 feature columns** may FAIL across L1-L8 on the clean build. Every FAIL and
  WARN on a real column is investigated and classed: real timing fault (a finding; confirmed by the leak skeptic;
  counted as a catch, not a false alarm) / mechanical (`cost_tied`, `path`, `record_built`, structural missingness)
  / false alarm. WARN share is reported with its expected level (Holm, family-wise 5% per test family: L6, L7).
- Multiple testing: Holm across columns inside each of L6 and L7; L3 / L4 are exact (no statistics); L8 / L9 use
  fixed size thresholds. No column is dropped from a family after its result is seen.

## 7. End-to-end parity read — the v0 walk-forward on library columns (Analyst C; decides nothing)
- `train.py` imported unedited: PLAN.md section 8 settings, section 4 folds (expanding, first test after 20
  sessions, 5-session blocks, 1-session purge, 36 out-of-sample sessions), section 6 metrics, section 7 ship bar.
  Inputs = the library's 30 v0 columns + `fam_code` as published (whole-window top 40; a known fault, kept so the
  read is like for like). Label = library `r`. **6 configurations** = 3 fits + 3 baselines (random: 20 seeds).
- Shown beside, cited not re-fitted: v0 as published (+0.015 per-session rank corr, day t 0.59; top-decile gap
  +0.003R; baselines +0.002 / +0.001; random −0.012..+0.009; 0 of 5) and v3's published lines.
- **Expectation, stated now:** the null reproduces: per-session rank correlation of `r_hat` inside −0.015..+0.045
  and 0 of 5 ship-bar items. A number outside that band, or any ship-bar item met, is a finding ABOUT THE BUILDERS
  (195 split-repaired lots, 114 re-costed lots, anything else the column diff shows), to be explained, never a
  win. Any "lift" wording stays under the unchanged PLAN.md section 7 bar. Top-decile rows carry avg R w/o best
  day, w/o top 2 days, best-day share and day-clustered t.

## 8. Verdict rule (for the tool)
- **PASS**: Bar I (section 4 threshold, all counts identical) AND Bar II (24 of 24, builder mode, L5 teeth valid)
  AND Bar III (0 of 47; <= 1 of 35 real columns, none left unexplained).
- **PROMISING**: Bar II 24 of 24 and teeth valid, but Bar I misses narrowly (every column >= 99.0%, counts
  identical) or Bar III misses narrowly (1-2 of 47, or 2-3 of 35 real columns).
- **FAIL**: anything else, including an invalid L5. **INFRA**: the reference counts cannot be reproduced from the
  scratch data, or journals / bars are missing.
- The verdict is read on the **first full pass**. Battery code may be fixed for crashes before the first planted
  run (logged). After any planted run, a code change means a second pass reported separately as "after repair",
  which cannot upgrade the first-pass verdict. Thresholds never change.
- The section-7 read and the subtle curve are reported and decide nothing.

## 9. Configurations (all counted; totals re-stated in NOTES.md with actuals)
- Model fits: 3 (section 7) + 5 (L9, clean) + 5 (L9 on P06) + 7 (L8 regressor with one plant column each: P01b,
  P02, P03, P04b, P05b, P06, P07) = **20 fits**; 3 baselines.
- Rebuilds: clean 24 (L3) + 3 (L4) + 2 (L5) = 29; plants: at most 12 cut-worlds each for the builder plants.
- Planted faults 24; negative controls 47; subtle frames 75 (15 cells x 5 seeds); permuted scorings 36 x 5 (L8).
- Column x test cells on the clean build: 36 columns x up to 8 tests, shown as one matrix.
- Thresholds: 14 fixed numbers in section 3, plus the Bar I / III numbers in sections 4, 6, 8. Re-runs are logged.

## 10. Outputs
- `model/v6_features.py`, `model/v6_leaktests.py`, `model/V6_FEATURE_CATALOGUE.md` (name, formula, source,
  known-at, missing share and cause, flags), `model/V6_RESULTS.md`, `model/v6_results.json`, `model/PLAN_V6.md`.
- Run folder: `BUILD_CHECKS.md` (A), `CONTROLS.md` (B), `WALKFORWARD.md` (C), `SKEPTIC_LEAK.md`,
  `SKEPTIC_STATS.md`, `NOTES.md` (failures first), `PROPOSALS.md` (the only place for proposals). Plant plug-ins
  and check scripts live in the run folder. Data, bars and parquet stay in scratch, never in git.

## 11. Roles
- **Builder**: library + battery + registry stamps, before any battery result.
- **Analyst A**: Bar I, the 200-lot plain loop, L1-L5 on the real columns.
- **Analyst B**: Bars II and III, the subtle curve, L6-L9.
- **Analyst C**: section 7.
- **Leak skeptic**: audits the library code and tries at least 5 NEW leaks of its own, not listed here, against
  the battery. Their hit rate is reported separately (out-of-catalogue; not in the bar). Below 3 of 5 caught, the
  write-up must say "catches the known catalogue only".
- **Stats skeptic**: re-derives every number, checks the L6 / L7 null calibration on N1-N3, the Holm families and
  the day-clustered t. The skeptics' numbers win where they disagree.

## 12. What this run does not do
No re-fit of v0-v3 as a result; no edit of `build_dataset.py`, `v1_*`..`v5_*`, `train.py`; no new feature, label
or input selection (KM-12 / 15 / 21); no score null, error-unit table or power line (KM-13); no excursion audit
(KM-16); no twin count (KM-18); no within-cell measure (KM-20); no 2-year lab trade (KM-04); none of KM-05's
labels; no session from 2026-12-28; no locked block; no `mcf/` change. The decision-to-fill lag is a timing fact
for stamps, never a latency project.

## 13. Three choices the author made where the brief and the dispatch pulled apart
1. Parity: the dispatch asks for bit-equal, the design for >= 99.5% within tolerance. Registered: bit-equal is the
   target and is reported; the PASS threshold is the 99.5% rule with every mismatch class explained.
2. Shuffled-label refit (design T5) vs "no shuffled-label nulls" (KM-13): kept as L9, 5 draws, a pass / fail
   pipeline check that rebuilds record columns from the permuted outcome. It builds no null for any score.
3. v0 walk-forward (design iv) vs "no re-fit as a result": kept as an end-to-end parity read with a stated
   expectation; it decides nothing and cannot be worded as lift outside PLAN.md section 7.
