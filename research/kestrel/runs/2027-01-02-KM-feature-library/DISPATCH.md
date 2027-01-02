Educational only — not financial advice

# KM-06 dispatch (dedup record) — "Point-in-time feature library + leak tests (tool)" = Kestrel-M v6

Run 2027-01-02-06 KM. Research only, report only. Written before any pre-registration, build or number of this run.
Searched: `research/kestrel/REGISTRY.md` (all lanes; open tool rows KM-13 / KM-16 / KM-18 / KM-20; running KM-04 /
KM-05 PREREGs and plan pointers), `KNOWLEDGE.md`, `research/explorer/TOPICS.md` and `INDICATORS.md`,
`research/backlog.jsonl` titles (3 hits on the key words, all setup ideas), the `research/` folder names and the
NOTES / REPORT / RESULTS headlines matching `feature library|feature builder|leak test|look-ahead audit|permutation
audit|point-in-time|missingness` (323 files match the loose words, 45 the tool words; every tool-like one is a row
below), `docs/RESEARCH_RULES.md` rule 26, the shared harnesses (`research/swarm_1207/harness/STANDARD.md`,
`research/hunch/v2_1209/VERIFY.md`, `research/accel_1222/r2/predledger`), `research/kestrel/fable_review_1226/`
and `mcf/research/` (read-only).

## Verdict
- **Not a duplicate: about 35-40% of KM-06 is already done, under half.** dup = false.
- **Not guardrailed.** It is a research tool (inputs and their timing); it fits no score, names no setup and
  proposes no rule. It turns into rule-26 territory only if a feature or a leak finding is worded as a skip, gate,
  floor, cap, size or entry-speed idea (see "Guardrails"). Report only.
- Already done, by hand and per run: the feature formulas (v0-v3 builders), the `signals.info` source for quote
  fields, a permutation audit and a missingness table in each of v0-v3, a "delete every later bar and rebuild"
  test (KM-03 only), plain-loop re-derivations on 20 / 200 / 3,000 lots, a price-basis repair, and a static scan
  of the repo for the `trades.meta` parse trap (fable review).
- Not done anywhere: (1) ONE importable builder that every study calls instead of copying v0-v3; (2) a leak
  battery that runs by itself on any feature table and returns pass / fail per column; (3) proof that the battery
  works: planted leaks it must catch and known-clean columns it must not flag; (4) a stated "known at" time per
  feature (decision / fill / prior close) checked against the start of whatever label the study uses; (5) a
  feature catalogue with missingness cause (structural vs outcome-linked) for every column.

## Overlap table
All numbers Live (paper fills, run 1), LR8 basis, sessions 2026-10-06..2026-12-24, unless the row names another
source. Rule-change context: LR8 booked from 2026-11-12; ARENA from session 2026-12-02.

| neighbour | what it already answered | KM-06 must NOT redo |
|---|---|---|
| **v0** `model/PLAN.md` Addendum A, `V0_RESULTS.md` "Void first run", `build_dataset.py` | 30 features and their formulas; the first leak (void run: per-session rank corr +0.61, t 22.7; `spread_bps` missing +0.58R vs present −0.48R); permutation audit after the fix: no feature moves the score by more than 0.03 | Re-fit or re-score v0 as a result. Edit `build_dataset.py`. The 30 formulas are the parity target, not a new design |
| **KM-01 / v1** `runs/2026-12-28-KM-move-target/{BUILD_CHECKS,SKEPTIC_LEAK}.md` | Last feature bar ends at or before the fill on 47,822 of 47,822 lots; `from_open_atr` = last CLOSED bar on 100.0%; 20-lot plain-loop re-derivation (max diff 5.5e-06); permutation: largest single drop +0.010, largest group +0.017; missingness: largest t 1.20; signal stamped before the fill on 99.99% (lag 56 s median); 206 lots with a bar closed between decision and fill; 195 split-basis lots | The move label, the slip split, overlap / clustering tables, 30-seed nulls (KM-13). Take the figures as parity gates |
| **KM-02 / v2** `runs/2026-12-30-KM-never-worked/{BUILD_CHECKS,SKEPTIC_LEAK}.md` | Quote fields = `signals.info` on 47,822 of 47,822; setup-form columns on 200 lots × 14 columns from raw timestamps (2,799 of 2,800; 173 of 200 would differ under "entered before", so the check has teeth); bar features on 200 lots × 8 columns: 0 differences; five fill-built inputs named; `stop_cost_r` missing by account (all-or-none in 100% of cells; flags-only model AUC 0.525, t 3.0); 114 mis-costed lots | The `mfe_r` audit and any excursion rebuild (KM-16). The never-worked label. Twins as a dataset (KM-18) |
| **KM-03 / v3** `runs/2026-12-31-KM-within-setup/{BUILD_CHECKS,SKEPTIC_LEAK}.md`, `v3_build_dataset.py` | Deletion test: bar features rebuilt after deleting every later bar (cuts 10:30 / 12:00 / 14:00; 11,692 / 30,809 / 42,214 lots) and later daily bars (4 sessions, 3,495 lots): largest difference 0.0; decision-time `*_dec` geometry; cost from `trades.meta`, features from `signals.info`; missing never varies inside a cell except `or_pos` (5 lots); permutation within session and within cell (largest 0.018-0.028, all decision-time fields) | The within-setup measure, shared tape and entry order (KM-20). The GEOD / STATE lists are reused as they are; no new feature is invented here |
| **KM-04 / v4** (claimed, running) `runs/2027-01-01-KM-2y-pretrain/PREREG.md` §9.1, `DISPATCH.md` | Registers its own leak item (feature bars end at or before entry in both sources; lab features identical after deleting later bars; quote fields = `signals.info`) and a 19-input list buildable in Live and in the 2-year lab; a source-shift check | Any 2-year lab trade, any `v4_*` file, the 19-input Live / lab parity, the source classifier. KM-06 is Live-lot features only |
| **KM-05 / v5** (claimed, running) `runs/2027-01-02-KM-gross-vs-cost/PREREG.md` §10.4, §13 | Registers a per-input permutation within session (one draw per input), three jointly permuted blocks (order / latch, tape, geometry) and a "clean lots" read (last feature bar closed by the signal time) | Any `v5_*` file, its labels (`r_gross`, `slip_r`, `r_ref`), its clean-lot verdict leg. KM-06 may only offer the same checks as a callable tool |
| **Fable review 12-26** `research/kestrel/fable_review_1226/` task 4 (done), task 11 ("partial"), `tools/meta_audit.py`, `tools/meta_static.py`, `out/meta_*.txt` | The leak's real mechanism: `trades.meta` entry fields are present on 100% of lots for every exit reason; the exit step APPENDS tokens (`;touch_fill` on 100.0% of target exits and 0.0% of stops, present +0.615R vs absent −0.422R; `;exit_parts=`; `;costs=lr8`), and a parse cut at one suffix or none fails on target fills. Static scan: 35 files read entry keys from a `meta` string, 3 TRAP lines on the research branch (`bdi/eu1103/open/latency.py:44`, `kestrel/model/build_dataset.py:67`, `live_ready/load.py:20`), 5 CHECK lines. Task 11 says of KM-06: "the safe meta reader is its first brick; the library itself is Kestrel-M's open row" | Re-audit the ~70 scripts or re-run the key-presence table as a finding. Cite it; the static scanner is reused, not rewritten. Note: `mcf.research.meta.entry_meta` (named in KNOWLEDGE.md) is NOT in this tree (`mcf/research/meta.py` absent; KM-03 BUILD_CHECKS §10.3) |
| **KM-13** (open tool) | Null and error units for a fitted SCORE: 30+ shuffled-label refits, session / symbol-day / fold t, bootstrap interval, detectable rank correlation | Any refit null, any t-by-unit table, any power line for a score. KM-06's permutation shuffles an INPUT column and reads the change; it never builds a score's null distribution |
| **KM-16** (open data tool) | Journal `mfe_r` / `mae_r` audit and rebuild from 1-minute bars (a LABEL / outcome field) | Any excursion field, any 1-minute pull, any re-statement of never-worked shares. KM-06 only checks that a label's start time is not earlier than a feature's "known at" time |
| **KM-18** (open tool) | Twin-group key, effective number of independent lots, one-row-per-twin dataset, re-read of v0-v2 | Counting independent lots, collapsing twins, re-reading any verdict. KM-06 carries v3's `twin_key` column through unchanged and no more |
| **KM-20** (open tool) | Shared-path-safe within-cell measure (entry order out, tape out, win-rate gap, rank vs size of R) | Any within-cell measure. KM-06 only TAGS path columns (SPY drift, clock, running counts) in the catalogue |
| **KM-12 / KM-15 / KM-21** (open) | KM-12 lists builder fixes inside a new-label version (cost-tied features out, `dist_vwap_atr` on the bar basis, top-40 families from training only); KM-15 / KM-21 change the label / training unit | A new label, a new model, dropping features for a model. KM-06 provides the fixed columns; those rows choose what to feed |
| **KM-09 / 11 / 17 / 19** (open) | Frozen forward re-scores on sessions from 2026-12-28 | Any read of those sessions, even to "test the builder on new data" |
| `research/accel_1222/r2/predledger/leaktest.py` | A future-perturbation leak test for a LEDGER WRITER: all rows dated after D shuffled, rescaled, half dropped, seats flipped; ledger hashes identical on 7 of 7 as-of dates | That ledger. Borrow the idea (perturb the future, demand bit-identical output); it works on setup records by date, not on lot features by minute |
| `research/swarm_1207/harness/` (`STANDARD.md`, `swarmlib.py`, `selftest.py`) | A shared bar-panel builder for pattern mining on the 2-year / T2 / T3 history (snapshots at fixed clock times) with the rule "no feature may use data after t"; no journal, no `signals.info`, no automatic leak test | Universe-wide bar panels, pattern mining, the T2 / T3 windows |
| `research/hunch/v2_1209/VERIFY.md` | Look-ahead checked by reading the code; a previous-day placebo | Nothing to redo; the placebo is a score test (KM-13 family) |
| `research/bdi/sat_1226/NOTES.md` "Process lesson" | The same-symbol-day random baseline is look-ahead biased (day set conditioned on the rule firing later): random +0.06..+0.20 | Baselines. Listed in the catalogue as a non-feature leak |
| **Explorer A17** (claimed, theirs), **A83** (open, theirs) | A17: past replays on the half-day 12-02 / 12-15 bar files. A83: packs that cannot be rebuilt because bars are split-adjusted on the pull date; design of a pinned as-traded price file | Re-running replays; designing or building a pinned price file. KM-06 records the pull date and checks the basis per lot, as v1-v3 do |
| `research/factory96_1220/approaches/a5_ml_classifier`, `research/steady_1201/{model,round5}` | Setup-level or bar-level ML with their own hand-built features (2-year bench); one possible family leak noted (MF* / RW* on both sides of a split) | Setup-level features, bench features |
| `docs/RESEARCH_RULES.md`, `mcf/` | Rules 31-32 (one cost basis, label every engine); the runner writes `signals.info` at the decision (insert-only) | Any change to `mcf/`; the library lives in `research/kestrel/model/` as `v6_*` |

## What is genuinely new in KM-06 (the part worth pre-registering)
1. **One builder.** `v6_features.py` (name for the author to fix): an importable function that takes the fenced
   journals + bar cache and returns the v3 columns, bit-equal to v3 on the 47,822 lots (parity gate: 47,822 lots,
   306 setups, 57 sessions; `r_gross` mean −0.091 / median +0.005; 195 split-repaired lots in 17 symbols). v0-v3
   each re-implemented or imported the previous one by hand; four builders exist, no library.
2. **A "known at" stamp per column** (prior close / last closed bar / signal time / fill / outcome-dependent) and
   an automatic check of it against the start of the study's label. No prior run stores this; every timing fault
   in the catalogue below was found by a person reading code.
3. **An automatic leak battery**, one call, every column: (a) source check (quote fields equal the signals row);
   (b) future-deletion / future-perturbation rebuild (bit-identical); (c) missingness vs outcome, inside
   (setup, session) cells as well as pooled, with structural causes (account, date, "setup has no target")
   separated; (d) per-input permutation and a single-column "too good" screen; (e) price-basis check;
   (f) the static parse-trap scan.
4. **Positive and negative controls.** The battery is run on planted faults (catalogue A-B below, re-created on
   purpose in scratch copies) and on columns known to be clean. Pass bar for the TOOL: catches every planted
   fault, flags none of the clean ones. Nobody has measured the hit rate or the false-alarm rate of the hand
   audits; "tool fails" is a valid result.
5. **A feature catalogue** (one table: name, formula, source, known-at, missing share and cause, path column
   yes / no, cost-tied yes / no, fill-built yes / no) so later versions choose inputs by reading, not by re-audit.

## Positive-control catalogue: every leak / look-ahead / build bug found by hand so far
The battery must catch group A and B when they are planted. Group C belongs to other tools and is listed so it is
not mistaken for a feature fault. Group D must NOT be flagged.

### A. Outcome or future information inside an input (must be caught)
| # | fault | size | source file |
|---|---|---|---|
| A1 | **`trades.meta` parse trap**: entry quote read from `trades.meta`; exit tokens appended at target fills break the JSON parse, so "`spread_bps` missing" = "hit its target" | void v0 run: rank corr +0.61 (t 22.7), top-decile gap +1.1R; missing +0.58R vs present −0.48R; `;touch_fill` on 100.0% of targets, 0.0% of stops | `model/V0_RESULTS.md` "Void first run"; `model/PLAN.md` Addendum A; mechanism: `fable_review_1226/out/meta_audit_out.txt`, KM-02 `SKEPTIC_LEAK.md` §7 |
| A2 | Same trap still in other scripts | 3 TRAP lines: `research/bdi/eu1103/open/latency.py:44`, `research/kestrel/model/build_dataset.py:67` (the parser; v0 now feeds it `signals.info`), `research/live_ready/load.py:20`; 5 CHECK lines in `explorer/2026-12-25-A-signal-funnel` | `fable_review_1226/out/meta_static_out.txt` |
| A3 | **Fill-built inputs described as "before the entry minute"**: `stop_pct`, `stop_atr`, `tgt_r`, `log_price`, `dist_vwap_atr` use the fill; `tgt_r` minus nominal ranks −0.99 with `slip_r` | worth 0.030 AUC to v2's M1 (paired t 6.5) against a label whose window opens before the fill | KM-02 `SKEPTIC_LEAK.md` §3, check 5; `V2_RESULTS.md` corrections |
| A4 | **Bars that closed between the decision and the fill** are in the bar features (features cut at the fill, not at the signal time) | 206 lots (0.43%; 20 OOS); a look-ahead for any label or forecast that starts at the decision | KM-01 `SKEPTIC_LEAK.md` §3; KM-05 `PREREG.md` §13 ("clean lots") |
| A5 | **Category built on the whole window**: `prep()` takes the top-40 families by row count over all sessions, test blocks included | 6 families change, 2,094 OOS rows touched | KM-01 `SKEPTIC_LEAK.md` §6; `V1_RESULTS.md` corrections |
| A6 | **Label window opens before the input's known-at time**: journal `mfe_r` starts at the floor of the entry minute, fill-built inputs read the fill | 421 OOS lots wrongly "worked" (avg R −1.196); the model learned it (`p_nw` vs `slip_r` +0.26, t 18.9) | KM-02 `SKEPTIC_LEAK.md` §3-4 (the field itself is KM-16's) |
| A7 | **Label contains a quantity an input measures**: the move label starts at the paper fill and holds the entry slip | slip +0.0103 ATR (t 16.8); `spread_bps` ranks it +0.186 (t 19.7), `stop_atr` +0.718 (t 39.6) | KM-01 `SKEPTIC_LEAK.md` §4; `V1_RESULTS.md` corrections |
| A8 | **"Entered before" instead of "closed before"** in setup-form columns (not a live bug: the check that proves the rule has teeth) | 173 of 200 sampled lots would differ | KM-02 `SKEPTIC_LEAK.md` check 3 |
| A9 | **`stop_cost_r` as an outcome**: it is the cost filter's own decision-time arithmetic, capped at 0.15R and written only where the filter is on | forecastable by construction; missing on 48.6% of OOS lots | KM-05 `DISPATCH.md` trap 2 |

### B. Build and basis bugs in an input or in the R it is judged on (must be caught)
| # | fault | size | source file |
|---|---|---|---|
| B1 | **Split-adjusted bars vs journal prices**: bars are adjusted as of the pull date, fills are as traded; `dist_vwap_atr` mixes the two | 195 lots, 17 symbols, 2026-10-09..11-30 (77 in the OOS window); \|value\| median 40.3 vs 0.13; blanking it moved v1's P1 from +0.0275 to +0.0155 | KM-01 `BUILD_CHECKS.md` §5b, `SKEPTIC_LEAK.md` §6; KM-03 `BUILD_CHECKS.md` §4 |
| B2 | **Bar cache not pinned**: bars re-pulled on 12-28, 12-30, 12-31; the adjustment basis moves with the pull date | every re-pull; same 195 lots so far | KM-02 `BUILD_CHECKS.md` §10.3; KM-03 `BUILD_CHECKS.md` §10.1; Explorer A83 (theirs) |
| B3 | **`signals.info` handed to `cost_r_lr8`**: multi-part exits before 2026-11-12 costed as one part; flows into `setup_*_prior` / `fam_*_prior` | 114 lots (65 OOS), largest 0.10R, net +0.04R; largest shift in a form column 0.0003R | KM-02 `SKEPTIC_LEAK.md` §7, check 13; KM-03 `BUILD_CHECKS.md` §2 |
| B4 | **A helper that does not exist**: `mcf.research.meta.entry_meta` is named in `KNOWLEDGE.md` and a dispatch brief; not in this tree | import fails | KM-03 `BUILD_CHECKS.md` §10.3 |
| B5 | **Fill outside its own 5-minute bar** (paper fill at a quote beyond the traded range) | 1,862 lots (3.9%) | KM-01 `SKEPTIC_LEAK.md` §3 |
| B6 | **Lots without a signal row**; same setup + symbol + session in two accounts within 2 minutes (the HH:MM key cannot merge them) | 3 lots; 55 lots, none OOS | KM-03 `SKEPTIC_LEAK.md` claims 3, 17 |
| B7 | **Running setup rate used inside the setup**: below 0.5 by arithmetic | 0.434 | `V2_RESULTS.md` corrections |
| B8 | **Journal fields empty by period**: `mfe_r` empty on reconcile-closed lots and before 2026-10-13 | 2.7% of lots | KM-02 `BUILD_CHECKS.md` §3 (field is KM-16's) |
| B9 | **Wording fault that sends builders the wrong way**: "meta is rewritten" (PLAN.md Addendum A) vs "tokens appended, one parse habit" (fable review; in current journal heads `trades.meta` equals `signals.info` on all 47,819 lots once the suffix is cut) | 2 conflicting statements in the repo | KM-02 `SKEPTIC_LEAK.md` §7; KM-03 `SKEPTIC_LEAK.md` claim 3; `KNOWLEDGE.md` "Leak lesson (corrected 12-26)" |

### C. Faults of the score, label or measure (NOT KM-06's; tag the column, leave the fix to the named row)
| # | fault | size | owner row | source file |
|---|---|---|---|---|
| C1 | Shared tape inside a (setup, session) cell: side × SPY drift | −0.114 (t −9.98) inside cells, +0.80R per unit between sessions | KM-20 | KM-03 `SKEPTIC_LEAK.md` §3, claim 15 |
| C2 | Entry order through the −2R latch | +0.054 (t 3.69) on Graveyard-journal lots, +0.007 elsewhere | KM-20 | KM-03 `SKEPTIC_LEAK.md` claim 16; `PREREG.md` Addendum A1 |
| C3 | Within-session shuffle is not a null; one shuffled fit is not a null | null at 0.517 (13 of 30 "significant"); one draw −0.028 vs +0.012, sd 0.011 | KM-13 | `V2_RESULTS.md`, `V1_RESULTS.md` corrections |
| C4 | Lot-level error unit | t 4.63 by lot, 3.62 by symbol-day, 0.94 by session; 22.8 vs 5.5 | KM-13 | KM-01 `SKEPTIC_LEAK.md` §5; `V2_RESULTS.md` |
| C5 | Twin lots | 23.3% of lots; label shared 93.6% | KM-18 | KM-02 `SKEPTIC_LEAK.md` check 10 |
| C6 | Journal excursion: exit under-measured; target closer than the label threshold | 213 lots; 1,012 lots | KM-16 / KM-15 | KM-02 `SKEPTIC_LEAK.md` §4 |
| C7 | Rank skill on R can be the R unit | W2 rank vs \|R\| −0.046 (t −4.46), win-rate gap 0 | KM-20 | `V3_RESULTS.md` corrections |
| C8 | Look-ahead in a baseline, not a feature: same-symbol-day random bar | random +0.06..+0.20 | none (process lesson) | `research/bdi/sat_1226/NOTES.md` |
| C9 | Other lanes' timing traps (context only): `1day` packs include the session's own bar; half-day packs 12-02 / 12-15; news `created_at` batched at :00 / :30; volume normalised by that day's own volume on 13% of rows; 2-year packs pulled on several dates | see files | lanes H / Q, Explorer A17 | `KNOWLEDGE.md` data-trap lines (KQ-01 BUILD, KH midsession-news, KH repeat-movers skeptics) |

### D. Negative controls: look like leaks, are not (the battery must NOT fail them)
| # | pattern | why it is clean | source file |
|---|---|---|---|
| D1 | `stop_cost_r` missing on 48.6% of OOS lots, label gap 21.0% vs 26.2% (t −4.3) | written by account / date (Graveyard 99.5%, Gen 72%, Primary 52%, others 0%; none before 2026-10-30); all-or-none in 100% of cells | KM-02 `SKEPTIC_LEAK.md` check 7, §7 |
| D2 | `tgt_r` missing on 29.4% | setups without a target, fixed at entry; missing vs R t 1.20 | KM-01 `SKEPTIC_LEAK.md` §2 |
| D3 | `spread_bps` / `stop_pct_dec` top the permutation table | drops 0.018-0.028, decision-time fields, cost arithmetic | KM-03 `SKEPTIC_LEAK.md` claims 10-11 |
| D4 | Permuting `fam_code`, `from_open_atr` or `spy_vs_0950` RAISES the score | noise or the shared-tape fault (C1), not look-ahead | KM-01 `SKEPTIC_LEAK.md` §1; KM-03 claim 14 |
| D5 | In-sample rank +0.375 vs out-of-sample +0.027 | memorised noise; a leak shows out of sample too | KM-01 `SKEPTIC_LEAK.md` §1 |
| D6 | Setup-form columns use lots closed earlier the same day and in the purged session | point in time; re-derives exactly | KM-01 `SKEPTIC_LEAK.md` §6 |
| D7 | Paper fill = decision quote on 69.3% of lots (within 1 cent on 86.4%) | "fill-built" is mostly quote-built; A3 matters only against a label that starts before the fill | KM-03 `SKEPTIC_LEAK.md` claim 12 |

## What to reuse (never edit)
- `research/kestrel/model/v3_build_dataset.py` (`load_trades`, `pull`, `decision_geometry`, `twin_columns`, GEOD 8 +
  STATE 16, FILL_BUILT, FORM_COLS) and through it v0 `daily_feats` / `intraday_feats` and the v1 basis repair.
- Check code to lift into the battery: `runs/2026-12-31-KM-within-setup/{build_checks.py,skeptic_leak.py}`
  (deletion test, within-cell missingness, permutation), `runs/2026-12-30-KM-never-worked/skeptic_leak.py`
  (closed-before-entry re-derivation), `fable_review_1226/tools/meta_static.py` (static scan),
  `accel_1222/r2/predledger/leaktest.py` (future perturbation).
- Paced pull: v2 / v3 `pull` (2.6 s per page, GET only). Scratch `/home/user/kscratch/km06/` starts empty.

## Guardrails (rule 26, STOP2, PROT list)
- A leak test result is about a column, never about a setup: no "this setup's lots with X missing lose" lines
  (live per-setup filters from short samples, STOP2: 0 of 31 passed, −58.2R, `research/crunch/w4_conditions/RESULTS.md`).
- A4 (bars between decision and fill) and the 56 s decision-to-fill lag are timing facts for features; never a
  latency / streaming / limit-entry idea (rule 26; order lag costs about zero R, `guild/1112/obs-fillclock`).
- Spread and stop-cost columns sit behind PROT-01 and the 0.15R cost filter: lots past those lines do not exist,
  so their distributions are truncated by the rules. State it; propose no tightening.
- SPY-drift columns are tagged as path columns only; acting on the tape is a day-type switch (rule 26).
- The battery uses outcomes (R) only to test for leaks. Every such line carries the source label (Live, paper
  fills, LR8) and, where an R value is shown for a group, avg R w/o best day, best-day share and day-clustered t.
- No `mcf/` change, no `v4_*` / `v5_*` file, no session from 2026-12-28, no locked block.

## Suggested shape for the pre-registration (author decides)
- The thing under test is the TOOL. Two registered bars at most: (T1) parity: the v6 builder reproduces v3's
  columns on all 47,822 lots; (T2) the battery catches every planted A / B fault and fails none of D1-D7, with
  the thresholds fixed before any planted run. Count every planted fault, every threshold and every re-run.
- One descriptive output: the feature catalogue. No model verdict, no new score, no new feature.
