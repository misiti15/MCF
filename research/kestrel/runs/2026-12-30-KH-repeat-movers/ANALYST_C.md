Educational only — not financial advice

# KH-04 Analyst C — trade forms, capture, liquidity floor (DEV only)

Written 2026-12-30. DEV block 2025-04-07..2026-05-21, 280 sessions (rankers: fitted on the first 100, scored on the
last 175). Every number is a **bar study on 2-year history bars** (survivor-biased tier), not Live trades and not a
2-year backtest. R numbers carry the engine label **"KH-04 bar-return event study with costs"** (1R = 0.25 x ATR14,
stop at 1R, time exit at 90 minutes, entry at the 09:51 open). Only `universe_dev.parquet` and
`controls_dev.parquet` were opened: no holdout or un-suffixed file, no other analyst's file. Alpaca requests: 0.
Nothing committed. **Configurations scored by me: 17** (9 registered, 3 gated cells seen or re-computed, 5 post-hoc; list in section 8).

**In plain words.**
1. **Neither trade form makes money. Both lose after costs on every side.** Following the last big move (T-CONT)
   loses **−0.127R** a trade after LR8-strict; fading it (T-REV) loses **−0.111R** (long plus borrowable shorts,
   about 46,000 trades each, 280 sessions, day t −10.7 / −10.1). After the lighter LR8 cost: −0.062R / −0.048R.
2. **There is nothing to pay the costs with.** Before costs the average trade is +0.004R (T-CONT) and +0.012R
   (T-REV), against a round-trip cost of 0.06R (LR8) or 0.125R (LR8-strict). The repeat names' move in the
   direction of their last move, net of matched names, is +0.0002 ATR = +0.001R: zero.
3. **The same trade in matched non-repeat names does just as badly** (post-hoc): −0.120R / −0.114R after
   LR8-strict. The repeat flag adds no R in either direction (difference before costs −0.005R / −0.002R).
4. **Capture is real but directionless.** The repeat list (184 names a session) holds **26.6% of the day's 50
   catalogue moves**, against 17.6% for a random list of that size and 16.2% for matched names (+10.4 points, day
   t 13.6). Split by side it is 13.30% on the side of the last move and 13.29% on the other side: a coin flip.
5. **The repeat flag adds nothing to a ranker that already sees the 09:50 facts.** Top-50 precision is 24.9% with
   and without it (base rate 4.1%); recall@50 changes by −0.02 points (t −0.09). On the stricter $95M catalogue the
   change is +0.19 points (t +0.81). The raw repeat rate holds on both floors (ratio 1.50 at $75M, 1.46 at $95M).
6. **No cell in my part clears the DEV bar except the raw repeat rate (A5).** My recommendation is to freeze only the
   two primaries PREREG always scores (A1 and B1) and no extra finalist from the trade or capture side.

## 1. Failures and problems first

- **Both trade forms fail on DEV, long and short, with and without the borrow cut.** No side has avg R after
  LR8-strict above zero, so holdout condition 5 of WHICH WAY (tradable) has no DEV support.
- **A1 (my re-fit) is flat: −0.02 points, t −0.09** against a bar of +2.61. With A5 passing, this is the registered
  "FAIL — absorbed: repeats are real, the 09:50 facts already carry them" pattern on DEV.
- **The two trade forms do not rank the way the excess does.** T-REV loses a little less than T-CONT (−0.111R
  against −0.127R), while the pooled excess leans continuation by +0.0002 ATR. Both are noise. The frozen trade
  direction must follow the sign of B1's DEV mean as PREREG says, not the less-bad trade form.
- **Longs lose less than shorts in both forms** (−0.086R to −0.096R against −0.146R to −0.164R after LR8-strict).
  The matched names show the same gap, so this is the market's upward drift in the block, not a repeat effect.
- **My role differs from PREREG section 8.** PREREG gives analyst C the independent rebuild of A5, A1 and B1 from
  the raw packs. My task was trade form and capture. My A1 and A5 are computed from the builder's table, so they
  are a second calculation, not an independent rebuild from the packs.
- **Costs in R are larger than the quoted median.** The median LR8-strict quote is 0.076R, but the average charge
  per trade is 0.125R, because 43% of trades stop out and a stop pays max($0.02, 4 bp) more.
- **One descriptive row sits above 2.61 and cannot be used.** Names with a prior DOWN move that are not easy to
  borrow continue down by +0.015 ATR (4,339 events, t +2.80). That is one of 8 borrow cuts, the trade would be a
  short in names that cannot be borrowed, and T-CONT there still loses −0.071R after LR8-strict.
- **Borrow flag and fund class are a December 2026 snapshot** (builder caveat 2), so "borrowable" is approximate.
- **No spread data.** Cost tiers come from the LR8-strict formula at the entry price.
- **Survivorship:** the 2-year tier is survivor-biased; 19 of 1,301 early names are absent from the late packs.

## 2. Minimum detectable effect (filled before any event mean was printed)

- Placebo: for each event, its nearest matched name traded in the event's direction minus the mean of the other
  four (before costs, in R). sd of the per-session mean: **0.089R**, 280 sessions.
- **MDE = 2.49 x 0.089 / sqrt(280) = 0.013R** (80% power, one-sided 5%).
- Median round-trip cost: LR8-strict 0.076R (5.9 bp), LR8 0.033R (2.3 bp). MDE is below the cost: **not
  underpowered**. A lean big enough to pay costs would have been seen.

## 3. Trade forms on all repeat events (B1: 51,385 events, 280 sessions)

Avg = R per trade. Day t = t of the per-session mean R. Best-day share is blank where the total is negative.
"Short ok" = easy to borrow and not under the short-sale restriction.

| form, side | n | sessions | cost | avg R | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| **T-CONT** long | 24,896 | 280 | before | +0.031 | +0.024 | +0.018 | 24% | +1.42 |
| | | | LR8 | −0.030 | −0.037 | −0.043 | — | −1.06 |
| | | | LR8-strict | **−0.096** | −0.103 | −0.109 | — | −3.68 |
| T-CONT short ok | 21,463 | 280 | before | −0.038 | −0.043 | −0.049 | — | −1.72 |
| | | | LR8 | −0.100 | −0.105 | −0.110 | — | −4.20 |
| | | | LR8-strict | **−0.164** | −0.169 | −0.174 | — | −6.78 |
| T-CONT short, all names | 26,489 | 280 | LR8-strict | −0.145 | −0.151 | −0.156 | — | −6.60 |
| T-CONT long + short ok | 46,359 | 280 | before | −0.001 | −0.004 | −0.007 | — | +0.01 |
| | | | LR8 | −0.062 | −0.065 | −0.068 | — | −5.25 |
| | | | LR8-strict | **−0.127** | −0.130 | −0.133 | — | −10.74 |
| **T-REV** long | 26,489 | 280 | before | +0.036 | +0.031 | +0.026 | 14% | +1.70 |
| | | | LR8 | −0.023 | −0.028 | −0.033 | — | −0.93 |
| | | | LR8-strict | **−0.086** | −0.091 | −0.096 | — | −3.70 |
| T-REV short ok | 19,583 | 280 | before | −0.021 | −0.028 | −0.033 | — | −0.84 |
| | | | LR8 | −0.082 | −0.089 | −0.094 | — | −3.15 |
| | | | LR8-strict | **−0.146** | −0.153 | −0.159 | — | −5.57 |
| T-REV short, all names | 24,896 | 280 | LR8-strict | −0.142 | −0.150 | −0.156 | — | −5.72 |
| T-REV long + short ok | 46,072 | 280 | before | +0.012 | +0.009 | +0.007 | 20% | +1.03 |
| | | | LR8 | −0.048 | −0.050 | −0.052 | — | −4.37 |
| | | | LR8-strict | **−0.111** | −0.114 | −0.116 | — | −10.11 |

- Stop rate 40-44%; share of trades above zero after LR8-strict 39-43%.
- Per session that is about 165 trades: **−21R (T-CONT) / −18R (T-REV) a session after LR8-strict**, −10R / −8R
  after LR8.
- **Without the 5 shock sessions (2025-04-07..04-11):** T-CONT −0.127R, T-REV −0.109R after LR8-strict (long plus
  short ok). No change.
- **Without `hist_gap` rows (post-hoc):** −0.127R / −0.111R. No change.
- Full table: `analyst_c/trade_forms.csv`, `trade_forms_noshock.csv`, `posthoc_trade_forms_nohistgap.csv`.

## 4. Size before costs against the round-trip cost

| | T-CONT | T-REV |
|---|---|---|
| avg R before costs (all 51,385 events) | +0.004 | +0.012 |
| the same in bp of price | +0.5 | +0.3 |
| avg cost charged, LR8 | 0.061R | 0.060R |
| avg cost charged, LR8-strict | 0.125R | 0.125R |
| median quote, LR8 / LR8-strict | 0.033R (2.3 bp) / 0.076R (5.9 bp) | same |
| excess over matched names, no stop, in R | +0.001 | −0.001 |
| avg size of a trade's result, either sign | 0.96R | 0.96R |

1R is 82 bp of price at the median. The cost is 5 to 30 times the average trade before costs and about 100 times
the excess over matched names.

**By LR8-strict cost tier (DB13), all sides together.**

| tier | n | sessions | excess, ATR (day t) | T-CONT before | T-CONT strict | T-REV before | T-REV strict | cost strict |
|---|---|---|---|---|---|---|---|---|
| low (<= 10 bp) | 41,527 | 280 | +0.0002 (+0.12) | +0.002 | −0.102 | +0.011 | −0.092 | 0.078R, 5.4 bp |
| high (> 10 bp) | 9,858 | 280 | +0.0004 (+0.33) | +0.013 | −0.204 | +0.016 | −0.201 | 0.163R, 14.8 bp |

Without the best day and the top 2 days every after-cost number is a little lower; none changes sign
(`analyst_c/db13_cost_tier.csv`).

**By side and borrow flag (DB14).** Excess e90 in ATR, positive = continuation.

| group | n | sessions | avg | w/o best | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|
| prior up | 24,896 | 280 | +0.0028 | +0.0022 | +0.0017 | 22% | +0.99 |
| prior up, short ok | 19,583 | 280 | +0.0034 | +0.0029 | +0.0023 | 17% | +1.20 |
| prior up, not easy to borrow | 4,867 | 280 | +0.0009 | −0.0001 | −0.0011 | 108% | +0.38 |
| prior up, restricted | 828 | 229 | −0.0084 | −0.0124 | −0.0154 | — | +0.06 |
| prior down | 26,489 | 280 | −0.0022 | −0.0033 | −0.0041 | — | −0.60 |
| prior down, short ok | 21,463 | 280 | −0.0052 | −0.0062 | −0.0070 | — | −1.29 |
| prior down, not easy to borrow | 4,339 | 280 | +0.0148 | +0.0114 | +0.0099 | 23% | +2.80 |
| prior down, restricted | 1,243 | 246 | −0.0137 | −0.0191 | −0.0235 | — | −0.07 |

The largest of these is 0.015 ATR = 0.06R before costs. Trade-form R for each group: `analyst_c/db14_side_borrow.csv`
(every group is below zero after LR8-strict in both forms).

**The same trade in the matched names (post-hoc, cannot be a finalist).**

| | n | sessions | controls before | controls strict | event minus controls, before (day t) |
|---|---|---|---|---|---|
| T-CONT, all sides | 51,385 | 280 | +0.009 | −0.120 | −0.005 (−0.43) |
| T-REV, all sides | 51,385 | 280 | +0.014 | −0.114 | −0.002 (−0.19) |
| T-CONT long | 24,896 | 280 | +0.034 | −0.092 | −0.002 (+0.03) |
| T-CONT short ok | 21,463 | 280 | −0.018 | −0.155 | −0.020 (−1.29) |
| T-REV long | 26,489 | 280 | +0.041 | −0.088 | −0.005 (−0.30) |
| T-REV short ok | 19,583 | 280 | −0.018 | −0.150 | −0.003 (−0.32) |

## 5. Capture C1: how many of the day's 50 moves the repeat list flags

One value a session, 280 sessions. "Moves" = the 25 up + 25 down catalogue entries (rebuilt catalogue CAT75, 59.9%
name overlap with the stored Live Move Hunt catalogue on 20 shared holdout-period sessions, per BUILD).

| measure | avg | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|
| repeat list size, names | 183.6 | 183.5 | 183.4 | 0.4% | — |
| share of the 50 moves on repeat names | **26.6%** | 26.5% | 26.3% | 0.9% | 40.5 |
| chance: random list of the same size | 17.6% | 17.6% | 17.5% | 0.5% | — |
| chance: the matched names | 16.2% | 16.1% | 16.0% | 1.1% | 37.6 |
| repeat minus matched names, points | **+10.4** | +10.2 | +10.1 | 1.9% | +13.6 |
| share on names that were movers yesterday (44 names) | 10.9% | 10.8% | 10.6% | 1.8% | 22.2 |
| moves on the side of the last move (T-CONT direction) | 13.30% | 13.20% | 13.13% | 1.1% | 32.9 |
| moves on the opposite side (T-REV direction) | 13.29% | 13.14% | 13.01% | 1.5% | 29.6 |
| same side minus opposite side, points | **+0.01** | −0.09 | −0.17 | — | +0.01 |
| matched names, same side / opposite side | 8.08% / 8.16% | | | | |
| movers on the repeat list, names a session | 11.9 | 11.8 | 11.7 | 1.0% | — |
| precision of the repeat list | 6.5% | 6.5% | 6.4% | 0.9% | — |
| base rate in the eligible universe | 4.3% | 4.3% | 4.3% | 0.5% | — |

- So the list flags about 13 of the 50 moves a session in advance, 5 more than a matched list. It cannot say which
  side: the direction-matched share is half of the total in both directions.
- **R after costs if the whole list is traded:** section 3 (−0.127R / −0.111R a trade after LR8-strict).
- **Where the R sits, in hindsight (post-hoc, not tradable, not known at 09:50), after LR8-strict, all sides:**

| what the name did today | share of events | n | sessions | T-CONT avg R (day t) | T-REV avg R (day t) |
|---|---|---|---|---|---|
| not a mover | 93.5% | 48,067 | 280 | −0.152 (−14.5) | −0.133 (−12.5) |
| mover, same side as its last move | 2.8% | 1,457 | 275 | +1.48 (+15.9) | −0.92 (−36.4) |
| mover, opposite side | 2.8% | 1,456 | 271 | −0.88 (−31.2) | +1.34 (+16.1) |
| mover on both sides | 0.8% | 405 | 187 | +0.50 (+3.5) | −0.11 (−2.2) |

  A right-side entry at 09:51 on a name that becomes a mover is worth about +1.4R after costs. The repeat list
  gets the name right 6.5% of the time and the side right half of that, and the other 93.5% pay costs.
  Files: `analyst_c/c1_capture.csv`, `c1_per_session.csv`, `posthoc_trade_by_outcome.csv`.

## 6. Capture C2 and the WHO primary (DEV-score, 175 sessions; rankers fitted on DEV-fit, 100 sessions)

| measure | avg | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|
| precision@50, ranker B (9 known facts) | 24.95% | 24.76% | 24.58% | 1.3% | — |
| precision@50, ranker B+R (adds the repeat flags) | 24.94% | 24.76% | 24.58% | 1.3% | — |
| base rate | 4.07% | 4.06% | 4.05% | 0.8% | — |
| precision B+R minus B, points | −0.01 | −0.07 | −0.12 | — | −0.05 |
| extra movers a session in the top 50 | −0.006 | −0.03 | −0.06 | — | −0.05 |
| recall@50, B / B+R | 27.91% / 27.89% | | | | |
| **A1: recall@50 B+R minus B, points** | **−0.02** | −0.08 | −0.13 | — | **−0.09** |
| **A5: P(mover given repeat) minus base, points** (280 sessions) | **+2.16** (6.50% vs 4.34%, ratio 1.50) | +2.13 | +2.09 | 2.0% | **+13.7** |

- The known-facts ranker already finds 12.5 movers in 50 names (6 times the base rate). The repeat flags move
  that by nothing. In the B+R fit the repeat coefficients are positive (0.14 to 0.29 per lag) and the weight on
  the 5-session range (`rr5`) drops from +0.19 to −0.09: the flag and the recent range carry the same information.
- Coefficients: `analyst_c/ranker_coefs_dev_fit.json`. Per session: `c2_per_session_cat75.csv`.

## 7. Liquidity floor (DA6, as far as PREREG allows)

CAT95 = the same study inside names with $95M or more of minute-built dollar volume (935 names a session), target
and flags rebuilt inside that universe, feature percentiles re-ranked inside it (my reading).

| measure | sessions | avg | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|
| DA6 A1 on CAT95: recall@50 B+R minus B, points | 175 | +0.19 | +0.11 | +0.05 | 45% | +0.81 |
| extra movers a session in the top 50 | 175 | +0.09 | +0.06 | +0.03 | 31% | +0.86 |
| DA6 A5 on CAT95: repeat rate minus base, points | 280 | +2.26 (7.17% vs 4.91%, ratio 1.46) | +2.22 | +2.19 | 1.9% | +14.0 |
| post-hoc: A5 (CAT75) inside names >= $95M | 280 | +2.21 (ratio 1.52) | +2.18 | +2.14 | 2.0% | +14.0 |
| post-hoc: A5 (CAT75) inside names $75M-$95M | 280 | +1.71 (ratio 1.35) | +1.61 | +1.53 | 6.4% | +4.3 |
| post-hoc: A1 (CAT75) without `hist_gap` rows | 175 | +0.04 | −0.02 | −0.07 | 162% | +0.16 |
| post-hoc: A5 (CAT75) without `hist_gap` rows | 280 | +2.12 (ratio 1.49) | +2.09 | +2.05 | 2.0% | +13.4 |

- **The WHO primary does not depend on the floor.** The raw repeat rate is the same at both floors and in both
  liquidity bands. The added lift is zero at $75M and +0.19 points at $95M, a fifth of the +1.0 point the
  registered size test asks for, and not different from zero.
- The gappy-history funds do not drive anything.
- File: `analyst_c/who_floor_capture.csv`, `da6_per_session_cat95.csv`.

## 8. Configurations scored: 17

| # | cell | kind |
|---|---|---|
| 1 | T-CONT on B1 | registered trade form |
| 2 | T-REV on B1 | registered trade form |
| 3 | both forms without the 5 shock sessions | registered cut |
| 4 | DB13 cost tier | registered descriptive |
| 5 | DB14 long / short, borrow and restriction cuts | registered descriptive |
| 6 | B1 pooled mean of the excess (a by-product of the size table; not the registered per-session statistic) | gated cell seen |
| 7 | trade forms in the matched names | post-hoc |
| 8 | trade forms without `hist_gap` | post-hoc |
| 9 | C1 capture recall | registered capture |
| 10 | trade R split by today's outcome | post-hoc, hindsight |
| 11 | A1 (re-fit, needed for C2 and DA6) | gated cell re-computed |
| 12 | C2 capture precision | registered capture |
| 13 | A5 (reference for DA6) | gated cell re-computed |
| 14 | DA6 A1 on CAT95 | registered descriptive |
| 15 | DA6 A5 on CAT95 | registered descriptive |
| 16 | A5 by dollar-volume band | post-hoc |
| 17 | A1 and A5 without `hist_gap` | post-hoc |

No threshold, window or stop was changed and nothing was re-run to cross a bar. `analyst_c/configs.json`.

## 9. Which cells clear the DEV bar (t >= 2.61, same sign without the top 2 days, best-day share < 50%)

- **A5 (raw repeat rate): clears.** +2.16 points, ratio 1.50, t +13.7, best-day share 2%.
- **A1 (P0-WHO): does not clear.** −0.02 points, t −0.09.
- **Trade forms and capture are not gated cells.** For the record: no trade-form side is above zero after either
  cost model; C1's capture lift over matched names is +10.4 points (t 13.6) and its direction split is +0.01
  points (t 0.01).
- B1 to B12 and A2, A3, A4, A6 were not scored by me.

## 10. Recommendation for the freeze

- **WHO: freeze A1 only** (PREREG scores it on the holdout in any case). From my numbers there is no reason to add
  a finalist; A5 is a measurement, already absorbed by the known facts on DEV. Expected holdout reading:
  "FAIL — absorbed: repeats are real, the 09:50 facts already carry them", with the raw rate (ratio about 1.5) and
  the capture (26.6% of the moves from a 184-name list) as the measurement.
- **WHICH WAY: freeze B1 only**, direction = the sign of B1's registered per-session DEV mean (analyst B's number;
  my pooled by-product is +0.0002 ATR, which is zero). Run the one trade form that matches that sign at the holdout
  and expect condition 5 to fail: the trade loses 0.11R to 0.13R after LR8-strict on DEV and the matched names
  lose the same.
- **What can be salvaged.** The repeat list is a cheap, direction-free shortlist: 184 names hold a quarter of the
  day's moves, and a right-side entry on a real mover at 09:51 is worth about +1.4R after costs. The list alone is
  no better than the nine 09:50 facts, so the open question is side, not names. That is a pointer for the Move
  Hunt rankers, not a setup, and nothing here is proposed as a gate, a sizing tilt or a config change.

Code: `code/analyst_c_trade_capture.py`
(`python code/analyst_c_trade_capture.py --data /home/user/kh04-scratch --out analyst_c`, about 1 minute).
