Educational only — not financial advice

# KM-02 — Kestrel-M v2 "never-worked lots at entry": pre-registration (2026-12-30)

Written and pushed BEFORE any label rate, score or relation between the label and features, setups or R was
computed. Only journal schemas and overall counts were inspected (closed run-1 lots up to 2026-12-24 in the ten
journals, before de-duplication: 47,843; `mfe_r` present on 46,549, missing on 1,294 = 2.7%). The never-worked rate
itself has not been looked at. Research only, report-only: no order, filter, gate, skip rule, size, setup, exit,
config or workflow change follows from this run, whatever the result.

## 1. Question
MarcoFlow's biggest loss class was the trade that "never worked" (never more than +0.15% in favour: 840 trades,
39.7% of its book, lost more than the whole book; MARCOFLOW_CONTEXT.md item 3, docs/MARCOFLOW_ANALYSIS.md section 5).
MCF tallies the same class in autopsies but has never tried to see it coming.
**At the moment a setup enters, do the facts known then flag the lots whose best favourable excursion will stay
under 0.15R better than (b) the trade's own stop / cost geometry and (c) the setup's own never-worked record
already do — walk-forward, on Live lots?** And are the flagged lots worse after costs than their setup-mates?

Kestrel-M v0 asked for R, v1 for the signed 60-minute move; both found no lift. v2 changes the target only: a yes /
no label about the first leg of the path.

## 2. Mechanism (plain English)
A lot never works when the move the setup was betting on is already over, or was never there:
- **late into a spent move** — far from VWAP, far from the open, at the edge of the day's range, a big range already
  printed: the buyers / sellers the setup needs have already acted;
- **no participation** — thin relative volume so far, low dollar volume: nobody is there to carry it;
- **against the tape** — entering against SPY's drift since the 09:50 anchor;
- **crowded** — several lots already in the same symbol or from the same setup that session: the same bet, later
  and at a worse price;
- **a setup in a cold stretch** — its recent lots have been dying at once.

**Known trap.** Part of never-worked is arithmetic, not foresight. A tight stop (small `stop_pct` / `stop_atr`), a
wide spread or a high `stop_cost_r` take a lot out before the stock can travel 0.15R; 0.15R is a smaller distance on
a tight stop; a late entry has less time. A model can score well on the label by reading only that. Section 6
registers the controls: the full model has to beat a geometry + cost model, the setup's own record, and both put
together.

## 3. Source and unit (never blended)
- **Live only** (paper fills). Every closed lot, run 1, kind paper, all ten journals incl. Graveyard (as data, not a
  verdict), identical signals once (DECAY-1222 convention: key strategy|symbol|date|HH:MM, first account in BRANCHES
  order), as `build_dataset.py`. Expected: the v0 / v1 rows (47,822 lots, 306 setups, 57 sessions
  2026-10-06..2026-12-24). A different row count is explained in BUILD_CHECKS.md before any score.
- **Date fence, at load:** the v2 loader filters in SQL (`trades.date <= '2026-12-24'`, `signals.day <=
  '2026-12-24'`) and again on the ET entry date; no bar is requested for a date after 2026-12-24. Sessions from
  2026-12-28 on are reserved for the frozen forward re-score (KM-09 / KM-11). The locked block
  2024-11-01..2025-02-28 is never read (asserted).
- **Costs:** `r` = `mcf.costs.cost_r_lr8` on every row (LR8 basis, rule 32).
- **Entry-time fields** from `signals.info` of the same broker order, never from `trades.meta` (v0 leak).
- **Bars:** Alpaca SIP 5-minute and daily bars, GET only, split-adjusted; cache in scratch (`km02/bars/`), reused
  if present, at most 25 requests per minute. Bar labels are excursions measured on bars over the lot's OWN holding
  period ("Live lots + bars"): **not a simulator**; no alternative stop, target or exit is simulated (ENG1-A).
- **Rule-change context:** ARENA from session 2026-12-02 (1R = 0.125% of equity, −2R per-setup stop on closed R
  everywhere, −20R halt, SHOCK-V, cost filter 0.15R) sits inside the out-of-sample window; LR8 costs effective
  2026-11-12 (the LR8 basis is applied to every row). These change which lots exist, not how a lot's excursion is
  measured.

## 4. Labels (never features)
`mfe_r`, `mae_r`, `exit`, `exit_time`, `exit_reason`, holding time and everything derived from them are known only
after the exit: label ingredients and audit columns, never model inputs.

Per lot: `t0` = entry time, `side` = ±1, `stop_dist` = |entry − stop|, `stop_pct` = stop_dist / entry × 100.

| label | definition | role |
|---|---|---|
| **`nw_j`** | journal `mfe_r` < 0.15 (the runner's MFE: best favourable price on 1-minute bars from the entry minute to the exit, from the entry fill, in units of stop_dist) | **primary** (unless L-RULE below fires) |
| `nw_bar` | `mfe_bar_r` < 0.15, where `mfe_bar_r` = max(0, side × (exit − entry) / stop_dist, max over label bars of side × (H − entry) / stop_dist), H = bar high for longs / bar low for shorts; **label bars** = the 5-minute bars of (symbol, date) that START at or after `t0` and END at or before `exit_time` (first full bar after entry to the exit; bars put on the journal price basis with v1's `px_factor`) | secondary: checks the journal field |
| `nw_pct` | MarcoFlow form: best favourable excursion under +0.15% of the entry price = (primary label's MFE in R) × `stop_pct` < 0.15 | secondary: no stop distance in the label |

- `n_label_bars` (count of label bars) is stored. A lot with none (in and out before one full bar) gets its
  `mfe_bar_r` from the exit price alone. `mfe_bar_r` leaves out the part-bars around entry and exit, so it leans
  toward never-worked; `mfe_bar_wide_r` (bars that overlap [t0, exit_time] at all) is stored as the upper bracket.
  Audit column only, no fit.
- Known quirks of the journal field, stated now: it starts at the floor of the entry minute (that 1-minute bar may
  hold prices from before the fill) and from the paper fill (v1: about 0.04R of entry slip is inside); lots closed
  by reconcile carry no `mfe_r`.
- **Missing `mfe_r` and the fallback rule (L-RULE), decided by the builder before any model is fitted:**
  the builder reports the missing share overall, by `exit_reason`, by account and by session.
  `nw_j` stays primary only if BOTH hold: (i) missing share over all dataset lots ≤ 5%; (ii) no `exit_reason` class
  with ≥ 200 lots has a missing share above 10%. Then missing-`mfe_r` lots are left out of training and scoring for
  `nw_j` (count reported) and one sensitivity scores the same fits with those lots' labels filled from `nw_bar`.
  **If (i) or (ii) fails, missingness depends on how the lot ended, and `nw_bar` becomes the primary label**
  for everything in sections 6-9 (every lot with a finite `stop_dist` has it); `nw_j` and `nw_pct` (then built
  from `mfe_bar_r`) are secondary. The rule is applied once, from these counts only; nothing else can switch the
  primary label.
- Label agreement is reported (2 × 2 table `nw_j` × `nw_bar`, agreement %, by `n_label_bars` = 0 / ≥ 1). Agreement
  under 85% is called out in NOTES.md; it changes no verdict.
- The 0.15 threshold is fixed. A descriptive read of the SAME primary fit against 0.10R and 0.25R versions of the
  label (no refit) is reported and decides nothing.
- Lots with `stop_dist` not finite or ≤ 0: no label, dropped, counted.

## 5. Features, folds, model settings
**Features (point in time, 32 + family code).** v0's 30 `FEATURES` built by the v0 functions, with the v1
corrections, plus the setup's own never-worked record:

| group | columns |
|---|---|
| GEO — geometry + cost (8) | `stop_pct`, `stop_atr`, `spread_bps`, `stop_cost_r`, `tgt_r`, `log_price`, `mins_from_open`, `side` |
| STATE — stock, market, crowding (16) | `gap_pct`, `gap_atr`, `atr_pct_prior`, `log_adv`, `ret5d_prior`, `dist_vwap_atr`, `from_open_atr`, `range_pos`, `range_so_far_atr`, `or_pos`, `rvol_so_far`, `spy_vs_open`, `spy_vs_0950`, `day_lots_before`, `setup_lots_today_before`, `sym_lots_today_before` |
| FORM — setup's R record (6, v0) | `setup_n_prior`, `setup_avg_prior`, `setup_last10_prior`, `setup_shrunk_prior`, `fam_n_prior`, `fam_avg_prior` |
| NWFORM — setup's never-worked record (2, new) | `setup_nw_n_prior`, `setup_nw_rate_prior` |
| family | `fam_code` (native categorical) |

- **v1 corrections:** (1) `dist_vwap_atr` on the bar basis: (entry / `px_factor` − VWAP so far) / ATR$ × side;
  split-basis lots are repaired with v1's `price_basis`; a lot whose basis cannot be settled is dropped and counted
  (v0's value kept as `dist_vwap_atr_v0`, audit only). (2) `fam_code` = the top-40 families by row count in the
  fold's TRAINING window only, rest "other", refit per fold. (3) the price basis is checked on every lot.
- **NWFORM:** from lots of the same setup CLOSED strictly before this lot's entry time (expanding, any account,
  same convention as v0 `setup_form`), with the label in use: n = count with a label, k = count never-worked. The
  dataset stores n and k for each label; **`setup_nw_rate_prior` = (k + 50 × p_train) / (n + 50)**, where p_train is
  the fold's training base rate, computed at scoring time. The shrink weight 50 is fixed here. This is the one
  addition to the v0 / v1 feature set; it makes the baselines nested inside the full model.
- **Walk-forward by session date — v0 / v1 folds:** expanding window, MIN_TRAIN 20 sessions, BLOCK 5, PURGE 1
  (train = days[:s−1], test = days[s:s+5], s = 21, 26, …). Expected out of sample (OOS): 36 sessions
  2026-11-04..2026-12-24, 8 folds.
- **Model:** `HistGradientBoostingClassifier`, PLAN.md section 8 settings (learning_rate 0.05, max_iter 200,
  max_leaf_nodes 15, min_samples_leaf 200, l2_regularization 1.0, early_stopping False, random_state 0), no class
  weights, no tuning; sklearn 1.10.0. Score = P(never-worked), `p_nw`.

## 6. Configurations (counted): 6 fits + 1 null (30 refits) + 3 baselines = 10
| id | score | what | role |
|---|---|---|---|
| **M1** | `p_nw` | full model: GEO + STATE + FORM + NWFORM + `fam_code`, primary label | **primary** |
| M2 | `p_geo` | GEO only (the 8 columns, nothing else), primary label | baseline (b): geometry + cost |
| M3 | `p_known` | GEO + NWFORM + `fam_code`, primary label: what the stop, the cost and the setup's identity already tell | combined baseline (PASS condition) |
| M4 | `p_nogeo` | M1 without the 8 GEO columns | diagnostic: what is left without geometry; decides nothing |
| M5 | `p_nw_bar` | M1's feature set on the other excursion label (`nw_bar`; `nw_j` if L-RULE fired) | secondary |
| M6 | `p_nw_pct` | M1's feature set on `nw_pct` | secondary |
| N1 | `p_shuf_00..29` | M1 trained on the primary label permuted within each training session, 30 refits, seeds `default_rng(1000 + i)` | null |
| B1 | `b_setup_nw` | (c): `setup_nw_rate_prior` used as the score, no fit | baseline (c): setup's prior rate |
| B2 | `b_rate` | the fold's training base rate (a constant) | Brier reference |
| B3 | `rand` | random scores, 20 seeds, a range | reference |

No other fit, threshold, feature set, shrink weight or setting is tried. Anything added after this push is
labelled "post-hoc, not pre-registered" and decides nothing.

## 7. Metrics (OOS only; the error unit is the session)
Day t = mean / (sd(ddof 1) / √n) over session values. A session counts for a label metric with ≥ 20 scored lots
and ≥ 5 lots in each class.
- **Per-session AUC** of the score against the label (ties at mid-rank): mean over sessions, day t of (AUC − 0.5),
  share of sessions above 0.5, mean w/o the best 1 / 2 sessions, pooled AUC.
- **Paired comparisons:** per-session AUC difference M1 − M2, M1 − B1, M1 − M3: mean, day t, one-sided p.
- **Brier skill** of `p_nw` against B2: 1 − BS(model) / BS(B2), pooled and as a per-session mean with day t.
- **Reliability:** by decile of `p_nw` (pooled OOS): mean predicted vs realised never-worked rate.
- **Top-decile lift:** within a session, flagged = `p_nw` ≥ the session's 0.9 quantile; never-worked rate of
  flagged ÷ the session's base rate, and the difference in points; mean and day t.
- **Null:** mean per-session AUC of each of the 30 N1 refits: mean, sd, range; rank of M1 among them. Shuffling
  inside a session removes geometry too, so N1 is a noise / leak null; M2 and M3 are the geometry controls.
- **Value bridge to R (report only), flagged = M1 top decile within the session, sessions with ≥ 20 lots:**
  - **V1 pooled:** mean LR8 `r` of flagged − mean of the rest, per session; mean gap, day t, gap w/o its most
    extreme session.
  - **V2 inside setups (the bar):** the same gap on `r_dm` = `r` − the setup's training-window mean R, shrunk
    n / (n + 150) × avg + 150 / (n + 150) × (training mean of all lots), from the fold's training rows only (a setup
    unseen in training gets the training mean).
  - **V2b setup-mates (KQ-16 form, companion):** inside each (session, setup) cell holding both flagged and
    unflagged lots: mean `r` flagged − mean `r` unflagged, weighted by flagged lots, one value per session, day t;
    share of flagged lots covered.
  - For the flagged group and the rest: lots, sessions, avg R, **avg R w/o best day, best-day share, avg R w/o top
    2 days, day-clustered t** (and w/o worst day, since the group is expected to be negative).
  - The same V1 / V2 lines for M2, M3 and B1, and the paired per-session difference in V2 gap, M1 − M3.

## 8. The one primary test, the bar and the verdicts
**Primary test P1 (one test, three legs, all on the primary label and M1; all must hold):**
1. mean per-session AUC of `p_nw` > 0.5 with **day t ≥ 2.0**;
2. M1 beats the geometry + cost baseline M2: paired per-session AUC difference > 0;
3. M1 beats the setup's prior never-worked rate B1: paired per-session AUC difference > 0;

legs 2 and 3 each at **paired day t ≥ 2.03** (one-sided p ≤ 0.025 with 36 sessions = `t.isf(0.025, n − 1)`: the
Bonferroni level over the two comparisons, which also satisfies Holm). Holm-adjusted p values are reported.
Everything else is secondary or diagnostic, reported with raw t.

| verdict | definition |
|---|---|
| **PASS (report signal)** | P1 holds AND M1 beats the combined baseline M3 (paired day t ≥ 2.0) AND M1's mean AUC is above all 30 N1 refits AND bridge V1 gap ≤ −0.10R with day t ≤ −2.0 and still < 0 w/o its most negative session AND bridge V2 gap ≤ −0.05R with day t ≤ −2.0 and still < 0 w/o its most negative session, V2b same sign AND Brier skill > 0. Means only: show P(never-worked) as a report column and re-score the frozen fit forward once on sessions from 2026-12-28. |
| **PROMISING** | P1 holds, but M3, the null rank, the bridge or Brier fails. The label is rankable beyond geometry and beyond the setup's rate taken one at a time; it is not shown to add to both together, or not shown to reach R inside setups. Say which part failed. |
| **FAIL (mechanical)** | leg 1 holds but leg 2 or leg 3 does not: never-worked is predictable at entry only as far as the stop / cost geometry or the setup's own rate already tell. |
| **FAIL** | leg 1 does not hold. "No lift" is a valid result. |

No re-windowing, no added configuration and no change of label, threshold or bar to cross a line.

## 9. Skeptic checks (pre-listed; reported; none can upgrade a verdict)
1. **Leak audit:** each feature permuted within session on the OOS rows (`default_rng(0)`), re-predicted with the
   fold models; a feature that moves M1's mean AUC by more than 0.02 is examined for look-ahead. Missingness audit:
   never-worked rate with `tgt_r`, `stop_cost_r`, `spread_bps`, `setup_avg_prior` missing vs present, within session.
   Every feature bar ends at or before `t0`; every label bar starts at or after `t0` (asserted on every row).
2. **Label check:** P1 on `nw_bar` scored with the primary fit (no refit) next to M5; results by `n_label_bars`
   0 / ≥ 1; the L-RULE sensitivity.
3. **Geometry strata:** M1's per-session AUC inside thirds of `stop_pct` and of `mins_from_open` (within a third
   the geometry is nearly shared, so a pure geometry score ranks little).
4. **Splits:** before / from ARENA (2026-12-02); longs / shorts; Graveyard-journal lots dropped from scoring;
   entries at or after 15:00 dropped; the two early-close sessions (2026-11-27, 2026-12-24) dropped; split-repaired
   lots dropped.
5. **Overlap:** first lot per symbol-day-side only; t by symbol-day and by lot shown next to the day t.
6. **Bridge honesty:** the V2 gap of a flag built from the TRUE label (an upper bound that uses the future) next
   to M1's, so the size of what is on offer is known.

## 10. Limits (stated in advance)
- About 36 OOS sessions, one market stretch, 8 folds (the last is one session); ARENA changes the lot mix mid-window.
- Paper fills. Lots are a selected sample (only moments a setup fired) and overlap within a session.
- The journal MFE and the bar MFE are both coarse (1-minute / 5-minute extremes, entry-minute and part-bar effects).
- Never-worked lots are nearly all losers by construction, so a real flag should reach R; v0 found that these
  columns do not rank R. A pass on the label with no bridge is PROMISING at most.
- **Report only — never a skip rule or filter.** A flag that looks like "setup X should not enter when the score is
  high" is a live per-setup filter from a short sample and a gate on proven setups (guardrail STOP2 (2), rule 26:
  0 of 31 such conditions passed, 8 of 31 worse, −58.2R, research/crunch/w4_conditions/RESULTS.md). Any proposal
  going that way must flag this prior result and ask the owner first.

## 11. Builder specification
Files: `research/kestrel/model/v2_build_dataset.py` (imports the v0 / v1 functions; v0 / v1 files are never
edited), `research/kestrel/model/v2_train.py`, `research/kestrel/model/v2_results.json`, run folder
`research/kestrel/runs/2026-12-30-KM-never-worked/` with `results/` (tables, OOS metrics; no data). Dataset in
scratch only: `<scratch>/km02/ds_v2.parquet`; journals `<scratch>/km02/journals/`; bars `<scratch>/km02/bars/`.

`ds_v2.parquet`, one row per lot, sorted by `entry_time`:
- **ids:** `lot_id` (acct + ":" + trades.id), `strategy`, `family`, `symbol`, `acct`, `date`, `entry_time`;
- **features (inputs):** the 30 v0 `FEATURES` (`dist_vwap_atr` corrected) — nothing else is a model input;
  `fam_code` and `setup_nw_rate_prior` are made per fold in `v2_train.py`;
- **NWFORM ingredients:** `setup_nw_n_prior_j`, `setup_nw_k_prior_j`, and the same with `_bar` and `_pct`;
- **labels:** `mfe_r_j`, `mfe_missing`, `mfe_bar_r`, `mfe_bar_wide_r`, `n_label_bars`, `mfe_pct`, `nw_j`, `nw_bar`,
  `nw_pct`, `nw` (the primary after L-RULE), `primary_label` (its name);
- **outcome / audit (never inputs):** `r` (LR8), `r_gross`, `mae_r_j`, `exit_reason`, `exit_time`, `hold_min`,
  `entry`, `stop`, `target`, `exit`, `stop_dist`, `prev_close`, `px_factor`, `split_fix`, `dist_vwap_atr_v0`,
  `feat_bar_end`, `first_label_bar_start`.
- `r_dm` (setup-demeaned R) is NOT in the dataset: `v2_train.py` computes it per fold from training rows only.
- The builder writes BUILD_CHECKS.md (row identity with v0 keys and `r`, coverage, L-RULE counts and decision,
  label agreement, basis repairs, the date fence) before `v2_train.py` is run. It may report label counts and the
  L-RULE tables; it does not cross the label with features, setups or R.
