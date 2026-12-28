Educational only — not financial advice

# KQ-01 Volatility forecast accuracy — PRE-REGISTRATION

Run 2026-12-27-22 KQ, lane Q, area KQ-01. Written 2026-12-28, committed and pushed BEFORE any forecast is scored.
REPORT ONLY: nothing here changes a setup, exit, stop, size, config, rule or account. PROT-27 is not touched.
Outside methods and their pitfalls: `SOURCES.md` in this folder.

**In plain words (5 lines).**
1. The system sizes every stop from one number per stock per day: ATR14, the average daily range of the last 14 days
   (1R = 0.25 x ATR14). It does not know what today looks like or what time it is.
2. We ask one thing: at 09:50, 10:30, 11:30, 13:00 and 14:30, which number best forecasts how far the stock will
   travel (high minus low) in the NEXT 60 minutes: ATR14, or a range-based estimate built from today's 1-minute bars?
3. 24 candidate forecasts and 5 baselines are fixed below. They are fitted on Apr-Dec 2025, compared on Jan-Jun 2026,
   and at most 3 finalists are scored ONCE on Jul-Dec 2026.
4. A finalist "wins" only if it beats ATR14 by 5% or more on the main error score, on most days, at 4 of the 5 times
   and in every liquidity third. "No lift: ATR14 is good enough" is a valid result.
5. Even a win says nothing yet about trade results. A better forecast is not a better stop (PROT-27 guard).

What was looked at before this file was written: the schema and bar counts of ONE session's packs (2025-06-02, FIT
period) to make the builder rules exact (columns, bar stamps, how many symbols pass each filter). No target, no
forecast and no loss was computed. Configurations scored so far: 0.

---

## 1. Question, mechanism, why it matters

**Question.** For a liquid US stock at a decision time t after 09:50 ET, do Parkinson / Garman-Klass /
Rogers-Satchell estimates from today's 1-minute and 5-minute bars, Yang-Zhang from prior daily bars, or a HAR-type
blend forecast the realised high-low range of the next 60 minutes better than the daily ATR14 the system uses?

**Mechanism (why a candidate could win; each part is falsifiable).**
- *Volatility clusters at several horizons.* A stock that is twice as active as usual in the last 30 minutes tends to
  stay more active in the next hour; a stock that was active last week tends to stay active this week. ATR14 sees only
  the 14-day horizon and nothing of today. (Corsi 2009; research/swarm_1207: move SIZE is predictable.)
- *High-low ranges use more of each bar than closes do.* Parkinson / Garman-Klass / Rogers-Satchell are several times
  more efficient than close-to-close variance on the same bars, so a short window can already be a usable reading.
- *Volatility has a time-of-day shape.* The first hour is wide, midday narrow. A constant fraction of ATR14 is too
  tight early and too wide at midday. (Andersen-Bollerslev 1997.) This part is "knowing the clock", and it is
  measured separately from "knowing today" (baselines B0 and B0T below).
- *What would falsify it:* (a) 1-minute ranges are dominated by bid-ask bounce and discrete trading, so the intraday
  estimates are noise once ATR14 gets its own time-of-day scale; (b) the lift exists only at 09:50 (the opening range,
  already known from research/movehunt_1127) or only in illiquid names.

**Why it matters.** 1R = 0.25 x ATR14 (PROT-27; 52 of 63 Live setups use 0.20-0.35 ATR, explorer B17). If the coming
hour's range is forecast better, a stop can be a more constant fraction of the move that is actually coming, instead of
tight on active days and loose on quiet ones. This study measures ONLY forecast accuracy. Any stop change needs the
PROT-27 change guard (beat t1s1 on the same signals, per setup, costs in, >= 15 Testing sessions, owner approval).

**Prior results this builds on / must not contradict silently.** swarm_1207 (size predictable, direction not; regime,
weekday, opex, SPY gaps did not predict range in own-ATR units); movehunt_1127 (09:30-09:49 range in ATR units is the
best single predictor of movers: used here as reference baseline B2); explorer 2026-12-27-B-stop-size (stops 2-4x
wider catch no more move); stopfloor_1127 (tight stops lose mainly to cost); swarm1010 w4 (5-min ATR trails worse);
stoplab (stop-width multipliers, no estimator comparison). P44 "hold to the set stop / target" is not questioned.

---

## 2. Data, source labels, the locked block

| block | target sessions | bar tier (source label) | use |
|---|---|---|---|
| warm-up | 2025-03-03..2025-03-31 | 2-year history bars | trailing features only, no targets |
| FIT | 2025-04-01..2025-12-31 | 2-year history bars | fit calibrations / regressions |
| VALIDATION | 2026-01-02..2026-06-30 | 2-year history bars | compare all 29 series, pick <= 3 finalists |
| HOLDOUT | 2026-07-01..2026-12-24 | 2-year history bars to 2026-10-05, Live session bars from 2026-10-06 | scored ONCE |

- 1-minute packs: release `bars2y-<YYYY-MM>` (sessions to 2026-10-05) and `bars-<YYYY-MM>` (from 2026-10-06), assets
  `1min-<day>.parquet` (symbol, ts UTC = bar START, open, high, low, close, volume; RTH; trade bars only, a minute
  with no trade has no row) and `1day-<day>.parquet` (Alpaca daily bars, about 80 calendar days up to AND INCLUDING
  the session; ts = 00:00 ET of the bar date). `bars-2024-09` / `bars-2024-10` are never read.
- The HOLDOUT spans two bar tiers. Every holdout number is shown for the whole holdout (said to be both tiers) and
  per tier. Live trades (section 9) are labelled Live.
- **Locked block 2024-11-01..2025-02-28: never read, never downloaded.**
  - No 1-min pack before 2025-03-03 is downloaded. Pack data before 2024-11-01 is not used at all.
  - A `1day` pack holds about 80 calendar days, so the packs of sessions before 2025-05-20 contain locked-dated daily
    rows. Those packs are NOT opened. For target sessions 2025-04-01..2025-05-19 the daily history comes from the
    "donor" pack `1day-2025-05-20.parquet` (rows dated >= 2025-03-03 and < the session). From 2025-05-20 each session
    uses its own `1day` pack.
  - Footer check before any `1day` pack is loaded: read only the parquet footer statistics of `ts`; if min(ts) is
    before 2025-03-01, delete the file unopened, log it, and use the next session's pack as donor.
  - Consequence (stated, checked by the skeptic): on the 34 donor sessions a symbol that left the universe before
    2025-05-20 has no daily history and is not eligible. This touches FIT only.
- The first target session is 2025-04-01 because 21 daily bars dated 2025-03-03 or later are needed (section 4).
- This is a forecast-scoring study on bars. No trade simulator is written or used (rule 31). The only trade R in the
  study is Live R after LR8 costs in section 9.

---

## 3. Time grid, unit, target

**Bar stamps.** A 1-minute bar stamped HH:MM covers HH:MM:00-HH:MM:59. m = minutes from 09:30 ET to the bar stamp
(09:30 -> 0, 15:59 -> 389). UTC stamps are converted to America/New_York.

**Unit.** One row = (symbol, session, decision time tau), tau in {09:50, 10:30, 11:30, 13:00, 14:30} ET,
m_t = {20, 60, 120, 210, 300}. Nothing before 09:50.

**Decision instant and "decision minute".** The decision is made at tau:00, when the bar stamped m_t - 1 has just
closed (the system fires on 5-minute bar closes). The decision minute is bar m_t - 1.
- Features use only bars with m <= m_t - 1 of the session, and prior sessions.
- The target uses only bars with m_t <= m <= m_t + 59 (strictly after the decision minute).
- Target windows: 09:50-10:49, 10:30-11:29, 11:30-12:29, 13:00-13:59, 14:30-15:29. The first two overlap by 20
  minutes; all inference is on per-session means, so this does not inflate any t.

**Decision price.** p0 = close of the last ACTUAL 1-min bar with m_t - 5 <= m <= m_t - 1.

**Primary target.** hi60 = max high, lo60 = min low over the actual bars with m_t <= m <= m_t + 59.
`y_range = max(hi60 - lo60, 0.01) / p0` (no bar in the window: hi60 - lo60 = 0). The $0.01 floor is one tick;
`y_floor` = 1 when it binds. Variance-like target: `y_v = y_range^2`.

**Other targets (stored by the builder, descriptive only, never a gate):**
- `y_env = max(max(hi60, p0) - min(lo60, p0), 0.01) / p0` (range including the decision price).
- `y_exc = max(hi60 - p0, p0 - lo60, 0.01) / p0` (symmetric excursion: the larger of the best and the worst move).
- `y_range120`: as y_range over m_t <= m <= min(m_t + 119, 389). `y_rangeclose`: over m_t <= m <= 389.

---

## 4. Session calendar and universe filter (all known at the decision instant)

**FULL session.** A session is FULL when SPY has >= 385 actual 1-min bars with first m = 0 and last m >= 388, AND at
least 2,000 symbols have a bar with m >= 330. Half-days (13:00 closes: 2025-07-03, 2025-11-28, 2025-12-24,
2026-11-27, 2026-12-24) and short packs (known: 2026-12-02, 2026-12-15) fail this. The calendar K is the ordered list
of FULL sessions from 2025-03-03; non-FULL sessions are removed from K (no targets, skipped by every "previous N
sessions" feature) and listed in `sessions.csv`. Daily bars are NOT filtered by K (ATR14 is computed as the system
does). FULL uses the whole day's pack: it is a data-quality exclusion, not a selection on outcomes.

**Valid symbol-session** V(i, s): s in K, the symbol's first bar has m_first <= 4, and it has >= 195 actual 1-min bars
in s. (Used only for PAST sessions in trailing features.)

**Daily inputs** (Alpaca daily bars from the `1day` pack, rows with ET date < session, locked rows never present;
g = the last 30 such bars):
- `n_daily` = number of bars in g. `prev_close` = close of the last bar.
- `atr14` = the system's ATR14 exactly as `mcf/features.py atr(daily, n=14)` via `mcf/data/priors.py`:
  TR_i = max(H_i - L_i, |H_i - C_{i-1}|, |L_i - C_{i-1}|); atr14 = simple mean of the last 14 TR (dollars).
  Fixed for the whole session. The session's own daily bar (present in the pack) is excluded.
- `dv_med20` = median of close x volume over the last 20 bars.

**Eligibility** (`elig` = 1 when ALL hold; every scored number uses elig = 1 rows only, the same rows for every series):
- E1 session in K and block in {FIT, VALIDATION, HOLDOUT}.
- E2 `n_daily >= 21`, `prev_close >= 2.00`, `p0 >= 2.00`.
- E3 `dv_med20 >= 5,000,000` dollars (the live core tier uses a $5M 20-day floor).
- E4 `atr14 / prev_close >= 0.01` (the live universe's `min_atr_pct`: drops bond / T-bill ETFs).
- E5 today so far: `m_first <= 4`; actual 1-min bars with m < m_t: `n_bars_sofar >= 0.5 x m_t`; p0 defined (a bar in
  the last 5 minutes).
- E6 trailing history: `wr_prev` valid, `wr_n20 >= 15`, `rv_d` valid, `rv_w_n >= 4`, `rv_m_n >= 15` (section 5).
- E7 adjustment guard: `|ln(p0 / prev_close)| <= ln 3`.

E2-E4 = `elig_static`. On the look-at session (2025-06-02) about 2,880 symbols pass elig_static and about 2,400-2,470
also pass E5 at each tau, so the panel is roughly 5 million rows.

**Result splits (fixed).** Liquidity tercile by `dv_med20`: the two cut points are the 33.33rd / 66.67th percentiles of
dv_med20 over FIT fitting rows, frozen in `cuts.json`. Price bucket by p0: [2, 10), [10, 30), [30, 100), [100, inf).
Also by tau, by bar tier (holdout) and by calendar month.

---

## 5. Features (exact)

**Filled 1-min grid (features only).** For a symbol with m_first <= 4, minutes 0..m_t - 1: an actual bar keeps its
OHLC; a missing minute after m_first gets O = H = L = C = the previous minute's close; minutes before m_first get
O = H = L = C = the first bar's open. Forward information is never used. 5-min bar k (k = 0, 1, ...) = minutes
5k..5k+4 of the filled grid: O of the first, max H, min L, C of the last. m_t is a multiple of 5, so every 5-min bar
with 5k + 4 <= m_t - 1 is complete. If m_first > 4 the intraday features are NaN (row not eligible).

**Per-bar terms** (bar i with O, H, L, C; ln = natural log): hl = ln(H/L), c = ln(C/O), u = ln(H/O), d = ln(L/O).
- Parkinson: `pk_i = hl^2 / (4 ln 2)`
- Garman-Klass: `gk_i = 0.5 hl^2 - (2 ln 2 - 1) c^2`
- Rogers-Satchell: `rs_i = u (u - c) + d (d - c)`

**Windows** at decision time tau (never before 09:30): W30 = minutes max(0, m_t - 30)..m_t - 1; W60 = minutes
max(0, m_t - 60)..m_t - 1; SO (since open) = minutes 0..m_t - 1. At 09:50 all three are the same 20 minutes; at
10:30 W60 = SO. `v_<est>_<bar>_<win>` = MEAN of the per-bar term over the bars of the window (bar = 1m or 5m), i.e.
variance per bar.

**Raw 60-minute range, intraday:** `x = max(1.5958 x sqrt(v x 60 / b), 0.01 / p0)`, b = 1 or 5 (1.5958 = sqrt(8/pi);
the constant is absorbed by the calibration and is kept only so the fitted scale can be read against theory).

**Yang-Zhang, daily** (n = 10 or 20; bars 1..n = the last n daily bars before the session, C_0 = the close before
bar 1): j_i = ln(O_i / C_{i-1}); c_i, u_i, d_i as above.
`v_O` = sample variance (n - 1 divisor) of j; `v_C` = sample variance (n - 1) of c; `v_RS` = mean of rs_i;
`k = 0.34 / (1.34 + (n + 1) / (n - 1))`.
- `v_yz_d<n> = v_O + k v_C + (1 - k) v_RS` (the published estimator, overnight gap included)
- `v_yzrth_d<n> = k v_C + (1 - k) v_RS` (open-to-close part only)
- Raw 60-minute range: `x = max(1.5958 x sqrt(v x 60 / 390), 0.01 / p0)`.

**Same-window history (B1).** For a past session s and the same tau: `wr(i, s, tau)` = y_range of that session
(its own p0, hi60, lo60, same floor), valid when V(i, s) holds and p0 is defined.
`wr_prev` = wr at the previous K-session. `wr_mean20` = mean of the valid wr over the previous 20 K-sessions,
`wr_n20` = how many were valid.

**Opening range (B2).** `or20 = max(max H - min L over actual bars with 0 <= m <= 19, 0.01) / p0`.

**Realised variance (HAR).** On the filled grid of a whole session (minutes 0..389, 78 five-minute bars):
`rv5_day = sum_k r_k^2`, r_1 = ln(C_1 / O_1), r_k = ln(C_k / C_{k-1}); valid when V(i, s).
- `rv_d` = rv5_day of the previous K-session.
- `rv_w` = mean of the valid rv5_day over the previous 5 K-sessions (`rv_w_n` valid).
- `rv_m` = mean over the previous 20 K-sessions (`rv_m_n` valid).
- `rv_today` = sum of r_k^2 over the complete 5-min bars with 5k + 4 <= m_t - 1 of today's filled grid.
- Each is floored at (0.01 / p0)^2 before logs.

**ATR as a forecast input.** `x_b0 = atr14 / p0`.

The time-of-day factor S of SOURCES.md section 6 is not applied by hand: every series is calibrated separately per
decision time (section 6), and at a fixed tau the window-to-target clock ratio is one constant, which the per-tau
intercept absorbs. ATR14 gets the same treatment (B0T), so no series can win only by knowing the clock.

---

## 6. Baselines, candidates, calibration

**Calibration family (identical for every series except B0).** For series k and decision time tau, on the fitting
rows: OLS of `ln y_range = a + b ln x + e` (HAR / B2: several regressors). Then
- range forecast `f = exp(a + b ln x)`;
- variance-scale forecast `h = s x f^2`, with the smearing factor `s = mean(y_v / f^2)` over the same fitting rows
  (so mean(y_v / h) = 1 on the fitting rows: the intercept is QLIKE-optimal given the slope).
One (a, b, s) per series per tau: 5 calibrations per series. Pooled across symbols; never per symbol.

**Fitting rows.** elig = 1, not purged, and
- coefficient set **F** (used to score VALIDATION): FIT sessions 2025-04-01..2025-12-31;
- coefficient set **P** (used to score HOLDOUT; primary): FIT + VALIDATION sessions 2025-04-01..2026-06-30, computed
  from the dev file only and committed (`coefs_P.json`) before the holdout file is opened.

### Baselines (5; they are references, never finalists)

| id | definition |
|---|---|
| **B0** | The system's shape, literal: ONE constant for all times. `h = kappa x x_b0^2`, kappa = mean(y_v / x_b0^2) over all fitting rows (all tau pooled); `f = exp(mean(ln y_range - ln x_b0)) x x_b0`. |
| **B0T** | ATR14 with the SAME calibration family as every candidate: per-tau intercept + slope on x = x_b0. **This is the baseline the gate is applied to** (the stricter one). B0 -> B0T = what the clock alone is worth. |
| **B1a** | Same window yesterday: x = wr_prev. |
| **B1b** | Same window, trailing 20 sessions: x = wr_mean20. |
| **B2** | Opening range next to ATR (movehunt_1127): per-tau OLS of ln y_range on [1, ln x_b0, ln or20]. |

### Candidates (24 = the hard cap; nothing may be added without a "post-hoc" line in section 11)

Each of C01-C22 is x from section 5 with the per-tau intercept + slope calibration.

| id | name | raw input |
|---|---|---|
| C01 | PK-1m-W30 | Parkinson, 1-min bars, last 30 min (`v_pk_1m_w30`) |
| C02 | PK-1m-W60 | Parkinson, 1-min bars, last 60 min |
| C03 | PK-1m-SO | Parkinson, 1-min bars, since the open |
| C04 | PK-5m-W30 | Parkinson, 5-min bars, last 30 min |
| C05 | PK-5m-W60 | Parkinson, 5-min bars, last 60 min |
| C06 | PK-5m-SO | Parkinson, 5-min bars, since the open |
| C07 | GK-1m-W30 | Garman-Klass, 1-min bars, last 30 min |
| C08 | GK-1m-W60 | Garman-Klass, 1-min bars, last 60 min |
| C09 | GK-1m-SO | Garman-Klass, 1-min bars, since the open |
| C10 | GK-5m-W30 | Garman-Klass, 5-min bars, last 30 min |
| C11 | GK-5m-W60 | Garman-Klass, 5-min bars, last 60 min |
| C12 | GK-5m-SO | Garman-Klass, 5-min bars, since the open |
| C13 | RS-1m-W30 | Rogers-Satchell, 1-min bars, last 30 min |
| C14 | RS-1m-W60 | Rogers-Satchell, 1-min bars, last 60 min |
| C15 | RS-1m-SO | Rogers-Satchell, 1-min bars, since the open |
| C16 | RS-5m-W30 | Rogers-Satchell, 5-min bars, last 30 min |
| C17 | RS-5m-W60 | Rogers-Satchell, 5-min bars, last 60 min |
| C18 | RS-5m-SO | Rogers-Satchell, 5-min bars, since the open |
| C19 | YZ-D10 | Yang-Zhang, 10 prior daily bars, gap included (`v_yz_d10`) |
| C20 | YZ-D20 | Yang-Zhang, 20 prior daily bars, gap included |
| C21 | YZrth-D10 | Yang-Zhang open-to-close part, 10 prior daily bars (`v_yzrth_d10`) |
| C22 | YZrth-D20 | Yang-Zhang open-to-close part, 20 prior daily bars |
| C23 | HAR | per-tau pooled OLS of ln y_range on [1, ln rv_d, ln rv_w, ln rv_m, ln rv_today, ln wr_mean20] |
| C24 | HAR+ATR | C23 plus ln x_b0 (does anything add to ATR, and does ATR add to the rest?) |

Notes. C21 / C22 are added at pre-registration inside the cap (the dispatcher's list has 22). In C23 the regressor
`wr_mean20` is the stock's own time-of-day profile for that window (Andersen-Bollerslev, per symbol); the market-wide
clock is the per-tau intercept. C24 nests B0T, so its t against B0T is conservative (SOURCES section 8); it is read
as stated, with no adjustment in its favour. HAR is "walk-forward" in the sense of sets F and P: fitted on earlier
dates, scored on later ones.

---

## 7. Splits, purge, stages

- Splits are by session date only (section 2). **Purge:** the first 5 K-sessions of VALIDATION (expected 2026-01-02,
  01-05, 01-06, 01-07, 01-08) and of HOLDOUT (expected 2026-07-01, 07-02, 07-06, 07-07, 07-08) carry `purge = 1`: they
  are in the files, feed trailing features, and are never fitted on or scored.
- **Files.** The builder writes dev (FIT + VALIDATION) and holdout to separate files. Nobody opens
  `panel_holdout.parquet` before stage 5. The builder's own checks on it are limited to schema, row counts per
  session and NaN counts of FEATURE columns; no statistic of any target column is computed or printed.

| stage | what | reads |
|---|---|---|
| 1 Build | packs -> panels, `sessions.csv`, `BUILD_LOG.md`; raw packs deleted after reduction (scratch <= 5 GB) | packs |
| 2 Dev | coefficient set F; all 29 series scored on VALIDATION; finalists picked by the rule below | panel_dev |
| 3 Skeptic | section 10 checklist on dev; an independent re-code of the estimators and losses on a sample | panel_dev, a few FIT packs |
| 4 Freeze | finalists, `coefs_P.json`, `cuts.json` and the holdout script committed and pushed | panel_dev |
| 5 Holdout | ONE run of the frozen script: finalists + 5 baselines, every number of section 8 in one pass | panel_holdout |
| 6 Live (descriptive) | section 9; may start after stage 4 | panel_live_x, Live journals |

**Finalist rule (VALIDATION, coefficient set F, mean QLIKE as in section 8).** At most 3, at least 1:
1. the candidate with the lowest validation QLIKE;
2. the best fixed-formula candidate (C01-C22), if not already pick 1;
3. the next-best candidate from a family not yet picked (families: PK, GK, RS, YZ, HAR), only if it beats B0T on
   validation QLIKE.
Picks 1 and 2 go to the holdout even if they do not beat B0T on validation (the holdout then confirms "no lift").
All 24 candidates and 5 baselines are reported at stage 2, failures first.

---

## 8. Losses, comparison, pass bar

Row losses (y = floored target, forecasts from section 6):
- **Primary: QLIKE on the variance scale** (Patton 2011): `L = y_v / h - ln(y_v / h) - 1`.
- Secondary: MSE of log range `(ln y_range - ln f)^2`.
- Secondary: cross-sectional Spearman rank correlation between h and y_range per (session, tau), averaged over the
  tau of a session.
- Always shown: bias `mean(y_v / h)` per tau; share of rows with y_floor = 1; share of rows where x sat on its floor.
- MAE is never used to rank.

**Aggregation.** Per-session mean loss Lbar(k, s) = mean over that session's elig rows (all tau, all symbols).
Level = mean over sessions (each session weighs the same). Relative improvement of candidate k over baseline B:
`RI = 1 - mean_s Lbar(k, s) / mean_s Lbar(B, s)`.

**Comparison (sessions are the unit; Diebold-Mariano style).** d_s = Lbar(B, s) - Lbar(k, s), T sessions.
- day-clustered t = mean(d) / (sd(d) / sqrt(T)), sd with T - 1;
- Newey-West t with 5 Bartlett lags (long-run variance = g_0 + 2 sum_{l=1..5} (1 - l/6) g_l);
- **gate t = the smaller of the two**;
- RI and mean(d) without the best session and without the top-2 sessions (largest d_s); best-session share =
  max(d_s) / sum(d_s) when the sum is positive.
- The same per tau, per liquidity tercile, per price bucket, per bar tier and per month.

**PASS bar — HOLDOUT, coefficient set P, against B0T.** A finalist PASSES only if ALL hold:
1. RI (QLIKE) >= 5%;
2. gate t >= 3.0 (allowance for up to 24 candidates: sqrt(2 ln 24) = 2.52);
3. mean(d) > 0 in at least 4 of the 5 decision times;
4. mean(d) > 0 in every liquidity tercile;
5. one-big-day check: mean(d) without the top-2 sessions > 0 and best-session share < 50%;
6. it also has lower QLIKE than the literal B0.

**PROMISING:** not PASS, but RI >= 2% and gate t >= 2.0. **FAIL** otherwise ("no lift: ATR14 is good enough").
**INFRA** (no verdict) if data prevents a fair test: fewer than 90 scored holdout sessions; more than 10% of a
block's sessions not FULL; y_floor = 1 on more than 2% of holdout rows; or the builder cannot reproduce ATR14.
The study verdict is the best finalist's verdict; every finalist is reported. The same six conditions are also
computed against the literal B0 and shown on a second line labelled "includes the clock"; that line is not the verdict.
Each finalist is also shown against B1b and B2: if it does not beat B2, the report says the lift is information the
opening range already gives.

**Pre-registered sensitivity checks (finalists + baselines only; no gate; cannot change finalists or the verdict):**
- S1 target y_env instead of y_range (QLIKE, own calibration). VALIDATION and HOLDOUT.
- S2 only rows with n_bars_sofar >= 0.8 x m_t. VALIDATION and HOLDOUT.
- S3 coefficient set F refitted without 2025-04-03..2025-04-11 (the shock week that made most older winners).
  VALIDATION only.
- S4 coefficient set F refitted without the 34 donor-pack sessions (2025-04-01..2025-05-19). VALIDATION only.
- S5 HOLDOUT scored with coefficient set F (no refit on validation).
- S6 Spearman of h against y_exc, y_range120 and y_rangeclose (rank only, no recalibration). VALIDATION and HOLDOUT.

---

## 9. Secondary, descriptive only: Live trades (analyst C)

**No gate, no filter, no sizing tilt, no setup verdict** (rule 26: no live per-setup filters from short samples, no
sizing tilts). It only says whether a follow-up study is worth registering.

- **Population (source: Live).** Closed lots of run kind 'paper' (run_id 1) on every non-Graveyard account branch
  (mcf-data, -testing, -testing2, -explore1, -livelab, -testingd, -testinge, -testingf, -gen), sessions
  2026-10-06..2026-12-24, one pool (no account leads). Identical signals across accounts count once
  (strategy | symbol | date | signal HH:MM; the first branch in the order above is kept). Whatif (run 2) and shadow
  (run 3) rows are never read.
- **R.** R after LR8 costs via `mcf.costs.with_cost_r` (raw R shown next to it).
- **Forecast.** Finalist 1 with coefficient set P, read from `panel_live_x.parquet` (features only, no targets) at
  tau* = the latest decision time <= the lot's signal_time. Lots with no matching row or a missing input are
  dropped and counted.
- **Ratio.** `rho = sqrt(h) / (|entry - stop| / entry)`: the forecast next-hour range in units of the lot's own 1R
  distance. `rho0` = the same with B0T's h (reference: what ATR alone implies).
- **Tables.** Lots in quintiles of rho (cut points over all matched lots), and of rho / rho0. Per quintile: lots,
  sessions, stop-out rate (exit_reason stop), target rate, flatten + timestop rate, median hold minutes, avg R after
  costs, avg raw R, avg R w/o best day, avg R w/o top 2 days, best-day share, day-clustered t. Also the per-session
  Spearman of rho with R after costs and with the stop-out flag (mean, day t). Split by side, by tau*, and for the
  lots whose stop is 0.25 x ATR14 (| |entry - stop| / atr14 - 0.25 | <= 0.02).
- **Rule changes inside the window (shown next to every figure, with a before / after split at 2026-12-02):**
  2026-10-29 -2R per-setup latch; 2026-11-12 LR8 costs and LR3; 2026-11-20 stop-price rounding away from price;
  2026-11-30 ETF-STOP50 (half stop distance for one setup); 2026-12-02 ARENA-U2 (1R = 0.125% of equity everywhere:
  sizing, not stop distance); 2026-12-03 HALT-SCALE-1202.
- **Follow-up flag (not a verdict):** "worth registering" only if the stop-out rate is monotone across the five rho
  quintiles AND the top-minus-bottom difference in avg R after costs has |day-clustered t| >= 2 on both sides of
  2026-12-02. Otherwise "no follow-up suggested". Any follow-up is a new pre-registered study under the PROT-27 guard.
- Holdout hygiene: this stage never opens `panel_holdout.parquet` and never computes a forecast target.

---

## 10. Skeptic checklist (a separate pass; its numbers win where it disagrees)

1. **Look-ahead.** The session's own daily bar is in its `1day` pack: confirm it is excluded from atr14, dv_med20,
   prev_close and Yang-Zhang. Feature bars m <= m_t - 1, target bars m >= m_t; bar stamps are bar STARTS; UTC -> ET
   across both DST changes. Forward-fill only. Trailing features use sessions before s only. Tercile cut points,
   smearing factors and coefficients come from fitting rows only.
2. **Scale-fit leakage.** Recompute set F from scratch on a random 50% of FIT sessions: validation ranks of the top 5
   must not depend on it. Confirm no VALIDATION / HOLDOUT row enters F and no HOLDOUT row enters P. Purge respected.
3. **Survivorship.** 2-year history packs are rebuilt point-in-time with delisted names; Live session packs are the
   live universe.csv. Count symbols per session by tier; share of symbols lost on the 34 donor sessions; the
   20-session history rule drops new listings (count them).
4. **Half-days and short packs.** `sessions.csv` lists every non-FULL session with its reason; none carries a target
   or feeds a trailing mean. Check 2026-12-02 and 2026-12-15 by name.
5. **Bar holes.** Median 280 of 390 minutes have a bar across the whole pack; among eligible rows report the
   distribution of n_bars_sofar / m_t and n_bars_60. Duplicated (symbol, ts) rows: count and drop.
6. **Stale / illiquid names, zero-range bars.** Share of H = L bars (`zero1_so`), share of rows on the y floor and on
   each x floor, by liquidity tercile and price bucket. Does any candidate's lift come from floor rows? Re-score
   finalists without rows where y_floor = 1 or n_bars_60 < 30 (labelled as conditioning on the future: diagnostic
   only).
7. **Bid-ask bounce / tick size.** Lift by price bucket and liquidity tercile; 1-min against 5-min versions of the
   same estimator; fitted slope b far below 1 = the raw estimate is mostly noise.
8. **Shared days.** Sessions are the unit; Newey-West next to the plain t; the 09:50 / 10:30 window overlap; one
   market-wide shock day (best-session share, w/o top 2).
9. **Clock vs estimator.** B0 -> B0T (clock) and B0T -> candidate (estimator) shown separately; lift by tau; does the
   lift exist beyond 09:50; does the finalist beat B2.
10. **Split adjustment / bad prints.** |ln(p0 / prev_close)| > ln 3 rows; y_range above 50% (count, list the top 20,
    re-score finalists with y winsorised at the 99.9th FIT percentile as a diagnostic).
11. **ATR14 reproduction.** For Live lots of setups with `r_atr_frac` 0.25, compare |entry - stop| / 0.25 with atr14
    from `panel_live_x`: the median |ratio - 1| should be <= 3% (the stop is set from the signal price and rounded,
    so it is approximate). If not, find out why before any verdict.
12. **Formulas.** SOURCES.md wrote the formulas from memory. Builder self-test on a seeded driftless Brownian path
    (1,000 sub-steps per minute, 390 minutes, 200 paths): PK, GK and RS per-bar means within -6% / +2% of the true
    per-bar variance; with a strong drift added RS stays within that band while PK and GK rise. Cross-check the four
    formulas against R's TTR `volatility` documentation.
13. **Multiple testing.** 24 candidates, 5 baselines, 6 sensitivity checks; only <= 3 finalists meet the holdout.
14. **Tier break.** Holdout by tier (to 2026-10-05 / from 2026-10-06): same sign? The universe construction changes
    at the break.
15. **Holdout hygiene.** One holdout run; script hash in the report; any crash before output is logged.

---

## 11. Configurations counter (starts here; any addition is logged as post-hoc and cannot be a finalist)

| group | ids | count |
|---|---|---|
| Baselines (references, not candidates) | B0, B0T, B1a, B1b, B2 | 5 |
| Intraday range estimators | C01-C18 | 18 |
| Daily Yang-Zhang | C19-C22 | 4 |
| HAR-type | C23, C24 | 2 |
| **Candidates** | C01-C24 | **24 (cap 24)** |
| Forecast series scored on VALIDATION | | 29 |
| Finalists scored on HOLDOUT | <= 3 (+ 5 baselines) | <= 3 |
| Sensitivity checks (no gate) | S1-S6 | 6 |
| Live descriptive ratios (no gate) | rho, rho / rho0 | 2 |
| Post-hoc additions | none | 0 |
| Scored so far | | 0 |

---

## 12. Builder outputs (scratch, not in git): `/home/user/kq01-scratch`

- `panel_dev.parquet` — FIT + VALIDATION target sessions (2025-04-01..2026-06-30), purge rows included and flagged.
- `panel_holdout.parquet` — HOLDOUT target sessions (2026-07-01..2026-12-24), purge rows included and flagged.
  Not opened before stage 5.
- `panel_live_x.parquet` — sessions 2026-10-06..2026-12-24, every symbol with p0 defined (no static filter), the
  same columns WITHOUT the target group. For section 9 and skeptic item 11 only.
- `sessions.csv` — session, tier, release_tag, full, reason, spy_bars, n_symbols, k_idx, block, purge, daily_source
  (own / donor file), n_rows, n_elig.
- `BUILD_LOG.md` — packs read, footer checks, donor sessions, self-test result, row counts, non-FULL sessions.

Rows written to the two panels: block sessions in K, `elig_static` = 1 and p0 defined (so check S2 and the
eligibility counts need no packs). One row per (symbol, session, tau). Prices float64, everything else float32 /
small ints.

**Exact columns (63).**
- Keys (8): `symbol`, `session`, `tau` ("09:50" ...), `m_t`, `k_idx`, `block` (FIT / VAL / HOLD), `purge`, `tier`
  ("2y" / "live").
- Eligibility (12): `n_daily`, `prev_close`, `dv_med20`, `atr14`, `atr_pct_prev` (= atr14 / prev_close), `m_first`,
  `n_bars_sofar`, `m_last` (last actual bar before m_t), `p0`, `adj_ok` (E7), `elig_static`, `elig`.
- Targets (9; absent from panel_live_x): `n_bars_60`, `hi60`, `lo60`, `y_range`, `y_floor`, `y_env`, `y_exc`,
  `y_range120`, `y_rangeclose`.
- Baseline inputs (5): `x_b0` (= atr14 / p0), `wr_prev`, `wr_mean20`, `wr_n20`, `or20`.
- Intraday estimators (18, variance per bar): `v_pk_1m_w30`, `v_pk_1m_w60`, `v_pk_1m_so`, `v_pk_5m_w30`,
  `v_pk_5m_w60`, `v_pk_5m_so`, `v_gk_1m_w30`, `v_gk_1m_w60`, `v_gk_1m_so`, `v_gk_5m_w30`, `v_gk_5m_w60`,
  `v_gk_5m_so`, `v_rs_1m_w30`, `v_rs_1m_w60`, `v_rs_1m_so`, `v_rs_5m_w30`, `v_rs_5m_w60`, `v_rs_5m_so`.
- Diagnostic (1): `zero1_so` (share of the m_t filled 1-min bars with H = L).
- Daily Yang-Zhang (4, variance per day): `v_yz_d10`, `v_yz_d20`, `v_yzrth_d10`, `v_yzrth_d20`.
- HAR (6): `rv_d`, `rv_w`, `rv_w_n`, `rv_m`, `rv_m_n`, `rv_today`.

Every candidate and baseline can be rebuilt from these columns; analysts never need the raw packs.

---

## 13. What this study will NOT do

No stop, exit, size or filter is simulated or proposed. No setup is judged. No holdout re-look. If a finalist
passes, the only output is a proposal to register a follow-up under the PROT-27 change guard (same signals, per
setup, costs in, >= 15 Testing sessions, owner approval); nothing is applied. If it fails, the report says so and
lists what, if anything, is worth keeping (for example the clock part B0 -> B0T, which is KQ-04's question).
