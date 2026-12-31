Educational only — not financial advice

# KH-05 Afternoon movers from the 12:00 state — HOLDOUT result (scored once)

Run 2026-12-30 KH, lane H (Move Hunt). HOLDOUT 2026-06-01..2026-12-23, 141 sessions (88 on 2-year history bars,
53 on Live session bars), 158,076 name-sessions, 6,389 afternoon movers. One run of `code/freeze_holdout.py
--mode holdout` (sha256 `dc370756…`, unchanged since the freeze commit `fd401e24`, pushed before any holdout file
was opened) with the frozen weights (`frozen/ranker_coefs.json`, sha256 `650a6e6c…`); nothing was fitted, nothing
re-windowed, no second look. Every number is a **bar study**: not Live trades, not a 2-year backtest. Alpaca
requests: 0. RESEARCH ONLY: no setup, config, rule or account is changed. Provisional until the skeptic passes.

## Verdict

| lane | verdict | why |
|---|---|---|
| **WHO (headline)** | **PROMISING — "carried names only"** | W1-W5 hold; W6 (fresh names) misses its t bar by a hair |
| WHICH WAY | **FAIL** | no direction on DEV (t −0.89) and none on the holdout (t −0.42) |
| TRADE | **FAIL — "no direction to trade"** | by rule no holdout R was computed |
| INFRA | none | 141 sessions, median 1,118 eligible names, 7,040 events, 0.14% dropped, 0 unmatched, 0 entries before 12:01 |

**In plain words (failures first).**
1. **There is still no direction.** The 50 names the 12:00 ranker picks neither continue nor reverse their
   morning move into the close: −0.003 ATR (−0.01R) against matched names, t −0.42. Same on both bar tiers, with
   and without leveraged funds. Nothing to trade; no trade form was scored.
2. **Fresh names are the weak spot.** About 77% of the afternoon's 50 movers were NOT on the morning list. On
   those the 12:00 ranker finds 15.6% against 14.2% for the 09:50 ranker: +1.3 points, day t 2.02 and carry t
   1.95 against a bar of 2.04. That is a miss, a narrow one, and one session (2026-06-09) is 36% of it. On DEV
   the same cell was +0.5 (t 0.9). Read together: a small edge on fresh names at best.
3. **The headline holds.** A 50-name list made at 12:00 holds 27.6% of the afternoon's movers (12.3 of 45.3 a
   session); the 09:50 facts carried forward hold 20.9% (9.4). Difference +6.7 points, t 11.2 (DEV +7.0).
4. **It is more than "this morning's movers".** Against the plain morning range it is +3.8 points (t 6.6), better
   than on DEV (+2.0). Against "volatile liquid names" +20.0 points. Random is 4.5%.
5. **Where the gain sits:** names already on the morning list. The ranker finds 70% of the carried movers (09:50
   facts 43%; the plain morning range also 70%). So at noon the list mostly says "which of this morning's movers
   keep going, plus a few new ones", and it does not say which way.

## 1. Gated cells (HOLDOUT bar: day t and carry t >= 2.04)

Value = mean over sessions of the per-session paired difference in recall@50, in percentage points (B1: ATR).
"w/o best" = highest session dropped. Carry t = Newey-West, 5 session lags.

| cell | HOLDOUT | levels | w/o best day | w/o top 2 | best-day share | day t | carry t | sessions > 0 | floor | DEV (175 sessions) | met |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **A1** 12:00 ranker − 09:50 ranker | **+6.67** | 27.56% vs 20.89% | +6.36 | +6.19 | 5% | 11.23 | 9.78 | 83% | +2.0 | +7.01, t 11.47 / 11.89 | yes |
| A2 − morning range alone | +3.78 | 27.56% vs 23.78% | +3.66 | +3.55 | 4% | 6.64 | 7.59 | 66% | +1.0 | +2.01, t 3.45 / 3.23 | yes |
| A3 − clock-and-ATR | +19.99 | 27.56% vs 7.57% | +19.71 | +19.49 | 2% | 20.78 | 13.80 | 98% | +2.0 | +22.14, t 23.1 / 13.7 | yes |
| A4 % label | +1.13 | 52.95% vs 51.82% | +0.98 | +0.87 | 14% | 2.22 | 2.26 | 48% | > 0 | +1.30, t 3.02 / 2.70 | yes (condition is > 0) |
| A5 fresh movers only | +1.31 | 15.56% vs 14.25% | +0.84 | +0.76 | 36% | **2.02** | **1.95** | 50% | > 0, t >= 2.04 | +0.52, t 0.94 / 1.06 | **no** |
| **B1** direction, excess over controls (ATR) | **−0.0027** (−0.011R) | n 7,040 events | −0.0045 (sign-aware −0.0011) | −0.0061 (sign-aware +0.0003) | 61% (sign-aware) | −0.42 | −0.51 | 47% | \|e\| >= 0.05 | −0.0069, t −0.89 / −0.92 | **no** |

n: 158,076 name-sessions and 141 sessions for every A cell (A5: 4,962 fresh movers; all 141 sessions have >= 5).

## 2. Conditions, applied literally (PREREG section 8)

| condition | reading | result |
|---|---|---|
| W1 | HOLDOUT A1 +6.67 >= 2.0, t 11.23 / 9.78 >= 2.04; DEV +7.01, t 11.47 / 11.89 >= 2.79 | met |
| W2 | A1 +6.36 w/o best day, +6.19 w/o top 2; best-day share 5% | met |
| W3 | A1 on 2-year history bars +6.06 (88 sessions, t 7.98); on Live session bars +7.67 (53, t 8.13) | met |
| W4 | A2 +3.78 (t 6.64 / 7.59); A3 +19.99 (t 20.8 / 13.8); both > 0 on DEV | met |
| W5 | A4 +1.13 on HOLDOUT, +1.30 on DEV; A1 without leveraged / inverse funds +6.18 (t 10.97) | met |
| W6 | A5 +1.31 > 0 but day t 2.018 and carry t 1.949 < 2.039 | **not met** |
| **WHO** | W1, W2, W3 hold; W6 fails | **PROMISING — "carried names only"** |
| Y1 | DEV \|t\| 0.89 < 2.79; HOLDOUT sign = DEV sign (−) but \|t\| 0.42 < 2.04 | not met |
| Y2 | sign flips without the 2 most helpful days (+0.0003); best-day share 61% | not met |
| Y3 | both tiers negative (−0.0039 / −0.0007); own hedged move −0.0075 with \|t\| 0.98 < 1.5; own raw −0.0053 | not met |
| Y4 | \|e\| 0.0027 < 0.05 ATR | not met |
| **WAY** | DEV part of Y1 failed | **FAIL** |
| **TRADE** | DEV part of Y1 failed | **FAIL ("no direction to trade")**, no holdout R |

W6 is a near miss and stays a miss: the bar was fixed before the run. Things that argue against reading it as a
hidden pass: the DEV value is +0.52 with t 0.94; without 2026-06-09 the holdout value is +0.84; only 50% of
sessions are positive. Things for it: it is positive on both tiers (+1.09 / +1.67) and on Live session bars alone
day t is 2.21 (53 sessions; description, not a test).

## 3. By bar tier (description; DA11, DB9)

| cell | 2-year history bars (88 sessions) | Live session bars (53 sessions) |
|---|---|---|
| A1 | +6.06 (w/o best +5.56, w/o top 2 +5.39, best-day share 9%, t 7.98 / 7.11) | +7.67 (+7.25, +6.86, 7%, t 8.13 / 7.40) |
| A2 | +3.02 (t 4.40 / 5.74) | +5.04 (t 5.13 / 5.92) |
| A3 | +18.81 (t 15.8 / 11.0) | +21.94 (t 13.6 / 9.0) |
| A4 % label | +0.60 (t 0.92; best-day share 42%) | +2.00 (t 2.51 / 2.80) |
| A5 fresh | +1.09 (w/o best +0.34, best-day share 69%, t 1.17) | +1.67 (w/o best +1.50, 12%, t 2.21 / 2.16) |
| recall@50 levels R1200 / R950 / morning range | 26.2% / 20.1% / 23.1% | 29.9% / 22.2% / 24.8% |
| B1 (ATR) | −0.0039 (n 4,395, t −0.46) | −0.0007 (n 2,645, t −0.07) |

The Live session tier, the cleaner universe (no survivor bias), is no worse than the 2-year history tier on any
WHO cell.

## 4. Named splits and description (no gate; none can change a verdict)

Rows printed in the pass: 81, so a surprise needs |t| >= 3.2; none of the rows below is claimed as a result.

- **Fresh vs carried (DA6).** 77.4% of the afternoon 50 are fresh names (35.2 fresh + 10.1 carried a session;
  DEV 73.9%). Recall@50 on carried movers: R1200 70.2%, R950 42.6%, morning range 70.0%. On fresh movers: R1200
  15.6%, R950 14.2%, morning range 10.6% (R1200 − morning range +4.98 points, w/o best +4.85, t 8.9; DEV +3.54,
  t 5.9). Names on the morning list make the afternoon list 21.3% of the time against 3.3% for the rest. 39.5% of
  the ranker's top 50 are morning-list names.
- **Inside the whole day (DA7).** 34.0% of the afternoon 50 are also on the whole-day top 25 of that side (DEV
  37.3%). Median afternoon-list move 0.76 ATR (2.5%) against 1.08 ATR (3.7%) for the whole-day list. 64.9% of
  afternoon-list moves are decided 12:00-13:55. 18.2% of whole-day list moves are decided at or after 12:00.
- **FOMC sessions (DA8 / DB8; 5 sessions, too few for anything).** A1 +2.16 (14.4% vs 12.2%; one day 63%; w/o top
  2 −0.75) against +6.83 on the other 136. Recall is about half its usual level on those days. B1 +0.078 ATR on
  249 events with 62% from one day; others −0.0057 (t −0.91).
- **Leveraged / inverse funds (DA9 / DB7).** Without them A1 +6.18 (w/o best +5.92, t 10.97 / 9.99), A2 +3.43
  (t 6.07); B1 −0.0028 (t −0.42). They are 4.1% of the top 50 and 4.4% of the universe: not the driver.
- **April-2025 shock stretch.** Not in the holdout; DEV row DA10 (weights refitted without it): +6.54.
- **Earnings window (DA15; calendar-covered).** Movers inside a window (787; 22.5% of in-window names are
  movers): both rankers already find most of them (per-session recall 77.6% vs 73.1%, +4.46 points, t 2.52, only
  108 sessions; pooled 69.6% vs 66.2%). Outside: 21.3% vs 14.3%, +7.07 (w/o best +6.75, t 10.89 / 9.50). The
  gain is not an earnings effect.
- **Stored Live Move Hunt catalogue (DA16; 33 sessions, 172 stored rows decided at or after 12:00, 146 of them
  eligible names).** In the top 50 of R1200: 29.7% a session (pooled 26.7%); R950 22.3% (19.8%); morning range
  23.5% (20.9%). Difference +7.37 points (w/o best +6.43, w/o top 2 +5.56, best-day share 15%, day t 2.61, carry
  t 3.17; positive on 33% of sessions, zero on most). Same size as A1 on the rebuilt list.
- **Capture levels (K1 / K2).** recall@50 / @100 / @200: R1200 27.6% / 38.0% / 51.7%; R950 20.9% / 30.8% / 44.2%;
  morning range 23.8% / 32.9% / 46.3%; clock-and-ATR 7.6% / 14.3% / 25.8%; random 4.5% at 50. A1 at 25 / 100 /
  200: +5.45 / +7.14 / +7.47. Precision@50: 24.7% (base about 4.0%), R950 18.6%, morning range 21.2%.
- **Direction, description.** Continuation share 48.8% (−1.2 points from 50%, t −1.43; against controls −0.6,
  t −0.81). Morning-up events −0.014 ATR (t −1.36), morning-down +0.010 (t 0.98). Flagged movers moved on their
  morning side 47.1% of the time (unflagged 49.5%; t −1.85): a coin flip, leaning slightly against.
- **What is left to take (K4; hindsight, conditions on the outcome).** A flagged mover has a median 0.62 ATR =
  2.5R (2.0%) from the 12:01 open to the best price of its list move. Median round-trip cost of those names:
  0.036R LR8, 0.074R LR8-strict, 0.195R at the quote (KH-04's 11:21 half-spread sample extrapolated to 12:01 and
  to the exit; KH-04 measured that bar studies under-charge about 3 times on this universe).
- **Tradability of the top 50 (K5), top 50 vs all eligible.** Cost 3.7 bp LR8 / 7.9 bp LR8-strict / 16.8 bp at the
  quote (universe 3.7 / 7.8 / 15.5); in R 0.043 / 0.091 / 0.210. Short-sale-restriction proxy `ssr12` 8.9% against
  3.8%: any short form on this list must drop those names. Easy to borrow 85.0% vs 85.1% (December 2026
  snapshot). Median price $86 vs $82; median ADV20 $169M vs $213M.

## 5. Expectations against outcome

| written before the run (FROZEN section 7) | outcome |
|---|---|
| A1 holds near +5 to +7 | +6.67: as expected |
| A2 positive but thin, at risk at t 2.04 | +3.78, t 6.6: clearly better than expected |
| A5 about zero, W6 fails | +1.31, t 2.02: W6 fails, but closer than expected |
| B1 zero | −0.0027 ATR: zero |
| WHO PROMISING, WAY FAIL, TRADE FAIL | as expected ("carried names only"; W4 held) |

## 6. What this settles about 12:00 (for the lane-M dispatcher, KM-08 fence)

- At 12:00 a plain logistic ranker on 21 facts beats the 09:50 nine-fact score carried forward by 6.7 points of
  recall@50 on the afternoon list, and the morning range alone by 3.8 points. Noon facts alone do the work (DEV
  row DA4: 30.3% against 30.7% with all 21).
- The gain is mostly a re-ranking of morning-list names; on fresh names it is +1.3 points and did not clear its
  bar. Direction at 12:00 is settled as "none" for this list (DEV + holdout, hedged, against matched controls).
- KM-08 should not repeat: the 12:00 decision time with the afternoon-list target, the logistic form, the
  morning-range and clock-and-ATR baselines, or a continue / reverse test from 12:00 to the close on a ranked
  list. Left open for KM-08: 09:50 and 10:30, the next-60-minute target, learner comparison.

## 7. Named next step (required by a PROMISING verdict; a proposal only, nothing is changed)

1. **Forward re-score, own pre-registration:** A1, A2 and A5 with these frozen weights on Live session bars
   from 2026-12-28 (reserved sessions), about 40 sessions before any verdict. A5 is the cell to watch.
2. **Use as a measurement, not a setup:** the 12:00 list as a Move Hunt capture yardstick ("how many of the
   afternoon's movers were knowable at noon": 12 of 45 in 50 names, 23 of 45 in 200). It carries no side, so by
   itself it is not a setup and nothing here is a gate, tilt, cap or switch (rule 26).
3. **If fresh names are pursued:** a separate target (fresh movers only) with its own features and its own
   pre-registration; this run's ranker was not built for it.

## 8. Honest limits

- The holdout sessions were scored once each by KH-02, KH-03 and KH-04 for other targets: "unread for this
  target", not virgin.
- 88 of 141 holdout sessions are 2-year history bars (survivor-biased; the packs are a trailing-volatility
  screen). The 53 Live sessions agree.
- Stale ATR: on the % label the gain is small (+1.13, 48% of sessions positive) because `atr_pct` alone already
  finds half the %-movers (52% recall for both rankers). The ATR-unit result is the registered one; the % view
  says the practical gain in dollar-move terms is thinner.
- The registered 09:50 baseline was about 1 point weaker on DEV than KH-04's own frozen weights (DA3); A1 would
  still clear +2.0 by a wide margin.
- One session, 2026-06-09, is odd: 42 movers of which only 9 fresh, the 09:50 ranker found 4.8%, the morning
  range 78.6%. It is 5% of A1's sum and 36% of A5's. For the skeptics.
- C and the freeze recomputed from the builder's table, not from raw packs; the raw-pack checks are the
  builder's. Seam and leak are the leak skeptic's to confirm.
- Borrow flag and fund class are a December 2026 snapshot; `ssr12` is a price-rule proxy; the at-the-quote cost
  is an 11:21 sample extrapolated to 12:01.
- Rule-change context: none applies. This is a bar study of market data; no MCF rule, sizing or account change
  enters any number.

## 9. Configurations and files

- **Configurations scored, cumulative: 52** = 48 registered (44 on DEV by the analysts + the 4 holdout-only rows
  DA11, DA15, DA16, DB9) + 4 post-hoc DEV looks (A 2, C 2). The freeze and holdout passes added no new
  configuration. Holdout tests: 6 gated cells against the bar for 8 (B1 two-sided, C1 not run).
- Holdout looks: 1. Deviations: (a) the parquet schemas (column names) of the three holdout files were read
  before the freeze; (b) the readings of DA15 and DA16 were fixed in FROZEN.md, not in PREREG; (c) "t" was read
  as day t AND carry t at every bar (PREREG section 8); A5 misses on both.
- Files: `FROZEN.md`, `frozen/ranker_coefs.json`, `frozen/dev_scores.csv`, `frozen/dev_per_session.csv`,
  `frozen/dev_funnel.json`, `code/freeze_holdout.py`, `holdout/holdout_scores.csv` (81 rows),
  `holdout/holdout_per_session.csv`, `holdout/side_by_side.csv`, `holdout/verdict.json`.
