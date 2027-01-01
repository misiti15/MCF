Educational only — not financial advice

# KM-04 — Kestrel-M v4 "2-year pretraining": pre-registration (2027-01-01, run 2027-01-01-00 KM)

Written and pushed BEFORE any 2-year lab trade was built and before any outcome number of this run (R, rank skill,
gap, Brier) existed. The author read only code, published results and DISPATCH.md (lot / setup COUNTS, no outcome
crossed with a feature or score). Nothing below may be changed after the first score; anything added later is
labelled "post-hoc, not pre-registered", counted, and decides nothing.

**Report only.** Whatever the result, no order, filter, gate, skip rule, size, setup, exit, config or workflow
change follows from this run. A trade score is never a live per-setup filter (rule 26, STOP2) and a 2-year result
is never a pass for a setup (rule 26: "2-year meets parent"). No per-setup number here is a verdict on a setup.

## 1. Question
REGISTRY row KM-04: **if the trade scorer is also trained on 2-year-backtest lab trades of the live setups, does it
rank Live lots better than the same scorer trained on Live lots only?**

## 2. Mechanism (plain English), why it may fail, falsifier
**Why it could work.** A Live training fold holds 13,000-40,000 lots from 20-56 sessions of one market stretch
(Oct-Dec 2026). The same setups' rules, run by the lab bench over about 840 earlier sessions (2023-01..2024-10 and
2025-04..2026-10-05), give an expected 500,000-700,000 labelled lots: 10-50 times more, across several market
regimes. If "which surroundings make a setup's trigger pay" (gap, room left in the day's range, participation,
tape, stop / target shape) is a stable property of the setups, 57 sessions are too few to learn it and the lab
trades are enough.

**Why it may not (prior evidence, source-labelled).**
- **Live, Kestrel-M v0-v3** (OOS 36 sessions, 34,811 lots, avg −0.131R, day t −4.14): per-session rank correlation
  v0 +0.015 (t 0.59), v0 without setup form +0.027 (t 1.12), v1 +0.027 (t 1.24); v2 AUC 0.598 = geometry alone
  0.600; v3 inside setups +0.018 / +0.023 (t 1.40 / 1.92). The only signal so far is entry friction (geometry +
  cost control +0.043, t 4.51), and its two quote columns cannot be built on history (section 4).
- **2-year backtest, round5 bench, LIVE-L costs:** a gate trained AND scored on the bench itself reached AUC
  0.485-0.526 and +0.03..+0.04R over a random gate, mostly by picking cheaper trades. Net R per trade: FIT −0.007
  (gross +0.113), CHECK −0.051 (gross +0.061), selection-clean T2 −0.121 (gross +0.019); per-setup gross
  correlation FIT vs T2 0.08.
- **2-year backtest vs later Live, setup level (SRCV1, src_value):** Spearman +0.04 [−0.47, +0.60] over 15 setups,
  optimistic by +0.06..+0.09R, weight 0 for records.
- **Engine mismatch:** 2-year replay vs Live matched 79.4% of trades with 34.8% extra and +0.031R optimism; the lab
  bench has never been matched to Live lot by lot and cannot be here (no shared dates). Bench fills are bar closes;
  Live fills are paper fills under slots, latches and halts.

**Falsifier.** The mechanism is wrong, or too small to see at this sample, if the pooled model (PL) does not rank
Live lots better than the Live-only model (L) on the 36 out-of-sample sessions, or if its lift sits inside the
shuffled-lab-label refits, or is cost arithmetic only (section 8). "No lift" is a valid verdict and is the
expected one given the priors.

## 3. Data and source labels (never blended in one number)
| source | role | rows | label basis |
|---|---|---|---|
| **Live** (paper fills) | **the ONLY scoring population**; training rows for L, PL, PS | every closed lot of the ten journals incl. Graveyard (as data), run 1, identical signals once = the v3 dataset, rebuilt unchanged by `v3_build_dataset.py`: expected 47,822 lots / 306 setups / 57 sessions 2026-10-06..2026-12-24 | `r` = R after **LR8** costs (`mcf.costs.cost_r_lr8`, `trades.meta` handed for costing only); entry-time fields from `signals.info` only |
| **2-year backtest** (round5 lab bench engine: entry at the signal bar's close, stop = geom × 0.25 daily ATR, 5-minute walk, stop first, flat 15:55, no slots / latch / halt) | **training only**, down-weighted, always its own column; never scored, never in a Live average | lab trades of the Live-traded setups that pass the bench's coverage test (`inventory_v4.csv`, expected 208 setups), lab universe `research/lab_symbols.txt` (1,226 symbols), blocks **P0 = 2023-01-03..2024-10-31** and **P1 = 2025-04-01..2026-10-05** | `r` = gross R in stop units − **LIVE-L** cost (`research/steady_1201/round4/common.livel(price, w_bps, kind == 1)`, cells `research/primshorts_1126/cells_live.json`); `r_gross` kept |

- **Fences (asserted in every script).** Live: SQL and ET entry date ≤ 2026-12-24 (sessions from 2026-12-28 are
  reserved for KM-09 / 11 / 17 / 19 and stay unread). Lab trades: date in P0 or P1, all strictly before
  2026-10-06. **Locked block 2024-11-01..2025-02-28: no bar requested, no trade built, no row read.** Bar pulls:
  2022-10-03..2024-10-31 and 2025-03-03..2026-10-05 (5-minute and daily), plus the v3 Live pull.
- Lab costs are NOT LR8 (`cost_r_lr8` needs journal fills). Every lab number is labelled "2-year backtest, bench
  engine, LIVE-L". Lab label levels by block are reported beside Live, never averaged with it.
- **Rule-change context (printed with every figure):** ARENA from session 2026-12-02 sits inside the OOS window
  (expected 19 sessions before, 17 from; both halves reported; at 17 sessions the two-sided 5% line for a day t is
  2.12). LR8 basis on every Live row (LR8 effective 2026-11-12). Lab trades use the config blocks of the build
  commit (2027-01-01) for every year; Live lots traded under the blocks of their day. LIVE-L was calibrated on Live
  trades 2026-10-14..11-25, i.e. inside the Live window (section 8 control).

## 4. Shared feature set: 19 inputs, built the same way in both sources
| group | columns |
|---|---|
| geometry at the DECISION + clock + side (6) | `stop_pct_dec`, `stop_atr_dec`, `tgt_r_dec`, `log_price_dec`, `mins_from_open`, `side` |
| stock and market state (13) | `gap_pct`, `gap_atr`, `atr_pct_prior`, `log_adv`, `ret5d_prior`, `dist_vwap_atr_dec`, `from_open_atr`, `range_pos`, `range_so_far_atr`, `or_pos`, `rvol_so_far`, `spy_vs_open`, `spy_vs_0950` |

= v3's 24 inputs minus the five that cannot be built on history. Every one of the 9 fitted estimators uses exactly
these 19 (PS adds the frozen P score as a 20th). No setup id, family code, account, symbol, setup form or source
flag is a model input (asserted).
- **Left out of every fit** (no honest lab counterpart): `spread_bps`, `stop_cost_r` (decision quotes; none on
  history); `day_lots_before`, `setup_lots_today_before`, `sym_lots_today_before` (crowding: the bench has no
  accounts, slots or latch; also session-path columns, V3 correction); the six setup / family running-record
  columns; the five fill-built v0 columns; journal `mfe_r`.
- **V3 corrections followed.** (1) Geometry is the decision-time version (`*_dec`; lab: the signal bar's close is
  the reference price). (2) Cost-tied columns: the two quote columns are out, but `log_price_dec` and
  `stop_pct_dec` still fix the LIVE-L cost of a lab lot exactly, so a lab-trained fit can learn a cost table;
  section 8 carries the cost-arithmetic controls (gross reads, the no-fit cost score B4, the gross-label fit PG).
  (3) The two SPY-drift columns and the clock are session-path columns: legitimate for the pooled per-session
  measure (lots of many setups and both sides), NOT interpretable as a level inside (setup, session) cells; the
  within-cell secondary S4 is therefore a paired difference between two fits that carry the same columns, with
  the order-neutral form beside it. (4) Win-rate gap and |R| rank beside every R gap. (5) Session-clustered t only.
  (6) Minimum detectable effects from fitted scores, not random scores. (7) Graveyard-journal lots split out.
- **Approximate parity, stated:** `mins_from_open` (lab: 5-minute grid, 09:50-15:00); stop columns (lab: pure
  0.25-ATR geometry; Live also carries stop-floor / spread-floor rules); `tgt_r_dec` (nominal; missing for hold
  geometries as for Live lots without a target); price and VWAP distance (bar close vs decision quote).
- **Domain-shift check (diagnostic, no outcome, decides nothing; in BUILD_CHECKS.md before any fit):** per
  feature and per block (Live / P0 / P1): missing share, quantiles 1 / 5 / 25 / 50 / 75 / 95 / 99, standardised
  mean difference and KS distance vs Live; and a **source classifier** (PLAN.md section 8 trees, the 19 inputs,
  Live rows vs an equal-size random lab sample `default_rng(9000)`, 5 folds grouped by session date): its AUC and
  each input's permutation share. A high AUC is a warning printed with the results; it changes no configuration.

## 5. Walk-forward on Live (identical to v0-v3)
Expanding window by session date; 20 training sessions; 1-session purge; 5-session test blocks (train =
days[:s−1], test = days[s:s+5], s = 21, 26, …). Expected OOS: 36 sessions 2026-11-04..2026-12-24, 8 folds, 34,811
lots. All lab trades end on 2026-10-05, before the first Live session, so a lab-only fit is trained once and is
out of sample on every Live session. Scoring uses the true, unclipped Live `r`.

**Model settings (PLAN.md section 8, unchanged, untuned):** `HistGradientBoosting` regressor / classifier,
learning_rate 0.05, max_iter 200, max_leaf_nodes 15, min_samples_leaf 200, l2_regularization 1.0, early_stopping
False, random_state 0; missing values native; no categorical input. Regressor target = clip(`r`, −3, +3) of the
row's own source basis; classifier target = `r` > 0.

## 6. Configurations (counted): 7 training recipes (9 estimators) + 4 baselines + 2 nulls = 13
| id | trained on | output | role |
|---|---|---|---|
| **L** | Live rows of the fold | `r_hat_L`, `p_win_L` | **reference** = the v0 recipe on the shared 19 inputs |
| **P** | all lab rows (P0 + P1), once, frozen | `r_hat_P` | transfer, lab only (secondary S1) |
| **PL** | Live rows of the fold + all lab rows, weights below | `r_hat_PL`, `p_win_PL` | **primary transfer configuration** |
| **PS** | Live rows of the fold, 19 inputs + `r_hat_P` as a 20th | `r_hat_PS` | transfer, stacked (secondary S2) |
| P0 | lab rows of block P0 only, once | `r_hat_P0` | diagnostic: selection-clean, older; decides nothing |
| P1 | lab rows of block P1 only, once | `r_hat_P1` | diagnostic: recent, overlaps the period the setups were chosen on; decides nothing |
| PG | as P, target = clip(lab `r_gross`, −3, +3) | `r_hat_PG` | diagnostic: lab labels without the LIVE-L cost table; decides nothing |
| B1 | no fit | setup's prior avg R on Live (`setup_avg_prior`, unknown → training mean) | PLAN.md baseline |
| B2 | no fit | C3-BAR2 shrunk avg on Live (`setup_shrunk_prior`) | PLAN.md baseline |
| B3 | no fit | random scores, 20 seeds `default_rng(5000 + i)` | PLAN.md baseline (range) |
| B4 | no fit | minus the LIVE-L stop-cell cost evaluated on the Live lot's decision price and stop width (`-livel(ref, w_bps, kind=1)`, kind 1 = stop cell) | cost-table control for section 8 |
| N1 | PL regressor with the lab target permuted over ALL lab rows (Live targets untouched), 30 refits, `default_rng(7000 + i)`, all 8 folds | null for the primary contrast |
| N2 | P regressor with the lab target permuted over all lab rows, 30 refits, `default_rng(8000 + i)` | null for S1 |

- **PL weights (ONE rule, fixed):** Live lot weight 1; lab lot weight w = min(0.2, N_live_train(fold) / N_lab), the
  same for every lab row: the lab rows together weigh as much as the fold's Live rows, and never more than 0.2 per
  lot (PLAN.md section 2). Expected w ≈ 0.02-0.06.
- **PL regressor target is centred by source:** clip(`r`) minus the mean clipped `r` of that source's training
  rows (one constant per source per fold), so the fit is not paid for separating a lab row from a Live row by its
  label level. Rank metrics are unchanged by a constant. The PL classifier uses `r` > 0 as is.
- Fits: L 16, P 1, PL 16, PS 8, P0 / P1 / PG 3, N1 240, N2 30 = 314. No other feature set, weight, target, block,
  window, threshold or hyper-parameter is tried.
- **Fallback, fixed now:** if block P0 cannot be built (pull stopped at the 09:20 ET cut-off), P = P1 rows only,
  configurations P0 and P1 are dropped (11 counted), every lab line says "P1 only, selection-contaminated", and the
  best possible verdict is PROMISING.

## 7. Metrics (Live OOS sessions only; the session is the error unit)
Day t = mean / (sd(ddof 1) / √n) over sessions; one-sided p from the t distribution, n − 1 df.
- **ρ_d — per-session rank correlation** (v0 definition): Spearman of the score with LR8 `r` over all scored Live
  lots of session d (sessions with ≥ 20 lots and a non-constant score). Mean, day t, share of sessions > 0, mean
  w/o the best 1 / 2 sessions, both ARENA halves.
- **Paired contrast D_d(A, B) = ρ_d(A) − ρ_d(B)**: mean, paired day t, 95% range, w/o the best 1 / 2 sessions,
  both ARENA halves, sessions after 2026-11-25, and the same against Live `r_gross`.
- **Top-decile gap** (v0 definition): per session, lots with score ≥ its 0.9 quantile vs the rest; mean gap in R
  per lot, day t, gap w/o the best session and w/o the top 2. Beside it (V3 correction): the win-rate gap and the
  per-session rank correlation of the score with |r|.
- **Within-cell rank skill** (KM-03 P-RHO): cells = (setup, session) with ≥ 5 lots and a non-constant `r`;
  session value = lot-weighted mean of cell Spearman; sessions with ≥ 3 cells holding ≥ 30 lots; raw and
  order-neutral (entry order taken out, KM-03 Addendum A1).
- **Brier:** p_win vs `r` > 0; skill vs the fold's Live training base rate; per-session Brier difference.
- **Required columns for every group of lots cited** (top decile, rest, matched subset, each lab block): lots,
  sessions, avg R, **avg R w/o best day, avg R w/o top 2 days, best-day share, day-clustered t**
  (`mcf/analytics/robust.py` form), source-labelled.
- **Populations:** headline = **all Live OOS lots** (comparable with v0-v3). Beside it, deciding nothing: the
  **matched subset** (setup in `inventory_v4` with ≥ 1 lab row AND symbol in the lab universe; expected 24,098
  OOS lots) and its complement; longs / shorts; Graveyard-journal lots out; P's ρ_d on all 57 Live sessions.

**Power (stated before any score).** With 36 sessions the effect found 4 times in 5 is 2.88 × the standard error.
Published per-session SDs, Live: a single score's ρ_d 0.125-0.154 (v0 `p_win`, setup avg, no-form, `r_hat`:
standard error 0.021-0.026) → **detectable ρ_d ≈ 0.060-0.074** (0.047-0.058 for P on 57 sessions); a paired
difference of two unrelated scores 0.20-0.21 (v0 model − baselines) → 0.10; two fits sharing inputs and rows are
closer (v3 within-cell: paired SD 0.084 vs 0.057-0.078 single), so the **primary contrast is expected to detect
a difference of about 0.05-0.07** and no smaller. Rank skills seen so far are 0.015-0.045: a true lift of 0.03
would be found only about 1 time in 4 to 2 in 5. Top-decile gap SD 0.33R (v0) → detectable 0.16R; a true +0.10R
gap passes its bar less than half the time. Within-cell: 0.035 single (V3), about 0.040 paired. The run prints its
own minimum detectable effect first (from the paired SD of D_d(PL, L) and from the sd of the 30 N1 refits). **A
FAIL is read as "not shown at this sample size" unless the 95% range of the contrast excludes +0.03.**

## 8. Tests and verdicts (fixed)
**Primary test (ONE): mean D_d(PL, L) > 0 with paired day-clustered t ≥ 2.0** on `r_hat`, all Live OOS lots,
LR8 `r`, 36 sessions. No correction (one test).

**Secondaries (Holm over these five one-sided p values at 0.05; each also needs its own bar):**
| id | test | bar |
|---|---|---|
| S1 | P alone vs 0: mean ρ_d(P), 36 OOS sessions | > 0, day t ≥ 2.0 |
| S2 | stacked vs Live-only: mean D_d(PS, L) | > 0, paired day t ≥ 2.0 |
| S3 | top-decile minus rest gap of `r_hat_PL` | ≥ +0.10R per lot, day t ≥ 2.0, > 0 w/o the best session |
| S4 | within-cell rank skill, PL − L, paired | > 0, paired day t ≥ 2.0, and > 0 in the order-neutral form |
| S5 | Brier: per-session Brier(`p_win_L`) − Brier(`p_win_PL`) | > 0, paired day t ≥ 2.0 (Brier skill of each vs the base rate shown) |

**Cost-arithmetic controls (V3 correction; can only downgrade):** (i) mean D_d(PL, L) against Live `r_gross` > 0;
(ii) mean D_d(PL, B4) > 0 (PL ranks better than the LIVE-L cost table alone). PG and the "sessions after
2026-11-25" read (LIVE-L calibration ended 11-25) are shown beside them.

| verdict | definition |
|---|---|
| **INFRA** | the comparison cannot be run as registered: lab dataset < **150,000** lots, or < **250** lab sessions, or < **120** setups with ≥ 30 lab lots AND ≥ 1 Live OOS lot, or those setups hold < **50%** of Live OOS lots, or any of the 19 inputs except `tgt_r_dec` is missing on > 30% of lab rows, or the Live rebuild differs from 47,822 lots / 306 setups / 57 sessions by more than 0.5% without an explained cause, or a fence assertion fails. Decided from BUILD_CHECKS.md (counts only) BEFORE any fit; no model is then scored. |
| **PASS (report signal)** | the primary holds AND mean ρ_d(PL) > 0 with day t ≥ 2.0 AND mean D_d(PL, L) is above all 30 N1 refits AND it stays > 0 w/o the best session, w/o the top 2 sessions, in both ARENA halves and on sessions after 2026-11-25 AND both cost-arithmetic controls hold AND S3 holds at its bar with a win-rate gap > 0 and (when the top decile's R is positive) a best-session share < 50% AND PL beats B1 and B2 (paired t ≥ 1.5, PLAN.md §7.3). Means only: show the score as a report column and re-score the frozen fit once on sessions from 2026-12-28 (a new REGISTRY row). Never a filter, gate or size. |
| **PROMISING** | the primary holds, is above all 30 N1 refits and both cost-arithmetic controls hold, but another PASS condition fails; OR the primary does not hold but S1 (above all 30 N2 refits) or S2 holds after Holm. Say which. Means only: a forward re-score row in REGISTRY. |
| **FAIL (cost arithmetic)** | the primary holds on LR8 `r` but a cost-arithmetic control fails: the lab trades taught a cost table, not which trades pay. |
| **FAIL** | none of the above: 2-year pretraining gives no lift over Live-only training at this sample. |

The PLAN.md section 7 ship bar (5 legs) is printed for L and PL as a table; it adds no test. P0, P1, PG, B1-B4,
the matched subset and every split are descriptive: none can earn or upgrade a verdict; a diagnostic that looks
better than the primary is post-hoc material for a new REGISTRY row. No re-windowing, no added configuration, no
change of weight, bar or threshold to cross a line.

## 9. Skeptic checks (pre-listed; none can upgrade a verdict)
1. **Leak:** every feature bar ends at or before the entry time (both sources, every row); lab features rebuilt
   after deleting all later bars are identical; no lab row on or after 2026-10-06 or in the locked block; Live
   quote fields equal `signals.info`; no identity / form / source column in any fit; N1 and N2 centred on zero.
2. **Cost:** the cost-arithmetic controls; PL and P read on Live `r_gross`; PG vs P; sessions after 11-25.
3. **Selection:** P0 vs P1 (ρ_d and paired); lab label level by block (2-year backtest, LIVE-L) beside the
   round5 published levels.
4. **Coverage:** matched subset vs complement; setups without a config block (late GEN) and symbols outside the
   lab universe named as uncovered, not as failures.
5. **Concentration and splits:** w/o best 1 / 2 sessions; ARENA halves; longs / shorts; Graveyard-journal lots
   out; early-close sessions 2026-11-27 and 2026-12-24 out; twins collapsed (one lot per `twin_key`).
6. **Statistics:** lot-level and symbol-day t shown beside the day t and labelled overstated; Holm table for
   S1-S5; the run's own minimum detectable effect; a blind re-computation of the primary from the two parquets.

## 10. DATA SPEC (binding for the two builders and all analysts)
Two parquet files, scratch only, one row per lot, sorted by `entry_time` then `lot_id`:
- **`/home/user/kestrel_scratch/live_v4.parquet`** — Live. = the v3 dataset (`v3_build_dataset.py pull` + `build`,
  unchanged) with EVERY v3 column kept under its v3 name and dtype, plus the added columns below. Expected 47,822
  rows, dates 2026-10-06..2026-12-24.
- **`/home/user/kestrel_scratch/lab_v4.parquet`** — 2-year backtest. Built by new files
  `research/kestrel/model/v4_fetch_bars.py`, `v4_inventory.py`, `v4_lab_trades.py`, `v4_build_dataset.py`
  (importing round5 `bench` and the v0 / v1 / v3 builder functions; no earlier file edited). Dates only in
  2023-01-03..2024-10-31 (P0) or 2025-04-01..2026-10-05 (P1).

**Shared columns (same name, dtype and meaning in both files):**
| column | dtype | meaning |
|---|---|---|
| `source` | string | exactly `"Live"` or `"2-year backtest"` |
| `block` | string | `"Live"`, `"P0"` or `"P1"` |
| `lot_id` | string | Live: v3 `lot_id` (`acct:id`); lab: the text `lab:` followed by setup, symbol, date and entry HH:MM joined by `/` (unique, asserted) |
| `setup` | string | setup id (Live: copy of v3 `strategy`; lab also carries `strategy` = `setup`) |
| `family` | string | `mcf.research.shadow_calib.family_of(setup)` on both (not `bench.family`) |
| `symbol` | string | ticker |
| `side` | int8 | +1 long, −1 short |
| `date` | string | session date, ET, `YYYY-MM-DD` |
| `entry_time` | datetime64[ns, America/New_York] | Live: fill time (v3); lab: close time of the signal bar (= the entry) |
| `r` | float64 | R after costs on the source's own basis: Live = LR8 (`trades.meta` basis, v3 `r`); lab = `r_gross` − `cost_r` (LIVE-L) |
| `r_gross` | float64 | Live: v3 `r_gross` (fill to exit, stop units); lab: bench gross R in stop units |
| `cost_r` | float64 | Live: `r_gross` − `r`; lab: LIVE-L cost in R (stop cell on stop exits, market cell otherwise) |
| `feat_bar_end` | datetime64[ns] (naive ET, as v3) | end of the last bar used by any feature; ≤ `entry_time` on every row (asserted) |
| the 19 inputs of section 4 | float64 (`side` int8) | v3 names. Daily five by `v0.daily_feats` on Alpaca daily bars (prior days only); intraday seven + two SPY by `v0.intraday_feats` with the v1 bar-basis correction on 5-minute bars that keep `vw` (bars closed at or before `entry_time`); `mins_from_open` = minutes from 09:30 ET to `entry_time`. Decision geometry with ref = Live `signals.ref_price` (v3) / lab signal-bar close: `stop_pct_dec` = \|ref − stop\| / ref × 100; `stop_atr_dec` = `stop_pct_dec` / `atr_pct_prior`; `tgt_r_dec` = \|target − ref\| / \|ref − stop\| (NaN when no target); `log_price_dec` = ln(max(ref, 0.5)); `dist_vwap_atr_dec` = side × (ref − VWAP so far) in prior-ATR units (v3 formula). Missing stays NaN. |

**Live-only added columns:** `in_lab_setup` (bool: setup in `inventory_v4.csv` and ≥ 1 row in `lab_v4.parquet`),
`in_lab_universe` (bool: symbol in `research/lab_symbols.txt`), `matched` (bool: both), `b4_cost` (float64:
`livel(ref, stop width in bps, kind=1)` on the decision price and stop, kind 1 = stop cell; audit / baseline B4 only). The v3 columns
`spread_bps`, `stop_cost_r`, the three crowding columns, the six form columns (`setup_avg_prior` and
`setup_shrunk_prior` feed B1 / B2), `acct`, `twin_key`, `exit_reason` etc. stay in the file and are never inputs.

**Lab-only columns:** `geom` (string), `entry`, `stop`, `target` (float64; target NaN when none), `exit_kind`
(string: `stop` / `target` / `flat`), `exit_time`, `w_bps` (float64, stop width in bps as handed to `livel`),
`atr_d` (float64, the bench frame's daily ATR, parity audit only). None is a model input.

**Builder assertions:** fences of section 3 on every row and every bar request; `(setup, symbol, date, HH:MM)`
unique per file; `source` / `block` values exact; the 19 input columns present with the stated dtypes in both
files; no outcome column (`r`, `r_gross`, `cost_r`, `exit_kind`, `exit_time`, `exit_reason`, `hold_min`, `slip_r`)
among the inputs. `inventory_v4.csv` (setup, geometry, coverage reason, build commit) goes in the run folder.
**BUILD_CHECKS.md** (before any fit; COUNTS and feature distributions only, no R crossed with a feature or score):
rows / setups / sessions / symbols per block, the INFRA minimums of section 8, missing share per input and block,
the domain-shift check of section 4, `atr_pct_prior` vs `atr_d` parity, pages pulled / 429s / symbols without bars.

## 11. Limits (stated in advance)
- 36 OOS sessions, one market stretch, ARENA mid-window; power as in section 7.
- The two quote inputs where v3's only signal sat cannot be built: "no lift" may mean "no quote data".
- Labels differ by engine (bar-close entry and bench exits vs paper fills; LIVE-L vs LR8); nothing is averaged
  across sources.
- LIVE-L was fitted on Live lots inside the window (a cost level by price band, not a per-lot outcome).
- Today's config blocks and today's symbol list are applied to all history (survivorship; setups chosen with
  knowledge of 2025-26); 16.4% of Live lots have no lab counterpart setup and 13.5% sit outside the lab universe
  (they are still scored: no identity input).
- Lab breadth context is over 1,226 symbols; Live context is over the live universe.

## 12. Files
Run folder: DISPATCH.md, this file, `inventory_v4.csv`, BUILD_CHECKS.md, analyst and skeptic files, NOTES.md.
`research/kestrel/model/`: `PLAN_V4.md`, `v4_*.py`, `v4_results.json`, `V4_RESULTS.md` (v4 names only; v0-v3
files are imported, never edited). Bars, journals, lab trades and both parquets stay in
`/home/user/kestrel_scratch/`, never in git.
