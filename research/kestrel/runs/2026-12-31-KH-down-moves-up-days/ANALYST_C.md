Educational only — not financial advice

# KH-06 ANALYST C — lane C (CAPTURE): the short trade form on the flagged names, DEV only

Run 2026-12-31-02 KH, area KH-06. Written 2026-12-31 about 03:40 ET (market closed). RESEARCH ONLY: nothing in
config, setups, exits, rules, ledger, backlog or any account was touched. Alpaca requests 0, MarcoFlow 0.

- **Source of every number below: DEV-score, 175 sessions 2025-09-09..2026-05-21, 2-year history bars** (rankers
  fitted on DEV-fit, 100 sessions 2025-04-07..2025-08-29). A bar study: not Live trades, not a 2-year backtest.
- **Engine of every R: "KH-04 bar-return event study with costs"** (the builder's `ts_*` / `tl_*` columns; no new
  simulator). Short at the 09:51 (10:31) open, 1R = 0.25 x ATR14, 1R stop on 1-minute highs, 90-minute time exit.
- **Only `universe06_dev.parquet` was opened.** The holdout, the catalyst file and `daytype_holdout.csv` were not
  read. The locked block 2024-11-01..2025-02-28 is asserted unread in the script.
- **Day state:** splits use only the decision-time state (`S950` = SPY 09:30 open to 09:49 close beyond +/-0.10%;
  `S1030` to 10:29 beyond +/-0.15%). Ex-post day type (known at 16:00) appears in ONE table, labelled description.
  No switch, gate or hedge is proposed (rule 26).
- Rule changes inside the window: none apply. These are bar-study rows, not account trades; LR8 costs are applied
  on one basis throughout.
- **Configurations run: 11** = 8 registered (C1-C4, K1-K4) + 1 rebuild (A1 / A2) + 2 post-hoc (PH1, PH2, labelled).
  Plus one self-test of the holdout code path on DEV rows (in-sample, not a result, not kept in the run folder).

## 1. Failures first

1. **C1 (P0-TRADE) is negative at every cost level on DEV-score, so T1's DEV leg (> 0) is NOT met.** Shorting the
   shortable names in the top 50 of RDN950 at the 09:51 open: **−0.182R a session-mean after LR8-strict**
   (6,358 trades, 175 sessions, w/o best day −0.193, w/o top 2 −0.202, day t −4.91, carry t −5.17). Before any
   cost it is already −0.051R (t −1.38). At the quote −0.306R; shadow fills B −0.439R.
2. **The excess over a matched random short is negative too, so T4's DEV leg (> 0) is NOT met.** C1 minus its
   matched random short: **−0.055R after LR8-strict** (t −1.88, carry t −1.95; w/o best day −0.065). The flagged
   names are a slightly WORSE short than same-volatility names picked at random. Under PREREG section 8 the best
   C1 verdict left after the holdout is therefore FAIL (T4 needs > 0 on DEV-score), whatever the holdout shows.
   The holdout is still scored once, as registered.
3. **All four trade forms fail, none close.** C2 (10:31) −0.184R, C3 (side-free list) −0.192R, C4 (top 10)
   −0.156R after LR8-strict; every excess is negative (C2's at t −3.37).
4. **On decision-time up-state mornings the short is worse, not better:** C1 −0.203R after LR8-strict (52
   sessions, t −3.53), excess −0.060R (t −1.13). The owner's target case (down-movers on up days) is not where
   this short works.
5. **Own rebuild of A1 is NEGATIVE: −1.37 points** of recall@50 (RDN950 28.07% vs RSF950 29.44%; t −2.74, carry
   t −2.45; w/o best day −1.52). The side-aware facts put FEWER of the 25 down-movers in the 50-name list than
   the side-free nine. On up-state mornings −1.77 points (52 sessions). A2 rebuild −1.17 points (t −2.47).
   Checked against analyst A's `analyst_a/dev_rows.csv` (read after this lane's numbers were final): A1 −1.371,
   A2 −1.166, A3 −1.769 there too. The independent rebuild agrees to 0.00 point (limit 0.3).
6. **The list is not a down list.** The top 50 of RDN950 holds 14.0% names that make the DOWN list and 15.1% that
   make the UP list. It finds "who moves" (6.3 times the base rate), not "which way".
7. **Power is thin against the registered floor.** The control-against-control placebo has a per-session sd of
   0.279R, so the smallest excess detectable is 0.053R on 175 sessions (0.087R on the 52 up-state sessions) and
   about 0.059R on the 141 holdout sessions: just above T4's +0.05R floor. A true +0.05R excess could be missed;
   the measured one is negative.
8. **Shortability caveats that cut against even these numbers** (section 6): the borrow flag is one undated
   December 2026 snapshot; the restriction flag is a bar proxy; at-the-quote costs use an 11:21 spread table at
   09:51 / 10:31 and understate the cost; 2-year history bars are survivor-biased.
9. Not built: a measured 09:51 quote sample (reserved for the costs skeptic). Shadow fills B is computed with the
   KH-05 costs skeptic's formula on top of the 11:21 quote line, so it is also understated at 09:51.

## 2. INFRA counts and MDE (printed before any event mean)

| check | value | limit | result |
|---|---|---|---|
| C1 shortable events, DEV-score | 6,358 (17 to 47 a session, median 37) | >= 2,000 | pass |
| top-50 names dropped, no entry / no exit | 1 + 3 of 8,750 (0.05%) | <= 10% | pass |
| events without a matched control | 0 of 6,358 (5.0 controls an event) | <= 20% | pass |

| cell | sessions | placebo sd (R, per-session mean) | placebo mean (t) | MDE all sessions | up-state sessions | MDE up-state |
|---|---|---|---|---|---|---|
| C1 | 175 | 0.279 | +0.001 (0.07) | 0.053R | 52 | 0.087R |
| C2 | 175 | 0.272 | −0.020 (−0.96) | 0.051R | 67 | 0.059R |
| C3 | 175 | 0.280 | −0.035 (−1.65) | 0.053R | 52 | 0.084R |
| C4 | 175 | 0.525 | −0.033 (−0.82) | 0.099R | 52 | 0.159R |

Placebo = each event's nearest control against the mean of its other controls, after LR8-strict; MDE = 2.49 x sd /
sqrt(sessions).

## 3. Trade forms C1-C4 (DEV-score, 2-year history bars; engine: KH-04 bar-return event study with costs)

"avg" = per trade; "day mean" = mean of per-session means (the registered statistic); "w/o best" and "w/o top 2"
= day mean without the best one / two sessions. Best-day share is not defined for any row here (every total is
negative). DEV bar 3.14: no row clears it on the positive side.

| row | cost | n | sessions | avg | day mean | w/o best | w/o top 2 | day t | carry t | stop rate |
|---|---|---|---|---|---|---|---|---|---|---|
| **C1** top 50 of RDN950, 09:51 | before costs | 6,358 | 175 | −0.045 | −0.051 | −0.062 | −0.071 | −1.38 | −1.43 | 58% |
| C1 | LR8 (0.067R) | 6,358 | 175 | −0.112 | −0.117 | −0.128 | −0.137 | −3.17 | −3.31 | |
| **C1** | **LR8-strict (0.132R)** | 6,358 | 175 | −0.177 | **−0.182** | −0.193 | −0.202 | −4.91 | −5.17 | |
| C1 | at the quote, 11:21 table (0.258R) | 6,358 | 175 | −0.303 | −0.306 | −0.317 | −0.326 | −8.26 | −8.56 | |
| C1 | shadow fills B (0.392R) | 6,358 | 175 | −0.437 | −0.439 | −0.450 | −0.459 | −11.70 | −12.11 | |
| C1 matched random short | LR8-strict | 6,358 | 175 | −0.125 | −0.127 | −0.136 | −0.144 | −3.71 | −3.45 | 47% |
| **C1 excess over random** | before costs | 6,358 | 175 | −0.043 | −0.046 | −0.056 | −0.062 | −1.59 | −1.63 | |
| **C1 excess over random** | **LR8-strict** | 6,358 | 175 | −0.052 | **−0.055** | −0.065 | −0.072 | −1.88 | −1.95 | |
| C1 beside, NOT traded: list names not shortable | LR8-strict | 2,388 | 175 | −0.109 | −0.139 | −0.151 | −0.161 | −2.85 | −2.77 | 58% |
| **C2** top 50 of RDN1030, 10:31 | before costs | 6,152 | 175 | −0.044 | −0.056 | −0.065 | −0.074 | −1.58 | −1.87 | 51% |
| C2 | LR8-strict (0.128R) | 6,152 | 175 | −0.172 | −0.184 | −0.193 | −0.202 | −5.09 | −6.00 | |
| C2 | at the quote (0.257R) | 6,152 | 175 | −0.300 | −0.310 | −0.320 | −0.329 | −8.65 | −9.87 | |
| C2 | shadow fills B (0.389R) | 6,152 | 175 | −0.432 | −0.442 | −0.452 | −0.461 | −12.07 | −13.52 | |
| C2 excess over random | LR8-strict | 6,152 | 175 | −0.067 | −0.071 | −0.077 | −0.081 | −3.37 | −3.24 | |
| **C3** top 50 of RSF950 (side-free), 09:51 | before costs | 6,625 | 175 | −0.059 | −0.062 | −0.071 | −0.078 | −1.77 | −1.77 | 59% |
| C3 | LR8-strict (0.130R) | 6,625 | 175 | −0.189 | −0.192 | −0.201 | −0.208 | −5.45 | −5.47 | |
| C3 | at the quote (0.252R) | 6,625 | 175 | −0.311 | −0.311 | −0.321 | −0.328 | −8.85 | −8.78 | |
| C3 excess over random | LR8-strict | 6,625 | 175 | −0.064 | −0.066 | −0.074 | −0.081 | −2.30 | −2.31 | |
| **C4** 10 best shortable of RDN950, 09:51 | before costs | 1,750 | 175 | −0.025 | −0.025 | −0.040 | −0.051 | −0.51 | −0.52 | 62% |
| C4 | LR8-strict (0.132R) | 1,750 | 175 | −0.156 | −0.156 | −0.171 | −0.183 | −3.14 | −3.18 | |
| C4 | at the quote (0.256R) | 1,750 | 175 | −0.281 | −0.281 | −0.296 | −0.307 | −5.67 | −5.71 | |
| C4 excess over random | LR8-strict | 1,750 | 175 | −0.047 | −0.047 | −0.062 | −0.072 | −0.95 | −1.00 | |

Cost in brackets = mean cost per trade in R. In bp on the list (K4): LR8 3.5, LR8-strict 7.8, at the quote 16.6
(mean; medians 2.2 / 5.7 / 17.1). Win share of C1: 34% before costs, 33% after LR8-strict.

What the side facts add to a short (C1 against C3): +0.010R after LR8-strict (−0.182 vs −0.192). Nothing.

**By decision-time state (splits of counted rows; LR8-strict; no switch proposed).**

| row | state | n | sessions | day mean | w/o best | w/o top 2 | day t | carry t | excess over random (t) | random short |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | S950 up | 1,876 | 52 | −0.203 | −0.227 | −0.247 | −3.53 | −4.07 | −0.060 (−1.13) | −0.143 |
| C1 | S950 flat | 2,576 | 69 | −0.196 | −0.225 | −0.243 | −3.21 | −4.53 | −0.085 (−1.61) | −0.111 |
| C1 | S950 down | 1,906 | 54 | −0.144 | −0.173 | −0.199 | −1.96 | −2.03 | −0.012 (−0.28) | −0.132 |
| C2 | S1030 up | 2,364 | 67 | −0.187 | −0.211 | −0.226 | −3.40 | −4.00 | −0.053 (−1.63) | −0.134 |
| C2 | S1030 flat | 2,074 | 59 | −0.198 | −0.226 | −0.254 | −3.14 | −3.39 | −0.115 (−2.99) | −0.083 |
| C2 | S1030 down | 1,714 | 49 | −0.162 | −0.194 | −0.216 | −2.21 | −2.23 | −0.043 (−1.09) | −0.119 |
| C3 | S950 up | 1,963 | 52 | −0.188 | −0.210 | −0.229 | −3.12 | −3.77 | −0.039 (−0.72) | −0.150 |
| C4 | S950 up | 520 | 52 | −0.154 | −0.176 | −0.198 | −2.14 | −2.67 | −0.031 (−0.35) | −0.123 |

A morning that is already down at 09:50 does not rescue the short either (−0.144R, t −1.96).

**By EX-POST day type — DESCRIPTION ONLY, known at 16:00, never a condition (LR8-strict).**

| row | ex-post type | n | sessions | day mean | w/o best | w/o top 2 | day t | carry t | excess over random (t) | random short |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | up | 1,914 | 54 | −0.404 | −0.431 | −0.451 | −7.57 | −7.85 | −0.046 (−1.05) | −0.357 |
| C1 | flat | 3,161 | 86 | −0.129 | −0.151 | −0.166 | −2.40 | −2.67 | −0.004 (−0.09) | −0.125 |
| C1 | down | 1,283 | 35 | +0.029 | −0.011 | −0.048 | +0.35 | +0.35 | −0.195 (−2.87) | +0.224 |
| C2 | up | 1,846 | 54 | −0.315 | −0.334 | −0.351 | −5.94 | −6.09 | −0.041 (−1.23) | −0.274 |
| C2 | flat | 3,065 | 86 | −0.259 | −0.271 | −0.283 | −6.46 | −7.81 | −0.091 (−3.15) | −0.167 |
| C2 | down | 1,241 | 35 | +0.203 | +0.166 | +0.128 | +1.92 | +2.18 | −0.068 (−1.15) | +0.271 |

Reading: the matched random short reproduces the known hole on ex-post up days (−0.36R at 09:51, −0.27R at 10:31
after LR8-strict; upshort_1222's 2-year screen gave −0.19R to −0.32R). The flagged names do not beat it on any day
type, and on ex-post down days they fall LESS than random names (−0.195R, t −2.87): names that already carry
their own bad news take part less in a market-wide slide.

**Drift check (registered, DEV once): the LONG side of C1's events.** Before costs +0.017R a session-mean (6,358
trades, 175 sessions, w/o best day +0.006, w/o top 2 −0.001, best-day share 90%, t 0.46); after LR8-strict
−0.114R (t −2.98). Short −0.051 and long +0.017 before costs have opposite signs, so this is not group drift; the
sum of the two (−0.034R an event, t −1.16) is the cost of two 1R stops in a noisy name (58% of shorts and 57% of
longs stop out).

## 4. Capture rows K1-K4 (DEV-score, 2-year history bars)

**K1, flagged in advance (down-movers a session out of 25).**

| anchor | list | in the top 50 | recall | random 50 | lift | w/o best / top 2 | in the top 100 | recall |
|---|---|---|---|---|---|---|---|---|
| 09:50 | RDN950 (side-aware) | 7.02 | 28.1% | 1.12 | 6.3x | 6.97 / 6.91 | 10.04 | 40.2% |
| 09:50 | RSF950 (side-free) | 7.36 | 29.4% | 1.12 | 6.6x | 7.31 / 7.25 | 10.00 | 40.0% |
| 09:50 | RDN − RSF | −0.34 (t −2.74, carry −2.45) | | | | −0.38 / −0.41 | +0.04 (t 0.31) | |
| 10:30 | RDN1030 | 7.55 | 30.2% | 1.13 | 6.7x | 7.49 / 7.43 | 10.42 | 41.7% |
| 10:30 | RSF1030 | 7.85 | 31.4% | 1.13 | 6.9x | 7.79 / 7.73 | 10.35 | 41.4% |
| 10:30 | RDN − RSF | −0.29 (t −2.47, carry −2.03) | | | | −0.32 / −0.35 | +0.07 (t 0.59) | |

175 sessions each; n = 1,228 / 1,288 / 1,322 / 1,373 flagged name-sessions in the top 50.

**K2, flagged and tradable (names a session; 175 sessions).**

| step | 09:50 (RDN950) | share of 25 | 10:30 (RDN1030) | share of 25 |
|---|---|---|---|---|
| the day's down list | 25.00 | 100% | 25.00 | 100% |
| 1. on the list (top 50) | 7.02 | 28.1% | 7.55 | 30.2% |
| 2. and a common stock | 5.41 | 21.6% | 5.67 | 22.7% |
| 3. and easy to borrow, not restricted at the entry | 4.85 | 19.4% | 4.98 | 19.9% |
| 4. and a valid trade | 4.85 | 19.4% | 4.98 | 19.9% |
| 5. and still >= 1R of fall after the entry open | **4.26** | **17.1%** | **4.33** | **17.3%** |
| lost on the list: restricted at the entry | 0.86 | 3.5% | 1.14 | 4.6% |
| lost on the list: class unknown (not in the snapshot) | 1.08 | 4.3% | 1.22 | 4.9% |
| lost on the list: leveraged / inverse fund | 0.21 | 0.8% | 0.27 | 1.1% |
| lost on the list: common, not easy to borrow | 0.04 | 0.2% | 0.03 | 0.1% |
| no list at all: down-movers that are shortable | 18.19 | 72.8% | 17.90 | 71.6% |
| no list at all: shortable with >= 1R of fall left | 16.97 | 67.9% | 16.44 | 65.8% |

So 17 of the 25 down-movers a session are shortable with room left; the list catches 4.3 of them (25%). Hindsight
size of the prize for a flagged shortable down-mover: median 4.1R from the 09:51 open to the low of its list move
(848 names, 170 sessions; 88% have >= 1R left, 8.5% have none); at 10:31 median 3.5R (871 names, 164 sessions).

**K3, precision.**

| anchor | group | in D25 | base rate | lift | w/o best / top 2 | day t | on the UP list U25 |
|---|---|---|---|---|---|---|---|
| 09:50 | top 50 of RDN950 | 14.0% (1,228) | 2.24% | 6.3x | 13.9 / 13.8 | 25.4 | 15.1% |
| 09:50 | its shortable events | 13.3% (848) | 2.36% (all shortable names) | 5.7x | 13.2 / 13.1 | 21.9 | 14.7% |
| 09:50 | its not-shortable names | 15.5% (380) | | | 15.0 / 14.8 | 14.4 | |
| 10:30 | top 50 of RDN1030 | 15.1% (1,322) | 2.27% | 6.7x | 15.0 / 14.9 | 27.3 | 16.2% |
| 10:30 | its shortable events | 14.3% (871) | 2.36% | 6.1x | 14.2 / 14.0 | 22.4 | 15.7% |
| 10:30 | its not-shortable names | 16.3% (450) | | | 16.1 / 15.9 | 16.5 | |

**K4, tradability of the list against all eligible names (per-session means; 09:50 / 10:30).**

| measure | top 50 (09:50) | all eligible | top 50 (10:30) | all eligible |
|---|---|---|---|---|
| LR8 cost, bp / R | 3.5 / 0.041 | 3.4 / 0.044 | 3.5 / 0.041 | 3.5 / 0.044 |
| LR8-strict cost, bp / R | 7.8 / 0.092 | 7.7 / 0.099 | 7.8 / 0.091 | 7.7 / 0.099 |
| at the quote (11:21 table), bp / R | 16.6 / 0.214 | 16.1 / 0.224 | 16.5 / 0.214 | 16.0 / 0.223 |
| restricted at the entry | **11.7%** | 2.5% | **13.7%** | 2.7% |
| easy to borrow (snapshot) | 83.8% | 80.1% | 82.9% | 80.1% |
| common stock | 80.5% | 70.1% | 79.0% | 70.1% |
| leveraged / inverse fund | 2.4% | 3.7% | 3.3% | 3.7% |
| shortable (common + borrow + not restricted) | 72.7% | 68.6% | 70.3% | 68.5% |
| median entry price | $86.6 | $79.8 | $87.5 | $78.8 |
| median ADV20 | $202M | $212M | $207M | $214M |

K4's cost-in-R columns are means over all list names with an entry; the trade tables' costs (0.13R strict) are
higher because a stopped trade pays the stop charge. The list is nearly 5 times as often restricted as the
average name (day t 14.8): the side facts pull in names already down 10%.

## 5. Post-hoc (labelled; counted; cannot be a finalist)

**PH1, hindsight split of C1's events (why the short loses although the list finds movers).**

| C1 events | cost | n | sessions | avg | day mean | w/o best | w/o top 2 | best-day share | day t | carry t | stop rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DID make the down list | before costs | 848 | 170 | +0.775 | +0.983 | +0.925 | +0.883 | 8.5% | 6.97 | 9.17 | 60% |
| DID make the down list | LR8-strict | 848 | 170 | +0.642 | +0.850 | +0.792 | +0.750 | 10.1% | 5.96 | 7.92 | 60% |
| did NOT make it | before costs | 5,510 | 175 | −0.171 | −0.180 | −0.189 | −0.196 | n/a | −5.54 | −5.18 | 58% |
| did NOT make it | LR8-strict | 5,510 | 175 | −0.303 | −0.312 | −0.321 | −0.328 | n/a | −9.41 | −8.89 | 58% |

This conditions on the outcome and is NOT tradable. Two readings: (a) even a name that goes on to make the day's
top-25 fall stops the 1R short out first 60% of the time, because its big 90-minute fall can start any time up to
15:30 while the trade lives 09:51-11:21; a hit is worth only +0.64R, against a 4.1R median prize. (b) With hits at
+0.64R and misses at −0.30R per trade, break-even needs about 32% of the shorted names to be true down-movers; the
list delivers 13.3%. The other 86.7% lean UP after the entry (−0.17R before costs), consistent with K3 (the list
holds as many up-movers as down-movers).

**PH2, diagnostic of the A1 rebuild (is the negative sign a bug).** RDN950 against RSF950 on DEV-score: AUC 0.7507
vs 0.7472, log-loss 0.09554 vs 0.09604; in-sample on DEV-fit recall@50 34.80% vs 35.12%. The side-aware ranker is
the better classifier over the whole universe and still the worse one at the top 50, in sample too. So the sign
is not an overfit or a coding slip: the side facts re-order the middle of the list, not the top. Fitted signs
(DEV-fit): `pd_drop` +1.02, `lo_d` +0.92, `vw_s` −0.81, `ssr_f` +0.61, `pd_ret` −0.46, `rs_sec` −0.41, `mo_s`
−0.28, while `or20` falls from 2.37 to 1.79.

## 6. Shortability and cost caveats

- **Borrow:** intraday shorts pay no overnight fee; locate availability is ONE undated December 2026 snapshot
  applied to sessions back to 2025-09. A name easy to borrow today may not have been then. 13.6% of the list's
  names are not in the snapshot at all and are treated as not shortable.
- **Restriction:** a price-rule proxy from bars (prior session's low or today's low before the entry <= 0.90 x the
  close before), not the exchange's list. 11.7% of the list is restricted at 09:51 and 3.5% of the day's
  down-movers are lost there. A name that trips the rule AFTER the entry is still held to the exit here; the
  by-minute rebuild is KH-16's question and is not answered.
- **Costs:** LR8-strict 0.13R, at the quote 0.26R, shadow fills B 0.39R a trade. The quote line uses a spread
  table sampled at 11:21 and understates 09:51 and 10:31. With 1R = 0.25 ATR, a 7.8 bp round trip is already
  0.13R.
- **Stops:** 58% of C1 shorts stop out (random short 47%); a gap through the stop fills at the bar open.
- **Survivorship:** 2-year history bars lack delisted names, which likely understates down-moves and their
  capture. The Live session tier exists only in the holdout.
- **Not Live.** MCF's Live shorts on up days: −0.471R (4,647 trades, 15 sessions, w/o best day −0.543, day t
  −3.51; DISPATCH part 2). This DEV bar study agrees in sign.

## 7. What can be salvaged (optimistic reading, honest numbers)

- The WHO part works as a mover screen at both times: 7.0-7.6 of the 25 down-movers in 50 names, 6-7 times
  random, steady without the best days (t above 25). The side-free nine do it as well or slightly better.
- The prize is real and mostly shortable: 17 of 25 down-movers a session are common, borrowable, unrestricted and
  still have >= 1R left at the entry; median 4.1R of fall after 09:51 for the flagged ones.
- What is missing is WHEN and WHICH WAY, not WHO. A blind 09:51 short with a 1R stop and a 90-minute clock is
  stopped out in 60% of the true fallers. A next pre-registration would need a trigger at the time the fall
  starts (mechanism: a name with its own bad news breaks down when buyers stop defending a level, not at a fixed
  clock time). That is KM-08 / lane-M territory; it is NOT tested here and nothing is proposed from this lane.
- Measured, not proposed (rule 26): shorts on the list do worst on up-state mornings and on ex-post up days.

## 8. Frozen artefacts and the holdout script

- `code/analyst_c_trade_capture.py` (sha256 `696f42bef6b5...`): `python code/analyst_c_trade_capture.py <split>
  --run <run folder> --out <dir>`; split = `dev` or `holdout`. The holdout pass needs `--confirm-holdout`, reads
  `universe06_holdout.parquet` and `build/daytype_holdout.csv`, applies `analyst_c/frozen_c.json` (or `--coefs`),
  prints INFRA counts and the MDE before any mean, adds the bar-tier split to every trade form and writes
  `configs_holdout.json` with T1-T4's holdout parts. The code path was executed once on DEV rows (`--selftest`).
- `analyst_c/frozen_c.json`: RDN950, RSF950, RDN1030, RSF1030 refitted on all 280 DEV sessions (logistic, L2,
  C = 1.0, no search) + the constants (top 50, top 10, 5 controls, matching cells, shadow-fills-B formula, bars
  3.14 / 2.54). sha256 of the ranker block `866949368c34...`. Written before any DEV score was printed; nothing
  was tuned. If the freeze stage writes its own `frozen/ranker_coefs.json`, the two fits should agree to solver
  tolerance; pass it with `--coefs` only in the same json layout.
- No threshold was chosen on DEV: every constant is PREREG's.
- `analyst_c/`: `C1_C4_trade_forms_dev.csv` (all 186 rows incl. every state and day-type split of C2-C4),
  `C1_long_side_dev.csv`, `K1_flagged_dev.csv`, `K2_funnel_dev.csv`, `K3_precision_dev.csv`,
  `K4_tradability_dev.csv`, `rebuild_A1_dev.csv`, `posthoc_dev.csv`, `per_session_dev.csv`,
  `mde_and_counts_dev.json`, `configs_dev.json`, `configs_total.json`, `ranker_coefs_devfit.json`,
  `run_log_dev.txt`.

## 9. DEV reading against PREREG section 8 (the verdict itself is the holdout's)

| condition | DEV leg | DEV-score value | met |
|---|---|---|---|
| T1 | avg R after LR8-strict > 0 | −0.182R (t −4.91) | no |
| T4 | excess over the matched random short > 0 | −0.055R (t −1.88) | no |

With both DEV legs failed, C1 cannot be PASS or PROMISING. M4 ("selection is not a trade") is not falsified on
DEV. Nothing from this lane goes to the backlog.
