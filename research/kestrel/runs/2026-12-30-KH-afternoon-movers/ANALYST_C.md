Educational only — not financial advice

# KH-05 Analyst C — trade form and capture at 12:00 (DEV only)

Written 2026-12-30 evening ET (market closed). DEV block only: rankers fitted on DEV-fit (100 sessions,
2025-04-07..08-29), every row scored on DEV-score (175 sessions, 2025-09-09..2026-05-21), 5-session inner purge.
Every number is a **bar study on 2-year history bars** (survivor-biased tier): not Live trades, not a 2-year
backtest. Every R carries the engine label **"KH-04 bar-return event study with costs", 12:01 entry** (1R = 0.25 x
ATR14, 1R stop on 1-minute bars, no target, time exit at the 15:54 close; the builder's `tl_*` / `ts_*` columns, no
new simulator). Only `universe12_dev.parquet` was opened: no holdout or un-suffixed file, no other analyst's file.
Alpaca requests: 0. Nothing committed.

**Configurations scored by me: 11** = 7 registered (C1, C2, K1-K5) + 2 rebuilds of gated cells (A1, B1; not new
configurations) + **2 POST-HOC** (cannot pass). List in section 9. **DEV bar: day t and carry t >= 2.79**
(sqrt(2 ln 49), all 48 registered configurations).

**In plain words.**
1. **Neither trade form makes money. Both lose after every cost line, long and short.** Fading the morning move
   (T-REV, the direction my B1 rebuild points to) loses **−0.119R a trade after LR8-strict and −0.223R at the
   quote** (long plus borrowable shorts, 7,635 trades, 175 sessions, day t −4.2 / −7.8). Following it (T-CONT)
   loses −0.103R / −0.209R (7,392 trades, day t −3.1 / −6.2).
2. **There is no direction to trade.** My B1 rebuild: the ranked 50 move **−0.007 ATR (−0.03R)** against their
   morning move net of matched names, day t −0.89, against a floor of 0.05 ATR and a bar of 2.79. Before costs the
   average trade is +0.007R (T-REV) and +0.026R (T-CONT); the round trip costs 0.06R (LR8), 0.13R (LR8-strict) or
   0.23R (at the quote).
3. **The who-moves list is real.** 50 names picked at 12:00 hold **30.7% of the afternoon's movers** (13.6 of
   44.9 a session): random 4.7%, clock-and-ATR 8.5%, the 09:50 facts 23.6%, "already moving" 28.6%.
4. **Most of that is this morning's movers.** 43.6% of the top 50 are already on the morning list. The list finds
   73% of the carried movers (8.5 of 11.6 a session) but only **15% of the fresh ones (5.1 of 33.3)**, and three
   quarters of the afternoon list is fresh names. The edge over the plain morning range is +2.0 points.
5. **A flagged mover has about 2.8R left after 12:01, but the side is a coin flip**: 49.8% of flagged movers move
   on their morning side (unflagged 51.8%).
6. **Lane finalist: none.** PREREG has no finalist selection in this lane. C1 becomes a candidate only if B1 clears
   its DEV bar; on my rebuild it does not, so the TRADE lane reads **FAIL ("no direction to trade")** and no
   holdout R should be computed. K1-K5 go to the holdout as measurements only.

## 1. Failures and problems first

- **C1 and C2 fail on every side and cost line.** No row has avg R above zero after LR8, LR8-strict or at the
  quote, with or without the borrow cut, with or without leveraged funds (section 4).
- **B1 (my rebuild) is noise: −0.0069 ATR, day t −0.89, carry t −0.92.** The DEV part of Y1 fails. The sign that
  names C1 is therefore arbitrary. I label T-REV as C1 because my mean is negative; **analyst B's number governs.**
  If B's mean is positive the C1 / C2 labels swap; both directions are printed in full, so nothing else changes.
- **The reconciliation PREREG asks for is not done.** I was told not to read the other analysts' files. My A1 is
  +7.01 points and my B1 is −0.0069 ATR on 8,742 events: the freeze step must check these against A (within 0.3
  point) and B (within 0.002 ATR, n within 1%) before freezing. My rebuild uses the builder's table with my own
  ranker fit, ranking, matcher and statistics, so it is a second calculation, not a rebuild from the raw packs.
- **Capture is mostly carry.** Recall on fresh names is 15% against 73% on carried names. Mechanism M1 ("information
  arrives during the morning") is at risk of being M2 ("volatility clusters") under another name. A5 is analyst
  A's cell; my figures here are levels only.
- **Before-cost R is slightly positive in BOTH directions** (+0.026R and +0.007R). That is the 1R stop cutting
  losers at 56-57% of trades on names that range wide, not an edge: the matched names show the same.
- **Costs in R are larger than the quoted median.** Median LR8-strict is 0.073R, the average charge is 0.126R,
  because 56-57% of trades stop out and a stop pays max($0.02, 4 bp) more.
- **The at-the-quote line is an extrapolation.** It uses KH-04's 11:21 half-spread sample of repeat names, applied
  to 12:01 and to the exit of every eligible name. The costs skeptic should test it.
- **11.7% of the top 50 carry the short-sale-restriction proxy** (`ssr12`) against 3.1% of all eligible names.
  Shorts in those names are excluded from every "short ok" row. `ssr12` is a price-rule proxy from bars.
- **Borrow flag and fund class are a December 2026 snapshot**; 17% of the top 50 have no class and count as not
  borrowable.
- **K4 conditions on the outcome.** "2.8R left" is the size of the prize for names already known to be movers,
  with the side known. It is not a trade result.
- **Survivorship:** the 2-year history tier holds names only while in the stored packs.
- **Rule-change context:** none applies. This is a bar study with one fixed cost model; no live rule or config
  change enters these numbers.

## 2. Counts and minimum detectable effect (printed before any event mean)

| count | value | INFRA limit | result |
|---|---|---|---|
| top-50 rows, DEV-score | 8,750 (50 x 175) | | |
| dropped: zero side / no entry bar / no CLOSE exit | 8 / 0 / 0 = 0.09% | <= 10% | pass |
| events without a matched control | 0 of 8,742 (5.0 controls each) | <= 20% | pass |
| **events** | **8,742 on 175 sessions** | >= 6,000 | pass |
| entry minute | 12:01 on 8,595; 12:02 119; 12:03-12:05 28 | none before 12:01 | pass |

- Placebo: each event's nearest matched name against the mean of its other four, on the event's side.
- Hedged move: sd of the per-session mean 0.056 ATR. **MDE = 2.49 x 0.056 / sqrt(175) = 0.0105 ATR = 0.042R**
  (80% power, one-sided 5%). Below 0.05 ATR: **not underpowered for a tradable lean.**
- Trade form before costs: sd 0.196R, **MDE 0.037R**.
- Median round-trip cost of the events: LR8 0.032R (2.4 bp), LR8-strict 0.073R (6.0 bp), at the quote 0.174R
  (17.1 bp). A lean large enough to pay the at-the-quote cost would have been seen four times over.

## 3. Rebuilds of the gated cells (not new configurations)

| cell | n | sessions | value | w/o best day | w/o top 2 | best-day share | day t | carry t | DEV condition |
|---|---|---|---|---|---|---|---|---|---|
| **A1** recall@50, 12:00 state − 09:50 state (points) | 175 | 175 | **+7.01** (30.65% vs 23.64%) | +6.75 | +6.51 | 4% | +11.47 | +11.89 | > 0 and t >= 2.79: **met** (floor +2.0 also met) |
| **B1** excess e, 12:01 open to CLOSE (ATR) | 8,742 | 175 | **−0.0069** | −0.0098 | −0.0118 | — | −0.89 | −0.92 | \|t\| >= 2.79: **not met** (floor 0.05 ATR not met) |
| own hedged move on the morning side (ATR) | 8,742 | 175 | −0.0073 | −0.0118 | −0.0135 | — | −0.87 | −0.93 | description |
| matched names, same side (ATR) | 8,742 | 175 | −0.0004 | −0.0014 | −0.0022 | — | −0.15 | −0.17 | description |
| own raw move, no SPY hedge (ATR) | 8,742 | 175 | −0.0006 | −0.0052 | −0.0093 | — | −0.07 | −0.08 | description |

Value = mean of per-session means. Best-day share is blank where the total is negative.

## 4. C1 and C2: the trade forms (8,742 events, 175 sessions)

Avg R = per trade. Day mean = mean of the per-session avg R. W/o best day and w/o top 2 drop the sessions with the
highest total R. "Short ok" = easy to borrow and not under the `ssr12` proxy. At the quote = LR8 + 2 x the 11:21
half-spread (extrapolated to 12:01 and to the exit). Multiple-testing bar 2.79; **no row meets its DEV condition
(avg R > 0)**.

| form, side | n | sessions | cost | avg R | day mean | w/o best day | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|
| **C1 T-REV** long | 4,338 | 175 | before | −0.003 | −0.000 | −0.019 | −0.033 | — | −0.01 | −0.01 |
| | | | LR8 | −0.063 | −0.061 | −0.080 | −0.094 | — | −1.37 | −1.46 |
| | | | LR8-strict | **−0.125** | −0.123 | −0.142 | −0.155 | — | −2.72 | −2.90 |
| | | | at the quote | **−0.224** | −0.222 | −0.242 | −0.255 | — | −4.95 | −5.39 |
| C1 T-REV short ok | 3,297 | 175 | before | +0.021 | +0.023 | +0.011 | +0.003 | 45% | +0.49 | +0.46 |
| | | | LR8 | −0.045 | −0.043 | −0.054 | −0.063 | — | −0.90 | −0.83 |
| | | | LR8-strict | **−0.111** | −0.109 | −0.120 | −0.129 | — | −2.27 | −2.11 |
| | | | at the quote | **−0.220** | −0.218 | −0.229 | −0.238 | — | −4.56 | −4.19 |
| C1 T-REV short, all names | 4,404 | 175 | LR8-strict | −0.120 | −0.111 | −0.129 | −0.138 | — | −2.65 | −2.21 |
| | | | at the quote | −0.215 | −0.207 | −0.225 | −0.234 | — | −4.97 | −4.11 |
| **C1 T-REV long + short ok** | 7,635 | 175 | before | +0.007 | +0.004 | −0.002 | −0.009 | over 100% | +0.15 | +0.15 |
| | | | LR8 | −0.055 | −0.059 | −0.065 | −0.072 | — | −2.04 | −2.10 |
| | | | LR8-strict | **−0.119** | −0.122 | −0.128 | −0.135 | — | −4.21 | −4.36 |
| | | | at the quote | **−0.223** | −0.225 | −0.232 | −0.240 | — | −7.76 | −8.08 |
| **C2 T-CONT** long | 4,404 | 175 | before | −0.004 | −0.002 | −0.014 | −0.023 | — | −0.04 | −0.04 |
| | | | LR8 | −0.069 | −0.067 | −0.079 | −0.088 | — | −1.52 | −1.44 |
| | | | LR8-strict | **−0.135** | −0.134 | −0.145 | −0.155 | — | −3.01 | −2.87 |
| | | | at the quote | **−0.231** | −0.230 | −0.241 | −0.251 | — | −5.17 | −4.95 |
| C2 T-CONT short ok | 2,988 | 174 | before | +0.068 | +0.051 | +0.051 | +0.035 | 26% | +1.03 | +1.11 |
| | | | LR8 | +0.006 | −0.011 | −0.012 | −0.028 | over 100% | −0.21 | −0.23 |
| | | | LR8-strict | **−0.056** | −0.073 | −0.074 | −0.091 | — | −1.43 | −1.54 |
| | | | at the quote | **−0.176** | −0.190 | −0.194 | −0.211 | — | −3.77 | −4.01 |
| C2 T-CONT short, all names | 4,338 | 175 | LR8-strict | −0.063 | −0.084 | −0.091 | −0.111 | — | −1.84 | −2.14 |
| | | | at the quote | −0.163 | −0.184 | −0.192 | −0.211 | — | −4.07 | −4.65 |
| **C2 T-CONT long + short ok** | 7,392 | 175 | before | +0.026 | +0.028 | +0.014 | +0.006 | 46% | +0.85 | +0.97 |
| | | | LR8 | −0.038 | −0.036 | −0.050 | −0.058 | — | −1.10 | −1.26 |
| | | | LR8-strict | **−0.103** | −0.101 | −0.115 | −0.122 | — | −3.06 | −3.50 |
| | | | at the quote | **−0.209** | −0.206 | −0.220 | −0.228 | — | −6.22 | −7.05 |

- Stop rate 54-58%; share of trades above zero after LR8-strict 34-37%.
- Per session (about 43 trades): T-REV **−5.2R after LR8-strict, −9.7R at the quote**; T-CONT −4.3R / −8.8R.
- The least bad cell, T-CONT short ok after LR8 (+0.006R a trade), is carried by one day (best-day share over
  100%; −0.012R without it; day mean −0.011R) and is −0.056R after LR8-strict. It is not a lead.
- Full rows (all four cost lines for every side): `analyst_c/C1_C2_trade_forms.csv`.

**Control comparison — POST-HOC 1 (cannot pass).** The same trades in each event's matched names, long + short ok:

| direction | cost | ranked 50 avg R | matched names avg R | difference | w/o best day | w/o top 2 | day t | carry t |
|---|---|---|---|---|---|---|---|---|
| T-REV | before | +0.007 | −0.019 | +0.026 | +0.022 | +0.019 | +1.23 | +1.32 |
| T-REV | LR8-strict | −0.119 | −0.144 | +0.025 | +0.021 | +0.018 | +1.15 | +1.24 |
| T-REV | at the quote | −0.223 | −0.247 | +0.024 | +0.020 | +0.017 | +1.12 | +1.19 |
| T-CONT | before | +0.026 | +0.016 | +0.010 | +0.004 | −0.002 | +0.60 | +0.63 |
| T-CONT | LR8-strict | −0.103 | −0.109 | +0.006 | −0.000 | −0.006 | +0.45 | +0.47 |
| T-CONT | at the quote | −0.209 | −0.214 | +0.005 | −0.001 | −0.007 | +0.43 | +0.45 |

The ranked names do as badly as names with an equal morning range. The list adds no R in either direction.

**POST-HOC 2 (cannot pass): without leveraged and inverse funds** (323 of 8,742 events removed). T-REV long + short
ok: −0.127R after LR8-strict (7,425 trades, w/o best day −0.135, w/o top 2 −0.142, day t −4.53), −0.232R at the
quote. T-CONT: −0.106R (7,211 trades, −0.113 / −0.120, day t −3.13), −0.213R at the quote. Funds change nothing.

## 5. K1 flagged in advance, K2 precision

Afternoon movers a session: 44.9 (a name on both sides counts once); eligible names a session: about 1,086.
Recall = share of the afternoon list inside the top K. Value = mean over 175 sessions; best-day share 1-2% in
every level row.

| list | recall@50 | movers in 50 | w/o best day | w/o top 2 | recall@100 | recall@200 | precision@50 (base 4.2%) |
|---|---|---|---|---|---|---|---|
| **R1200** (12:00 state) | **30.65%** | 13.6 | 30.45% | 30.28% | 42.56% | 56.07% | **27.2%** (6.5x) |
| BMOV ("already moving") | 28.65% | 12.7 | 28.41% | 28.20% | 38.49% | 50.39% | 25.4% (6.1x) |
| R950 (09:50 facts) | 23.64% | 10.5 | 23.47% | 23.32% | 34.38% | 47.64% | 21.0% (5.0x) |
| BCLK (clock-and-ATR) | 8.51% | 3.8 | 8.40% | 8.30% | 15.33% | 27.11% | 7.6% (1.8x) |
| random | 4.66% | 2.1 | | | 9.31% | 18.63% | 4.2% |

Paired differences, points of recall, 175 sessions each (DEV condition: > 0 with day t and carry t >= 2.79):

| R1200 minus | @50 | w/o best day | w/o top 2 | best-day share | day t | carry t | @100 (day t) | @200 (day t) | DEV condition |
|---|---|---|---|---|---|---|---|---|---|
| R950 | **+7.01** | +6.75 | +6.51 | 4% | +11.47 | +11.89 | +8.18 (+12.0) | +8.43 (+10.2) | met |
| BMOV | **+2.01** | +1.80 | +1.60 | 11% | +3.45 | +3.24 | +4.07 (+6.9) | +5.69 (+9.2) | met |
| BCLK | +22.14 | +21.93 | +21.74 | 2% | +23.09 | +13.68 | +27.23 (+24.2) | +28.97 (+24.2) | met |
| random | +26.00 | +25.80 | +25.63 | 1% | +29.34 | +18.51 | +33.25 (+31.2) | +37.45 (+34.6) | met |

- These are K1 measurements. The gated versions are A1-A3 (analyst A); no verdict comes from this table.
- **Fresh vs carried.** Of 44.9 movers a session, 33.3 are fresh and 11.6 carried. The top 50 holds 5.1 fresh
  (15%) and 8.5 carried (73%). 43.6% of the top 50 are on the morning list (4.3% of all eligible names).
- The edge over the plain morning range grows with list size: +2.0 points at 50, +4.1 at 100, +5.7 at 200.
- Precision@100 / @200: R1200 18.9% / 12.5%; BMOV 17.1% / 11.2%; R950 15.3% / 10.6%; BCLK 6.9% / 6.1%.

## 6. K3 side of flagged movers

Afternoon list side against the sign of the 09:50-12:00 move (a name on both lists takes its larger move; 512
flagged and 384 unflagged movers are on both sides).

| row | n | sessions | value | w/o best day | w/o top 2 | day t | carry t | DEV condition |
|---|---|---|---|---|---|---|---|---|
| flagged movers on their morning side | 2,374 | 175 | **49.8%** | | | | | |
| unflagged movers on their morning side | 5,439 | 175 | 51.8% | | | | | |
| flagged − 50% (points) | 175 | 175 | −0.82 | −1.11 | −1.38 | −0.58 | −0.73 | not met |
| flagged − unflagged (points) | 175 | 175 | −2.55 | −2.84 | −3.10 | −1.66 | −1.86 | not met |
| flagged, morning up | 1,210 | 173 | 51.9% | | | | | |
| flagged, morning down | 1,164 | 174 | 47.6% | | | | | |

The two side rows lean the same way (up in the afternoon, 52%): the block's upward drift, not a rule. Knowing a
name will be an afternoon mover does not tell its side.

## 7. K4 what is left to take (conditions on the outcome: size of the prize only)

Move from the 12:01 open to the best price of the name's list move, on the list side. Value = mean of per-session
medians.

| group | list moves | sessions | per-session median (R) | w/o best day | w/o top 2 | pooled median | quartiles (R) | list move (ATR) | best price at or before 12:01 open |
|---|---|---|---|---|---|---|---|---|---|
| **flagged movers** | 2,891 | 175 | **2.97R** | 2.95 | 2.93 | 0.70 ATR = 2.80R = 2.3% | 1.78 / 3.92 | 0.88 | 8.4% |
| unflagged movers | 5,857 | 175 | 3.08R | 3.06 | 3.05 | 0.74 ATR = 2.96R = 2.1% | 2.14 / 3.97 | 0.81 | 3.8% |
| flagged, up moves | 1,514 | 174 | 2.71R | 2.68 | 2.66 | 2.72R | 1.73 / 3.87 | 0.86 | 9.2% |
| flagged, down moves | 1,377 | 173 | 2.94R | 2.91 | 2.89 | 2.83R | 1.84 / 3.99 | 0.90 | 7.6% |
| flagged, fresh | 1,022 | 172 | 2.87R | 2.85 | 2.83 | 2.67R | 1.80 / 3.83 | 0.83 | 6.8% |
| flagged, carried | 1,869 | 174 | 3.01R | 2.99 | 2.97 | 2.86R | 1.76 / 4.01 | 0.90 | 9.3% |

- Cost next to it, flagged movers, median round trip: **LR8 0.036R, LR8-strict 0.080R, at the quote 0.199R**
  (mean at the quote 0.221R). The prize is 14 times the at-the-quote cost.
- 28% of flagged list moves start from a decision point at 14:00 or later; the best price falls at 14:15 on the
  median.
- Reading: a flagged mover leaves about 2.8R of travel after 12:01 and costs are small next to it. What is missing
  is the side (K3) and the path: with a 1R stop both directions lose (section 4). Day t is not a test here (the
  value is positive by construction).

## 8. K5 tradability of the top 50 against all eligible names

| fact (names with a 12:01 entry) | top 50 mean | all E12 mean | top 50 median | all median | difference of per-session means | day t |
|---|---|---|---|---|---|---|
| LR8 cost, round trip | 3.7 bp = 0.039R | 3.5 bp = 0.044R | 2.4 bp = 0.032R | 2.4 bp = 0.035R | +0.17 bp / −0.005R | +3.8 / −13.0 |
| LR8-strict cost | 8.1 bp = 0.088R | 7.8 bp = 0.100R | 6.0 bp = 0.073R | 6.0 bp = 0.081R | +0.30 bp / −0.013R | +3.2 / −14.0 |
| at-the-quote cost (11:21 table, extrapolated) | 16.7 bp = 0.201R | 15.9 bp = 0.221R | 17.1 bp = 0.174R | 16.9 bp = 0.192R | +0.83 bp / −0.022R | +11.9 / −8.6 |
| half-spread | 6.5 bp | 6.2 bp | 7.2 bp | 6.8 bp | +0.33 bp | +7.8 |
| short-sale-restriction proxy `ssr12` | **11.7%** | 3.1% | | | +8.7 points | +15.4 |
| easy to borrow | 79.2% | 80.2% | | | −1.2 points | −1.8 |
| leveraged / inverse fund | 3.7% | 3.8% | | | −0.1 point | −0.3 |
| fund class known | 82.7% | 83.9% | | | −1.4 points | −2.3 |
| on the morning list | 43.6% | 4.3% | | | +39.2 points | +55.8 |
| entry price | $138 | $133 | $78 | $77 | +$5.5 | +1.9 |
| ADV20, minute-built | $465M | $604M | $187M | $219M | −$136M | −7.7 |
| ATR14 / prior close | 4.46% | 4.02% | 3.73% | 3.15% | +0.48 points | +7.2 |

- The ranked names are a little less liquid and a little wider in bp, but cheaper in R because their ATR is larger.
- The list is not a leveraged-fund list (3.7%, same as the universe).
- One name in nine carries the short-restriction proxy, nearly four times the universe rate: any short form must
  drop them, as the "short ok" rows do.
- Without-best-day figures for every row: `analyst_c/K5_tradability.csv` (none changes by more than 3%).

## 9. Configurations scored (11) and what goes to the freeze

| # | row | kind | meets its DEV condition |
|---|---|---|---|
| 1 | A1 rebuild | rebuild (not new) | yes: +7.01 points, t +11.5 |
| 2 | B1 rebuild | rebuild (not new) | **no**: −0.0069 ATR, t −0.89 |
| 3 | **C1** T-REV (direction from my B1 sign) | registered | **no**: −0.119R LR8-strict, −0.223R at the quote |
| 4 | C2 T-CONT | registered | no: −0.103R / −0.209R |
| 5 | PH1 trade forms in matched names | **POST-HOC** | cannot pass |
| 6 | PH2 trade forms without leveraged funds | **POST-HOC** | cannot pass |
| 7 | K1 flagged in advance | registered | measurement: 30.7% at 50 names |
| 8 | K2 precision | registered | measurement: 27.2% vs 4.2% base |
| 9 | K3 side | registered | no: 49.8%, t −0.58 vs 50% |
| 10 | K4 what is left | registered | measurement: 2.8R median, hindsight |
| 11 | K5 tradability | registered | measurement |

- **Lane finalist: none.** TRADE reads FAIL ("no direction to trade") on DEV; per PREREG no holdout R is computed
  unless analyst B's B1 clears |t| >= 2.79, which my rebuild says it will not.
- **For the freeze:** (a) reconcile my A1 (+7.01 points; 30.65% vs 23.64%) and B1 (−0.0069 ATR, n 8,742, 175
  sessions) with analysts A and B; (b) take the C1 direction from analyst B's sign, not from the less-bad trade
  form; (c) K1-K5 are scored on the holdout as measurements.
- **What can be salvaged (optimistic reading, no claim):** the list itself. At 12:00, 50 names hold 13.6 of the
  afternoon's movers with about 2.8R of travel left each. It is a who-moves input for setups that bring their own
  direction and entry, not a trade. The open question for the WHO lane is whether it finds fresh names (15%
  here) or mostly repeats the morning list.

## 10. Files

- Code: `code/analyst_c_trade_capture.py` (sha256 `00b8ba0b7033`). Re-run:
  `/home/user/kh05-scratch/venv/bin/python code/analyst_c_trade_capture.py --data /home/user/kh05-scratch --out analyst_c`
- `analyst_c/`: `mde_and_counts.json`, `rebuild_A1_B1.csv`, `C1_C2_trade_forms.csv`, `posthoc_trade_forms.csv`,
  `K1_flagged.csv`, `K2_precision.csv`, `K3_side.csv`, `K4_left_to_take.csv`, `K5_tradability.csv`,
  `per_session.csv`, `ranker_coefs_devfit.json`, `configs.json`, `run_log.txt`.
