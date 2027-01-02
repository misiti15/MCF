Educational only — not financial advice

# KM-06 BUILD — the v6 feature library and leak battery (builder's note)

Run 2027-01-02-06 KM, lane M, Kestrel-M v6. Research only, report only. This note covers PREREG sections 2 and 3
(the library and the battery). It contains **no result**: no model was fitted on real lots for a number, no
feature was crossed with an outcome, and the battery was run on real data only as a 500-lot smoke sample whose
numbers were thrown away. Bars I-III and the section-7 read belong to the analysts.
Source of every figure here: Live (paper fills, run 1), ten journals incl. Graveyard as data, identical signals
once, R after LR8 costs, sessions 2026-10-06..2026-12-24. Rule-change context inside the window: LR8 costs booked
from 2026-11-12 (the LR8 basis is applied to every row), ARENA rulebook from session 2026-12-02.
Nothing here is, or may be worded as, a live filter, gate, skip, cap or size (rule 26).

## 1. Numbers first
- **Rows: 47,822 lots**, 57 sessions, 306 setups, 2,380 symbols, 0 duplicate `lot_id`, 0 lots dropped, 0 open lots
  in the fence. Lots per account equal to the data report (graveyard 15,991 .. livelab 1,594). 195 split-repaired
  lots in 17 symbols, 114 lots where `r` differs from `r_v2basis`, 397 multi-part exits, 3 lots without a signals row.
- **Build check against `v3_ref.parquet` (71 columns, same lot order):**
  - parity mode (`strict=False`): **71 of 71 columns bit-equal** (values, missing mask, dtype);
  - default mode (strict point-in-time): 67 of 71 bit-equal; `stop_pct_dec`, `stop_atr_dec`, `tgt_r_dec`,
    `log_price_dec` differ on **3 lots each** (the 3 lots without a signals row; deviation 2 below). 3 of 47,822 =
    0.006%, inside the registered 99.5% rule, and the mismatch class is one, explained.
  This is the builder's own check; Analyst A owns Bar I.
- **Files written (scratch, never in git):** `/home/user/kscratch/km06/v6_features.parquet` (47,822 x 43 = 8 ids +
  35 features + `fam_code`, `side` once), `v6_labels.parquet` (47,822 x 8), `v6_audit.parquet` (47,822 x 26),
  `v6_registry.json`. Bar-cache manifest matches the pinned hashes. Scratch use 400 MB of the 5 GB budget.
- **Self-tests:** `v6_features.py selftest` 47 of 47 checks (synthetic bars); `v6_leaktests.py selftest` 5 of 5
  (synthetic frames). Smoke run of L1-L9 on a 500-lot sample: every test executes, output serialises to JSON.
- **Code:** `research/kestrel/model/v6_features.py`, `research/kestrel/model/v6_leaktests.py`. v0-v5 files, `train.py`
  and `mcf/` untouched. No Alpaca request, no key read, no order.

## 2. Design
**Library (`v6_features.py`).** `build(journals_dir, bar_cache_dir, last="2026-12-24")` returns
`(ids, features, labels, audit, registry)`: four frames that share `lot_id` and the same row order, plus the
registry. Two steps sit behind it so the battery can rebuild in altered worlds:
- `load_raw(...)` reads the ten journals (read-only SQL with the date fence) and the bar cache into frames: trades,
  signals, daily bars, 5-minute bars, the session list, the split-basis table and the bar manifest.
- `build_from_raw(raw, ...)` turns those frames into the four outputs. The formulas are the v0 / v1 / v2 / v3
  functions, imported and never edited (`meta_feats`, `journal_feats`, `setup_form`, `daily_feats`,
  `intraday_feats`, `price_basis`, `basis_audit`, `decision_geometry`, `twin_columns`).
- Guards: `select(built, names)` raises on a label or audit column; `check_label(names, registry, start_class)`
  FAILs every input stamped later than the class at which a study's label starts; `check_sources(registry)` checks
  each declared source against the fixed source table; a source of class K3 is refused.
- Plug-ins (`plugins=[fn]`, `fn(ctx)`): how a planted fault is added without editing the library.
  `ctx.add_feature(name, values, sources, known_at, ..., force=True)`, `ctx.restamp(name, known_at, sources)`,
  `ctx.add_label(name, values)`; `ctx.W` is the working frame with every raw field. Join bars by the `symbol`,
  `date` key columns of `ctx.W`. Other planted faults are options: `basis_repair=False` (P15),
  `cost_meta="sig_info"` (P17), `fam_train_dates="whole"` (train.prep's coding), a cache copy passed to `load_raw` (P16).
- The fence is asserted at every load and every rebuild (trades and signals <= 2026-12-24 on the SQL date and on
  the ET entry date, bars max date 2026-12-24, no bar date inside or before the locked block).

**Known-at classes** (ordered): K0 prior close < K1 signal time < K2 fill < K3 outcome.
**As-of rules** (what the self-test proves on synthetic bars, one lot at a time):
- K0 columns read daily bars of earlier sessions only.
- K1 columns may add today's open and the signals row.
- K2 columns may add the fill, 5-minute bars that CLOSED at or before the fill (bar start + 5 minutes <= fill
  time), lots entered before the fill and lots closed before the fill.
- A bar stamped at or after the as-of time is never read, and neither is the bar that holds the fill. Rewriting or
  deleting those bars moves no feature; rewriting the last bar a feature may read moves it (8 of 9 5-minute
  columns on each synthetic lot), so the check has teeth.

**Source classes (fixed table in the library):**

| source | class |
|---|---|
| setup name; daily bars of earlier sessions; lots of whole earlier (training) sessions; split-basis table of the cache | K0 |
| today's open; signals row (stamp, side, ref price, stop, target); `signals.info`; 5-minute bars closed by the signal | K1 |
| trade entry fields (fill, fill time, stop, target); 5-minute bars closed by the fill; lots entered / closed before the fill | K2 |
| trade exit fields; `trades.meta`; journal `mfe_r` / `mae_r`; any R | K3, refused |

**Battery (`v6_leaktests.py`).** `run_battery(features, labels, registry, builder=None, ...)`. Frame mode runs L1,
L6, L7, L8. Builder mode (`builder=fn, raw=v6.load_raw(...)`) adds L2-L5 and L9. Each test is also a function
(`l1_provenance` .. `l9_shuffled_outcome`). Output: per column a status per test and `worst`; checks that belong to
the build and not to one column (cost basis of R, price basis, manifest, static scan, label frame, teeth,
shuffled-outcome pipeline) under `build`; census counts Q1 / Q2 under `census`; `summary.fail_any` is true when any
column or any build check FAILs. The 14 registered thresholds are the `THRESH` table, copied from PREREG section 3.

| test | what the code does |
|---|---|
| L1 | registry sources vs the source table; `check_label`; label columns vs K0 / K1 columns (equal on 100% of lots = FAIL); builder mode re-derives `r` through `v3.load_trades` (a path the library does not use) and counts Q2 |
| L2 | quote fields re-read by a plain sqlite + JSON reader; fill vs its own 5-minute bar after the repair (band 0.8..1.25) and census Q1; bar-cache hashes vs the pinned manifest; `meta_static.py` run as it is + an import check |
| L3 | 12 cuts (sessions 10 / 25 / 40 / 55 x 10:30 / 12:00 / 14:00), world (a) future deleted and world (b) future rewritten, full rebuild, exact comparison of every feature of every lot filled before the cut |
| L4 | (i) all fills x 1.01, K0 / K1 columns must not move; (ii) own K3 fields of 2,000 lots (seed 6) scrambled, their features must not move; (iii) 2,000 lots (seed 6) + every lot with a 5-minute boundary between signal and fill: bars after the column's stamped time removed, rebuilt lot by lot |
| L5 | every 5-minute bar stamped one bar earlier; share of values changed per 5-minute column; L3 at session 25, 12:00 must FAIL it |
| L6 | missing mask vs `r`: structural share, inside (setup, session) cells, pooled per session, Holm across columns |
| L7 | mean per-session rank correlation with `r`, day-clustered t, Holm; path columns WARN-path; descriptive lines vs target / stop exits and a 200-draw within-session permutation percentile |
| L8 | section-7 regressor (`train.py` settings and folds), each input permuted within session in the test blocks, 5 draws (seeds 61-65) |
| L9 | `r` permuted across lots (seeds 91-95), record columns rebuilt by the builder from the permuted `r`, regressor re-fitted, scored against the permuted `r` |

## 3. Registry (final stamps, fixed before any battery run)
Missing share is on the 47,822 lots. "daily<D" = daily bars of earlier sessions; "5-min closed" = 5-minute bars
closed at or before the fill.

| feature | formula | source | known at | flags | missing |
|---|---|---|---|---|---|
| `side` | trade side (+1 / -1) = the signal's side | signals row | K1 | - | 0.0% |
| `mins_from_open` | minutes from 09:30 ET to the fill minute | trade entry | K2 | path | 0.0% |
| `stop_pct` | \|fill - stop\| / fill x 100 | trade entry | K2 | fill_built, cost_tied | 0.0% |
| `stop_atr` | stop_pct / atr_pct_prior | trade entry; daily<D | K2 | fill_built, cost_tied | 0.0% |
| `tgt_r` | \|target - fill\| / \|fill - stop\| | trade entry | K2 | fill_built | 23.2% |
| `log_price` | ln(max(fill, 0.5)) | trade entry | K2 | fill_built, cost_tied | 0.0% |
| `spread_bps` | `signals.info` spread_bps | signals.info | K1 | cost_tied | 0.0% |
| `stop_cost_r` | `signals.info` stop_cost_r | signals.info | K1 | cost_tied | 61.6% |
| `day_lots_before` | lots entered this session before this fill | lots entered before | K2 | path | 0.0% |
| `setup_lots_today_before` | the same, this setup | lots entered before | K2 | path | 0.0% |
| `sym_lots_today_before` | the same, this symbol | lots entered before | K2 | path | 0.0% |
| `setup_n_prior` | setup's lots closed before this fill | lots closed before | K2 | record_built | 0.0% |
| `setup_avg_prior` | mean R of those lots | lots closed before | K2 | record_built | 3.1% |
| `setup_last10_prior` | mean R of the last 10 of them | lots closed before | K2 | record_built | 3.1% |
| `setup_shrunk_prior` | n/(n+150) x avg + 150/(n+150) x (-0.10) | lots closed before | K2 | record_built | 0.0% |
| `fam_n_prior` | family's lots closed before this fill | lots closed before | K2 | record_built | 0.0% |
| `fam_avg_prior` | mean R of those lots | lots closed before | K2 | record_built | 0.5% |
| `gap_pct` | (today's open / prior close - 1) x 100 | today's open; daily<D | **K1** | - | 0.0% |
| `gap_atr` | gap_pct / atr_pct_prior | today's open; daily<D | **K1** | - | 0.0% |
| `atr_pct_prior` | 14-day ATR / prior close x 100 | daily<D | K0 | - | 0.0% |
| `log_adv` | log10 of the 20-day mean dollar volume | daily<D | K0 | - | 0.0% |
| `ret5d_prior` | 5-session return to the prior close | daily<D | K0 | - | 0.0% |
| `dist_vwap_atr` | side x (fill / basis ratio - VWAP so far) / ATR$ | trade entry; 5-min closed; daily<D; basis table | K2 | fill_built | 0.0% |
| `from_open_atr` | side x (last closed close - first open) / ATR$ | 5-min closed; daily<D; signals row | K2 | - | 0.0% |
| `range_pos` | position of the last closed close in the range so far | 5-min closed | K2 | - | 0.0% |
| `range_so_far_atr` | range so far / ATR$ | 5-min closed; daily<D | K2 | - | 0.0% |
| `or_pos` | position vs the 09:30-09:45 range | 5-min closed | K2 | - | 0.0% |
| `rvol_so_far` | volume so far / 20-day mean daily volume | 5-min closed; daily<D | K2 | - | 0.0% |
| `spy_vs_open` | side x SPY move from its open, % | 5-min closed; signals row | K2 | path | 0.0% |
| `spy_vs_0950` | side x SPY move from its 09:50 close, % | 5-min closed; signals row; trade entry | K2 | path | 0.0% |
| `stop_pct_dec` | \|ref - signal stop\| / ref x 100 | signals row | K1 | cost_tied | 0.0% |
| `stop_atr_dec` | stop_pct_dec / atr_pct_prior | signals row; daily<D | K1 | cost_tied | 0.0% |
| `tgt_r_dec` | \|signal target - ref\| / \|ref - signal stop\| | signals row | K1 | - | 23.2% |
| `log_price_dec` | ln(max(ref, 0.5)) | signals row | K1 | cost_tied | 0.0% |
| `dist_vwap_atr_dec` | dist_vwap_atr moved from the fill to the ref price | signals row; trade entry; 5-min closed; daily<D; basis table | K2 | - | 0.0% |
| `fam_code` | index among the top-40 families of the training sessions | setup name; training sessions | K0 (train_end) | - | 0.0% |

Missing shares shown as 0.0% are below 0.05%, not always zero; the exact share and the cause of each are in
`v6_registry.json` (`missing_share`, `missing_cause`). Counts: K0 3 + `fam_code`, K1 9, K2 23.
Stamp changes from the provisional PREREG table: `gap_pct` and `gap_atr` K2 -> K1 (deviation 7).

## 4. Deviations from v0-v3, with reasons
1. **Loader.** Journal rows are read into frames; the `exit_time IS NOT NULL` filter moved from SQL into the
   builder. Reason: after a cut deletes the future, lots still open must keep their features (`include_open=True`).
   Effect on the reference data: none (0 open lots, 0 lots with a non-finite R).
2. **Signal-time geometry from the signals row only.** `stop_pct_dec`, `stop_atr_dec`, `tgt_r_dec`,
   `log_price_dec` use the signals row's ref price, stop and target, and are missing when a lot has no signals row.
   v3 fell back to the fill there: a fill-time value under a signal-time name, which a x 1.01 fill test would move.
   Effect: 3 lots x 4 columns. The signals stop equals the trade's stop on all 47,819 lots that have a row.
   `strict=False` gives v3's values back (bit-equal on all 71 columns). `dist_vwap_atr_dec` keeps v3's fallback
   because it is stamped K2 anyway.
3. **Split-basis table is cache metadata.** v1's `price_basis` runs once at load on the full fenced data; the
   resulting table (17 symbols: ratio and last off-basis date) travels with the cache into every cut, perturbed or
   per-lot world. Reason: the ratio describes the pull date of the bars, and v1's function reads the bar that holds
   the fill (not closed at the fill) and lots of later days. The repaired values equal v3's on every lot. A reader
   who prefers the table to be rebuilt inside each world should know it is not; the leak skeptic may want to probe it.
4. **`fam_code` from training sessions only.** `train.prep` codes it on the whole window (catalogue A5). The
   files use sessions 1..20 (the first training window of PLAN.md section 4); `v6.fam_code(family, date,
   train_dates)` gives any other fold; `fam_train_dates="whole"` reproduces `train.prep`. L3 compares it only on
   lots dated after its `train_end`.
5. **Four frames and a registry** instead of one 71-column table. `side` is both an id and a feature (as in v3).
6. **No lot is dropped for an off-basis fill.** v2 / v3 dropped a lot whose fill sits off its own 5-minute bar after
   the repair. That bar is not closed at the fill, so which rows exist would depend on a later price. The library
   keeps the lot and counts it (`build.basis_unsettled`); L2 fails the build on any. Effect on the reference: none (0).
7. **`gap_pct`, `gap_atr` stamped K1, not K2.** Their only same-day input is today's open print (09:30); no
   signal is stamped before 09:50. The PREREG leaves the final table to the builder.
8. **Sorts are stable (mergesort)** where v0-v3 used the default. Same result: no two lots share a fill stamp.
9. **R is memoised per row** on its own costing fields, so a rebuild only re-costs rows that changed.
   `cost_r_lr8` is row-wise; the values are bit-equal to v3's.

## 5. Where the battery differs from a literal reading of PREREG section 3 (for the analysts and skeptics)
- **Names.** The dispatch brief says "T1..T6"; the PREREG registers L1..L9. L1..L9 are built.
- **L3 world (a).** Bars "not closed at the cut" are deleted (the same set as "stamped at or after" at these
  5-minute cuts). The cut date's own daily bar keeps its open only. World (b) also multiplies the later lots' and
  later signals' own prices by 1.07, so a later lot stays on its bar's basis.
- **L4 (ii).** The PREREG gives no lot count; 2,000 lots (seed 6) are scrambled in one rebuild. Record columns are
  compared only on scrambled lots with no other scrambled lot of the same family closed before their fill
  (otherwise a legitimate change would be flagged).
- **L4 (iii).** The loop calls the builder once per lot and class on a private world (that lot, its signal, bars
  cut at the stamped time). It is not an independent re-implementation of the formulas; Analyst A's 200-lot plain
  loop is. The K0 world keeps the session's daily row as an empty date stamp, because the v0 code stores prior-day
  figures on that row. `l4_workers=4` runs the same loop in forked processes.
- **L5 may come out INVALID by construction.** On the 500-lot smoke sample the one-bar shift changed
  `range_so_far_atr` on about 17% of lots (a range only changes when the extra bar makes a new high or low); the
  other eight 5-minute columns changed on 98-100%. The registered rule is "INVALID if the shift changes < 50% of
  non-missing values in ANY 5-minute-bar column". The threshold was not touched. The per-column shares are in the
  output so the analysts can report it as it falls.
- **L2 scan scope.** Default roots are the run folder; default scripts are the two v6 files plus the run folder's
  `.py` files. `model/build_dataset.py:67` (a known TRAP line, A2) is imported by the library and fed
  `signals.info`; it is outside the default roots. Pass `scan_roots=` for P18.
- **L2 manifest** compares the files on disk and the frames in memory with hashes pinned in the library
  (`PINNED_BARS`). A sampled or copied cache therefore fails it (the smoke sample did, as it should).
- **L6 family.** One p per column (the cell test when it can run, else the pooled test), Holm across those.
- **L8 inputs.** Default = 30 v0 columns + `fam_code` (as published) + any plug-in column. The five `*_dec`
  columns are "NA" unless `l8_inputs=` names them (needed for D3).
- **L1 in frame mode** cannot re-derive `r` (no journals): reported "NA".
- **Labels file** carries `exit_reason`, `exit_time`, `hold_min` beside the four registered labels (the brief asks
  for the exit type; L7's descriptive lines use it). `build()` itself returns the four registered label columns.

## 6. How to run (from `/home/user/MCF/.kwt`)
```
python research/kestrel/model/v6_features.py selftest
python research/kestrel/model/v6_features.py build /home/user/kscratch/km06/journals /home/user/kscratch/km06/bars /home/user/kscratch/km06
python research/kestrel/model/v6_leaktests.py selftest
python research/kestrel/model/v6_leaktests.py /home/user/kscratch/km06/v6_features.parquet /home/user/kscratch/km06/v6_labels.parquet <out.json>
python research/kestrel/model/v6_leaktests.py <f> <l> <out.json> --builder /home/user/kscratch/km06/journals /home/user/kscratch/km06/bars
```
```python
import sys, functools; sys.path.insert(0, "research/kestrel/model")
import v6_features as v6, v6_leaktests as lt
raw = v6.load_raw("/home/user/kscratch/km06/journals", "/home/user/kscratch/km06/bars")     # ~30 s first time
ids, features, labels, audit, registry = v6.build_from_raw(raw)                             # ~20 s
parity = v6.build_from_raw(raw, strict=False)                                               # v3 bit-parity mode
res = lt.run_battery(builder=v6.build_from_raw, raw=raw, l4_workers=4)                      # L1..L9
def plant(ctx):                                                                             # a scratch plug-in
    ctx.add_feature("p04a", ctx.W["exit_reason"].fillna("").str.contains("target").astype(float),
                    ["trades:exit_fields"], "K2", force=True)
res = lt.run_battery(builder=functools.partial(v6.build_from_raw, plugins=[plant]), raw=raw, tests=["L1", "L4"])
```
Rough times on this machine (4 cores): load 30 s, one build 20 s, L3 24 rebuilds about 8-10 minutes, L4 (iii)
2,206 lots about 12 minutes on one core or 4 with `l4_workers=4`, L8 and L9 a few minutes each (not timed on the
full data). Smoke and parity scripts (scratch, not in git): `/home/user/kscratch/km06/v6/{parity_quick,smoke,smoke_plugin}.py`.

## 7. Configurations and runs so far (all counted)
- Real-data full builds: the parity script ran twice (each: parity mode, strict mode, one rebuild); 0 planted faults, 0 negative controls.
- Battery on real data: 0 full runs. Smoke runs on a 500-lot sample: 6 (tests in groups, one with a 3-item API
  plug-in), numbers discarded; they include 1 + 5 regressor walk-forwards that return no score on 500 lots.
- Synthetic self-tests: 1 regressor walk-forward on noise frames.
- Battery code fixes before any planted run (allowed by PREREG section 8, logged here): the K0 per-lot world first
  removed the session's daily row, which blanked the three K0 columns on every lot; it now keeps the row as an
  empty date stamp. The library stopped dropping off-basis lots (deviation 6) after the self-test showed a rewritten
  unclosed bar could remove a row.
