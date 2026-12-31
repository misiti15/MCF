Educational only — not financial advice

# KH-08 Move-rich days — PRE-REGISTRATION (written before any score)

Research only. Written 2026-12-31 during market hours from `DISPATCH.md` and file names / column lists only.
Nothing has been scored: 0 configurations run, 0 Alpaca requests, 0 MarcoFlow requests, 0 bar downloads, no count
table built. **No outcome number appears in this file.** The only numbers below are session counts, definitions,
fixed settings and pass bars.

## 0. The study in 8 lines

1. **Question.** At 09:50 ET, can facts already known forecast HOW MANY big moves the rest of the session will hold?
   One number per session (a count), not a direction, not a label, not a switch.
2. **Primary targets (2):** T1 = count of eligible names whose best 90-minute move from a decision point at or
   after 09:50 clears a fixed ATR bar; T2 = the same on common stocks only with the SPY part of the move taken out.
3. **Sessions:** DEV 280 (fit 100, score 175), purge 5, HOLDOUT 141 scored once. Same split as KH-04 / 05 / 06.
4. **Three analysts, 59 configurations in total, all counted here:** A 34, B 14, C 11.
5. **Primary metric (HOLDOUT, per target):** Spearman rank correlation of forecast vs actual count, and the MAE
   ratio of the frozen model F against the best naive baseline N* (both on the log count).
6. **PASS** = Spearman >= 0.40 AND MAE at least 10% better than N* AND day t of the paired error difference
   >= 2.5 AND it survives without its best 2 sessions AND both data tiers agree in sign. PROMISING / FAIL in section 8.
7. **Allowed use of a pass:** one report line, "expected opportunity today". Nothing else (section 9).
8. Honest prior: persistence plus the first-20-minute activity count will carry most of the forecast; a clean
   "forecastable to rank correlation r; the stock-specific count is / is not" is a useful Move Hunt measurement.

## 1. Question and mechanism (plain English)

**Why would 09:50 facts tell the day's move count?** Five reasons, each one falsifiable:

| # | mechanism | what it predicts | fact group that carries it | falsified if |
|---|---|---|---|---|
| M1 | **Volatility clusters.** Busy days follow busy days; quiet stretches last | yesterday's count and the 5- / 20-session mean forecast today's | persistence (P) | B1 / B2 / B3 are no better than the trailing 60-session median B0 |
| M2 | **The first 20 minutes show how much of the list is "in play".** Wide opening ranges and heavy opening volume mean more names with real business to do | the first-20-minute activity count ranks the day's count beyond persistence | activity (A) | B4 and B5 do not beat B3 |
| M3 | **News comes in batches.** Reporting weeks put many single-stock stories on one day | reporting-season weeks (and, on the HOLDOUT only, the earnings count) lift the STOCK-SPECIFIC count T2 | calendar (C), earnings add-on | no lift on T2 over B5 |
| M4 | **Macro days move everything at once** (FOMC, month-end, expiry) | calendar flags and index facts lift the plain count T1 more than T2 | calendar (C), index (I) | no lift on T1 over B5 |
| M5 | **Market-wide vs stock-specific.** T1 is mostly "how wide is the market today" (already known forecastable: regime1009, KQ-01); T2 is the part no prior study measured | T1 is forecastable and largely restates index volatility; T2 is harder | T1 vs T2 side by side; Analyst C partial-out | T2 is as forecastable as T1 after index volatility is partialled out (then the "restates volatility" reading is wrong) |

Prior work (DISPATCH Part 2) says day SIZE is forecastable from level, opening range and volume, and every USE of
that as a switch / sizing dial failed. This study measures the count only.

## 2. Data and source labels

| data | source label | use |
|---|---|---|
| GitHub release packs `bars2y-2025-03` .. `bars2y-2026-10` | **2-year history bars** (2-year tier) | counts and facts, sessions to 2026-10-05 |
| GitHub release packs `bars-2026-10` .. `bars-2026-12` | **Live session bars** (Live tier; market data, not trades) | counts and facts, 2026-10-06..12-23 |
| `research/kestrel/runs/2026-12-31-KH-down-moves-up-days/build/sessions.csv` | session table (in git) | good-session list, split, `spy_ret_950`, `br950_share`; `expost_*` columns are NOT read |
| `research/regime_switch/base.py:15` | fixed FOMC date list | calendar flag |
| `research/earnings_cal_1222/earnings_calendar.csv` | earnings calendar, 2026-04-29..12-22, stamps back-filled before 2026-10-18 | HOLDOUT-only descriptive add-on (C6) |
| `research/bdi/moves/moves.csv` | **Live** Move Hunt catalogue | build check only (names overlap, sessions to 12-23); never a count source (fixed 25 per side) |

- Every number in this study is a count or a forecast error built from bars. It is labelled **"2-year history
  bars + Live session bars (bar-built counts)"**, shown by tier (88 / 53 on the HOLDOUT), never mixed without saying so.
- **No Live journal, Shadow row, Session replay or 2-year backtest trade is read** (section 9, deviation D4).
- **Costs:** no trade is simulated. The one cost use is the label T4 (move in R minus the LR8 round trip,
  `cost_lr8_R` of the KH-04 reduce = `K3.lr8_parts`, 1R = 0.25 ATR14). A label on bars, never a trade result.
- **Locked block 2024-11-01..2025-02-28 is never read.** Earliest bar 2025-03-03. `1day` packs before 2025-05-20
  are not opened. Every loader filters dates before the load.
- **Rebuild:** `research/kestrel/runs/2026-12-30-KH-repeat-movers/code/build_kh04.py` (`list`, `reduce`, `assemble`)
  gives `universe.parquet` (one row per eligible name-session). Scratch in this run's `scratch/` (untracked, under
  2 GB, raw packs deleted after the reduce). No Alpaca requests are planned at all.
- **Eligible name-session** (unchanged from KH-04): prior close >= $5, ATR14 / close >= 1%, minute-summed ADV20
  >= $75M. All three are known before the open. `n_elig` = eligible names that session.

## 3. Sessions and split (by date only)

| block | dates | good sessions | use |
|---|---|---|---|
| warm-up | 2025-03-03 .. 04-04 | 25 | ATR14 / ADV20 history only; no count exists here |
| **DEV-fit** | 2025-04-07 .. 2025-08-29 | 100 | thresholds X fixed here; first training window |
| inner purge | next 5 sessions | 5 | not scored |
| **DEV-score** | 2025-09-09 .. 2026-05-21 | 175 | every choice (model, alpha, N*, shock rule) is made here |
| purge | 2026-05-22 .. 05-29 | 5 | not scored |
| **HOLDOUT** | 2026-06-01 .. 2026-12-23 | 141 (88 2-year tier + 53 Live tier) | scored ONCE, from one script, after `FROZEN.md` is committed |
| reserved | from 2026-12-28 | — | not opened: forward re-scores only |

- Not good (excluded everywhere, also as lags they are skipped, the lag steps to the previous good session):
  half-days 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27; short packs 2026-12-02, 2026-12-15.
- Purged sessions are not scored. Their counts are still facts for later days (a lag is known at 09:50) and they
  enter a training window once they are at least 6 sessions old (section 6).
- Shock week 2025-04-07..04-11 = the first 5 DEV-fit sessions: flagged; fit with and without (B5 rows).
- **Holdout re-use, stated up front:** these 141 sessions were scored once each by KH-04, KH-05, KH-06 (name-level
  targets) and by KQ-01 (range). No per-session count has been read, but the block is known to be quieter than DEV.
  So a PASS here is "PASS, pending a forward re-score on sessions from 2026-12-28".

## 4. Targets (fixed now)

Decision time 09:50. Decision points = 5-minute closes 09:50..15:00. Move = decision close to the best high (up) /
low (down) of the next 90 minutes, capped 15:55, at least 5 bars, in ATR14 units (`mv_u_atr`, `mv_d_atr`; % version
`pmv_u`, `pmv_d`). A name counts once (either side). Moves decided before 09:50 never count.

**Threshold rule (all targets):** the bar X is the value on a 0.01 grid at which the MEDIAN DEV-fit session holds
the number of names closest to 50 (the catalogue's size; tie -> the higher X). X is set by the builder from the 100
DEV-fit sessions only, written to `build/thresholds.json`, and never changed. Setting X is a definition, not a score.

| target | definition | role |
|---|---|---|
| **T1 N_atr** | eligible names with max(`mv_u_atr`, `mv_d_atr`) >= X1 | **primary** |
| **T2 N_own** | eligible COMMON stocks only (`class_known` true, `kind` = common stock, `lev_inv` false; funds, leveraged / inverse and unclassified names out). Move re-measured on the SPY-removed path: for decision point t and each later minute s in the window, adj(t, s) = (ln(P_s / P_t) − beta × ln(SPY_s / SPY_t)) × P_t / ATR14, on 1-minute closes, `beta` as stored in the reduce; up move = max over s, down move = −min over s; best decision point per name. Count of names with max(up, down) >= X2 (own X by the threshold rule) | **co-primary** |
| T2b (fallback) | T1 on common stocks only, no SPY removal, own X | used INSTEAD of T2 only if the builder cannot make the residual pass inside the scratch limit; which one ran is stated in `BUILD.md` before any forecast is scored |
| T3 N_pct | eligible names with max(`pmv_u`, `pmv_d`) >= X3 (% move) | secondary: stale-ATR check, never the headline |
| T4 N_cost | eligible names with max(`mv_u_atr`, `mv_d_atr`) / 0.25 − `cost_lr8_R` >= 2 (a 2R move after the LR8 round trip; no threshold fitting) | secondary: "moves that pay their toll" |
| description only | up-count, down-count; T1 at 1.5 × X1 and 2 × X1; size of the 25th-ranked move per side; T1 with and without `hist_gap` names | no forecast, no verdict |

- **Scale forecast:** y = ln(1 + N). The share N / n_elig is shown next to every count (the universe grows).
- Up-count / down-count are never forecast and never compared ("more up than down" is direction: KQ-14's).

## 5. Facts known at 09:50 (exact list)

All from bars up to and including the 09:49 minute close, prior completed sessions, or the calendar. Yesterday's
count is complete at 15:55 the day before, so it is known. Cross-sections are over that session's eligible names
(for T2 models: P and A facts are recomputed on common stocks; `a20` uses the raw opening range, not a residual).

| group | name | definition |
|---|---|---|
| P persistence | `y_l1` | y of the previous good session |
| P | `y_m5` | mean y of the previous 5 good sessions (at least 1) |
| P | `y_m20` | mean y of the previous 20 good sessions (at least 5; else `y_m5`) |
| P | `y_med60` | median y of the previous 60 good sessions (at least 20; else all so far) — used by B0 and the tercile cut-offs only |
| A activity | `a20` | ln(1 + number of names with `or20` >= X_or); X_or by the threshold rule (median DEV-fit session = 50 names) |
| A | `or20_med` | median `or20` (09:30-09:49 high − low, in ATR14) |
| A | `rvol20_med` | median `rvol20` (09:30-09:49 volume vs its 20-session mean) |
| A | `rvol20_sh2` | share of names with `rvol20` >= 2 |
| A | `fo20_sd` | cross-sectional sd of `fo20_signed` (09:50 close vs 09:30 open, in ATR14) |
| G gaps | `gap_n3` | ln(1 + names with abs(open / prior close − 1) >= 3%) |
| G | `gap_sd` | cross-sectional sd of the open-vs-prior-close gap (%) |
| I index | `spy_absgap` | abs SPY gap (%) |
| I | `spy_absret20` | abs SPY 09:30-09:49 return (`spy_ret_950`, absolute) |
| I | `spy_or20` | SPY 09:30-09:49 range / SPY ATR14 |
| I | `spy_atr_pct` | SPY ATR14 / prior close |
| I | `spy_tr_prev` | SPY prior-day true range (%) |
| I | `spy_tr5` | mean SPY true range (%) of the previous 5 sessions |
| I | `spy_ret_prev` | SPY previous session close-to-close return, SIGNED (the one signed input; KQ-05 lesson: it belongs in a day-size baseline) |
| I | `qqq_or20`, `qqq_absret20` | the same two first-20-minute facts for QQQ |
| I | `vixy_absgap`, `vixy_absret20` | abs gap and abs 09:30-09:49 return of VIXY. Kept only if VIXY has bars on >= 95% of good sessions (presence counted by the builder, no outcome read); otherwise both are dropped and that is stated in `BUILD.md` |
| B breadth | `br_oneside` | abs(`br950_share` − 0.5): one-sidedness, sign-free |
| U universe | `ln_nelig` | ln(n_elig) |
| C calendar | `dow_tue`..`dow_fri` | 4 day-of-week flags |
| C | `month_end`, `month_first` | last / first trading day of the month |
| C | `opex_fri` | third Friday of the month |
| C | `first_fri` | first Friday of the month (a declared PROXY for payrolls day; known wrong on delayed releases) |
| C | `fomc` | decision day, list in `research/regime_switch/base.py:15` |
| C | `after_gap_day` | first session after a holiday or half-day |
| C | `earn_season` | weeks 3-6 of the calendar quarter (the whole-window stand-in for earnings load) |

- 34 model inputs when VIXY is kept (P 3, A 5, G 2, I 11, B 1, U 1, C 11), 32 if it is dropped.
- **Left out, on purpose:** CPI dates (no dated list in the repo; none typed from memory), news counts before 09:50
  (about 2,700 Alpaca requests: not during market hours), pre-market bars (not in the packs), option data (KQ-27's).
- No fact reads anything at or after the 09:50 bar. The leak skeptic rebuilds 3 facts from raw bars to check.

## 6. Walk-forward protocol (all models)

- One-step-ahead forecasts by date. Fitted models are refit on the **first good session of each calendar month**,
  on every good session from 2025-04-08 up to the session 6 good sessions before the refit date (5-session purge),
  expanding window. The first refit that can score is the one for September 2025 (training = DEV-fit).
- Inputs are standardised with the training window's means and sds. Fixed seed 808 everywhere.
- All choices are made on DEV-score and written to `FROZEN.md` (per target: N*, final model F and its settings,
  shock rule, thresholds, VIXY kept or not). The commit of `FROZEN.md` comes before the HOLDOUT script runs.
- On the HOLDOUT the frozen RECIPE keeps refitting monthly on past sessions only (this is what keeps the level
  fresh; a frozen intercept would be the stale-level trap). No setting is changed after the freeze.
- The HOLDOUT is scored once, by one script, which prints every HOLDOUT number of sections 7-8 in one pass.

## 7. Configurations, counted (59)

A configuration = one forecast rule or one fact-target test. By-tier, by-shock and robustness views of the same
row are not new configurations. Nothing outside this list is run; anything extra is labelled "post hoc, not counted
toward any verdict" and the count is restated.

### Analyst A — naive baselines and single facts (34)

| id | configuration | n |
|---|---|---|
| A1 | **B0** trailing-60 median (`y_med60`), on T1 and T2 | 2 |
| A2 | **B1** yesterday's count (`y_l1`), T1 and T2 | 2 |
| A3 | **B2** 5-session mean (`y_m5`), T1 and T2 | 2 |
| A4 | **B3** HAR: OLS of y on `y_l1`, `y_m5`, `y_m20`, T1 and T2 | 2 |
| A5 | **B4** first-20-minute count scaled: `a20` + trailing-60 median of (y − `a20`) (at least 20 sessions, else all so far), T1 and T2 | 2 |
| A6 | Single-fact rank tests on DEV-score: Spearman of the fact with y, and partial Spearman given `y_m5`, for 12 facts × T1 and T2: `a20`, `or20_med`, `rvol20_med`, `fo20_sd`, `gap_n3`, `gap_sd`, `spy_or20`, `spy_atr_pct`, `spy_tr_prev`, `spy_ret_prev` (also as its absolute value in the same row), `br_oneside`, `vixy_absgap` (or `qqq_or20` if VIXY is dropped) | 24 |

A reports MAE, Spearman and Poisson deviance of each baseline on DEV-score, and names **N\*** per target = the
baseline B0..B4 with the lowest DEV-score MAE (tie within 1% -> the simpler, lower-numbered one). The same A rows
are printed again on the HOLDOUT by the one holdout script (same configurations, no new ones). A6 carries
Bonferroni over 24 (bar 3.1) and is description: no fact is selected by A6 for the model.

### Analyst B — walk-forward models on the fact set (14)

| id | configuration | n |
|---|---|---|
| B-H | **B5 hard baseline**: OLS of y on `y_l1`, `y_m5`, `y_m20`, `a20`, `spy_tr_prev`, `spy_ret_prev`, `ln_nelig`; T1 and T2 | 2 |
| B-R | **M-ridge**: ridge of y on all inputs of section 5, alpha in {1, 10, 100} (standardised inputs); T1 and T2 | 6 |
| B-P | **M-Poisson**: Poisson regression of N (log link) on all inputs, L2 penalty 1.0 (`sklearn` PoissonRegressor, standardised inputs); T1 and T2 | 2 |
| B-T | **M-tree**: one small boosted tree model of y on all inputs, fixed settings (200 trees, depth 2, learning rate 0.05, subsample 0.8, minimum leaf 10, seed 808), no search; T1 and T2 | 2 |
| B-S | **Shock check**: the best-alpha ridge trained without 2025-04-07..04-11; T1 and T2 | 2 |

- **Final model F (per target)** = the lowest DEV-score MAE among {best-alpha ridge, Poisson, tree}; within 1% ->
  ridge. If dropping the shock week lowers the ridge's DEV-score MAE by more than 2%, F's training set drops it too.
- B compares F with N* and with B5 on DEV-score (paired per-session absolute error, same statistics as section 8)
  and reports which fact groups carry the ridge (standardised coefficients, description).
- If F does not beat N* on DEV-score, F is still frozen and still scored once on the HOLDOUT (the bar does not move).

### Analyst C — usefulness (11; all on the frozen F, DEV-score first, then the one HOLDOUT pass)

| id | configuration | n |
|---|---|---|
| C1 | **Tercile hit rate.** Cut-offs = the lower and upper thirds of the previous 60 good sessions' ACTUAL counts (walk-forward). Hit = forecast and actual fall in the same third. Compared with 33% and with N*'s hit rate (paired). A scoring device for forecast accuracy only: no label is emitted, stored or proposed. T1 and T2 | 2 |
| C2 | **Richest-fifth precision.** Of the sessions F ranks in its top fifth (against its own previous 60 forecasts), the share whose actual count is in the top fifth of the previous 60 actuals; vs the 20% base and vs N*. T1 and T2 | 2 |
| C3 | **Does it merely restate market volatility?** Partial Spearman of F with the actual count given `spy_or20`, `spy_tr_prev` and `spy_atr_pct` (rank residuals). T1 and T2 | 2 |
| C4 | **Does it add over persistence + activity?** F vs B5, paired error difference. T1 and T2 | 2 |
| C5 | **Units check.** F's recipe run on T3 (% count) and T4 (cost-cleared count) with their own lags, vs their own N* | 2 |
| C6 | **Earnings add-on (HOLDOUT only, description).** Spearman of F's T2 error (actual − forecast) with ln(1 + names reporting since the prior close) | 1 |
| C7 | **Live arena R by forecast bucket: NOT RUN, 0 configurations** (deviation D4, section 9) | 0 |

C also reports the calibration slope (actual y on forecast y) and the Poisson deviance drop for F vs N*, the T1 vs
T2 comparison of every row (mechanism M5), and the FOMC-day and `hist_gap` views. These are views, not configurations.

**Total: 34 + 14 + 11 = 59.** Gated (verdict-bearing) cells: 2 (F vs N* on T1 and on T2, HOLDOUT). Everything
else is support or description.

## 8. Statistics, pass bar, verdicts

**Per-session statistics (each session = one observation; there is no intraday clustering to exploit).**
- Paired difference d = abs error of N* − abs error of F, on y. Mean d; **day t** = Newey-West t of mean d with
  lag 5 (counts cluster); session block bootstrap (blocks of 5, 2,000 draws, seed 808) 95% interval.
- Every lift is shown with: **value w/o best day, w/o top 2 days, best-day share** (largest d / sum of d, when the
  sum is positive) and the **day t**. For Spearman: the value after dropping the 1 and the 2 sessions whose removal
  lowers it most.
- MAE ratio = MAE(F) / MAE(N*). Also by tier (88 / 53) and with / without FOMC days.
- **Minimum detectable effect, quoted with the verdict:** n = 141, standard error of a rank correlation about
  1 / sqrt(n − 3) = 0.085, so a correlation under about 0.21 cannot clear 2.5 (0.17 at 2.0).

**Why these bars.** Persistence alone can give a high rank correlation on a clustered series, so correlation alone
proves nothing: the skill test is against N*. Spearman >= 0.40 asks for clearly more than the +0.23 already on
file for a volatility-level fact (regime1009), and is almost five standard errors from zero at n = 141. "10% better
MAE" is the smallest gain a reader would notice in a report line. Day t >= 2.5: Bonferroni for 2 gated cells at
one-sided 2.5% needs 2.24; 2.5 is the KH house bar and adds margin for the re-used holdout. (Across all 59
configurations the two-sided 5% Bonferroni bar is 3.34; it is quoted next to any non-gated row that looks strong.)

| verdict (per target, HOLDOUT) | all of |
|---|---|
| **PASS (pending forward re-score)** | (1) Spearman(F, actual) >= 0.40; (2) MAE ratio vs N* <= 0.90; (3) day t of mean d >= 2.5; (4) mean d > 0 w/o best day AND w/o top 2 days, best-day share < 20%; (5) mean d > 0 in both tiers (2-year tier 88, Live tier 53) |
| **PROMISING** | not PASS, but MAE ratio < 1.00 AND day t of mean d >= 1.65 AND mean d > 0 w/o top 2 days |
| **FAIL** | everything else ("no lift over persistence" is a valid, useful result) |

**Wording rules fixed now (they qualify a verdict, they never rescue one):**
- If N* already has Spearman >= 0.40 and F is not PASS: "the count is forecastable at 09:50 by <N*> alone; the
  other facts add nothing measurable".
- If F is PASS vs N* but C4 (F vs B5) has day t < 1.65: "forecastable by persistence + first-20-minute activity;
  calendar, index and gap facts add nothing".
- If C3's partial Spearman is under 0.21: "the forecast restates market volatility" (for that target).
- T1 PASS and T2 not: "the plain count is forecastable, the stock-specific count is not" (and the reverse).
- Study verdict = the better of T1 / T2, with both printed side by side, failures first.

**Multiple-testing control.** 2 gated cells, fixed here, Bonferroni inside the 2.5 bar. All 59 configurations and
every DEV choice are reported, failures first. One holdout pass, one script, no re-windowing, no second look. DEV
results never upgrade a HOLDOUT verdict. A PASS is not final until re-scored forward on sessions from 2026-12-28
(the recipe in `FROZEN.md`, unchanged).

## 9. Rule-26 fences and deviations (stated before any score)

**Fences (CLAUDE.md GUARDRAILS, RESEARCH_RULES 26; DISPATCH Part 3).**

| must NOT be | how it is kept a measurement |
|---|---|
| a day-type on/off switch (regime_switch: 0 of 74; daytype_1127: 24 configurations FAIL) | output = one number per session and its error; no threshold on it is tied to entries or any setup; the thirds / fifths of C1-C2 only score the forecast |
| a sizing tilt (swarm1010 W4: 0 of 16) | no R of any book, account or setup is cut by the forecast |
| a daily trade cap or sit-out | no table of trades, slots or caps by forecast bucket |
| a live per-setup filter from a short sample (STOP2) | no setup-level result; no Live journal read |
| a direction call | all facts sign-free except `spy_ret_prev` (baseline input); up / down counts are description |
| someone else's row (B68, KQ-17, KQ-24, KQ-27, KH-24) | no per-entry reach per unit of cost, no per-name range-level work, no SPY-range forecast as a result, no option data, no who-moves recall on a clone-free list |

Allowed use of any result: a report line "expected opportunity today" (Move Hunt capture read against how many
moves there were). Anything more is the owner's and ask-first; this study proposes none of it.

**Deviations.**
- D1 (from DISPATCH): primary metric is Spearman + MAE ratio on the log count (the task's choice); Poisson deviance
  drop and calibration slope stay as reported secondaries.
- D2 (from DISPATCH "no learner search"): one small tree model is added at fixed settings (the task asks for it);
  still no search: 3 ridge alphas, 1 Poisson, 1 tree.
- D3 (from DISPATCH "no rich / poor label"): tercile hit rates (C1) are added as an accuracy score, as the task
  asks. No label is emitted, stored or proposed.
- **D4 (from the task text): the "descriptive read of Live arena R per session on forecast-rich vs forecast-poor
  days" is NOT registered and will NOT be run.** Reasons: (a) R of the book by a day-type bucket is the evidence
  table of a day-type switch / sizing tilt, a rule-26 ask-first topic with prior results on file (regime_switch 0
  of 74, `research/regime_switch`; daytype_1127 24 configurations FAIL; swarm1010 W4 0 of 16 sizing / sit-out);
  (b) DISPATCH Part 3 fences it out ("no R of any book or setup is cut by the forecast", "Live journals are not
  read"); (c) the task text itself says such items must not be proposed or studied; (d) no owner is present in
  this run to ask. It is flagged to the orchestrator as an ask-first item for the owner, not decided here.
- D5: CPI days left out (no dated list in the repo; none typed from memory); `first_fri` is a declared proxy.
- D6: T2 uses 1-minute closes for the SPY-removed path (stock and SPY highs / lows do not line up in time); the
  T2b fallback is registered in section 4.

## 10. Builder, analysts, freeze, skeptics

1. **Builder:** re-run the KH-04 reduce into `scratch/`; make `build/day_table.csv` (one row per good session:
   targets, facts, block, tier, flags) and `build/thresholds.json`; `BUILD.md` with row counts, VIXY presence, T2 or
   T2b, and the moves.csv names-overlap check (sessions to 12-23). The builder may look at DEV-fit count levels to
   set X; it prints NO forecast score and NO HOLDOUT target summary. HOLDOUT target columns are written to a
   separate file `build/holdout_targets.csv` that analysts do not open before the freeze.
2. **Analysts A, B, C** work on DEV only (fit + score), each from its own script under `code/`, each stating its
   configuration count against section 7.
3. **Freeze:** `FROZEN.md` (N*, F, settings, thresholds per target) committed and pushed.
4. **Holdout:** one script, one run, `HOLDOUT.md`.
5. **Skeptics (separate passes; their numbers win):** leak (rebuild 3 facts and 20 name-days of the target from raw
   bars; check nothing reads the 09:50 bar or later; check the lag steps over not-good sessions), statistics
   (Newey-West lag 0 / 5 / 10, block bootstrap, drop-top-2, tier seam 2026-10-06, shock week, universe growth via
   the share version), units / costs (T1 vs T3 vs T4, `hist_gap`, index clones on wide days, class snapshot
   with unclassified names).

## 11. What this study will NOT do

No orders. No change to config, setups, exits, rules, workflows, ledger, backlog, `docs/live/*`, owner inbox. No
Alpaca bulk pulls (none planned at all). No locked-block data. No sessions from 2026-12-28. No Live / Shadow /
replay / backtest trade R. No rich / poor day label as an output, no switch, no sizing, no cap, no direction call.
No split of the count by how the day ended (ex-post day type). No new simulator. No second holdout pass.
