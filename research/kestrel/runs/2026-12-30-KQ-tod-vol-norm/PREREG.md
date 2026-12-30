Educational only — not financial advice

# KQ-04 Time-of-day volatility normalisation — PRE-REGISTRATION

Run 2026-12-30-16 KQ, lane Q, area KQ-04. Written 2026-12-30, committed and pushed BEFORE anything is scored.
REPORT ONLY: nothing here changes a setup, exit, stop, size, filter, config, rule or account. No trade is simulated
(ENG1-A): this is a measurement on bars plus a descriptive read-out on existing Live lots. PROT-27 is not touched.
Outside methods and pitfalls: `SOURCES.md`. What MCF already has (trigger census, prior work, data): `CONTEXT.md`.

**In plain words (6 lines).**
1. Every MCF trigger uses the same number all day: "moved 0.5%" or "moved 0.2 of its daily ATR14". But stocks move
   about twice as much per hour at 10:00 as at 14:00 (KQ-01: next-hour range 0.40 x ATR14 at 09:50, 0.18 at 13:00).
   So the same number is an ordinary move early and a rare one late.
2. We take 4 of the most-used trigger quantities and write each in three units: raw % (U0), ATR14 units (U1, what
   the system has today) and clock-adjusted units (U2 = the ATR14 reading divided by how big that reading usually is
   at that time of day, learned from earlier sessions only).
3. Main question (time-invariance): with one fixed threshold all day, does U2 fire equally often at every hour, and
   is what FOLLOWS the signal (size of the next 60-minute move, and whether it continues or reverses) the same at
   every hour? We measure how far apart the six clock buckets are, counting only the spread that repeats day to day.
4. Second question (information): at an equal number of signals, does U2 pick bigger or better-directed next moves
   than U1, after the clock, ATR14, the stock's own usual hour and the opening range (KQ-01's best plain baseline)
   are taken out? If not, U2 only re-labels signals.
5. 36 bar configurations, 3 Live read-outs and 8 sensitivity re-reads are fixed below. Fitted on Apr 2025 - Jun 2026,
   scored ONCE on Jul - Dec 2026. "No lift: the clock adds nothing a trigger needs" is a valid result.
6. A signal that is equally rare at 14:00 is a SMALLER move in %. Whether it clears a round trip of costs is shown
   next to every signed number. A pass here is a measurement, not a setup and not a filter.

What was looked at before this file was written: nothing in the bars. The context scout timed ONE pack (2025-06-02,
FIT period, deleted) for schema and speed and took no statistic. Configurations scored so far: **0**.

---

## 1. Question and mechanism

**Question.** For a liquid US stock at a decision time after 09:50 ET, does dividing a trigger reading by the
stock's expected size of that reading at that clock time (Andersen-Bollerslev intraday periodicity: volatility =
daily level x repeating time-of-day factor) make a fixed threshold mean the same thing at 10:00 and at 14:00?

**Mechanism (each part falsifiable).**
- *Intraday volatility is U-shaped.* A fixed 0.5% or 0.25-ATR move is about 1 "local sigma" in the first hour and
  several at midday. A fixed-threshold trigger therefore mixes two populations: ordinary early moves and rare late
  ones. If rarity is what carries meaning, the forward behaviour after the same raw reading should differ by clock,
  and should stop differing once the reading is in local-sigma units.
- *MCF's thresholds are pooled over the day.* Generator cuts come from one sample over all bar closes 09:50-15:00
  (`quantile_table`), every lab setup has a time window but none a time scale, and 36 setups run windows of 3+ hours
  (CONTEXT section 1). So the mixing is real in the live book.
- *What would falsify it.* (a) U2 flattens how OFTEN a trigger fires but not what follows it (re-labelling only).
  (b) Forward moves in 1R units get LESS even under U2: a fixed ATR cut late in the day already selects the most
  active names, which offsets the quiet clock; U2 removes that offset. (c) After the clock, ATR14, own-hour profile
  and opening range, U2 ranks the next move no better than U1 (nothing beyond KQ-01). (d) Any gain is only "rank
  inside the time slot" (reference UQ below), i.e. needs no volatility profile at all.

**Three separate claims (SOURCES "T1-T3"), tested in this order:** same rarity (FIRE), same forward meaning (SIZE in
1R units, SIZE relative to the clock, SIGN), same information (INFO). Results by clock were split before
(research/tod_1216, research/bdi/timeofday: time of day moves expectancy by ~0.02R); KQ-01 measured the clock in the
unsigned next-hour RANGE. Nobody rescaled a trigger. Not claimed out of sample here: the shape of the clock itself.

---

## 2. Data, source labels, blocks

| block | sessions | bar tier (source label) | use |
|---|---|---|---|
| warm-up | 2025-03-03..2025-03-31 (21) | 2-year history bars | trailing profiles only, never scored |
| FIT | 2025-04-01..2025-12-31 (187 full) | 2-year history bars | thresholds, baseline fit (set F) |
| VALIDATION | 2026-01-02..2026-06-30 (123; first 5 purged) | 2-year history bars | compare everything, pick U2* |
| HOLDOUT | 2026-07-01..2026-12-23 (120 full; first 5 purged -> 115) | 2-year history bars to 2026-10-05, Live session bars from 2026-10-06 | scored ONCE on the frozen spec |

- FIT + VALIDATION = DEV. Set **F** = fitted on FIT, scored on VALIDATION. Set **P** = fitted on FIT + VALIDATION,
  frozen, scored on HOLDOUT. Purge = first 5 full sessions of VALIDATION (2026-01-02, 05, 06, 07, 08) and of HOLDOUT
  (2026-07-01, 02, 06, 07, 08): present in files, feed trailing profiles, never fitted on or scored.
- Packs: release `bars2y-<YYYY-MM>` / `bars-<YYYY-MM>`, assets `1min-<day>.parquet` (bar START stamps in UTC,
  09:30-15:59 ET, trade bars only) and `1day-<day>.parquet`, read as KQ-01's `code/build_panel.py` does.
- **Never read:** the locked block 2024-11-01..2025-02-28 (no pack before 2025-03-03 is downloaded; `1day` packs of
  sessions before 2025-05-20 are not opened, the donor pack `1day-2025-05-20` + footer check `min(ts) >= 2025-03-01`
  is used as in KQ-01; `assert_unlocked` on every date). **Never touched:** any session on or after 2026-12-28
  (reserved for KQ-15 / KQ-17). `LAST_DAY = 2026-12-23` is a constant in the builder and the loader, asserted after
  every load, including on journals. 2026-12-24 (half-day) is not used.
- Every holdout number is shown for the whole block (said to span both tiers) and per tier. Bar numbers are labelled
  "2-year history bars" or "Live session bars"; Live-lot numbers "Live". Sources are never mixed in one number
  without saying so.

**Why the KQ-01 holdout is re-used, and what that costs.** No untouched block exists before 2026-12-28. KQ-01
scored that block once for unsigned next-60-minute range forecasts at 5 fixed times (plus skeptic re-reads and
descriptive Live cuts). It never looked at a signed return, a move conditional on a trigger, trigger counts by
clock, or a raw-vs-normalised comparison. So the block is first-look for THIS statistic, with these limits, all
accepted: (a) the block is disclosed as once-scored before; (b) nothing is claimed out of sample about the clock's
shape, and the U1 side of the FIRE test is expected from KQ-01 (the verdict cannot rest on FIRE alone, section 9);
(c) everything is fitted to 2026-06-30 with the same 5-session purge; (d) Live R by clock is descriptive only
(tod_1216, the Fable review and KQ-01 already cut Live lots by entry time).

---

## 3. Grid, universe, eligibility (all known at the decision instant)

**FULL session** (calendar K) as KQ-01: SPY has >= 385 one-minute bars with first m = 0 and last m >= 388, and
>= 2,000 symbols have a bar with m >= 330 (m = minutes from 09:30 ET). Half-days (2025-07-03, 2025-11-28,
2025-12-24, 2026-11-27, 2026-12-24) and the short packs (2026-12-02, 2026-12-15) fail it: no rows, skipped by every
"previous N sessions" window, listed in `sessions.csv`.

**5-minute bars.** Filled 1-minute grid as KQ-01 section 5 (missing minute after the first bar = previous close,
volume 0; forward information never used; a symbol with first bar m > 4 has no rows). 5-minute bar j = minutes
5j..5j+4.

**Decision times.** The decision is at tau:00, when the 5-minute bar ending at minute m_t - 1 has just closed.
Profiles and Live read-outs use all 63 five-minute closes 09:50..15:00. The scored panels keep the 32 ten-minute
closes 09:50, 10:00, ..., 15:00 (halves the panel; triggers are still 5-minute-bar quantities).

**Clock buckets (6, fixed):** B1 09:50-10:20, B2 10:30-11:20, B3 11:30-12:20, B4 12:30-13:20, B5 13:30-14:20,
B6 14:30-15:00 (decision times; 4 / 6 / 6 / 6 / 6 / 4 ten-minute closes). "10:00" = B1, "14:00" = B5.

**Daily inputs** (rows dated before the session; the session's own daily bar excluded): `atr14` exactly as
`mcf/features.py atr(daily, 14)` (simple mean of the last 14 true ranges, dollars); `prev_close`; `dv_med20`.
1R distance = 0.25 x atr14 (PROT-27 geometry; used only as a unit).

**Eligibility (`elig` = 1 when all hold; the same rows for every unit system and test):**
- E1 session in K, block FIT / VAL / HOLD.
- E2 >= 21 daily bars; `prev_close` >= 2.00; `p0` >= 2.00 (p0 = close of the decision bar, with an actual 1-minute
  bar in its 5 minutes).
- E3 `dv_med20` >= $5,000,000. E4 `atr14 / prev_close` >= 0.01.
- E5 first bar m <= 4; actual 1-minute bars so far >= 0.5 x m_t.
- E6 history: the stock has >= 15 valid sessions among the previous 20 K-sessions (valid = first bar m <= 4 and
  >= 195 one-minute bars).
- E7 price-basis guard: |ln(day open / prev_close)| <= ln 1.5 today and in each of the previous 14 K-sessions the
  stock traded (KH-04 screen for split / re-basis breaks: BITI, DXD, QID, RWM, SNDK, BITO and others).
- Liquidity third by `dv_med20`: cut points = 33.33 / 66.67 percentiles over FIT eligible rows, frozen in `SPEC.json`.

**Universe and survivorship (stated, not fixed).** The packs are a trailing volatility screen (a name is in a
day's pack when its prior-14-session true range is about 1%+; quiet names absent; known before the open). The
2-year tier holds only 1-8 now-inactive names per session, so it is survivor-biased; the Live tier is the true
daily universe. Every holdout result is shown per tier; a result present in only one tier is not a pass.

---

## 4. Trigger quantities and the three unit systems

Four stock-move quantities, chosen from CONTEXT section 1 because MCF uses each in raw % and / or ATR14 units
(C_k, H_k, L_k = close / high / low of the decision 5-minute bar; O_day = first print of the day; VWAP_k =
cumulative typical price x volume of the 5-minute bars from 09:30 to k):

| id | quantity | U0 raw (fraction of price) | U1 ATR14 units | MCF columns (setups) |
|---|---|---|---|---|
| Q1 `fo` | move from the open | C_k / O_day - 1 | (C_k - O_day) / atr14 | `fromOpen` 35, `fromOpen_atr` 4 |
| Q2 `ret15` | last-15-minute return | C_k / C_{k-3} - 1 | (C_k - C_{k-3}) / atr14 | `ret3_atr` 15, `ret3` 13 |
| Q3 `vwapd` | distance from VWAP | (C_k - VWAP_k) / VWAP_k | (C_k - VWAP_k) / atr14 | `vwapDistPct` 20, `vwap_atr` 4 |
| Q4 `brange` | decision-bar range (unsigned) | (H_k - L_k) / C_k | (H_k - L_k) / atr14 | `bar_range_atr` 6 |

Out of scope, stated: unit-free readings (RSI, flow shares, binary level events), volume ratios (I3 `ind-rvol` is
the Explorer's), and market-context filters (`spy_fo`, `qqq_fo`: one series per session, no cross-section).

**U2 = U1 divided by a clock shape.** For quantity q, session d, stock s in liquidity third g, 5-minute close b:
`a = |q in U1 units|`. All shapes use ONLY the K-sessions strictly before d (window: the previous 60, minimum 20)
and are normalised to mean 1 over the 63 closes 09:50..15:00 (so the opening-auction bar never enters the
normalisation and U2 differs from U1 by the clock SHAPE only, not by a level refresh; ATR14 stays the daily level):

| id | estimator (SOURCES) | definition of the un-normalised factor m(q, d, ., b) |
|---|---|---|
| **P1** pooled mean | E1 / E5 pooled | per third g: mean over the previous 60 K-sessions of that session's cross-sectional MEAN of a at b (eligible stocks of g) |
| **P2** per-stock, shrunk | E5 | own = mean of the stock's a at b over its valid sessions among the previous 60 (n; each value capped at 5 x that session's P1 cross-sectional mean); shape = n/(n+60) x own shape + 60/(n+60) x P1 shape; n < 20 -> P1 |
| **P3** pooled robust | E3 median form | per third g: MEDIAN over the previous 60 K-sessions of that session's cross-sectional MEDIAN of a at b |

`U2-Pj = (q in U1 units) / shape_Pj(q, d, s, b)`. The shape is quantity-specific (the expected size of THAT reading
at that time: for `ret15` and `brange` this is the classic volatility profile; for `fo` and `vwapd` it is the
Zarattini-style same-clock-time average, re-anchored on rows after 09:50). Today's bars never enter today's shape.

**Reference UQ (the simplest possible clock fix, not a candidate):** the percentile rank of |U1| among the eligible
stocks at the same session and decision time (all bars closed, so known at the decision). It fires equally often
by construction. If U2 does no better than UQ on what follows, no volatility profile is needed.

**Thresholds.** One two-sided threshold per (q, unit series): c = the 90th percentile of |reading| over the fitting
rows (all 32 decision times pooled, as the Generator pools; set F or set P). A row FIRES when |reading| >= c. So
each series fires on 10% of fitting rows (about the 5% / 95% one-sided cuts the Generator uses). UQ fires at
rank >= 0.90.

---

## 5. Forward outcomes and the cost yardstick

- `p1` = open of the first actual 1-minute bar with m_t <= m <= m_t + 4 (a different print from C_k, so the
  bid-ask bounce in the trigger's last print is not in the outcome; none -> row has no outcome and is not scored).
- `fwd30_r`, `fwd60_r` = (last actual close with m <= m_t + h - 1, minus p1) / (0.25 x atr14), h = 30 / 60, capped
  at +-20. Signed, in 1R units. `abs60` = |fwd60_r|.
- `rng60_r` = max(high - low over actual bars m_t..m_t + 59, 0.01) / (0.25 x atr14) (KQ-01's target in 1R units).
- Market-adjusted signed outcome: `fwdadj = fwd_r - median of fwd_r over the eligible rows of the same session and
  decision time` (the hour's tide moves every label; KNOWLEDGE section 7). Used for SIGN and INFO-SIGN; the raw
  version is shown next to it.
- Continuation of a signed trigger (Q1-Q3): `cont = sign(reading) x fwdadj`. Positive = the move went on.
- **Cost yardstick (no trade is simulated; shown next to every signed number, in bp and in R):**
  `cost_stop_r = (0.0001 x p0 + max(0.02, 0.0004 x p0)) / (0.25 x atr14)` (LR8 live model: 1 bp entry cushion + stop
  exit) and `cost_mkt_r = (0.0001 x p0 + max(0.01, 0.0001 x p0)) / (0.25 x atr14)` (market exit); regulatory fees
  (under ~0.3 bp) left out. LR8 sits on top of fills that already pay the quote, so the measured round trip
  "at the quote" is also quoted as a constant: about 21 bp = 0.21R at the 09:51 entry and about half that spread at
  11:21 (KNOWLEDGE section 2, KH-04 SKEPTIC_COSTS). Cents-based columns are wrong on re-based prices (E7 drops them).
  A continuation number smaller than these is "below one round trip" whatever its t.

---

## 6. Primary test: TIME-INVARIANCE

**Per session and bucket** (eligible rows; a bucket needs >= 30 fired rows, else the session is dropped for that
statistic in BOTH units of a comparison; dropped sessions are counted):

| test | x(s, b) | unit of the spread |
|---|---|---|
| **FIRE** | share of rows that fire in b, divided by the session's mean share over the 6 buckets | relative |
| **SIZE-R** | mean `abs60` over fired rows (next-60-min move in 1R units) | relative to the grand mean |
| **SIZE-REL** | mean `abs60` over fired rows / mean `abs60` over ALL eligible rows of (s, b) (lift over the clock) | relative to the grand mean |
| **SIGN** | mean `cont` (60 min) over fired rows, Q1-Q3 only | R, not rescaled |

**One dispersion statistic for all four: the repeatable clock spread V.** With T sessions, xbar_b = mean over
sessions, dev(s, b) = x(s, b) - mean_b x(s, b):

    V = (1/6) sum_b (xbar_b - mean_b xbar_b)^2  -  (1/(6T)) sum_b var_s( dev(s, b) )

i.e. the variance across the six buckets of the AVERAGE profile, minus the part one would get from day-to-day noise
alone (equal to the average cross-product of two different sessions' bucket patterns; it can be slightly negative
when there is no repeatable spread). For FIRE, SIZE-R and SIZE-REL, x is first divided by its grand mean, so
sqrt(V) reads as "the buckets sit about that share apart". Composite over quantities = the simple mean of the
per-quantity V (4 for FIRE / SIZE; 3 for SIGN).

**Comparison (sessions are the unit).** theta = V(U1) - V(U2); RR = 1 - V(U2) / V(U1) = share of the repeatable clock
spread removed. Delete-one-session jackknife on theta gives one pseudo-value per session: day t = mean / (sd /
sqrt(T)); Newey-West t (5 Bartlett lags) on the pseudo-values; **gate t = the smaller**. Reported with every theta:
fired rows n, sessions, day t, theta without the best session, without the top 2, best-session share (largest
positive pseudo-value / sum, when the sum is positive), and a session block bootstrap (blocks of 5, 2,000 draws)
95% interval for RR. If the bootstrap interval includes 0 while gate t passes, the weaker reading stands.
The same comparison is made for U1 vs U0 (what ATR14 already did) and for UQ vs U1 (reference).

**SIGN precondition.** SIGN is scored only if the composite V_SIGN(U1) is itself above zero with jackknife t >= 2
on the holdout; otherwise it reads "nothing to flatten" and counts neither for nor against.

**Always shown next to it (plain table, per quantity x unit x bucket, each with n, sessions, day t of the
per-session mean, value w/o best day, w/o top 2 days, best-day share):** firing rate; mean |raw %| of the fired
rows in bp; mean `abs60` in R and in bp; lift over all rows; `cont` in R (raw and market-adjusted) next to
`cost_stop_r` / `cost_mkt_r` and the at-the-quote constant; share of fired rows whose `abs60` exceeds 2 x cost.

---

## 7. Secondary test: INFORMATION (anything beyond the clock and KQ-01?)

With a pooled shape the order of signals inside one decision time cannot change; U2 can only re-select ACROSS
times (and across stocks for P2). So both tests pool all 32 decision times of a session.

- **Baseline (KQ-01's harder baseline, with the clock):** per decision time, pooled OLS on fitting rows of
  `ln rng60_r` on [1, ln(atr14 / p0), ln wr20, ln or20_r]; `wr20` = the stock's own mean `rng60_r` at that decision
  time over its valid sessions among the previous 20 (>= 15); `or20_r` = 09:30-09:49 range / (0.25 x atr14).
  Residual `e`. Coefficient sets F and P as in section 2.
- **INFO-SIZE:** per session, Spearman rank correlation between |reading| and `e` over all eligible rows.
  d_s = IC(U2) - IC(U1), composite = mean over the 4 quantities. Also shown: the plain IC with `abs60` (no baseline)
  and the matched-count read: mean `e` and mean `abs60` of the top 10% of rows per session by |U2| minus the top 10%
  by |U1| (equal counts by construction).
- **INFO-SIGN (Q1-Q3):** per session, Spearman between the signed reading and `fwdadj` (60 min). The direction
  sigma_q (+1 continuation / -1 reversal) = the sign of the mean IC of U1 over the fitting sessions, frozen.
  d_s = sigma_q x (IC(U2) - IC(U1)), composite = mean over Q1-Q3. Matched-count read: mean `cont` of the top 10% by
  |U2| minus the top 10% by |U1|, in R, next to the cost yardstick.
- Statistics: day-clustered t of d_s, Newey-West t (5 lags), gate t = the smaller; mean d w/o best session, w/o top
  2, best-session share. The same against UQ (reference).

---

## 8. Configurations (enumerated and counted now)

| group | what | count |
|---|---|---|
| A. 60-minute outcomes | 4 quantities x {U0, U1, U2-P1, U2-P2, U2-P3, UQ} | 24 |
| B. 30-minute outcomes | 4 quantities x {U0, U1, U2-P1} (SIZE-R, SIZE-REL, SIGN with `fwd30_r`; no gate) | 12 |
| **Bar configurations** | A + B | **36** |
| C. Live read-outs | L1, L2, L3 (section 10) | 3 |
| D. Sensitivity re-reads (no gate, finalist + U0 / U1 / UQ only) | S1a, S1b, S2-S7 | 8 |
| **Total** | | **47** |
| Post-hoc additions | none (any addition is logged as post-hoc and cannot enter the verdict) | 0 |
| Scored so far | | 0 |

Fixed, not configurations: threshold rate 10%, window 60 (min 20), shrink constant 60, 6 buckets, 5 Bartlett lags,
bucket floor 30 fired rows, the baseline.

**Finalist rule (VALIDATION, set F).** U2* = P1 unless P2 or P3 beats it by >= 0.02 on the selection score = the
mean of RR over FIRE, SIZE-R, SIZE-REL and SIGN (composites, 60 min, each RR clipped to [-1, 1]; SIGN left out if
its precondition fails on VALIDATION); the higher of the two then wins. All three are reported on DEV, failures
first. Only U2* meets the holdout, next to U0, U1 and UQ.

**Primary tests (6; HOLDOUT, set P, U2* against U1, 60 minutes, composites):** FIRE, SIZE-R, SIZE-REL, SIGN,
INFO-SIZE, INFO-SIGN. Everything else is secondary or descriptive.

**Multiple-testing bar.** N = 47 gives sqrt(2 ln 47) = 2.78; bar = max(1.5, 2.78) rounded up: **gate t >= 3.0** on
every primary test (covers up to 90 configurations, so the skeptics' counted re-reads fit under it).

**Sensitivity re-reads (pre-registered; cannot change U2* or the verdict):**
- S1a / S1b: thresholds at 20% / 5% of fitting rows.
- S2: walk-forward thresholds for every unit series (90th percentile of |reading| over the previous 60 K-sessions)
  instead of frozen ones: does a stale level explain a U0 / U1 result?
- S3: without the 8 FOMC statement days in each year (list frozen in `SPEC.json`; 2025-05-07, 06-18, 07-30, 09-17,
  10-29, 12-10; 2026-01-28, 03-18, 04-29, 06-17, 07-29, 09-16, 10-28, 12-09, written from memory: the builder
  checks them against a public calendar and logs any correction before stage 2) and, on DEV, without
  2025-04-03..04-11. The 10:00 macro releases have no calendar here: stated, not handled.
- S4: outcome window started one minute later (first actual open with m >= m_t + 1).
- S5: `ret15` divided by sqrt(sum of squared P1 shapes of the three 5-minute absolute returns) (the textbook
  "variances add" rule) instead of its own-reading shape.
- S6: high- vs low-activity sessions (session median `or20_r` above / below its previous-60-session median, known
  at 09:50): is the shape the same on wild and quiet days (multiplicative assumption)?
- S7: up-fires and down-fires separately (Q1-Q3).

---

## 9. Verdict rule (HOLDOUT; fixed now)

A time-invariance test **passes** when RR >= its floor AND gate t >= 3.0 AND theta without the top 2 sessions > 0
AND best-session share < 50% AND theta > 0 in both bar tiers, in each liquidity third and for >= 3 of the 4
quantities (>= 2 of 3 for SIGN). Floors: **FIRE RR >= 50%; SIZE-R, SIZE-REL, SIGN RR >= 25%.** A test is
**worse** when theta < 0 with gate t <= -3.0.
An information test passes when the composite mean d_s >= **+0.010 (INFO-SIZE) / +0.005 (INFO-SIGN)** AND gate
t >= 3.0 AND the mean without the top 2 sessions > 0 AND best-session share < 50% AND d > 0 in both tiers.

- **PASS** = FIRE, SIZE-R and SIZE-REL all pass and no primary test is worse. Tag "adds information" if INFO-SIZE
  or INFO-SIGN passes AND U2* is not below UQ on that test (d(U2* - UQ) gate t > -2); otherwise tag "re-labels only:
  nothing beyond the clock and KQ-01's baseline".
- **PROMISING** = FIRE passes and exactly one of SIZE-R / SIZE-REL passes while the other is not worse; or FIRE,
  SIZE-R and SIZE-REL all reach half their floors with gate t >= 2.0.
- **FAIL** = anything else. Named sub-cases to report: "equal rarity, not equal meaning" (FIRE only), "equal in
  local-sigma units, less equal in 1R units" (SIZE-REL passes, SIZE-R worse), "ATR14 already does it" (U1 vs U0
  removes the spread and U2 adds < 25%).
- **INFRA** (no verdict) = fewer than 90 scored holdout sessions; more than 10% of a block's sessions not FULL; a U2
  shape missing on more than 5% of eligible rows; a failed look-ahead check; more than 10% of holdout sessions
  dropped from a primary test by the 30-fired-rows floor; or ATR14 not reproducible from the daily bars.

SIGN and the two INFO tests do not gate PASS; they decide the tag and are reported with the same columns. A FIRE
pass alone is never called a result (the clock's shape on this block is known from KQ-01). The mean `cont` of U2*
fired rows by bucket is shown against the cost yardstick; if it is below one LR8 round trip in every bucket the
notes say so in the first five lines, whatever the verdict.

---

## 10. Tertiary read-out on Live lots (descriptive; no gate, no filter, no setup verdict)

Source: **Live**. Closed lots, run kind 'paper' (run_id 1), nine arena journals (`mcf-data`, `-testing`,
`-testing2`, `-explore1`, `-livelab`, `-testingd`, `-testinge`, `-testingf`, `-gen`; Graveyard not read), sessions
2026-10-06..2026-12-23 (asserted), one pool, identical signals counted once (strategy | symbol | date | signal
HH:MM). Safe fields only: strategy, symbol, side, date, signal_time, entry_time, entry, stop, target, exit,
exit_time, exit_reason, shares, pnl, pnl_adj. `trades.meta` is used only inside `mcf.costs.with_cost_r` for
multi-part exit costs; journal `mfe_r` / `mae_r` are not read. R = after LR8 costs (`with_cost_r`), raw R beside it.
Trigger readings are rebuilt from `live_x.parquet` (feature columns only) at the lot's decision bar = the last
complete 5-minute bar at `signal_time`. Lots with no bar row, off-basis fills (KM-01 check: fill vs the entry bar)
or on 2026-12-02 / 12-15 after the packs end are dropped and counted.

Every table: **before 2026-12-02 and from 2026-12-02 apart** (ARENA-U2), never pooled; shown pooled, inside setup
(setup-demeaned, setups with >= 30 lots in the regime) and inside setup x clock group; columns lots, sessions, avg R
after costs, day-clustered t, avg R w/o best day, w/o top 2 days, best-day share. Rule changes inside the window
are listed beside the figures (10-23 ST-A, 10-29 -2R latch, 10-30 cost filter, 11-12 LR8, 11-17 half-size testing
lots, 11-23 burst brake, 12-02 ARENA-U2, 12-03 HALT-SCALE).

- **L1 Stop in local-sigma units.** kappa = |entry - stop| / (0.25 x atr14 x expected `abs60` in R at that clock
  from the U2*-style trailing shape of `abs60`, pooled P1 form). Inside-setup thirds of kappa: avg R, stop-out
  rate, top minus bottom.
- **L2 Trigger size, re-labelled.** side x `ret15` at the decision bar in U1 and in U2* units. Inside-setup thirds
  under each unit; (top minus bottom under U2*) minus (top minus bottom under U1).
- **L3 Does R by clock get flatter?** Setup-demeaned R in three clock groups (09:50-11:29 / 11:30-13:29 /
  13:30-15:00 by signal time): early-minus-late gap as is, and the same gap inside thirds of kappa (L1) averaged
  over the thirds. "Flatter" = the gap shrinks towards zero.
- **Follow-up flag (not a verdict):** "worth registering" only if the L2 difference or the L3 shrink has
  |day-clustered t| >= 2 with the same sign in BOTH regimes. Otherwise "no follow-up suggested". No time-of-day
  switch, gate or per-setup filter is proposed from any Live cut (rule 26); a proposal, if any, goes only in
  `PROPOSALS.md` as a NEW pre-registered study.

---

## 11. Builder: checks it must pass, outputs, schema

**Budget.** Scratch `/home/user/kq04-scratch/` peak <= 4 GB (raw packs deleted after reduction; per-session
intermediates deleted as months are assembled), wall time < 40 minutes (expected 10-15 with 3-4 workers), nothing
> 5 MB committed. `pyarrow` via `pip install --target <scratch>/pylib`. The builder scores nothing: no statistic of
any outcome column is computed or printed beyond row and NaN counts.

**Look-ahead and hygiene checks (results in `BUILD.md`; a failure = INFRA until fixed):**
1. Perturbation: change every 1-minute bar with m >= m_t of a session -> no feature column of that decision time
   changes; change every bar of session d -> no shape, `wr20`, `n_own` or eligibility input of session d changes.
2. Independent recomputation of >= 3 random rows (features, shapes, outcomes) from re-downloaded packs with
   separate code; max difference reported.
3. Shapes for d use sessions < d only (window, minimum, normalisation over the 63 closes); non-FULL sessions
   skipped. The session's own daily bar is excluded from `atr14`, `prev_close`, `dv_med20`.
4. Bar stamps are bar STARTS; UTC -> America/New_York checked across the DST changes of 2025-03-09, 2025-11-02,
   2026-03-08, 2026-11-01. Duplicated (symbol, ts) rows counted and dropped.
5. `atr14` equals a literal transcription of `mcf/features.py atr()` on a sample; date asserts (locked block,
   <= 2026-12-23) in code and after each load; footer check before any `1day` pack is opened.
6. Holdout outcomes live in a separate file that nobody opens before stage 5. Disclosed: `wr20` and the `abs60`
   rows of `shapes.parquet` on holdout sessions are trailing averages of EARLIER sessions' outcomes (legal at the
   decision time, as in KQ-01); they carry only the clock's average shape, which is already known on this block.
7. Thresholds, liquidity cuts, baseline coefficients and sigma_q are NOT built here (analysts, fitting rows only).

**Files (scratch, not in git):**
- `panel_dev.parquet` — FIT + VAL, eligible rows, 32 decision times, x and y columns. About 24M rows.
- `panel_hold_x.parquet`, `panel_hold_y.parquet` — HOLDOUT features / outcomes, same row keys. About 9M rows.
  `panel_hold_y` is not opened before stage 5.
- `live_x.parquet` — sessions 2026-10-06..2026-12-23, every symbol with p0 defined, all 63 five-minute closes,
  x columns only (about 16M rows).
- `shapes.parquet` — pooled shapes: `session, liq, k5` (0..62), `q` (fo / ret15 / vwapd / brange / abs60 / r5),
  `shape_p1`, `shape_p3`, `n_sessions`.
- `symday.parquet` — `symbol, session, atr14, prev_close, dv_med20, o_day, or20_r, n_valid20, adj_ok, elig_static`.
- `sessions.csv` (session, tier, release_tag, full, reason, spy_bars, n_symbols, k_idx, block, purge, fomc,
  daily_source, n_rows, n_elig), `BUILD_LOG.md`.

**Panel columns (float32 unless said).**
- Keys (8): `symbol`, `session` (date), `k5` (int8, 0..62), `m_t` (int16), `bucket` (int8, 1..6), `block`,
  `purge` (int8), `tier` ("2y" / "live").
- Eligibility (7): `p0`, `atr14`, `atr_pct` (= atr14 / p0), `liq` (int8, 0..2; -1 before cuts exist: analysts
  assign from `dv_med20`), `dv_med20`, `n_bars_sofar` (int16), `elig` (int8).
- Triggers (8): `q0_fo`, `q0_ret15`, `q0_vwapd`, `q0_brange`, `q1_fo`, `q1_ret15`, `q1_vwapd`, `q1_brange`.
- Per-stock shapes (5): `g2_fo`, `g2_ret15`, `g2_vwapd`, `g2_brange` (the final shrunk P2 shape), `n_own` (int8).
- Baseline inputs (3): `wr20`, `wr_n20` (int8), `or20_r`.
- Cost yardstick (2): `cost_stop_r`, `cost_mkt_r`.
- Outcomes (7; `panel_dev` and `panel_hold_y` only): `p1`, `fwd30_r`, `fwd60_r`, `fwd60s_r` (S4), `rng60_r`,
  `n_bars_60` (int16), `y_floor` (int8).
U2-P1 / U2-P3 = `q1_*` / the `shapes.parquet` value joined on (session, liq, k5, q); U2-P2 = `q1_*` / `g2_*`; UQ and
`fwdadj` are computed by the analysts exactly as sections 4-5 say. Any change to this schema is a deviation.

---

## 12. Process (stages in order; deviations are disclosed in NOTES.md, failures first)

| stage | what | reads |
|---|---|---|
| 1 Build | packs -> panels, checks of section 11, `BUILD.md`; **nothing scored** | packs |
| 2 DEV, 3 analysts | A = time-invariance (sections 6, 8 groups A-B); B = information (section 7) + baseline; C = shape quality (stability, tiers, S1-S7 on DEV) and the Live read-out code on `live_x` (run after stage 3) | `panel_dev`, `shapes`, `symday` |
| 3 Freeze | `SPEC.json` (U2*, thresholds set P, liquidity cuts, baseline coefficients set P, sigma_q, FOMC list, cap values) + `code/holdout.py`; sha256 of both written in `FREEZE.md`; committed and pushed | `panel_dev` |
| 4 Two skeptics, BEFORE the holdout | look-ahead (section 11 re-done independently, bounce in `p1`, shape leakage), statistics (jackknife vs bootstrap on DEV, shuffled-clock null: bucket labels permuted within session >= 200 times must give V near 0 and RR near 0; multiple testing; one-day carry), costs and universe (yardstick vs at-the-quote, survivorship, tiers). Their numbers win; a required fix re-freezes with a new hash, disclosed | `panel_dev`, a few FIT packs |
| 5 Holdout, ONCE | one run of the frozen `holdout.py`: all six primary tests, tables of section 6, references, S-reads, per tier / third / quantity | `panel_hold_x`, `panel_hold_y` |
| 6 Post-holdout verification | independent re-computation from `SPEC.json` (same numbers or the discrepancy explained), hash check, no new cuts that could change the verdict; extra reads are counted and labelled post-hoc | holdout files |
| 7 Notes | `NOTES.md` (failures first, plain English first, every configuration with n / sessions / day t / w/o best day / w/o top 2 / best-day share), `PROPOSALS.md` only if something survives | — |

The Live read-out (section 10) runs after stage 3 and never opens `panel_hold_y`. A crash of the holdout script
before output is logged; a re-run after a bug fix is disclosed with both hashes.

---

## 13. What this study will NOT do

No trigger, threshold, window, stop or size of any live setup is changed or proposed for change. No time-of-day
on/off switch, no gate on a proven setup, no per-setup live filter (rule 26). No trade simulator. No second look at
the holdout. If U2 passes, the most that follows is a proposal (PROPOSALS.md) to pre-register clock-scaled units as
an option for NEW Generator setups, tested like any new setup; if it fails, the notes say what is still worth
keeping (for example the bucket table of firing rates and forward moves, which no MCF study has had).
