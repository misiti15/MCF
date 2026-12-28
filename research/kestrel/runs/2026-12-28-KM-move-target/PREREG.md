Educational only — not financial advice

# KM-01 — Kestrel-M v1 "predict the move, not R": pre-registration (2026-12-28)

Written and pushed BEFORE any target statistic or score was computed. Only schemas, row counts, feature coverage,
bar-cache shape and fold sizes were inspected. Research only, report-only: no order, filter, gate, size, setup, exit,
config or workflow change follows from this run, whatever the result.

## 1. Question
Kestrel-M v0 (research/kestrel/model/, 2026-12-26) found that MCF's entry-time features do not rank a lot's R after
costs (per-session Spearman +0.015, day t 0.59, Live). **Does the same feature set rank the signed after-entry MOVE
of the stock (30 / 60 minutes, prior-day ATR14 units) on the same Live lots?** And if it does, does that ranking carry
over to realised LR8 R, or is it lost between the move and the payoff?

## 2. Mechanism (plain English)
R is the move seen through a stop, a target, a time exit and costs. A stop turns every bad path into about −1R no
matter how bad; a target caps every good path; a trade that is right about direction but wiggles through its stop
first books a full loss; costs take the same bite from a small win as from a big one. The payoff is close to a coin
with fixed faces, so a feature that knows something about the *size and direction of the path* can be invisible in R
(v0's p_win found win RATE but not R). The move at a fixed horizon is continuous and has no geometry in it. If the
entry knows anything, it should show there first. The SIZE of the move is already forecastable (KQ-01, direction-free),
so only the SIGNED part counts as new here: a score that only ranks |move| is not lift.

## 3. Source and unit (never blended)
- **Live only.** Every closed lot, run 1, kind paper, all ten journals incl. Graveyard (as data, not a verdict),
  identical signals once (DECAY-1222 convention, key strategy|symbol|date|HH:MM, first account in BRANCHES order):
  47,822 lots, 306 setups, 57 sessions 2026-10-06..2026-12-24. Fills are paper fills.
- Dataset = the v0 dataset rebuilt 2026-12-28 by `research/kestrel/model/build_dataset.py` (unchanged), plus label-side
  columns from the same `load_trades` rows: `entry` (journal entry fill price), `stop`, `exit`, `exit_time`,
  `prev_close`. New builder `research/kestrel/model/v1_build_dataset.py` must assert row identity with v0 (same
  47,822 keys, same `r` to 1e-9). Entry-time features come from `signals.info` exactly as v0 (never `trades.meta`).
- Bars: cached Alpaca SIP 5-minute bars (`cache/m5.parquet`, split-adjusted) and daily bars (`cache/daily.parquet`).
  No new pulls expected. Labels are returns measured on bars ("Live lots + bars"), **not a simulator**: no alternative
  stop, target or time exit is simulated anywhere in this run (rule 31 / ENG1-A).
- No session after 2026-12-24 is read (reserved for KM-09). The locked block 2024-11-01..2025-02-28 is never read.
- Costs: the comparison target is `r` = `mcf.costs.cost_r_lr8` (LR8 basis on every row).

## 4. Targets (labels only; never features)
Notation per lot: `t0` = `entry_time` (ET, full timestamp), `side` = +1 long / −1 short, `P_ref` = `entry` (the lot's
entry fill, so entry slippage is inside the move), `ATR$` = `atr_pct_prior / 100 × prev_close` (v0's prior-day ATR14,
days strictly before the session, min 5 days), `stop_dist` = |entry − stop|.

- **Session close** `C` = 16:00 ET; on the NYSE early-close sessions **2026-11-27 and 2026-12-24, C = 13:00 ET**.
- **Usable label bars** for a lot = the 5-minute bars of (symbol, date) with `bar_end = timestamp + 5 min`,
  `bar_end > t0` and `bar_end ≤ C` (the cache's 16:00-start bar and anything after C is never used).
- **P(t0+H)**, H ∈ {30, 60} minutes = close of the LAST usable label bar with `bar_end ≤ min(t0 + H, C)`.
- `trunc_H` = 1 when `t0 + H > C` (the window is cut at the close; the close is used). Kept in the main numbers,
  dropped in a sensitivity (§9).
- `stale_H` = 1 when that last bar ends more than 15 minutes before `min(t0 + H, C)` (thin name; the last trade price
  is carried). Kept, flagged, count reported.
- **Missing**: no usable label bar with `bar_end ≤ min(t0+H, C)`, or `ATR$` / `stop_dist` not finite or ≤ 0 → target
  NaN. NaN-target rows are left out of that target's training and scoring; the count is reported per target.
- The move is the stock's path whatever the lot's own exit did (a lot stopped after 4 minutes still gets its
  30 / 60-minute move).

| name | definition | role |
|---|---|---|
| `move30_atr` | side × (P(t0+30) − P_ref) / ATR$ | secondary target |
| **`move60_atr`** | side × (P(t0+60) − P_ref) / ATR$ | **primary target** |
| `move60_r` | side × (P(t0+60) − P_ref) / stop_dist (no costs) | secondary target, R units |
| `r` | realised LR8 R after costs (v0's target) | comparison target (the bridge) |
| `r_gross` | side × (exit − entry) / stop_dist | decomposition only (§8) |
| `move60_atr_adj` | side × [(P(t0+60)/P_ref − 1) − (SPY(t0+60)/SPY(t0) − 1)] × P_ref / ATR$ | diagnostic target (§9), no beta |

SPY(t0) = close of the last SPY bar with `bar_end ≤ t0` (none → SPY's first open of the day); SPY(t0+60) = close of
the last SPY bar with `bar_end ≤ min(t0+60, C)` and `bar_end > t0` (none → NaN).

## 5. Features, validation, hyper-parameters — exactly v0
- **Features:** `FEATURES` imported from `build_dataset.py` (30 columns) + `fam_code` (top-40 families by row count
  over the whole dataset, rest "other", native categorical; `prep()` of train.py unchanged). Nothing added, nothing
  removed, the R-based setup-form features included as they are. The only change v0 → v1 is the target.
- **Walk-forward by session date:** expanding window, MIN_TRAIN 20 sessions, BLOCK 5, PURGE 1 (train = days[:s−1],
  test = days[s:s+5], s = 21, 26, …). OOS = 36 sessions 2026-11-04..2026-12-24, 34,811 lots, 8 folds — the same
  folds and the same OOS rows as v0. Every OOS row gets every score (features do not depend on the target).
- **HP (fixed, no tuning):** HistGradientBoostingRegressor, learning_rate 0.05, max_iter 200, max_leaf_nodes 15,
  min_samples_leaf 200, l2_regularization 1.0, early_stopping False, random_state 0; sklearn 1.10.0.
- **Training-target clipping (set before seeing any distribution):** `move30_atr`, `move60_atr` clipped to
  **[−2, +2] ATR**; `move60_r` and `r` clipped to **[−3, +3] R**. All scoring uses unclipped targets.

## 6. Configurations (counted): 6 model fits + 5 baselines = 11
| id | score column | what | role |
|---|---|---|---|
| M1 | `mhat30` | HGB regressor on move30_atr | secondary |
| **M2** | **`mhat60`** | HGB regressor on move60_atr | **primary** |
| M3 | `mhat60r` | HGB regressor on move60_r | secondary |
| M4 | `r_hat` | v0 regressor re-fit on r (all rows, clip ±3) | reference; must reproduce v0 (per-session Spearman vs r +0.015 ± 0.005, else stop and find out why) |
| M5 | `mhat60_noform` | M2 without the 6 setup-form features (FORM list of train.py) | diagnostic, decides nothing |
| M6 | `mhat60_shuf` | M2 trained on move60_atr permuted within each training session (default_rng(0)) | null / leak diagnostic, decides nothing |
| B1 | `b_setup_move` | setup's prior mean move_H (ATR), from lots of the same setup whose label window end `min(t0+H, C)` is strictly before this lot's `t0` (any earlier session or earlier the same day); no prior lot → mean of the fold's training rows. H matches the target scored (60 for the primary). | baseline |
| B2 | `rand` | random scores, 20 seeds from default_rng(0), reported as a range | baseline |
| B3 | `r_hat` as a score for the move | M4's output scored against the move targets | baseline |
| B4 | `b_setup_avg` | v0: setup's prior avg R (unknown → training mean R) | R baseline for the bridge |
| B5 | `b_shrunk` | v0: C3-BAR2 shrunk prior | R baseline for the bridge |

No other fit, horizon, clip, feature set or HP is tried. Anything added after this push is labelled "post-hoc,
not pre-registered" and decides nothing.

## 7. Metrics (out-of-sample blocks only; functions = train.py's, with the target column as a parameter)
For a score S and a target Y:
- **Per-session Spearman:** sessions with ≥ 20 lots having S and Y and > 1 distinct S; `scipy.stats.spearmanr`;
  report the mean, **day-clustered t** = mean / (sd(ddof 1) / √n) over sessions, share of sessions > 0, and the
  pooled Spearman.
- **Top-decile gap:** within a session (≥ 20 lots), top = S ≥ the session's 0.9 quantile of S, rest = below; gap =
  mean Y(top) − mean Y(rest); report mean gap, day t, gap without the best session (best = largest top-decile sum
  of Y), top decile's avg Y, avg Y w/o best session, best-session share (when the total is positive).
- **Move tests** (Y = the model's own target): M1, M2, M3, M5, M6, B1, B2, B3.
- **Bridge** (Y = realised LR8 `r`, all 34,811 OOS lots): for `mhat60` (and `mhat30`, `mhat60r` as secondary):
  per-session Spearman + day t, top-decile R gap + t + w/o best session, **top-decile avg R, avg R w/o best day,
  best-day share, day-clustered t of the top decile's per-session mean R, avg R w/o top 2 days**; paired per-session
  Spearman difference **`mhat60` − `r_hat`** (mean, t) and vs B4, B5 (mean, t).
- **Descriptive (no config, no verdict):** pooled OOS mean of move30_atr / move60_atr / move60_r with day t, w/o best
  day and best-day share ("is the average signed move after entry above zero"); the same by family only for families
  with ≥ 15 active days AND ≥ 30 lots, listed alphabetically, never ranked by raw average (rule 33), no per-setup
  verdict (early-kill guardrail).

## 8. Tests and pass bar
**The ONE primary test (P1):** mean per-session Spearman of `mhat60` vs `move60_atr` over the OOS sessions > 0,
one-sided t test, df = sessions − 1.
**Multiple testing:** family of 3 confirmatory move tests {P1 = M2, P2 = M1 vs move30_atr, P3 = M3 vs move60_r},
family-wise α = 0.05 one-sided. P1 is judged at the **Bonferroni level α/3 whatever P2 and P3 do: one-sided
p ≤ 0.0167, i.e. day t ≥ 2.22 with 36 sessions** (t.isf(0.05/3, 35) = 2.215). P2 and P3 are reported with Holm
step-down over the three (ordered p vs 0.0167 / 0.025 / 0.05; t 2.22 / 2.03 / 1.69 at 36 sessions). Everything else
(bridge, diagnostics, sensitivities) is reported with raw t and decides only what is written below.

**Robustness condition R1 (confound guard):** `mhat60` vs `move60_atr_adj` (SPY-adjusted) per-session Spearman > 0
with day t ≥ 2.0.

**Bridge bar (PLAN.md §7 items 1-3 and 5 applied to `mhat60` on realised LR8 r; item 4 Brier does not apply, no
classifier):**
1. per-session Spearman vs r > 0, day t ≥ 2.0;
2. top-decile − rest gap ≥ +0.10R per lot, day t ≥ 2.0, still > 0 without the best session;
3. beats BOTH setup baselines B4 and B5 on per-session Spearman vs r, paired t ≥ 1.5;
5. top decile's total R > 0 and its best-session share < 50%;
plus **6.** paired per-session Spearman difference `mhat60` − `r_hat` (vs r) > 0 with t ≥ 1.5.

| verdict | definition |
|---|---|
| **PASS (report signal)** | P1 passes AND R1 holds AND bridge items 1, 2, 3, 5, 6 all hold. Means only: show the score as a report column and re-score it forward once (KM-09). |
| **PROMISING** | P1 passes AND R1 holds, but the bridge fails. The move is rankable; it does not convert to R after costs. Then the report must say what the gap is made of (below). |
| **FAIL (market drift only)** | P1 passes but R1 fails: the score is side × market drift, not a stock-level read. |
| **FAIL** | P1 does not pass: the move is not ranked. "No lift" is a valid result. |

**Gap decomposition (run only if P1 passes; descriptive):** top decile by `mhat60` vs rest, per-session means in R
units for the same lots: (a) `move60_r` gap, (b) `r_gross` gap, (c) `r` gap. **Geometry = (a) − (b)** (what the lot's
own stop / target / exit timing did to the 60-minute move), **costs = (b) − (c)**. Also the exit-reason mix and the
median holding time (exit_time − entry_time) of top decile vs rest. Observed lots only; no alternative exit is
simulated or proposed (giveback_1119 FAIL; STOP2 (3)).

## 9. Skeptic checks (pre-listed; all reported, none can upgrade a verdict)
1. **Permutation leak audit:** for each feature, permute it within session on the OOS rows (default_rng(0)),
   re-predict with the fold models, recompute P1's mean per-session Spearman; any single feature that removes more
   than 0.03 is examined for look-ahead before any conclusion (the v0 leak was found this way).
   **Missingness audit:** for tgt_r, stop_cost_r, setup_avg_prior, setup_last10_prior, fam_avg_prior — mean
   move60_atr and mean r, missing vs present, within session. **Null fit:** M6 must sit inside the random range.
2. **Label / training overlap:** labels end at the session close and the purge is one full session, so no label
   window can cross into a test block; feature bars end at or before t0 and label bars end strictly after t0 —
   asserted in code (max feature bar_end ≤ t0 < min label bar_end) on every row.
3. **Overlapping lots:** session clustering is the headline. Also (a) collapse to one row per symbol-day-side (mean
   score, mean target) and recompute P1 over sessions with ≥ 20 such rows; (b) keep only the first lot per
   symbol-day-side and recompute P1.
4. **Trend / market-drift confound:** R1 above; P1 recomputed within longs only and within shorts only (within a
   side the market's drift is shared, so a side × drift score ranks nothing); share of the top decile that is long,
   per session, next to SPY's same-session open-to-close return.
5. **Size-only check (KQ-01):** per-session Spearman of `mhat60` vs |move60_atr|, and of |`mhat60`| vs |move60_atr|,
   next to P1. If the score ranks |move| but P1 fails, that is KQ-01 re-found, not lift.
6. **Late entries / truncation:** P1 and the bridge with (a) lots entered at or after 15:00 dropped, (b) all
   `trunc_60` = 1 lots dropped, (c) the two early-close sessions dropped, (d) `stale_60` = 1 lots dropped.
7. **Rule-change split:** P1 and bridge item 1 for OOS sessions before 2026-12-02 vs from 2026-12-02 (ARENA).
8. **Graveyard as data:** P1 with Graveyard-journal lots dropped from scoring (training unchanged).
9. **Horizon agreement:** sign and size of M1 vs M2 results; a pass at one horizon with the opposite sign at the
   other is called out as fragile.

## 10. Limits (stated in advance)
- 36 OOS sessions, one market stretch (2026-11-04..12-24), 8 folds; the last fold is one session.
- **Rule-change context:** ARENA from session 2026-12-02 (1R = 0.125% equity, −2R per-setup stop on closed R in every
  account, −20R halt, SHOCK-V, cost filter 0.15R; ledger 2026-12-02-arena-*) sits inside the OOS window; LR8 costs
  effective 2026-11-12 (LR8 basis applied to every row); earlier sizing / stop / filter changes per
  research/ledger.jsonl. The mix of lots that exist at all (latch, halt, burst brake) changes with these rules; the
  move label itself does not depend on them.
- Paper fills; `P_ref` is a paper entry fill. 5-minute closes, so the horizon is accurate to within 5 minutes.
- The lots are a selected sample (only moments a setup fired); nothing here says anything about names not traded.
- Setup-form features are R-based and unchanged; a move-based form feature would be a new configuration (not run).
- **Report-only.** No filter, gate, skip rule, exit or size change is proposed from this run. A result that looks
  like "setup X should only trade when the score is high" is a live per-setup filter from a short sample (rule 26
  STOP2 (2): 0 of 31 passed, 8 of 31 worse, −58.2R, research/crunch/w4_conditions/RESULTS.md) and a gate on proven
  setups: any PROPOSALS line going that way must flag this prior result and ask the owner first.

## 11. Files
`research/kestrel/model/v1_build_dataset.py`, `v1_train.py` (new; v0 files untouched); this folder: `PREREG.md`,
analyst notes, `results/v1_results.json`, skeptic notes, `NOTES.md`. Data, bars and OOS parquet stay in scratch.
