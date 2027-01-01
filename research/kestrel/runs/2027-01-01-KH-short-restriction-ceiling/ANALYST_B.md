Educational only — not financial advice

# KH-16 ANALYST B — stall or continue after the trip (lane B, DEV block only)

Written 2027-01-01 (market holiday). Source of every number: **bar study on 2-year history bars, DEV block
2025-04-07..2026-05-21 (280 sessions)**. Not Live trades, not a 2-year backtest, not a 2-year screen. The 2-year
tier is survivor-biased (collapsed / delisted names missing). No trade, no R and no cost appear in lane B: it is a
forward-path measurement in atr14 units and bp. Nothing was fitted. No holdout outcome file was opened. No
commit. Alpaca / MarcoFlow requests: 0. Other analysts' files were not read.

**Configurations scored: 27 registered (the lane-B rows of PREREG section 5) + 15 POST HOC = 42.**

## In plain words (failures first)

1. **No stall and no continuation shows at the 10% line on DEV.** A name that trips the restriction moves, in
   the next 30 minutes, exactly like matched names that fell 7-9.5% and stayed above the line: difference
   **+0.0003 atr14** (day t 0.03; 95% interval −0.025 to +0.026; 1,919 trips, 219 sessions). The interval sits
   inside the ±0.05 bar and the measured MDE (0.032) is under the bar, so this is a real "nothing", not a weak test.
2. Same at every horizon (5, 15, 60 minutes, to the close): all inside ±0.014 atr14, all |t| under 1.
3. **The control design itself is not neutral, and the two negative controls show it.** Where no rule exists, the
   deeper event keeps going MORE than its shallower matches: +10% mirror **+0.039 atr14** (t 3.55, over the DEV bar
   2.97, "marked"), −7% placebo **+0.018** (t 2.34). Against that background the trip side's zero is a small
   relative shortfall: B1 − mirror = **−0.032** (t −1.67), not significant. A weak hint of "stall relative to a
   10% up-move", nothing more.
4. **A quarter of the controls trip the line themselves within 30 minutes** (24.3% per session, 25.4% pooled).
   The control group is partly restricted too, which dilutes any true effect. It cannot be removed without
   using a future fact (post hoc rows PH-NT / PH-TR show how strongly that selection bends the result).
5. Every line in the ladder is followed by a small BOUNCE, not a continuation: −0.028 to −0.040 atr14 over 30
   minutes after the first cross of −7% .. −12%; no kink at −10% (ladder break −0.007, t −0.51).
6. Day 2: names carried over from yesterday's trip drift **0.030 atr14 lower** from 09:49 to 15:54 than names that
   just missed the line yesterday (t −2.09, carry t −2.66): the continuation side, under the 0.10 bar and under
   the 2.97 DEV bar. Its up-side mirror is zero (−0.003).
7. 421 of 2,340 trip events (18.0%) have no usable pair (418 no control inside the caliper, 3 no bar at T + 1).
8. Per-session means and pooled means differ by 2x or more on the ladder rows (a few crash sessions hold many
   events); the per-session mean is the headline as registered.

## 1. Primary cell and horizons (main pairs; positive = the fall continues)

Measured MDE of B1 on DEV, printed before any mean: sd of session values 0.1898, 219 sessions, **MDE 0.0319 atr14**.

| row | what | n (X) | sessions | mean atr14 | pooled | w/o best day | w/o top 2 | best-day share | day t | carry t | 95% interval | bp (mean / pooled) | X level / control level |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **B1** | **30 min** | 1,919 | 219 | **+0.0003** | −0.0024 | −0.0050 | −0.0081 | n/m (sum about 0) | **0.03** | 0.03 | −0.025 .. +0.026 | −9.3 / −7.0 | −0.048 / −0.049 |
| B3 | 5 min | 1,919 | 219 | −0.0070 | −0.0014 | −0.0042 | −0.0021 | 40% | −0.92 | −0.90 | −0.022 .. +0.008 | −6.4 / −3.9 | −0.022 / −0.015 |
| B4 | 15 min | 1,919 | 219 | +0.0083 | +0.0003 | +0.0047 | +0.0013 | 44% | 0.76 | 0.89 | −0.013 .. +0.030 | −1.2 / −3.9 | −0.031 / −0.039 |
| B5 | 60 min | 1,919 | 219 | +0.0021 | −0.0003 | −0.0026 | −0.0069 | n/m | 0.12 | 0.11 | −0.032 .. +0.036 | −11.7 / −4.0 | −0.071 / −0.073 |
| B6 | to 15:54 | 1,919 | 219 | −0.0132 | +0.0014 | −0.0010 | +0.0063 | 93% | −0.55 | −0.52 | −0.060 .. +0.034 | −11.7 / +0.4 | −0.087 / −0.074 |

- B1 sign: the atr14 mean is +0.0003, the pooled value −0.0024, the bp mean −9.3 (t −1.02), the median session
  −0.0006, 49.3% of sessions positive. **DEV gives no sign.** It flips without the best day (2026-02-09).
- "Best-day share" is not meaningful when the sum is about zero (computed 16.6 for B1).
- Levels: both sides bounce about 0.05 atr14 (36-45 bp) in the 30 minutes after the event.
- Matcher balance: mean fall of X 1.323 atr14, of controls 1.280; control minute − X minute +0.1 on average;
  control lines used: −7.0% 1,201, −7.5% 854, −8.0% 781, −8.5% 673, −9.0% 632, −9.5% 896 (5,037 control rows,
  2,991 distinct control name-sessions, so controls are reused 1.7 times on average).

## 2. Controls and robustness rows

| row | what | n | sessions | mean atr14 | pooled | w/o best day | w/o top 2 | best-day share | day t | carry t | bp mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B24 NC-P | −7% placebo pair, 30 min | 5,473 | 269 | +0.0180 | +0.0005 | +0.0149 | +0.0126 | 17% | 2.34 | 2.45 | +6.4 |
| **B25 NC-M** | +10% mirror pair, 30 min (+ = rise continues) | 2,286 | 240 | **+0.0388** | +0.0210 | +0.0353 | +0.0326 | 10% | **3.55** | 3.54 | +18.9 |
| B26 | B1 − B25 per session | 1,919 | 190 | −0.0319 | −0.0234 | −0.0262 | −0.0211 | 18% | −1.67 | −1.75 | |
| B27 | control against control | 1,635 | 174 | −0.0138 | +0.0025 | −0.0090 | −0.0062 | 35% | −1.22 | −1.22 | −4.8 |
| B23 | share of B1 controls that trip within 30 min | 4,991 | 219 | 24.3% | 25.4% | 23.9% | 23.6% | 2% | | | |
| B21 | B1 without possible-halt events | 1,919 | 219 | +0.0003 | −0.0024 | −0.0050 | −0.0081 | n/m | 0.03 | 0.03 | −9.3 |
| B15 | B1, common stock | 937 | 148 | +0.0313 | +0.0087 | +0.0236 | +0.0161 | 25% | 1.54 | 1.76 | +21.6 |
| B16 | B1, other names (funds, leveraged, unknown class) | 982 | 191 | −0.0178 | −0.0129 | −0.0129 | −0.0092 | 28% | −1.51 | −1.42 | −21.1 |
| B17 | B1, T 09:50..10:29 | 466 | 133 | +0.0041 | −0.0154 | −0.0056 | −0.0100 | n/m | 0.19 | 0.22 | −3.1 |
| B18 | B1, T 10:30..15:00 | 1,453 | 194 | +0.0126 | +0.0018 | +0.0066 | +0.0009 | 48% | 0.78 | 0.92 | −1.3 |
| B19 | 09:50 state: restricted at 09:50 vs low 7.0-9.5% under, 09:50 open to 10:19 close | 1,066 | 190 | +0.0247 | +0.0047 | +0.0174 | +0.0112 | 30% | 1.13 | 1.25 | +18.8 |
| B22 | B1 on wider-universe names outside the liquid universe | 1,566 | 227 | +0.0227 | +0.0054 | +0.0163 | +0.0109 | 29% | 1.66 | 1.69 | +8.5 |
| B20 | B1 by bar tier | | | holdout pass only: DEV is one tier (= B1) | | | | | | | |

- B21 equals B1: no event or control on DEV has the possible-halt mark (0 of 1,919 / 0 of 5,037).
- B27 is inside the ±0.02 band PREREG asks (S6) on the point estimate.
- B15 / B16 have opposite signs, neither near a bar: common stock leans continuation, other names lean stall.
- B22: 82% of the wider-only rows have no class, so its "same class group" is mostly "unknown against unknown".
- B19: 400 of 1,466 restricted-at-09:50 names had no usable control.

## 3. Ladder and day 2

| row | first cross of | n | sessions | mean c_30 atr14 | pooled | w/o best day | w/o top 2 | best-day share | day t | carry t | bp mean / pooled |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B7 | −7% | 6,372 | 278 | −0.0284 | −0.0102 | −0.0236 | −0.0221 | 17% | −3.54 | −3.69 | −16.7 / −5.0 |
| B8 | −8% | 4,616 | 272 | −0.0368 | −0.0142 | −0.0318 | −0.0297 | 14% | −3.99 | −4.06 | −27.3 / −10.3 |
| B9 | −9% | 3,339 | 267 | −0.0395 | −0.0192 | −0.0335 | −0.0299 | 16% | −3.56 | −4.20 | −36.2 / −17.2 |
| B10 | **−10%** | 2,491 | 258 | −0.0346 | −0.0173 | −0.0263 | −0.0236 | 24% | −2.52 | −2.77 | −38.0 / −19.6 |
| B11 | −11% | 1,730 | 244 | −0.0338 | −0.0123 | −0.0244 | −0.0217 | 28% | −2.25 | −2.26 | −32.9 / −10.5 |
| B12 | −12% | 1,265 | 215 | −0.0334 | −0.0235 | −0.0216 | −0.0157 | 36% | −1.78 | −1.87 | −25.2 / −15.4 |
| B13 | ladder break at −10% | 2,491 | 254 | −0.0070 | +0.0068 | −0.0035 | 0.0000 | 50% | −0.51 | −0.59 | |

Negative = a bounce. The largest bounce session on every ladder row is 2025-04-07. B7-B9 are over the DEV bar
2.97 ("marked") as descriptions of a mean-reversion after any deep first cross; they are no setup (the two long
setups at the trigger failed: pod1022 rows 373, 396) and they show no step at the rule's line.

| row | what | n (carried / comparison) | sessions | mean atr14 | pooled | w/o best day | w/o top 2 | best-day share | day t | carry t | 95% interval | bp mean | levels |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **B2** | day 2: carried − near-miss (+ = bounce, − = continuation) | 5,223 / 7,657 | 269 | **−0.0298** | −0.0139 | −0.0245 | −0.0193 | 18% | **−2.09** | −2.66 | −0.058 .. −0.002 | −28.2 | −0.024 / +0.006 |
| B14 | up mirror of B2 (+ = rise continues) | 6,197 / 7,544 | 278 | −0.0025 | −0.0322 | +0.0012 | +0.0043 | n/m | −0.16 | −0.15 | −0.033 .. +0.028 | +5.9 | +0.009 / +0.012 |

B2: under the 0.10 bar on the point estimate and the interval does not reach it; MDE 0.036.

## 4. POST HOC (15 rows, counted, never finalists; `analyst_b/dev_posthoc.csv`)

| row | what | n | sessions | mean atr14 | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| PH-M5 / M15 / M60 / Mcl | mirror pair at 5 / 15 / 60 min / close | 2,286 | 240 | +0.009 / +0.022 / +0.048 / +0.045 | +0.008 / +0.020 / +0.044 / +0.040 | +0.007 / +0.018 / +0.041 / +0.036 | 13 / 10 / 8 / 10% | 1.65 / 2.95 / 3.33 / 2.43 |
| PH-P5 / P15 / P60 / Pcl | placebo pair at 5 / 15 / 60 min / close | 5,473 | 269 | +0.010 / +0.015 / +0.025 / +0.019 | +0.009 / +0.013 / +0.021 / +0.012 | +0.008 / +0.011 / +0.017 / +0.008 | 12 / 18 / 18 / 34% | 2.70 / 2.36 / 2.59 / 1.17 |
| PH-Sup / Sflat / Sdown | B1 by the 09:50 state | 484 / 703 / 732 | 65 / 89 / 65 | +0.035 / −0.003 / −0.029 | +0.017 / +0.004 / −0.013 | +0.007 / +0.010 / −0.002 | 51% / n/m / 54% | 1.38 / −0.18 / −1.23 |
| PH-NT | B1, only controls that do NOT trip within 30 min (future fact) | 1,762 | 208 | +0.034 | +0.029 | +0.026 | 16% | 2.33 |
| PH-TR | B1, only controls that DO trip within 30 min (future fact) | 906 | 144 | −0.117 | −0.111 | −0.105 | 7% | −8.32 |
| PH-W | B1 winsorised 1 / 99% | 1,919 | 219 | −0.0003 | +0.003 | +0.006 | n/m | −0.03 |
| PH-BP | B1 in bp, full statistics | 1,919 | 219 | −9.3 bp | −6.2 bp | −2.9 bp | 34% | −1.02 |

- The mirror and placebo differences grow with the horizon: the "deeper event continues more than its shallower
  match" tilt is a steady property of the design wherever no rule exists. The trip side lacks it at every horizon.
- PH-NT / PH-TR split the controls by what they do NEXT, so they are selection, not evidence: they only show
  that control contamination (B23) matters and that B1 cannot be "cleaned" honestly.
- Independent price check (no statistic): 800 events' T + 1 open and 30-minute close rebuilt from the stored
  minute paths: 0 mismatches.

## 5. DEV reading against PREREG section 8 (the holdout decides; this is not a verdict)

- S1 on DEV: |B1| = 0.0003 against the 0.05 bar, t 0.03. **DEV reads "no visible stall or continuation at the line".**
- DEV sign for S1's "same sign on DEV": nominally + (mean +0.00032), with the pooled value, the bp mean, the
  median and both w/o-best-day values negative. **DEV supports neither sign**; a holdout effect of either sign
  would arrive without DEV support.
- S4 / S5 as they would read on DEV: the mirror (0.039) and the placebo (0.018) are both far larger than B1.
- S6 (B27 inside ±0.02): holds on DEV (−0.014). S7: trivially holds (no possible-halt events).
- B2 on DEV: −0.030, under its 0.10 bar.

## 6. Caveats

- The proxy is bars only: no bid, no qualifying-print test, no halts, no locate; not checked against an official
  list (PREREG 4a). If the proxy mislabels trips, lane B's contrast is blunted toward zero.
- X is by construction 0.5-3 points deeper than its control and crossed its line in a faster or larger fall;
  matching is on the fall in atr14 units, time of day (±30 minutes), session and class group only.
- 24% of controls become restricted inside the horizon (B23); controls may also have opened under the line.
- About 10 names have no reference close on this tier (GS, ROKU, WBD, AGQ, UGL ...) and are out; class is unknown
  for 13.8% of liquid rows (they sit in the "not common" group).
- Ladder rows (B7-B12) take every first cross from 09:50 with a 30-minute close available (events to about 15:30); the matched
  rows stop at 15:00 as registered. Hence B10 has 2,491 events and the matcher 2,340.
- 2-year history bars are survivor-biased: the worst collapses are missing, which is where continuation would be.
- Rule-change context: none applies (no Live trades; the panel and definitions are fixed by PREREG 2027-01-01).

## 7. FROZEN — what the holdout script must use for lane B (nothing left to choose)

**Code.** `code/analyst_b_stall.py`, sha256 `1089416ac86f1a9981fc4ec5a1b3d79888d515b9566a1fe7cd0f6aa595f1f28f`.
The holdout script imports it and calls, once:

```python
import analyst_b_stall as S
ev = pd.read_parquet(P + "holdout_outcomes_events.parquet")
pr = pd.read_parquet(P + "holdout_outcomes_pairs.parquet")
nm = pd.read_parquet(P + "holdout_outcomes_names.parquet", columns=["session", "symbol", "in_uliq", "ref_ok",
     "carry", "carry_up", "common", "atr14", "pc", "lo20", "rfrom", "o950x", "c1019", "c950", "c1554",
     "pd_low_ratio", "pd_high_ratio", "tier"])
rows, diag = S.score_block(ev, pr, nm, tiers=True)      # 27 rows; B20 printed as B20a (tier "2y") and B20b ("live")
```

No argument, constant or filter is changed. The pairs are the builder's (`build_kh16.match_pairs`, BUILD section
7 item 4); they are not re-matched. Definitions the function applies:

1. **Outcome.** `c_h` = (`o_next` − close column) / `atr14` on the down side, the negative of it on the up side
   (positive = the move continues). Close columns: 5 → `c5`, 15 → `c15`, 30 → `c30`, 60 → `c60`, close → `ccl`
   (15:54 bar). bp = the same difference / `o_next` x 10,000. `o_next` = open of the bar starting at the event
   minute + 1; an event with no bar there has no outcome (`o_next_any` is NOT used).
2. **Pair value.** Per X: `c_h`(X) − mean `c_h` of its controls (`ctl_rank` 1-3) that have an outcome. X is
   dropped (counted in `x_dropped_no_control_or_price`) when it has no control, no own outcome or no control
   outcome. Session value = mean over its X. Row value = mean of session values over sessions with >= 1 X.
   Pooled = mean over all X.
3. **Statistics** (`stat_row`): day t = `mcf/analytics/robust.py day_t` formula on the session values; carry t =
   Newey-West on the date-ordered session values, Bartlett weights, 5 lags; 95% interval = mean ± 1.96 x
   sd / sqrt(sessions); MDE = 2.49 x sd / sqrt(sessions). "Best day" of a two-sided row = the session adding most
   in the direction of the row mean's sign; w/o best day / top 2 drop those sessions; best-day share = that
   session's value / the sum of sign-adjusted session values (printed "n/m" when over 1 or the sum is <= 0).
4. **Rows.** B1 = `kind == "main"`, h 30. B3-B6 = h 5, 15, 60, close. B15 / B16 = X `common` True / False.
   B17 / B18 = `x_m` < 60 / >= 60 (09:50..10:29 / 10:30..15:00). B20 = by X `tier`. B21 = pairs where neither
   the X event nor the control event has `possible_halt`. B22 = `kind == "wide"`. B24 = `kind == "placebo"`.
   B25 = `kind == "mirror"` (up side). B26 = B1 session value − B25 session value on sessions that have both.
   B23 = among control rows entering B1, the share with `ctl_m` < control `t10` <= `ctl_m` + 30 (per-session
   mean; pooled beside). B27 = per X with >= 2 control outcomes: `c_30` of `ctl_rank` 1 − mean `c_30` of its
   other controls; session mean.
5. **Ladder B7-B12.** Events `side == "dn"`, `in_uliq`, `ref_ok`, not `carry`, `m` >= 20, `c_30` present, lines
   `0700`, `0800`, `0900`, `1000`, `1100`, `1200`; session mean of `c_30`; no matching, no upper minute bound
   other than the 30-minute close existing. **B13** = per session with all three lines present:
   c30(`1000`) − [2 x c30(`0900`) − c30(`0800`)].
6. **B2.** U-liq, `ref_ok`, `c950` and `c1554` present, `atr14` > 0. y = (`c1554` − `c950`) / `atr14`
   (bp over `c950`). Group A = `carry`; group B = 0.90 < `pd_low_ratio` <= 0.93. Sessions with >= 2 names in
   each. Session value = mean y(A) − mean y(B). Positive = bounce / stall, negative = continuation.
   **B14** = the same with A = `carry_up`, B = 1.07 <= `pd_high_ratio` < 1.10 (positive = the rise continues).
7. **B19** (`b19_pairs`; a reading of PREREG's one line, fixed here before the holdout). Base: U-liq, `ref_ok`,
   not `carry`, `atr14` > 0. X = 0 <= `rfrom` <= 20 (restricted at the 09:50 bar's open by today's own trip or
   an open under the line). Control = base name not restricted at 09:50 with 0.905 x `pc` <= `lo20` <= 0.93 x
   `pc`, same session, same `common` flag, another symbol. Match on the fall in atr14 units: X = 0.10 x `pc` /
   `atr14`; control = (`pc` − `lo20`) / `atr14`; caliper 25% of X's; the 3 nearest, ties A-Z; with replacement.
   Outcome = (`o950x` − `c1019`) / `atr14`, positive = the fall continues; pair value and session mean as in 2.
8. **Verdict arithmetic (PREREG section 8, lane B), as the script must evaluate it.**
   - S1: |B1 mean| >= 0.05 and |day t| >= 2.50 and |carry t| >= 2.50 (PREREG section 7), and sign(B1) equal to the
     DEV sign. **DEV B1 = +0.00032 atr14 (t 0.03): nominal sign +, stated as "DEV supports neither sign".** A
     negative holdout B1 fails the DEV-sign clause; a positive one meets it only nominally and must say so.
   - S2: `wo_best_day` and `wo_top2_days` have B1's sign; `best_day_share` < 0.50.
   - S3: B20a and B20b means both have B1's sign.
   - S4: (|B25| < 0.5 x |B1| or sign(B25) != sign(B1)) and sign(B26) = sign(B1) and |B26 day t| >= 2.0.
   - S5: sign(B1) x B24 < 0.5 x |B1|. S6: |B27 mean| <= 0.02. S7: sign(B21) = sign(B1).
   - B2: bar |mean| >= 0.10 with |day t| and |carry t| >= 2.50; same wording rules. DEV B2 = −0.0298 (t −2.09).
   - INFRA for B1: fewer than 300 X with a pair value, fewer than 60 sessions, or more than 30% of the main X
     events dropped (`x_dropped_no_control_or_price` / `main_x_events`). B2: fewer than 60 sessions.
9. **DEV legs to print beside the holdout rows:** `analyst_b/dev_rows.csv` (sha256 `dbbe622a69fe…`).
   Post hoc rows (`analyst_b/dev_posthoc.csv`) are NOT re-scored on the holdout.

## 8. Files

- `code/analyst_b_stall.py` (the 27 rows; frozen scorer), `code/analyst_b_posthoc.py` (15 post hoc rows + price check).
- `analyst_b/dev_rows.csv` (27 rows, all statistics), `analyst_b/dev_diag.json` (matcher balance, B1 session
  values), `analyst_b/dev_posthoc.csv`.
