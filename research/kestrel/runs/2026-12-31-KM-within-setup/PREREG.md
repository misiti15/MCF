Educational only — not financial advice

# KM-03 — Kestrel-M v3 "within-setup ranking": pre-registration (2026-12-31)

Written and pushed BEFORE any dataset was built for this run and before any outcome number (R, rank skill, gap,
cell count) was computed. Only code, journal schemas and already-published results were read. No journal and no
bar had been fetched when this file was pushed (the scratch folder did not exist).

**Report only.** Whatever the result, no order, filter, gate, skip rule, size, setup, exit, config or workflow
change follows from this run. **A within-setup score is never a live per-setup filter** (rule 26, STOP2: "live
per-setup filters from short samples"; evidence research/crunch/w4_conditions: 0 of 31 hand-made per-setup rules
passed, real excess +32R vs +135R from random removal). This run makes no proposal to gate, trim or filter any
setup, and no per-setup number in it is a verdict on a setup.

## 1. Question
REGISTRY row KM-03: **inside each setup, does a pooled model rank that setup's own lots (setup-demeaned R after
LR8 costs) better than chance on unseen sessions?**

v0 (R), v1 (60-minute move) and v2 (never-worked) ranked lots mostly ACROSS setups: only 3.3% of within-session
lot pairs are same-setup. Their inside-setup reads were side lines: v2 flagged-tenth gap inside setups +0.014R
(t 0.55), geometry alone +0.015R, no-geometry fit +0.040R (t 1.37), `p_nw` rank correlation with R inside setups
−0.015 (t −0.96) (Live, 36 sessions; research/kestrel/model/V2_RESULTS.md, runs/2026-12-30-KM-never-worked/
SKEPTIC_STATS.md §3-4). No model has been trained for the inside-setup question. v3 does that: the target has the
setup's own level taken out, and the score is judged only against the same setup's other lots of the same session.

## 2. Mechanism (plain English) and falsifier
A setup's rule fires on a pattern, but the same pattern prints in very different surroundings. Two lots of one
setup on one day can differ in:
- **room left** — one fires near VWAP early in a move, the other far from VWAP at the edge of the day's range
  after a large range is already printed;
- **participation** — one name is trading several times its usual volume, the other is quiet;
- **tape** — one goes with SPY's drift since 09:50, the other against it;
- **crowding** — the first lot in a name vs the fourth lot in the same name that session;
- **cost of the trade** — a wide spread or a stop that is tight against the spread costs more R before the trade
  starts.
If such facts matter beyond the setup's own trigger, a model that sees them should put a setup's better lots above
its worse ones.

**Falsifier.** The mechanism is wrong (or too small to see in this sample) if the model's rank skill inside
(setup, session) cells is not above zero, or is no better than a model that sees only the stop / target / cost
geometry (then the "skill" is cost arithmetic, not surroundings), or sits inside the range of the shuffled-label
refits. "No lift" is a valid result and is the expected one given the priors above.

## 3. Source and unit (never blended)
- **Live only** (paper fills). Every closed lot, run 1, kind paper, the ten journals in
  `mcf.research.shadow_calib.BRANCHES` incl. Graveyard (as data, not a verdict), identical signals once (key
  strategy|symbol|date|HH:MM, first account in BRANCHES order), exactly as `v2_build_dataset.py`. Expected: the
  v2 rows (47,822 lots, 306 setups, 57 sessions 2026-10-06..2026-12-24). A different count is explained in
  BUILD_CHECKS.md before any fit.
- **Date fence:** SQL `trades.date <= '2026-12-24'`, `signals.day <= '2026-12-24'`, and again on the ET entry
  date; no bar requested after 2026-12-24. Sessions from 2026-12-28 stay unread (reserved for KM-09 / KM-11 /
  KM-17). The locked block 2024-11-01..2025-02-28 is never read (asserted).
- **Costs (v2 correction):** `r` = `mcf.costs.cost_r_lr8` on a frame whose `meta` column is the lot's
  **`trades.meta`** (so `exit_parts` of multi-part exits is parsed by `mcf.costs.parts_from_row`; v0-v2 handed it
  `signals.info` and costed 114 pre-2026-11-12 multi-part exits as one part, largest error 0.10R). `trades.meta` is
  used for costing ONLY. The builder also stores the v2-basis value (`r_v2basis`) and reports how many lots differ.
- **Entry-time fields** (`spread_bps`, `stop_cost_r`, `bid`, `ask`) from `signals.info` of the same broker
  order; `ref_price`, signal `stop` / `target`, signal time from the `signals` row. **Never from `trades.meta`.**
- **Bars:** Alpaca SIP daily + 5-minute RTH bars, GET only, split-adjusted, via `v2_build_dataset.py pull` (same
  requests as v2: about 293 pages, sleep 2.6 s = at most 23 pages a minute; cache per date in scratch, a restart
  resumes). No 1-minute pull. Not a simulator: no alternative stop, target or exit is simulated (ENG1-A).
- **Rule-change context:** ARENA from session 2026-12-02 (1R = 0.125% of equity, −2R per-setup stop on closed R in
  every account, −20R halt, SHOCK-V, cost filter 0.15R) splits the out-of-sample window (expected 19 sessions
  before, 17 from). LR8 costs effective 2026-11-12 (the LR8 basis is applied to every row). Both halves are
  reported for every headline number; at 17 sessions the two-sided 5% line for a day t is 2.12.

## 4. Target and what is never a feature
- `r` = LR8 R of the lot (section 3). Everything known only after the exit (`r`, `exit`, `exit_time`,
  `exit_reason`, `mfe_r`, `mae_r`, holding time, `slip_r` is known at the fill but is audit-only here) is never a
  model input.
- **Training target** `y_dm` = clip(`r`, −3, +3) − m(setup), where, **from the fold's TRAINING rows only**:
  m(setup) = n / (n + 20) × (setup's mean clipped r) + 20 / (n + 20) × (mean clipped r of all training rows),
  n = the setup's training lots. The shrink weight 20 is fixed here. Recomputed per fold. No test-block row enters
  any mean.
- **Scoring needs no estimated mean.** The primary metrics compare a lot only with lots of the same setup in the
  same session (rank correlation and a difference of means inside the cell), so the setup's level cancels by
  construction and nothing estimated from the test block is used. All scoring is on the true, unclipped `r`.
- One secondary line (S2, section 8) uses `r_dm` = `r` − the setup's training-window mean shrunk with weight 150
  toward the training mean (v2's V2 definition, kept for comparison with v2's published +0.014R).
- **Never used as a score, baseline or model input in any v3 fit (W1-W5, W7, nulls):** `setup_n_prior`,
  `setup_avg_prior`, `setup_last10_prior`, `setup_shrunk_prior`, `fam_n_prior`, `fam_avg_prior`, the v2
  never-worked form columns, `fam_code`, the setup id, the account. A running setup record is anti-correlated with
  the outcome inside a setup by arithmetic (v2: 0.434, t −7.0). Asserted in code. (W6 is the published v0 model
  re-fit as it was, form columns included, and is flagged for exactly this.)

## 5. Features (24, no setup identity, no setup form)
| group | columns |
|---|---|
| GEOD — geometry + cost at the DECISION (8) | `stop_pct_dec`, `stop_atr_dec`, `tgt_r_dec`, `log_price_dec`, `spread_bps`, `stop_cost_r`, `mins_from_open`, `side` |
| STATE — stock, market, crowding (16) | `gap_pct`, `gap_atr`, `atr_pct_prior`, `log_adv`, `ret5d_prior`, `dist_vwap_atr_dec`, `from_open_atr`, `range_pos`, `range_so_far_atr`, `or_pos`, `rvol_so_far`, `spy_vs_open`, `spy_vs_0950`, `day_lots_before`, `setup_lots_today_before`, `sym_lots_today_before` |

- **Fill-built inputs flagged (v2 correction).** v0-v2's `stop_pct`, `stop_atr`, `tgt_r`, `log_price`,
  `dist_vwap_atr` are computed from the FILL, and R starts at the fill, so they read where the fill landed
  against the decision price (`slip_r`; v2: the favourable-fill group averaged −0.256R). The v3 primary uses the
  decision-time versions, with ref = `signals.ref_price` (the fill where it is missing, counted):
  `stop_pct_dec` = |ref − stop| / ref × 100; `stop_atr_dec` = `stop_pct_dec` / `atr_pct_prior`;
  `tgt_r_dec` = |target − ref| / |ref − stop| (missing when no target); `log_price_dec` = ln(max(ref, 0.5));
  `dist_vwap_atr_dec` = `dist_vwap_atr` + side × (ref − entry) / `px_factor` / (`atr_pct_prior` / 100 ×
  `prev_close`) (the formulas of runs/2026-12-30-KM-never-worked/skeptic_leak.py). The fill-built five are kept
  in the dataset and used only by the diagnostic W5 and the v0 re-fit W6.
- All other columns are built by the v0 functions with the v1 corrections (bar-basis `dist_vwap_atr`, price basis
  checked on every lot, unsettled lots dropped and counted). Every feature bar ends at or before the entry time
  (asserted on every row). Missing values are left to the tree learner (native).
- **Model:** `HistGradientBoostingRegressor`, PLAN.md section 8 settings, unchanged and untuned: learning_rate
  0.05, max_iter 200, max_leaf_nodes 15, min_samples_leaf 200, l2_regularization 1.0, early_stopping False,
  random_state 0. No categorical input. Higher score = better expected R than the setup's usual.
- **Walk-forward by session date (v0-v2 folds):** expanding window, 20 training sessions, 1-session purge, 5-session
  test blocks (train = days[:s−1], test = days[s:s+5], s = 21, 26, …). Expected out of sample (OOS): 36 sessions
  2026-11-04..2026-12-24, 8 folds (the last holds one session).

## 6. Configurations (counted): 7 fits + 2 nulls (30 refits each) + 1 baseline = 10
| id | score | what | role |
|---|---|---|---|
| **W1** | `s_w1` | pooled fit on `y_dm`, the 24 columns of section 5 | **primary** |
| **W2** | `s_w2` | W1 with every column except `side` z-scored inside the setup: z = (x − mean) / sd, mean and sd from the setup's TRAINING rows of the fold (non-missing values; a setup with < 30 such values for a column uses its family's training rows, a family with < 30 uses all training rows; sd under 1e-9 → the all-rows sd; z clipped to ±5); test rows are transformed with the training statistics | **primary** |
| W3 | `s_geo` | GEOD only (8 columns), on `y_dm` | required control: geometry + cost |
| W4 | `s_state` | STATE only (16 columns; no geometry, no cost-tied column), on `y_dm` | diagnostic: stock / market / crowding state alone (v2's no-geometry fit had the largest inside-setup gap, +0.040R, t 1.37; named in advance for that reason); decides nothing |
| W5 | `s_fill` | W1 with the five fill-built columns in place of their decision-time versions | diagnostic: what the fill's luck adds; decides nothing |
| W6 | `r_hat_v0` | the v0 `r_hat` re-fit as published (v0's 30 features incl. setup form + whole-data family code, v0 `dist_vwap_atr`, target = clipped raw R), scored on the v3 metrics | baseline: the existing across-setup model read inside setups |
| W7 | `s_raw` | W1's 24 columns, target = clipped raw `r` (not demeaned) | diagnostic: does taking the setup level out of the target matter; decides nothing |
| N1 | `s_n1_00..29` | W1 re-fit on `y_dm` permuted over the WHOLE training window, 30 refits, seeds `default_rng(3000 + i)` | null (leak / noise) |
| N2 | `s_n2_00..29` | W1 re-fit on `y_dm` permuted inside each setup over the training window, 30 refits, seeds `default_rng(4000 + i)` | second null (keeps each setup's own spread of outcomes); reported |
| B0 | `rand_00..19` | random scores, 20 seeds `default_rng(5000 + i)` | reference, and the noise level for the minimum detectable effect |

No other fit, feature set, target, shrink weight, cell size or threshold is tried. No within-session shuffle is
used as a null (it keeps session mix: 13 of 30 refits looked significant in KM-02). Anything added after this
push is labelled "post-hoc, not pre-registered", counted, and decides nothing.

## 7. Primary metrics (OOS only; the session is the error unit)
**Cells.** A cell = all scored OOS lots of one setup (`strategy`) in one session. A cell is **eligible** with
**≥ 5 lots** and a non-constant `r`. Eligibility depends on lot counts and `r` only, so every score is judged on
the same cells. Setups with fewer than 5 lots in a session are not in the primary metric that day (they have no
setup-mates to be ranked against); the share of OOS lots, setups and sessions covered is reported, and the lots
left out are described (count, avg R with its robust columns). A **session is eligible** with ≥ 3 eligible cells
holding ≥ 30 lots together. Day t = mean / (sd(ddof 1) / √n) over eligible sessions.

- **P-RHO — within-setup rank skill.** In each eligible cell, ρ_c = Spearman rank correlation of the score with
  `r` (mid-ranks for ties; ρ_c = 0 when the score is constant in the cell). Session value
  ρ_d = Σ_c n_c ρ_c / Σ_c n_c over that session's eligible cells (n_c = lots in the cell).
  Reported: mean of ρ_d, day t, one-sided p (t distribution, n − 1 df), share of sessions above 0, mean w/o the
  best 1 / 2 sessions, both ARENA halves.
- **P-GAP — within-setup top-vs-rest gap in R.** In each eligible cell, top = the k = floor(n_c / 4 + 0.5) lots
  with the highest score (k ≥ 1; score ties broken by a fixed random order, `default_rng(6000)`, never by `r`),
  rest = the cell's other lots; gap_c = mean `r` of top − mean `r` of rest. Session value
  G_d = Σ_c k_c gap_c / Σ_c k_c. Reported: mean of G_d in R per lot, day t, the mean w/o the best session and w/o
  the top 2 sessions, the best session's share of Σ G_d, both ARENA halves.
- **For the top group and the rest group** (all top lots / all rest lots of eligible cells): lots, sessions,
  avg R, **avg R w/o best day, avg R w/o top 2 days, best-day share, day-clustered t** (`mcf/analytics/robust.py`
  form), and the same before / from ARENA.
- **Paired comparisons:** per-session difference in ρ_d and in G_d, W1 − W3 and W2 − W3 (bar); W1 − W2, W1 − W4,
  W1 − W5, W1 − W6, W1 − W7 (reported): mean, paired day t.
- **Nulls:** the mean ρ_d and mean G_d of each N1 and N2 refit: mean, sd, range, and the rank of W1 / W2 among
  them. B0: the same over 20 seeds.
- **Minimum detectable effect (stated before the models are read).** SE0 = the median over the 20 B0 seeds of
  sd(session values) / √n, for ρ_d and for G_d. MDE = (t(0.975, n − 1) + t(0.80, n − 1)) × SE0: the true effect
  this sample finds 4 times in 5 at a day t of about 2. It is printed first in the results. Prior guide: v2's
  inside-setup tenth gap had a standard error of about 0.025R, so the detectable gap is expected near 0.07R; if
  the MDE for G_d is above the +0.05R bar, a FAIL is read as "not shown at this sample size", not as "shown absent".
- **Per-setup and per-family reading (owner's remedies rule):** for every setup with ≥ 30 OOS lots in eligible
  cells: its lot-weighted mean ρ_c and its top-vs-rest gap; **how many setups improve (gap > 0) and how many get
  worse, and by how much** (count, median, quartiles, the sum of gap × top lots on each side), against the same
  share under B0 (20 seeds); the same by family. These rows describe the pooled score. They are not setup verdicts
  and not a list to filter from (STOP2).

## 8. The primary test, the bar, the verdicts
**Primary family = {W1, W2} on P-RHO**, Holm over the two one-sided p values. A primary model **holds leg 1** when
its mean ρ_d > 0, its day t ≥ 2.0 and its Holm-adjusted p ≤ 0.05 (with 36 sessions: the better of the two needs
p ≤ 0.025, t ≥ 2.03; the other p ≤ 0.05 and t ≥ 2.0). Legs for a model M in {W1, W2}:
1. **Rank skill:** leg 1 as above.
2. **Beats geometry + cost:** paired per-session ρ_d difference M − W3 > 0 with paired day t ≥ 2.0.
3. **Reaches R:** mean G_d ≥ **+0.05R per lot** with day t ≥ 2.0, and the mean still > 0 w/o the best session.

| verdict | definition (for the better of W1 / W2 by day t on P-RHO; both are always shown) |
|---|---|
| **PASS (report signal)** | legs 1, 2, 3 hold AND mean ρ_d is above all 30 N1 refits AND mean G_d is > 0 w/o the top 2 sessions AND G_d > 0 in both ARENA halves AND the best session's share of Σ G_d < 50% AND ρ_d stays > 0 with twins collapsed and with first-lot-per-symbol (section 9) AND more than half of the setups with ≥ 30 covered lots have a gap > 0. Means only: show the score as a report column and re-score the frozen fit forward once on sessions from 2026-12-28 (a new REGISTRY row). It does not mean a filter. |
| **PROMISING** | legs 1 and 2 hold, but leg 3, the null rank, a concentration line, an ARENA half, a robustness line or the setup share fails. Say which. |
| **FAIL (mechanical)** | leg 1 holds but leg 2 does not: lots are rankable inside setups only as far as stop / target / cost geometry already tells. |
| **FAIL** | leg 1 holds for neither W1 nor W2. No lift inside setups. |

Coverage guard: if fewer than 20 OOS sessions are eligible, the test is not run as a test and the verdict is
"FAIL (not testable at this cell size)"; the cell size is not changed. No re-windowing, no added configuration,
no change of cell size, top fraction, threshold or bar to cross a line. W3-W7 cannot earn a verdict; a diagnostic
that looks better than the primaries is reported as post-hoc material for a new REGISTRY row.

**Secondary lines (raw t, decide nothing):**
- S1: P-RHO and P-GAP at cell sizes ≥ 10 and ≥ 20 (same fits).
- S2: v2's form for comparison: per session, top tenth of ALL lots by score vs the rest on `r_dm` (section 4).
- S3: block cells: ρ inside (setup, 5-session test block) cells with ≥ 20 lots, lot-weighted per block, 8 values.
  This also credits ranking a setup's good days over its bad days, which is a different question (close to
  day-type switching, a rule-26 ask-first topic): descriptive only, no proposal can come from it.
- S4: calibration by fifth of score inside eligible cells (mean `r` minus the cell mean, per fifth).

## 9. Skeptic checks (pre-listed; none can upgrade a verdict)
1. **Leak:** each W1 feature permuted within session on OOS rows (`default_rng(0)`), re-scored with the fold
   models; any feature that moves mean ρ_d by more than 0.01 is examined for look-ahead. Feature bar end ≤ entry
   time on every row. Rank correlation of each score with `slip_r` inside cells (audit: W5 should carry it, W1
   should not). Assertion that no form / identity column is in W1-W5, W7 or the nulls.
2. **Demeaning:** the training means use training rows only (asserted by recomputing from the fold frame); W1 vs
   W7 shows what the demeaned target changes.
3. **Cost basis:** lots where `r` differs from `r_v2basis` (expected 114, all multi-part exits before
   2026-11-12, none or few in OOS); P-RHO for W1 on the v2 basis as a one-line check.
4. **Twins.** Twins (same symbol, side, entry minute) sit in DIFFERENT setups by construction (identical signals
   of one setup are already one row), so they never share a cell; they tie cells of the same session together,
   which the day t already allows for. Robustness line: one lot kept per twin group (the smallest md5 of
   `lot_id`), cells and metrics rebuilt. Second line: first lot per (setup, symbol, session) only. Lot-level and
   symbol-day t shown beside the day t, labelled as overstated.
5. **Splits:** before / from ARENA; longs / shorts; Graveyard-journal lots dropped from scoring; entries at or
   after 15:00 dropped; the early-close sessions 2026-11-27 and 2026-12-24 dropped; split-repaired lots dropped;
   the ten largest setups dropped (they hold about 20% of lots).
6. **Top-40 families** (W6 only uses a family code): from the training window only in every v3-built column; W6's
   whole-data code is v0's published behaviour and is flagged.
7. **Upper bound that uses the future:** P-GAP of a score equal to the true `r` (what a perfect inside-setup
   ranker would book), so the size on offer is known.

## 10. Dataset the builder must produce (`v3_build_dataset.py`, one row per lot, scratch only)
- **ids:** `lot_id`, `strategy`, `family`, `symbol`, `acct`, `date`, `entry_time`
- **v0 / v2 inputs (30, built as v2):** `side`, `mins_from_open`, `stop_pct`, `stop_atr`, `tgt_r`, `log_price`,
  `spread_bps`, `stop_cost_r`, `day_lots_before`, `setup_lots_today_before`, `sym_lots_today_before`,
  `setup_n_prior`, `setup_avg_prior`, `setup_last10_prior`, `setup_shrunk_prior`, `fam_n_prior`, `fam_avg_prior`,
  `gap_pct`, `gap_atr`, `atr_pct_prior`, `log_adv`, `ret5d_prior`, `dist_vwap_atr`, `from_open_atr`, `range_pos`,
  `range_so_far_atr`, `or_pos`, `rvol_so_far`, `spy_vs_open`, `spy_vs_0950` (the six form columns feed W6 only,
  built on the v3 `r`)
- **decision-time geometry (5, new):** `stop_pct_dec`, `stop_atr_dec`, `tgt_r_dec`, `log_price_dec`,
  `dist_vwap_atr_dec`
- **outcome:** `r` (LR8, `trades.meta` basis), `r_v2basis` (audit), `r_gross`, `has_exit_parts`
- **audit, never inputs:** `exit_reason`, `exit_time`, `hold_min`, `entry`, `stop`, `target`, `exit`, `stop_dist`,
  `ref_price`, `ref_missing`, `sig_ts`, `slip_r`, `prev_close`, `px_factor`, `split_fix`, `dist_vwap_atr_v0`,
  `feat_bar_end`, `twin_key` (symbol|date|side|entry minute), `twin_n`, `sym_seq` (order of the lot within
  setup, symbol and session)
Built by importing the v0 / v1 / v2 builder functions; no v0 / v1 / v2 file is modified. BUILD_CHECKS.md (row
counts vs v2, cost-basis differences, missing shares, cell and coverage COUNTS only) is written before any fit.

## 11. Limits (stated in advance)
- About 36 OOS sessions, one market stretch, 8 folds; ARENA changes the lot mix mid-window.
- Paper fills; lots are a selected sample (only moments a setup fired).
- The primary metric covers only setups with at least 5 lots in a session: busy setups. Rare-trigger setups are
  outside it, and nothing here speaks for them.
- A setup's lots inside one session overlap in time and often in symbol; the session is the only error unit used
  for a verdict.
- Small cells make each ρ_c noisy; the lot-weighted session mean is unbiased under the null but has low power.
  The MDE line says how low.
- The fill is not known at the decision; W1 is restricted to decision-time geometry on purpose. A result that
  exists only in W5 is a statement about fills, not about ranking before entry.

## 12. Files
`research/kestrel/model/`: `PLAN_V3.md`, `v3_build_dataset.py`, `v3_train.py`, `v3_results.json`,
`V3_RESULTS.md` (v3_* / V3_* only). Run folder: this file, BUILD_CHECKS.md, analyst and skeptic files, NOTES.md.
Data, bars and the dataset stay in scratch (`…/scratchpad/km03/`), never in git.

---

## Addendum A (pre-scoring review), 2026-12-31

Written by the pre-registration skeptic BEFORE any dataset, fit or outcome number of this run existed (the scratch
folder held no data; no journal and no bar was read for this review). The original text above is unchanged.
Evidence: `prereg_null_sim.py` in this folder: **synthetic data only** (made-up outcomes; the only real inputs are
published counts: 36 OOS sessions, 34,656 OOS lots, 306 setups, ten largest setups about 20% of lots). Where this
addendum and the text above disagree, the addendum rules. Nothing here can upgrade a verdict.

### A0. What the review confirmed (no change)
- With a score that is independent of the outcome, P-RHO and P-GAP have mean zero (synthetic, 120 runs of 36
  sessions each): mean ρ_d −0.0005, mean G_d +0.0001R. Heavy score ties, outcomes clustered inside a cell, and
  flatter or more skewed setup sizes do not move the mean. Cells of 5-6 lots do not bias either metric; the
  mid-rank and "constant score → 0" rules are safe.
- The day t behaves: under the null a day t ≥ 2.0 came up in 1-5% of runs (nominal one-sided 2.7%).
- **Null sd of the 36-session mean (synthetic, sd of R 1.10, about 790 covered lots a session in about 58 cells):
  ρ_d 0.0055-0.0068; G_d 0.014-0.016R.** Minimum detectable effect (formula of section 7): **ρ_d about 0.016-0.020;
  G_d about 0.040-0.045R**, scaling with the real sd of R and rising to 0.025 / 0.058R if only about 425 lots a
  session are covered. The run's own MDE (B0 on the real cells) replaces these.
- The +0.05R bar cannot be met by chance (null share of runs with mean G_d ≥ +0.05R: 0-1.7%), but it sits at about
  the MDE: with a true gap of exactly +0.05R leg 3 holds less than half the time. A leg-3 miss with legs 1-2
  holding is therefore read as "PROMISING, R not shown at this sample size", as section 7 already says.
- Setup means and z-score statistics use training rows only as written; scoring uses no estimated mean. Twins never
  share a cell and the session stays the error unit. No text reads as a live per-setup filter.

### A1. DEFECT (material): outcome-dependent cell membership (the −2R latch) biases both metrics for any score that follows entry order
The −2R per-setup daily stop works on CLOSED R: a setup stops entering once its closed R of the day is ≤ −2
(every account from 2026-12-02; some accounts before). So which lots EXIST in a (setup, session) cell depends on
the outcomes of the cell's earlier lots, and a cell reaches 5 lots only if its early lots did not lose 2R. Inside
surviving cells the early lots are therefore better than the late ones **by selection alone**, although a lot's
expected R at the moment of entry is the same at every position (nothing is forecastable; the pooled relation of R
with position is flat, the within-cell relation is not). The −20R account halt and SHOCK-V act the same way.

Synthetic check (independent, identically distributed outcomes; no information in any score):
| score | mean ρ_d | mean G_d | share of runs with day t ≥ 2.0 |
|---|---|---|---|
| pure noise, with latch | +0.0002 | +0.002R | 2.5% |
| entry order (later = higher), −2R latch | −0.138 | −0.265R | 0% |
| noise − 0.5 z(order) (earlier = higher), −2R latch | **+0.062** | **+0.127R** | **100%** |
| the same, milder latch (−4R) | +0.025 | +0.049R | 94% |
| entry order, no latch | −0.0002 | −0.001R | 3.3% |
The synthetic latch binds more often than the real one may (unknown before the data are read), so the size is an
upper illustration; the sign and the mechanism are exact. A fitted score that leans on `mins_from_open`,
`setup_lots_today_before`, `day_lots_before` or `sym_lots_today_before` (all rise through a cell) would collect
this as "rank skill". W3 carries only `mins_from_open`, so leg 2 does not cancel it, and the N1 / N2 / B0 nulls
cannot see it (a noise score is unbiased). It would also be larger from ARENA than before it.

**Fix (pre-registered now, before scoring):**
1. **Entry order** o = the lot's rank by `entry_time` inside its cell (mid-ranks for equal times).
2. **Order-neutral P-RHO (ρ°):** in each eligible cell, the partial rank correlation of the score with `r` given o:
   rank the score, `r` and o in the cell (mid-ranks), take the least-squares line on rank(o) out of rank(score) and
   out of rank(`r`), correlate the two residuals (0 when either residual is constant). Session value and day t
   exactly as P-RHO. Synthetic: the +0.062 artefact becomes +0.004 (0.4 null sd); null sd about 10% larger.
3. **Order-neutral P-GAP (G°):** as P-GAP, but the top k lots are taken by the residual of rank(score) on rank(o)
   (same k, same tie rule). Synthetic: +0.127R becomes +0.017R (0.8 null sd): most, not all, of the artefact is
   removed, so G° is a necessary condition only.
4. **Verdict rule (can only downgrade):** every place sections 7-8 use ρ_d for leg 1 and leg 2, the order-neutral ρ°
   must ALSO hold (leg 1: mean ρ° > 0 with day t ≥ 2.0; leg 2: paired ρ° difference M − W3 > 0 with paired day
   t ≥ 2.0), and leg 3 needs mean G° > 0 as well. If leg 1 holds on ρ_d but not on ρ°, the verdict is
   **"FAIL (entry-order / latch selection)"**: the rank skill is not separable from which lots a latched setup was
   allowed to take. Holm stays on the two raw P-RHO p values; the ρ° conditions are extra hurdles, not extra tries.
5. **New no-fit baseline B1** `s_early` = −o (earlier = higher), scored on P-RHO, P-GAP and both ARENA halves, shown
   beside W1-W7 with the same robust columns. It measures the selection effect in the real cells and earns no
   verdict. **Configuration count: 11** (7 fits + 2 nulls + B0 + B1).
6. **Reported with it (decides nothing):** the within-cell rank correlation of each score with o; P-RHO for W1 / W2 /
   W3 on cells whose setup did NOT reach −2R closed that session vs cells that did (cumulative closed `r` by
   `exit_time`; labelled as conditioning on the outcome, descriptive only).
7. Wording: an entry-order effect inside cells is **never** described as "earlier lots are better" or as a reason
   to cap, skip or stop a setup's later lots (rule 26: daily trade caps, live per-setup filters). It is a selection
   effect of the latch, not a forecast.

### A2. Smaller fixes (ambiguity removed; none changes a bar)
- **Tie order for P-GAP** (section 7 says "a fixed random order"): the key is `default_rng(6000).random(N)` assigned
  to the OOS lots sorted by `lot_id` ascending, drawn once and reused by every score, null and baseline.
- **Top / rest group table:** k / n is 20-33% depending on cell size, so the pooled "top avg R" and "rest avg R" mix
  setups in different proportions; their difference is NOT the within-setup gap. The table is labelled
  "descriptive, setup mix differs"; only G_d (and G°) is the within-setup statement.
- **"Sum of gap × top lots" in the per-setup reading** is labelled "spread inside cells, not R available"; it is
  never added up into an R-gained or R-saved figure (raw what-if sums are not a result, rule 26).
- **Setup share condition of PASS** ("more than half of the setups … gap > 0"): twin copies and Workbench variants
  count as separate setups and move together. The share must also be above one half with twins collapsed (section 9
  check 4 data) and above the largest of the 20 B0 shares; otherwise the condition fails.
- **S4 fifths:** fifth = floor(5 × (rank − 0.5) / n_c) with the P-GAP tie key; cells of 5-9 lots give one or two
  lots a fifth, stated beside the line.
- **Power note (no change):** the training target is demeaned by setup, not by (setup, session), so the fit may
  spend splits on session-level columns that are nearly constant inside a cell. That lowers power, it does not bias
  the metrics. No session-demeaned target is added (it would be a new configuration).
