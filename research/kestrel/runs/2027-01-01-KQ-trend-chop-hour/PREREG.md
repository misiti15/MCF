Educational only — not financial advice

# KQ-18 Trend-or-chop hour (direction-free) — PRE-REGISTRATION

Run 2027-01-01-16 KQ, lane Q, area KQ-18. Written 2027-01-01, committed and pushed BEFORE anything is scored.
**Reviewed 2027-01-01 before any data was read: section 11 lists every edit (R1-R16); where the text below was
changed it is marked [R#]. This reviewed text is the frozen specification.**
REPORT ONLY: forecast scoring on bars. No trade, no R, no simulator, no setup, exit, stop, size, config or rule is
changed or proposed for change. PROT-27 untouched. Prior work: `DISPATCH.md`. Outside methods: `SOURCES.md`.

**In plain words (5 lines).**
1. For each stock at 09:50, 10:30, 11:30, 13:00 and 14:30 ET we ask how much of the NEXT hour's high-low range ends
   up as net move: E = |close − open| ÷ (high − low). E near 1 = the hour went one way; near 0 = it went nowhere.
2. Can E be forecast from what the stock did so far today (how one-way it has been, and the gap between a range
   estimate that reads drift as volatility, Parkinson, and one that does not, Rogers-Satchell)? No direction is used.
3. 16 candidate forecasts and 6 baselines are fixed below. The bar to beat is not the raw base rate: it is the clock
   + the stock's liquidity / tick / bar-count tier + the stock's own usual E for that hour (and, for the two
   candidates that also get range inputs, the same model without the shape features) [R9].
4. Fit on Apr-Dec 2025, compare on Jan-Jun 2026, at most 3 finalists scored ONCE on Jul-Dec 2026.
5. Honest prior: the effect is small or nil and the baseline takes most of it. "No lift" is a valid result.

What was looked at before this file: KQ-01's PREREG / BUILD / NOTES (its range statistics and eligibility counts on
its dev file) and the scout's made-up random walks. No E, no feature of this study and no loss was computed on
market data. Configurations scored so far: 0.

---

## 1. Question, mechanism, what would falsify it

**Question.** Is the next-60-minute efficiency E of a liquid US stock forecastable at the five decision times from
today-so-far efficiency and from the Parkinson vs Rogers-Satchell gap, beyond the base rate, the clock, the
liquidity / tick / bar tier and the stock's own usual E for that hour?

**Mechanism (each part falsifiable).**
- *One-sided flow persists.* On a news or re-pricing day a large order is worked for hours; price drifts one way and
  the drift (relative to noise) carries into the next hour. Then a high drift share so far -> higher E next.
- *Liquidity provision mean-reverts.* With no news, market makers fade moves; half-hour returns reverse within the
  hour (Heston-Korajczyk-Sadka; Safari-Schmidhuber: reversion below ~30 min). Then low drift share so far -> low E next.
- *Drift share has a direction-free reading.* Parkinson inflates with drift, Rogers-Satchell does not (KQ-01
  self-test 8.24x vs 0.92x on 5-min bars under a 2-sd drift), so 1 − RS / Parkinson is drift ÷ noise without a sign.
- *Hour-scale, not minute-scale.* Scout check: 1-minute autocorrelation −0.2..+0.2 moves mean E only 0.494..0.522;
  a 1-sd-per-hour drift moves it to 0.62. Only hour-scale drift persistence can matter.

**What would falsify it.** (a) No candidate beats baseline B3 on the holdout (gate t < 3): shape does not persist
within the day beyond what the clock and the stock's habit give. (b) The lift disappears once the range forecast is
controlled (B4): it was the denominator, already known from KQ-01. (c) The lift lives only in the thinnest / lowest
tick tier or only at 09:50: a bar / tick artefact or the opening range. (d) The lift is one market-wide number per
session (section 7, S4). Priors against: outsider_1222 (per-symbol trend-vs-revert correlates −0.17 across periods),
KQ-05 (SPY late move leans against the day), QR1 (0 of 3), steady round 7 (0 of 5).

---

## 2. Data, splits, locked block

| block | target sessions | source label | use |
|---|---|---|---|
| warm-up | 2025-03-03..2025-03-31 | 2-year history bars | trailing features only |
| FIT | 2025-04-01..2025-12-31 | 2-year history bars | fit, event cut-offs, tier cuts |
| VALIDATION | 2026-01-02..2026-06-30 | 2-year history bars | compare all 22 series, pick <= 3 finalists |
| HOLDOUT | 2026-07-01..2026-12-23 | 2-year history bars to 2026-10-05, Live session bars from 2026-10-06 | scored ONCE |

- Packs as KQ-01 (`code/build_panel.py` of run 2026-12-27-KQ-vol-forecast, GET only): `bars2y-<YYYY-MM>` /
  `bars-<YYYY-MM>`, assets `1min-<day>.parquet`, `1day-<day>.parquet`. Bar stamp = bar START, UTC -> America/New_York.
- **Holdout status, stated plainly.** 2026-07-09..12-23 (115 scored sessions) was KQ-01's holdout and was SPENT on
  range forecasts; other Kestrel runs (KQ-05, KH runs) read sessions of this span for other targets (KQ-17 and
  KQ-24 are still open in the REGISTRY and have not). Nobody has computed E or any feature of this study there.
  What IS known about it from KQ-01 (and was known to the authors of this file): its hours were narrower than the
  fit period's (realised / forecast variance 0.82) and 09:50 behaved differently for range estimators. Neither
  is a statement about E [R15]. It is "unused for this target, bars seen by an earlier builder". It is chosen
  because no other unscored block exists: sessions from 2026-12-28 are reserved for KQ-15 / KQ-17 and are NEVER read
  here (no pack dated after 2026-12-24 is downloaded; asserted). Every holdout number carries this sentence.
- **Purge:** the first 5 FULL sessions of VALIDATION (2026-01-02, 01-05, 01-06, 01-07, 01-08) and of HOLDOUT
  (2026-07-01, 07-02, 07-06, 07-07, 07-08) carry `purge = 1`: they feed trailing features, never fitted or scored.
  The 20-session trailing features of the first scored weeks reach back across the split (e.g. `e_own20` on
  2026-07-09 uses June targets). That is past data known at the decision, not a leak; the purge only keeps the
  boundary sessions out of both sides [R15].
- **Locked block 2024-11-01..2025-02-28: never read.** No 1-min pack before 2025-03-03 is downloaded; 1day packs of
  sessions before 2025-05-20 are not opened (donor pack `1day-2025-05-20`, rows >= 2025-03-03, with KQ-01's footer
  check). Every script drops rows dated in the block and asserts none remain.
- **Sessions.** KQ-01's FULL rule (SPY >= 385 bars, first m = 0, last m >= 388, >= 2,000 symbols with a bar at
  m >= 330). Half-days (2025-07-03, 11-28, 12-24; 2026-11-27, 12-24) and short packs (2026-12-02, 2026-12-15) leave
  the calendar K: no targets, skipped by every "previous N sessions" feature. Expected: FIT 187, VALIDATION 118
  scored, HOLDOUT 115 scored.
- Holdout rows go to a separate file that nobody opens before stage 5; the builder may print only schema, row
  counts and NaN counts of FEATURE columns for it (not the count of valid rows: validity is read from the target
  window) [R1].
- **Known limits of the packs (KQ-01 skeptic 1; stated, not fixable here) [R14].** (a) The 2-year history tier is
  close to a survivors' list (1-8 currently-inactive names per pack of 4,300-5,200). (b) It was fetched
  2026-11-17..19 with split adjustment as of then, so a name that split later shows rescaled prices and a
  rescaled cent range in its earlier sessions; `ticks` is then not the true number of price steps. (c) The 34 FIT
  sessions 2025-04-01..05-19 take daily bars from the donor pack, i.e. only names still in the universe on
  2025-05-20; the early-March 2025 warm-up universe was built forward-looking. (d) Bars may carry sub-penny
  off-exchange prints, so `ticks` is a range in cents, not a count of grid steps (stage 4 reports the share).
  The Live session tier (2026-10-06 on, that morning's real universe, fetched the same evening) has none of
  (a)-(c); pass condition 4 therefore requires the result in BOTH bar-source tiers.

---

## 3. Unit, target, events

**Unit.** One row = (symbol, session, tau), tau in {09:50, 10:30, 11:30, 13:00, 14:30} ET, m_t = {20, 60, 120, 210,
300} minutes from 09:30. The decision is at tau:00. Features use only bars with m <= m_t − 1 and prior sessions;
the target uses only bars with m_t <= m <= m_t + 59. Nothing before 09:50. The 09:50 and 10:30 windows overlap by
20 minutes; all inference is on one number per session.

**Target.** Over the ACTUAL 1-minute bars in the window: o = open of the first bar, c = close of the last bar,
hi = max high, lo = min low, n60 = number of bars, ticks = round((hi − lo) / 0.01).
`E = |c − o| / (hi − lo)`, in [0, 1]. No sign is stored or used anywhere.

**Target validity (ex post, the same rule for past sessions).** `valid = n60 >= 45 AND ticks >= 5`. Rows that are
eligible (section 4) but not valid are dropped from scoring and counted per block, tau and tier. This conditions on
the outcome window; it is kept small by the ex-ante rule E8 (with the build-time check of section 4) and checked
by sensitivity S1.

**Events (cut-offs fixed on FIT, per tau, frozen in `cuts.json`).** q80(tau), q20(tau) = 80th / 20th percentile of E
over FIT scored rows at that tau. "Trend hour" = E >= q80(tau). "Chop hour" = E <= q20(tau). The same cut-offs are
used on VALIDATION and HOLDOUT, so event base rates there are measured, not assumed 20%. These are labels of a
stock-hour only; no session is ever labelled a trend day or a chop day.

**Mechanical issue: E depends on bar count and range in ticks.** Few bars or a range of a few ticks push E towards
0, 0.5 or 1, so a "forecast" can be liquidity sorting. Controls, all fixed now:
1. Ex-ante eligibility E8 and the tier cells of baselines B2 / B3 (section 5).
2. Random-walk reference table `rw_ref.json` (builder, made-up data, seed 20270101): mean E, P(E >= 0.7), P(E <= 0.2)
   of a driftless walk observed as n bars (20 sub-steps each) for n = 45, 50, 55, 60, unrounded and rounded to a
   grid giving a median range of 5 / 10 / 20 / 50 / 200 ticks; 20,000 paths each. Printed next to the real mean E
   by (n60 bucket x ticks bucket) on FIT (descriptive; conditions on the outcome window).
3. Every result by liquidity third, bar tier and tick tier; pass condition 4 needs every liquidity third and bar tier.
4. Sensitivity S2 (adjusted target).

---

## 4. Eligibility (all known at the decision instant)

KQ-01's E1-E7 unchanged: E1 FULL session in a scored block; E2 n_daily >= 21, prev_close >= 2.00, p0 >= 2.00;
E3 dv_med20 >= $5,000,000; E4 atr14 / prev_close >= 0.01; E5 first bar m_first <= 4, bars so far >= 0.5 x m_t, p0
defined (close of the last actual bar in m_t − 5..m_t − 1); E6 wr_n20 >= 15 and the HAR history valid;
E7 |ln(p0 / prev_close)| <= ln 3. New for this study:
- **E8 shape history [R1].** Over the previous 20 K-sessions at the same tau. "Present" = the symbol has at least
  one bar in that session's pack; a present session whose window has no bar counts n60 = 0 and ticks = 0.
  `e_n20` = number with a valid target >= 15; `nb_own20` = mean n60 over ALL present sessions (valid or not) >= 50;
  `tk_med20` = median range in ticks over ALL present sessions >= 20. (The first draft took both over the valid
  windows only, which is a sample already cut at n60 >= 45 and ticks >= 5: biased up, and it let names with up to a
  quarter of their hours invalid pass.)
- **Build-time check of E8 (no E is read: bar counts and cent ranges only) [R1].** On FIT the builder prints the
  share of eligible, non-purged rows that are not valid, overall and per tau. If the overall share is <= 3%, E8
  stands as written ("rung 0"). If it is > 3%, E8 is tightened ONCE to the pre-set "rung 1": `nb_own20 >= 55` and
  `e_n20 >= 18` (nothing else changes), and the share is printed again. If it is still > 5% on rung 1 the run stops
  as INFRA at stage 1, before any score. The rung is written to BUILD.md and `cuts.json` before any analyst starts
  and cannot be revisited. It is decided on FIT only; VALIDATION's share is printed after the rung is fixed.
- SPY stays in the panel as a symbol. No row is dropped because of SPY: when SPY has no `e_so` / `g_p_so` at a
  (session, tau), C12's two features are missing for that (session, tau) (standard missing rule, section 6) [R6].

`elig` = E1-E8. Scored rows = elig = 1, purge = 0, valid = 1: the same rows for every series. Expected: fewer rows
than KQ-01's 77% (E8 removes thin and low-tick names); the builder reports the count per rule.

**Tiers (cut points = FIT thirds over eligible rows, frozen in `cuts.json`) [R2].** Liquidity third by dv_med20
(one pair of cuts for all tau, as KQ-01); bar tier by nb_own20 and tick tier by tk_med20 (one pair of cuts PER tau:
both change with the clock). Cuts c1, c2 = the 1/3 and 2/3 quantiles over FIT rows with elig = 1 (valid or not);
tier = 1 + (x > c1) + (x > c2). If c1 = c2 (nb_own20 piles up at 60) that variable has two tiers at that tau; it
is reported and "every tier" in section 8 means every non-empty tier. Cell = tau x liquidity third x bar tier x
tick tier (at most 5 x 27 = 135 cells). A cell with fewer than 500 fitting rows is "thin": it has no dummy (it
shares the tau intercept) and B2 gives it the tau mean (B1). Thin cells are listed in `cuts.json`, decided on FIT.
Price bucket by p0 ([2, 10), [10, 30), [30, 100), [100, inf)) is a reporting split only.

---

## 5. Baselines (6 references, never finalists, not counted as candidates)

Coefficient set **F** = fitted on FIT scored rows (scores VALIDATION); set **P** = FIT + VALIDATION scored rows
(scores HOLDOUT; computed from the dev file and hash-frozen + committed before the holdout file is opened).
Pooled across symbols, never per symbol. Each series gives three forecasts: f = E forecast (OLS, clipped to
[0, 1]), p_trend and p_chop (logistic regression, same regressors, unpenalised).

| id | definition |
|---|---|
| **B0** | base rate: one pooled mean of E (event share) over fitting rows |
| **B1** | clock: mean per tau |
| **B2** | clock x tier: mean per cell (135 cells; thin cells take B1, section 4) |
| **B3** | "nothing new": per tau, cell dummies + `e_own20` (the stock's own mean valid E at this tau over the previous 20 K-sessions) + ln dv_med20 + ln p0 + nb_own20 + ln tk_med20. **The gate is applied to B3.** |
| **B4** | range and activity control: B3 + ln(atr14 / p0) + ln wr_mean20 + ln or20 + ln rv_today + ln v_pk_5m_w60 (KQ-01's harder baseline and HAR inputs, KQ-01 floors) + `bs_so` = actual 1-min bars with m < m_t ÷ m_t [R3]. Shows lift beyond a forecastable denominator and beyond "how active is this name today" (today's cent range and bar count move E mechanically, and B3 only knows their 20-session level). |
| **B3G** | C16's own model WITHOUT the C01-C13 features [R4]: the same learner, hyper-parameters and seed on exactly the raw inputs dv_med20, p0, nb_own20, tk_med20, e_own20, atr14 / p0, wr_mean20, or20, rv_today, v_pk_5m_w60, bs_so and m_t; one model for all tau. The reference for C16 only. |

**Matched reference [R9].** Every candidate is judged against the baseline that has everything the candidate has
EXCEPT the shape features: **B3 for C01-C14, B4 for C15, B3G for C16.** (C15 and C16 also receive B4's range
inputs; against B3 they could win on those alone.) "Against its reference" below always means this.

**Columns with no variance [R5].** In any per-tau fit a regressor that is constant on the fitting rows (for
example a missing dummy that is 1 on every row, as for C07 at 09:50) or an exact copy of another regressor is
dropped. Dropping is decided on the fitting rows only and is part of sets F / P.

---

## 6. Candidates (16 = hard cap; an addition is "post-hoc" in section 10 and cannot be a finalist)

**Common definitions.** Filled 1-minute grid for minutes 0..m_t − 1 as KQ-01 (missing minute = previous close,
never forward information); 5-min bar k = minutes 5k..5k+4, complete when 5k + 4 <= m_t − 1. Windows: SO = minutes
0..m_t − 1; W60 / W30 = the last 60 / 30 minutes (never before 09:30; at 09:50 all three are the same 20 minutes).
Per 5-min bar: u = ln(H/O), d = ln(L/O), c = ln(C/O), hl = u − d; pk = hl² / (4 ln 2); rs = u(u − c) + d(d − c);
gk = 0.5 hl² − (2 ln 2 − 1) c². 5-min returns r_k = ln(C_k / C_{k−1}), r_0 = ln(C_0 / O_0).
Efficiency of a window W: `eff(W) = |C_last − O_first| / (max H − min L)` over the ACTUAL 1-minute bars inside W
(the same way the target is measured; the filled grid is used for the 5-min estimators only); missing when W has
no actual bar or its range is 0 [R7].

**Fitting (identical for C01-C15).** Regressors = all of B3's + the candidate's features, per tau. Each feature is
winsorised at its FIT 1st / 99th percentile per tau, standardised with FIT mean / sd per tau, and entered as x and
x² (shape effects may be U-shaped). A missing feature is set to 0 after standardising, with a 0/1 missing dummy.
No per-candidate tuning; winsor limits and scalers are part of sets F / P.

| id | family | features added to B3 (exact) |
|---|---|---|
| C01 | EFF | `e_so` = eff(SO): today-so-far efficiency from 09:30, read at tau |
| C02 | EFF | `e_w60` = eff(W60) |
| C03 | EFF | `e_w30` = eff(W30) |
| C04 | DRIFT | `g_p_so` = 1 − mean(rs) / mean(pk) over the complete 5-min bars of SO, clipped to [−1, 1]; missing when mean(pk) = 0. **Scout's primary method; the registry's own question.** |
| C05 | DRIFT | `g_p_w60` = the same over W60 |
| C06 | DRIFT | `g_gk_so` = 1 − mean(rs) / mean(gk) over SO, clipped to [−1, 1]; missing when mean(gk) <= 0 |
| C07 | PATH | `vr56` = sum_j R_j² / sum_k r_k²; R_j = non-overlapping 30-min log returns from 09:30 (blocks with 30(j+1) <= m_t), r_k = the 5-min returns inside those blocks; missing at 09:50 (no complete block) and when the denominator is 0. At 09:50 C07 therefore equals B3. |
| C08 | PATH | `runshare` = share of consecutive pairs of non-zero 5-min returns in SO with the same sign (zeros dropped first; a pair is "same" whether both up or both down); missing with fewer than 3 non-zero returns |
| C09 | PATH | `m_noise` = |ln(p0 / O_0930)| ÷ the mean of the same quantity at this tau over the previous 20 K-sessions (>= 15 valid; a past session is valid here when its first bar is at m <= 4 and its p0 at this tau is defined; missing when fewer than 15 or when the mean is 0 [R7]); O_0930 = open of the first bar (09:30 is a measuring point read at tau, not a decision) |
| C10 | EFF | `e_or20` = eff(minutes 0..19): opening-range efficiency, held fixed for all later tau (at 09:50 identical to C01-C03) |
| C11 | MKT | `mkt_e` = cross-sectional median of e_so, and `mkt_g` = median of g_p_so, over the rows with elig = 1 of the same (session, tau), whether or not their target later turns out valid [R7]: the commonality check |
| C12 | MKT | `spy_e` = SPY's e_so and `spy_g` = SPY's g_p_so at the same tau |
| C13 | EFF | `e_prev` = this stock's valid E in the same window at the previous K-session (same-clock persistence across days; B3 already has the 20-session mean) |
| C14 | COMBO | linear / logistic with e_so, g_p_so, vr56, m_noise, mkt_e together (x and x² each) |
| C15 | COMBO | linear / logistic with every feature of C01-C13 and B4's range inputs |
| C16 | GBT | gradient-boosted trees (scikit-learn HistGradientBoostingRegressor / Classifier: max_iter 200, learning_rate 0.05, max_leaf_nodes 31, min_samples_leaf 2000, l2_regularization 1.0, random_state 20270101, no early stopping) on raw B4 regressors + every feature of C01-C13 + m_t; one model for all tau. The "stronger learner must agree" check; compared with B3G. |

Notes. (1) e_so and g_p on ONE merged bar correlate 0.92 (scout), so C04-C06 are built from 5-min sub-blocks and
must be read next to C01; a win of C04 that C01 also has is "plain persistence of efficiency", reported as such.
(2) 1-min Rogers-Satchell is not used (it lost everywhere in KQ-01). (3) 09:50 has 20 minutes of inputs (4 five-minute
bars): flagged thin in every table. (4) Hurst / DFA and order-flow features are rejected (SOURCES 9-10); the gamma
channel (KQ-05) is not re-opened. (5) Deviation from the scout: trailing windows use 20 sessions (KQ-01's
convention), not 14; block length is 5 min only (k = 15 / 30 not registered). (6) [R10] C11 and C12 add the
same number to every stock of a (session, tau), so they cannot change the order of stocks inside it: their
top-decile precision equals B3's and pass condition 2 is out of reach by construction. They are the commonality
diagnostic; their best possible verdict is PROMISING, and a finalist slot is not spent on them (section 8).

**Estimator self-test (builder, before the panel; made-up paths, seed 20270101).** Driftless Brownian path, 8,000
sub-steps per minute, 390 minutes, 200 paths [R8: 60 paths leave a standard error of about 0.013 on the mean
ratio, so a correct formula could miss the band by chance]: mean pk / true and mean rs / true on 5-min bars within 0.96..1.02
(KQ-01 missed 0.94 at 1,000 sub-steps by 0.0001: the step count is raised here, stated before running). With a
drift of 2 sd per minute: rs stays within 0.94..1.02 and pk exceeds 5. And mean g_p_so at hour-drift 0 / 1 / 2 sd
is strictly increasing. Fail -> INFRA until the formula is fixed; formulas cross-checked against one open
implementation (SOURCES wrote them from memory).

---

## 7. Scoring (one script per stage; the holdout script is frozen before the holdout file is opened)

Per scored row: squared error (E − f)²; Brier (event − p)² for trend and for chop.
Per session s (all tau, all symbols; each session weighs the same):
- **Primary:** `d_s = MSE_s(B3) − MSE_s(k)`. Out-of-sample R² beyond B3 = 1 − mean_s MSE_s(k) / mean_s MSE_s(B3).
- Rank: Spearman of (f_k − f_B3) with (E − f_B3) within each (session, tau), averaged over the session's tau;
  not defined (shown n/a, left out of the average) where f_k − f_B3 is the same for every row [R11].
- Events: Brier skill vs B3 = 1 − mean BS(k) / mean BS(B3), for trend and chop.
- Top decile [R11]: within each (session, tau) with n scored rows, the ceil(0.10 x n) rows with the highest p_trend
  (p_chop). Ties at the cut are shared: precision is the expected event share under a random order of the tied
  rows (so a forecast that is the same for every row, B0 and B1, has precision = the base rate exactly).
  Session values: prec_s = mean over the session's tau of the precision; base_s = mean over its tau of the event
  share among all scored rows; gap_s(k, ref) = prec_s(k) − prec_s(ref). **Lift = mean_s prec_s ÷ mean_s base_s**
  (a ratio of means; no per-session ratios).
- The same statistics are computed against each candidate's matched reference (section 5); for C01-C14 that is B3.
For every per-session series: mean, **day-clustered t** (mean ÷ (sd / sqrt(T))), **Newey-West t with 5 Bartlett
lags**, **gate t = the smaller of the two**, lag-1 autocorrelation, best-session share (max d_s ÷ sum when the sum
is positive), mean without the best session and without the top 2 sessions, share of sessions with d_s > 0.
Splits (same statistics): by tau, liquidity third, bar tier, tick tier, price bucket, bar-source tier on the
holdout (2-year history bars / Live session bars), calendar month. No split by anything known only at the close.
Every table states the source label and n sessions / n rows. HOLDOUT.md counts every holdout row printed.

**Sensitivity checks (finalists + baselines only; no gate; cannot change finalists or the verdict).**
- S1 all eligible rows with ticks >= 1 and n60 >= 30 (looser validity), VALIDATION and HOLDOUT.
- S2 adjusted target: E minus the FIT mean E of its (tau, n60 bucket 45-49 / 50-54 / 55-60, ticks bucket 5-9 /
  10-19 / 20-49 / 50-199 / 200+) cell. Diagnostic (conditions on the outcome window).
- S3 numerator and denominator: Spearman of (f_k − f_B4) with |c − o| / p0 and with (hi − lo) / p0 separately.
- S4 market-wide share: refit the finalist with each feature replaced by (a) its (session, tau) cross-sectional
  median only, (b) its deviation from that median only; share of the lift from (a).
- S5 top decile picked within cell (session x tau x liquidity third x bar tier x tick tier; groups with fewer
  than 30 rows left out) instead of within (session, tau) [R11].
- S6 HOLDOUT scored with coefficient set F (no refit on validation).
- S7 set F refitted without 2025-04-03..2025-04-11 (shock week), VALIDATION only.
- S8 weekly blocks: t of the per-calendar-week mean of d_s (serial-correlation check; lag-1 was 0.37 in KH-04).

---

## 8. Finalists and pass bar (fixed now)

**Finalist rule (VALIDATION, set F, primary statistic) [R9, R10, R12].** All 16 candidates and 6 baselines are
reported, failures first. The ranking number of a candidate is its mean d_s against its MATCHED reference (B3 for
C01-C14, B4 for C15, B3G for C16). C11 and C12 are ranked and reported but are not eligible as finalists (note 6
of section 6). At most 3 finalists, at least 1:
1. the eligible candidate with the largest ranking number;
2. only when pick 1 is C14, C15 or C16: the best of C01-C10 / C13 (largest ranking number);
3. the best eligible candidate of a family not yet picked (EFF, DRIFT, PATH, COMBO, GBT), only if its validation
   gate t against its matched reference is >= 2.0.
Ties are broken by the lower id. Picks 1 and 2 go to the holdout even if they do not beat their reference (the
holdout then confirms "no lift").
Companion: C16 and B3G are scored on the holdout only for pass condition 7 (C16 is a finalist only if picked above).
**Range-controlled twin [R13].** For each finalist k in C01-C14 the twin "k+R" = B4's regressors + k's features,
fitted exactly as k (sets F and P). It is a control, never a finalist, and exists only for pass condition 6.
For C15 the twin is C15 itself (reference B4); for C16 it is C16 (reference B3G).

**PASS — HOLDOUT, coefficient set P, against the finalist's matched reference (B3 for C01-C14, B4 for C15, B3G
for C16) [R9].** d_s = MSE_s(reference) − MSE_s(k). A finalist passes only if ALL hold:
1. mean d > 0 with gate t >= 3.0 on d_s (family bar for 16 counted candidates: Bonferroni one-sided 0.05 / 16 ->
   z = 2.73, about 3.0 on the ~24 independent weeks of the holdout; sqrt(2 ln 16) = 2.35; 3.0 covers both);
2. practical size [R11]: top-decile trend-hour lift (mean_s prec_s ÷ mean_s base_s) >= 1.25 AND mean_s gap_s(k,
   reference) >= 2.0 points (the tier control);
3. mean d > 0 at >= 4 of the 5 decision times;
4. mean d > 0 in every liquidity third AND every bar tier AND every tick tier AND both bar-source tiers (2-year
   history bars, Live session bars) [R12: falsifier (c) of section 1 names the tick tier, and the Live tier is the
   only one free of the survivorship / split-adjustment limits of section 2];
5. one-big-day check: mean d without the top 2 sessions > 0 and best-session share < 50%;
6. range and activity control [R13]: the twin k+R against B4 has mean d > 0 with gate t >= 2.0 AND a top-decile
   trend precision gap against B4 above 0 points. (The first draft compared k itself with B4. That comparison is
   not like for like: k has no range inputs, so a real shape signal could lose it and nothing was learned about
   "beyond range". k against B4 is still printed, labelled "not nested".) For C15 / C16 this is condition 1;
7. stronger learner agrees: C16 against B3G has mean d > 0 with gate t >= 2.0.

**PROMISING:** condition 1 holds but any of 2-7 fails (significant, not big or broad enough).
**FAIL** otherwise ("no lift beyond the clock, the tier and the stock's own habit").
**INFRA** (no verdict): fewer than 90 scored holdout sessions; more than 10% of a block's sessions not FULL; more
than 5% of eligible holdout rows not valid (guarded beforehand by the build-time check of section 4, which can
itself end the run as INFRA at stage 1); the estimator self-test fails; or a locked-block assert fires.
The study verdict is the best finalist's verdict; every finalist is reported. A second line shows the same against
B1 (clock only), labelled "includes tier and own-hour habit"; it is not the verdict.

---

## 9. Use of the result

- **If PASS (report only):** (a) a candidate FEATURE for Kestrel-M, to be tested in lane M under its own
  pre-registered ship bar; (b) a descriptive Move Hunt day-shape tag per stock-hour for the capture tables.
  Either goes to the owner as a question first, with the prior record (regime switches 0 of 74, day-class gate
  0 of 84, day-type rules 0 of 31).
- **Never (rule 26 guardrails; PROT-27):** no "trend day" / "chop day" label for a session; no setup R scored by the
  forecast; no gate on a proven setup; no day-type on/off switch; no sizing, stop or exit dial; no live per-setup
  filter. Nothing is applied. No backlog row is written by this run.
- **If FAIL:** the report says so and keeps what is reusable (the base-rate table of E by clock and tier, the
  random-walk reference, the self-test).

---

## 10. Configurations counter and stage plan

| group | ids | count |
|---|---|---|
| Baselines (references) | B0, B1, B2, B3, B4, B3G | 6 |
| Single-feature-group candidates | C01-C13 | 13 |
| Fitted combinations | C14, C15 | 2 |
| Stronger learner | C16 | 1 |
| **Candidates** | C01-C16 | **16 (cap 16)** |
| Series scored on VALIDATION | | 22 |
| Finalists scored on HOLDOUT | <= 3 (+ baselines, + C16 / B3G companion) | <= 3 |
| Range-controlled twins (control refits of finalists, pass condition 6 only, never finalists) [R13] | k+R | <= 3 |
| Eligibility rung (decided on FIT bar counts only, no E read) [R1] | rung 0 or rung 1 | 1 used |
| Forecast outputs per series | E (primary), trend, chop | 3 |
| Sensitivity checks (no gate) | S1-S8 | 8 |
| Post-hoc additions | none | 0 |
| Scored so far | | 0 |

| stage | what | reads |
|---|---|---|
| 1 Build | self-test + `rw_ref.json`; packs -> `/home/user/kq18-scratch/panel_dev.parquet`, `panel_holdout.parquet`, `sessions.csv`; look-ahead check (recompute 3 rows with separate code; multiply every bar of TODAY at m >= m_t by 3: no feature, no eligibility flag and no tier may change; then multiply the previous K-session's target window by 3: e_prev, e_own20, tk_med20 MUST change, which shows the check has power) [R16]; the E8 build-time check and its rung; raw packs deleted as it goes (scratch <= 5 GB); BUILD.md | packs |
| 2 Analysts A / B / C | A: baselines B0-B4, base-rate and tier tables, cuts.json. B: C01-C13. C: C14-C16, B3G. All with set F on VALIDATION; finalists by the rule above | panel_dev |
| 3 Freeze | finalists, their range-controlled twins, set P coefficients (incl. winsor limits, scalers, dropped columns), cuts.json and the ONE holdout script hashed AND committed (KQ-01 froze by hash only) | panel_dev |
| 4 Skeptic (before the holdout; KQ-01 ran it after, here it must be able to block) | look-ahead (target starts at m_t, features end at m_t − 1, DST weeks), leakage of cut-offs / scalers, survivorship, tick / bar artefact (S1, S2, S5), share of non-whole-cent prices and any change of the minimum price step inside the sample, multiple testing, independent re-code of E and g_p on a sample | panel_dev, a few FIT packs |
| 5 Holdout | one run of the frozen script: finalists + baselines + companion, every table of section 7 in one pass; rows printed counted | panel_holdout |
| 6 Skeptics | two separate passes try to break the holdout result; their numbers win where they disagree | both panels |
| 7 NOTES.md, REGISTRY / KNOWLEDGE lines | failures first, plain English, source labels | — |

Every script: drop and assert no row dated 2024-11-01..2025-02-28; assert no pack or row dated after 2026-12-24.

---

## 11. Review changes (before any score)

Adversarial review of this file on 2027-01-01, before any pack was downloaded for this run and before any E,
feature or loss existed. Configurations scored at the time of the review: 0. Details and the items checked and
left unchanged: `PREREG_REVIEW.md`. Candidates stay at 16; no candidate, feature, window, threshold search or
scoring statistic was added. Two control baselines were made harder and one control comparison was corrected.

| # | section | edit | why |
|---|---|---|---|
| R1 | 4, 3, 2, 8, 10 | E8's `nb_own20` and `tk_med20` are taken over ALL present past sessions, not over the valid ones only. A build-time check on FIT (bar counts and cent ranges only) fixes one of two pre-set rungs of E8 (50 / 15, or 55 / 18 if more than 3% of eligible rows are not valid) and ends the run at stage 1 if rung 1 still leaves more than 5%. The builder may not print the holdout's valid-row count | The first draft averaged over windows already cut at n60 >= 45 and ticks >= 5 (biased up) and allowed 5 of 20 invalid hours. In KQ-01's panel about a fifth of eligible rows had fewer than 45 bars in the target hour, so the 5% INFRA limit could have been hit only AFTER the holdout was spent. The rung is outcome-blind |
| R2 | 4 | Tier cuts: liquidity pooled, bar and tick tiers per tau; exact tier formula; ties (two tiers) handled; cells with fewer than 500 fitting rows have no dummy and take the tau mean in B2 | "FIT thirds" was ambiguous (per tau or pooled; nb_own20 piles up at 60), and an empty or tiny cell would have had no B2 forecast or a wild dummy |
| R3 | 5 | B4 gains `bs_so` (share of minutes so far today with a bar) | E depends mechanically on today's bar count and cent range; B3 / B4 knew only their 20-session level. Today's range was already spanned by B4's inputs + ln p0; today's bar count was not |
| R4 | 5 | B3G written out: exactly C16's inputs minus the C01-C13 features, incl. m_t | "B4's regressors in the stronger learner" left open whether B3G gets the clock; without it C16 could "beat" B3G on the time of day |
| R5 | 5 | Constant or duplicate regressors are dropped per fit | C07's missing dummy is 1 on every 09:50 row; C01 = C02 = C03 = C10 at 09:50. Undefined fits otherwise |
| R6 | 4 | No row depends on SPY having a "valid row"; missing SPY features use the standard missing rule | "valid" is defined on the target window: the first draft conditioned every row on SPY's outcome hour |
| R7 | 6 | eff(W) on actual bars (as the target), missing with no bar; m_noise validity and zero denominator; C11's medians over elig = 1 rows regardless of later validity | Ambiguities; the last one would have put target-window information (validity) into a feature |
| R8 | 6 | Self-test on 200 paths, not 60 | Standard error about 0.013 against a band of 0.96..1.02: a correct formula could fail by chance and stop the run |
| R9 | 5, 7, 8 | Matched reference: C15 is judged against B4 and C16 against B3G, on validation (ranking) and on the holdout (conditions 1-5) | C15 / C16 also receive range inputs. Against B3 they could clear t >= 3 on range information alone and then needed only t >= 2 on the shape part: the family bar was weaker for exactly the two most flexible candidates, and the finalist rule would have favoured them for the wrong reason |
| R10 | 6, 8 | C11 / C12 (market-wide features) are reported but not eligible as finalists | They add one number per (session, tau), cannot reorder stocks, so condition 2 is impossible for them; a finalist slot would be wasted. Their verdict ceiling (PROMISING) is stated |
| R11 | 7, 8 | Top decile: ceil(0.10 n) rows, ties shared in expectation, lift = ratio of means; rank n/a for constant shifts; S5 within the full cell | Undefined for B0 / B1 / B2 (tied forecasts) and for C11 / C12; "mean over sessions" of a ratio was ambiguous |
| R12 | 8 | Condition 4 also requires every tick tier and both bar-source tiers; pick 2 only when pick 1 is a combination or the trees; ties by lower id | Section 1 (c) called a tick-tier-only lift an artefact but the pass bar did not test it; the 2-year tier has survivorship and split-adjustment limits the Live tier lacks; "if not pick 1" was ambiguous |
| R13 | 8, 10 | Condition 6 uses the nested twin k+R against B4 (gate t >= 2.0, top-decile gap > 0); k against B4 is still printed as "not nested" | The first draft's k-vs-B4 compares models with different information: a true shape signal could fail it, and it did not answer "does the lift survive the range control" |
| R14 | 2 | Survivorship, split-adjustment basis, donor-pack sessions and sub-penny prints stated | KQ-01 skeptic 1 found all four; the first draft mentioned none, and `ticks` relies on the price scale |
| R15 | 2 | Holdout sentence corrected (KQ-17 / KQ-24 are open and have not read it; other runs such as KQ-05 and KH runs have read sessions of the span) and what is known about it stated; purge vs 20-session trailing window explained | Accuracy; a reader could take the 5-session purge for a leak guard it is not |
| R16 | 10 | Look-ahead unit check extended to eligibility and tiers and given a power test; stage 3 freezes by commit; stage 4 must run before the holdout | KQ-01 deviations (hash-only freeze, skeptic after the holdout) |

Not changed, on purpose: the 16 candidates and their features, the windows, the 20-session convention, the
validity rule (n60 >= 45, ticks >= 5), the event cut-offs (FIT q80 / q20 per tau), the splits and purge, the gate
(t >= 3.0), the 1.25x / +2.0-point size bar, conditions 3, 5 and 7, sensitivity checks S1-S4 and S6-S8.
