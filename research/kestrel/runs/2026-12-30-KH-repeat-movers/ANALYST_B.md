Educational only — not financial advice

# KH-04 ANALYST B — WHICH WAY does a repeat mover go? (DEVELOPMENT block only)

**In plain words.**
1. **No direction.** A name that was on the top-50 mover list in the last 5 sessions moves, from 09:51 over the next
   90 minutes, **+0.0004 ATR (+0.001R)** in the direction of its last big move, measured against equal-volatility
   names with no list history. Day t **0.14**. That is zero: 51,385 name-sessions on 280 sessions.
2. To the close it leans slightly the other way (reversal): **−0.0066 ATR (−0.026R), day t −1.52**, and a third of
   that is one day. Not a result.
3. **None of the 12 gated cells clears the DEV bar (|day t| >= 2.61).** The closest is "appeared on both sides
   lately" (B11): +0.016 ATR (+0.065R), day t 2.11, still short of the bar and smaller than a round trip
   (0.076R LR8-strict, 0.033R LR8).
4. Conditional on being one of today's 50 movers, a repeat name goes the same way as its prior move **50.2%** of
   the time (3,318 mover-events; coin flip). Of each day's 50 catalogue moves, 26.6% sit on repeat names: 13.3% on
   the prior side, 13.3% against it.
5. The study had the power to see a lean: the smallest effect it could detect is 0.0039 ATR = **0.016R**, a fifth
   of the LR8-strict cost. So this is a clean "no", not an underpowered "maybe".
6. Both trade forms lose after costs on both sides (−0.08R to −0.17R after LR8-strict). Before costs the LONG
   side is positive whether it is the continuation (+0.031R) or the reversal (+0.036R) trade, and the short side
   is negative both ways: a long-side drift of the period, not a direction signal.
7. What is kept, honestly: repeat movers DO move again (a repeat name is a mover on a given side 3.6% of the time
   vs 2.2% for its matched controls, both sides alike) — that is the WHO question (Analyst A). Direction adds
   nothing to it on DEV.

Source of every number: **bar study on 2-year history bars** (DEV, 280 sessions 2025-04-07..2026-05-21), builder
tables. Not Live trades, not a 2-year backtest. Costed rows: builder columns, engine label "KH-04 bar-return event
study with costs" (no simulator written here). Costs: **LR8** (`mcf.costs` formulas) and **LR8-strict** =
2 x (1 cent + 1 bp) + 1.4 bp. 1R = 0.25 x ATR14, so R = 4 x ATR units.
Files opened: `universe_dev.parquet`, `controls_dev.parquet`, `catalogue_dev.parquet` only (the script asserts the
split and the date range). No holdout file, no un-suffixed file, no other analyst's file. Nothing committed.
Rule changes inside the window: none apply (a bar study; no live rule is involved).
Code `code/analyst_b_way.py` (sha256 first 12: see section 9); tables `analyst_b/*.csv`; full print
`analyst_b/main_output.txt`; counts `analyst_b/configs.json`.

**Statistics (PREREG section 5).** One event = one name-session. Per-session mean of the event values, then the
mean over sessions. "w/o best day" / "w/o top 2" = the same mean without the 1 / 2 sessions that help the sign of
the average most. Best-day share = that best session's mean over the sum of all session means (signed by the
average); "n/a" where the total is so close to zero that one day exceeds it. Day t = `mcf.analytics.robust.day_t`
on the per-session means. The CSVs also carry the pooled per-event average beside (`ev_*` columns); it never
changes a reading below. Positive = continuation, negative = reversal.

## 0. Failures and limits first

- **P0-WAY (B1) is zero on DEV**: day t 0.14; the sign flips without the best day (−0.00004) and without the top 2
  (−0.0004). PREREG pass condition 1 needs DEV |t| >= 1.5 for P0-WAY, so **P0-WAY can no longer PASS**, whatever the
  holdout shows. It is still scored there, as registered.
- **No gated cell clears the DEV bar**, so there is no WAY finalist to add.
- **The sign of B1 is not stable inside DEV** (post-hoc, counted): first 100 sessions −0.0024 (t −0.52), last 175
  +0.0024 (t 0.78). The frozen direction is therefore a formality.
- **Lag cuts show no pattern**: lag 1 +0.0035, lag 2 +0.0053, lag 3 −0.0086, lag 4 −0.0040, lag 5 +0.0031 ATR, none
  beyond |t| 1.65. Neither "fresh continues" nor "fresh reverses".
- **The best-looking descriptive rows are small-sample or untradable**: CNT5 >= 3 (+0.035 ATR, t 2.09, 1,126 events
  on 252 sessions, below the 2,000-event floor); prior-down names that cannot be shorted (+0.017 ATR, t 2.49: a
  continuation short that is not available). They are 2 of 72 descriptive rows; expected by chance.
- **All four trade rows lose after costs**, with and without the best day, on LR8 and LR8-strict.
- **DB12 (CAT95) uses an approximated side**: the CAT95 side is not stored. I used the CAT75 side where the name is
  also a CAT75 member that day (86.6% of events) and the name's larger own move otherwise.
- **Borrow flag is a December 2026 snapshot**; 14% of rows are names outside the class file (not easy to borrow,
  class unknown). Packs carry no quotes: "cost" is the model, not a measured spread.
- 2-year history bars are survivor-biased (BUILD section 5: 19 early names missing from late packs).
- `hist_gap` names (gappy pack history) do not matter here: B1 without them +0.0002 ATR, t 0.07 (post-hoc, counted).

## 1. MDE line (computed before any event mean)

Control-vs-control placebo: each event's nearest matched control, signed with the event's side, against the mean
of its other controls.

| horizon | placebo events / sessions | sd of the per-session mean (ATR) | **MDE (ATR / R)** | placebo mean (day t) | median cost LR8-strict / LR8 (R) | median cost (bp) |
|---|---|---|---|---|---|---|
| 90 minutes | 51,385 / 280 | 0.0261 | **0.0039 / 0.016** | −0.0012 (−0.77) | 0.076 / 0.033 | 5.9 / 2.3 |
| CLOSE | 51,410 / 280 | 0.0356 | **0.0053 / 0.021** | −0.0031 (−1.44) | 0.076 / 0.033 | 5.9 / 2.3 |

MDE (80% power, one-sided 5%) is well below the cost, so the run is **powered for a tradable lean**. The placebo
at CLOSE sits at t −1.44 with nothing in it: a reminder of how far noise alone reaches (compare B2 at −1.52).

## 2. Gated cells B1-B12 (excess over matched controls, ATR units; DEV bar |day t| >= 2.61)

| cell | n / sessions | avg ATR (R) | w/o best day | w/o top 2 | best-day share | day t | clears DEV bar |
|---|---|---|---|---|---|---|---|
| **B1 = P0-WAY** all repeats, 90m | 51,385 / 280 | **+0.0004 (+0.001)** | −0.0000 | −0.0004 | n/a | **0.14** | no |
| B2 all repeats, CLOSE | 51,410 / 280 | −0.0066 (−0.026) | −0.0045 | −0.0028 | 33% | −1.52 | no |
| B3 lag 1, 90m | 12,225 / 280 | +0.0035 (+0.014) | +0.0022 | +0.0012 | 37% | 0.56 | no |
| B4 lag 1, CLOSE | 12,231 / 280 | −0.0139 (−0.056) | −0.0047 | +0.0005 | 66% | −1.01 | no |
| B5 lag 2-5, 90m | 39,160 / 280 | −0.0008 (−0.003) | −0.0003 | +0.0001 | 58% | −0.31 | no |
| B6 prior up, 90m | 24,896 / 280 | +0.0037 (+0.015) | +0.0031 | +0.0026 | 16% | 0.99 | no |
| B7 prior down, 90m | 26,489 / 280 | −0.0024 (−0.010) | −0.0016 | −0.0009 | 32% | −0.60 | no |
| B8 lag-1 up, 90m | 6,083 / 280 | +0.0006 (+0.002) | −0.0008 | −0.0020 | n/a | 0.07 | no |
| B9 lag-1 down, 90m | 6,142 / 280 | +0.0063 (+0.025) | +0.0044 | +0.0026 | 30% | 0.74 | no |
| B10 CNT5 >= 2, same side each time | 2,469 / 280 | −0.0076 (−0.031) | −0.0042 | −0.0027 | 45% | −0.81 | no |
| B11 CNT5 >= 2, both sides (MIXED) | 4,654 / 280 | +0.0163 (+0.065) | +0.0143 | +0.0130 | 12% | 2.11 | no (t short of 2.61) |
| B12 early move agrees with the prior side | 25,158 / 280 | +0.0042 (+0.017) | +0.0033 | +0.0027 | 22% | 1.21 | no |

All event counts equal BUILD's table. All cells meet their event floors. **Cells clearing the DEV bar: none.**
B6 and B7 read together: prior-up names drift up and prior-down names drift up too (both a touch better long than
their controls) — a long lean, not a direction; it is +0.003 ATR and inside noise.

## 3. Continuation share and the side of today's move (DB1, DB4, C1)

| row | n / sessions | level | difference | w/o best / w/o top 2 | day t |
|---|---|---|---|---|---|
| DB1 share with hedged move on the prior side, 90m, vs 50% | 51,385 / 280 | 49.99% | −0.01 pt | +0.06 / +0.11 pt | −0.02 |
| DB1 same, repeats − matched controls, 90m | 51,385 / 280 | controls 49.95% | +0.05 pt | −0.02 / −0.08 pt | 0.13 |
| DB1 share, CLOSE, vs 50% | 51,410 / 280 | 49.86% | −0.14 pt | −0.06 / −0.01 pt | −0.42 |
| DB1 same, repeats − matched controls, CLOSE | 51,410 / 280 | controls 50.10% | −0.24 pt | −0.16 / −0.11 pt | −0.77 |
| DB4 today's larger 90-minute move is on the prior side, vs 50% | 51,385 / 280 | 49.54% | −0.46 pt | −0.39 / −0.33 pt | −1.25 |
| DB4 same, repeats − matched controls | 51,385 / 280 | controls 49.99% | −0.45 pt | −0.37 / −0.32 pt | −1.24 |
| DB4 lag 1: larger move on the prior side, repeats − controls | 12,225 / 280 | 49.08% vs 50.17% | −1.09 pt | −0.91 / −0.74 pt | −1.39 |
| **DB4 movers today (in the 50): catalogue side = prior side, vs 50%** | 3,318 / 280 | **50.24% pooled** (51.2% as a mean of session shares) | +1.2 pt (session basis) | +1.1 / +0.9 pt | 1.08 |
| — lag 1 movers | 1,334 / 269 | 50.15% pooled | +1.9 pt | +1.7 / +1.5 pt | 1.00 |
| — lag 2-5 movers | 1,984 / 277 | 50.30% pooled | −0.2 pt | −0.1 / +0.1 pt | −0.15 |
| — prior up / prior down movers | 1,806 / 1,512 | 50.22% / 50.26% pooled | +2.3 / −0.1 pt | | 1.46 / −0.06 |
| — CNT5 >= 2 movers | 781 / 237 | 48.02% pooled | +0.2 pt | | 0.07 |

Capture C1 (per session, 280 sessions; the direction is fixed only at the freeze, so both are shown):

| row | value | w/o best / w/o top 2 | day t |
|---|---|---|---|
| share of the day's 50 catalogue moves on repeat names (list: 184 names a session on average) | 26.6% | 26.5% / 26.3% | 40.5 |
| ... on repeat names AND on the prior side (what T-CONT could catch) | 13.30% | 13.20% / 13.13% | 32.9 |
| ... on repeat names AND against the prior side (what T-REV could catch) | 13.29% | 13.14% / 13.01% | 29.6 |
| continuation share − reversal share | +0.01 pt | −0.09 / −0.17 pt | 0.01 |
| per repeat name: mover on the prior side / against it | 3.65% / 3.66% | | |
| matched controls (chance line): mover on the event's side / against it | 2.20% / 2.22% | | |

Repeats are movers 1.65x as often as their matched controls, split evenly by side. Knowing the prior side buys no
extra capture.

## 4. Levels without the control, 60 minutes, 09:55 entry (DB2, DB3, DB9)

| row | n / sessions | avg ATR | w/o best / w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|
| DB2 excess, 60 minutes | 51,395 / 280 | +0.0009 | +0.0005 / +0.0001 | 49% | 0.39 |
| DB3 event's own SPY-hedged move, 90m | 51,385 / 280 | +0.0008 | +0.0000 / −0.0004 | n/a | 0.28 |
| DB3 event's own raw move, 90m | 51,385 / 280 | −0.0017 | −0.0011 / −0.0005 | 36% | −0.55 |
| DB3 controls' hedged move on the event's side, 90m | 51,385 / 280 | +0.0004 | +0.0001 / −0.0001 | n/a | 0.40 |
| DB3 event's own SPY-hedged move, CLOSE | 51,410 / 280 | −0.0041 | −0.0024 / −0.0011 | 41% | −0.97 |
| DB3 event's own raw move, CLOSE | 51,410 / 280 | −0.0073 | −0.0056 / −0.0039 | 24% | −1.62 |
| DB3 controls' hedged move on the event's side, CLOSE | 51,410 / 280 | +0.0025 | +0.0017 / +0.0012 | 33% | 1.51 |
| DB9 excess, entry at the 09:55 open, 90m | 51,382 / 280 | −0.0003 | +0.0004 / +0.0009 | n/a | −0.12 |
| DB9 excess, entry at the 09:55 open, CLOSE | 51,406 / 280 | −0.0068 | −0.0047 / −0.0029 | 31% | −1.59 |

Raw and hedged signs disagree at 90 minutes (−0.0017 vs +0.0008): PREREG's own falsifier ("within noise of zero,
equals the matched control"). The 09:55 entry turns B1 negative: no stable sign.

## 5. Cuts (DB5-DB7, DB10, DB11, DB13-DB16; 90-minute excess, ATR units)

| row | n / sessions | avg ATR (R) | w/o best / w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|
| DB5 lag 1 | 12,225 / 280 | +0.0035 (+0.014) | +0.0022 / +0.0012 | 37% | 0.56 |
| DB5 lag 2 | 10,730 / 280 | +0.0053 (+0.021) | +0.0041 / +0.0032 | 22% | 1.08 |
| DB5 lag 3 | 9,979 / 280 | −0.0086 (−0.034) | −0.0074 / −0.0065 | 14% | −1.65 |
| DB5 lag 4 | 9,444 / 280 | −0.0040 (−0.016) | −0.0029 / −0.0021 | 27% | −0.84 |
| DB5 lag 5 | 9,007 / 280 | +0.0031 (+0.012) | +0.0009 / −0.0008 | 70% | 0.55 |
| DB6 CNT5 = 1 | 44,262 / 280 | −0.0008 (−0.003) | −0.0002 / +0.0002 | 72% | −0.30 |
| DB6 CNT5 = 2 | 5,997 / 280 | +0.0014 (+0.006) | +0.0002 / −0.0008 | 83% | 0.23 |
| DB6 CNT5 = 3+ | 1,126 / 252 | +0.0348 (+0.139) | +0.0313 / +0.0280 | 10% | 2.09 |
| DB7 FLIP (last two appearances on opposite sides) | 3,552 / 280 | +0.0121 (+0.048) | +0.0097 / +0.0084 | 20% | 1.50 |
| DB10 B1 without 2025-04-07..04-11 | 50,462 / 275 | +0.0005 (+0.002) | +0.0001 / −0.0003 | n/a | 0.21 |
| DB10 B2 (CLOSE) without those 5 sessions | 50,487 / 275 | −0.0033 (−0.013) | −0.0024 / −0.0018 | 25% | −0.95 |
| DB11 B1 without leveraged / inverse funds | 49,123 / 280 | +0.0007 (+0.003) | +0.0003 / −0.0001 | 57% | 0.28 |
| DB11 leveraged / inverse funds only | 2,262 / 276 | −0.0057 (−0.023) | −0.0034 / −0.0012 | 40% | −0.56 |
| DB11 beside: class STOCK only | 39,300 / 280 | −0.0006 (−0.003) | −0.0001 / +0.0003 | 78% | −0.25 |
| DB13 cost tier low (<= 10 bp LR8-strict) | 41,527 / 280 | +0.0003 (+0.001) | −0.0001 / −0.0006 | n/a | 0.12 |
| DB13 cost tier high (> 10 bp) | 9,858 / 280 | +0.0014 (+0.006) | +0.0004 / −0.0003 | 68% | 0.33 |
| DB14 prior up, all (= B6) | 24,896 / 280 | +0.0037 (+0.015) | +0.0031 / +0.0026 | 16% | 0.99 |
| DB14 prior up, easy to borrow and not restricted | 19,583 / 280 | +0.0048 (+0.019) | +0.0041 / +0.0035 | 14% | 1.20 |
| DB14 prior up, not shortable | 5,313 / 280 | +0.0020 (+0.008) | +0.0009 / +0.0000 | 55% | 0.35 |
| DB14 prior down, all (= B7) | 26,489 / 280 | −0.0024 (−0.010) | −0.0016 / −0.0009 | 32% | −0.60 |
| DB14 prior down, easy to borrow and not restricted | 21,463 / 280 | −0.0053 (−0.021) | −0.0045 / −0.0039 | 14% | −1.29 |
| DB14 prior down, not shortable | 5,026 / 280 | +0.0171 (+0.068) | +0.0156 / +0.0142 | 9% | 2.49 |
| DB14 beside: names under the short-sale restriction | 2,071 / 269 | +0.0069 (+0.028) | +0.0044 / +0.0020 | 37% | 0.58 |
| DB15 prior move rank 1-10 | 20,085 / 280 | +0.0049 (+0.020) | +0.0043 / +0.0038 | 14% | 1.58 |
| DB15 prior move rank 11-25 | 31,300 / 280 | −0.0028 (−0.011) | −0.0019 / −0.0015 | 32% | −0.96 |
| DB16 early move does not agree (complement of B12) | 26,227 / 280 | −0.0034 (−0.014) | −0.0024 / −0.0015 | 29% | −0.95 |
| DB16 beside: early move strictly opposite | 25,948 / 280 | −0.0033 (−0.013) | −0.0023 / −0.0014 | 30% | −0.91 |

The mild, consistent thread (B11 MIXED t 2.11, DB7 FLIP t 1.50, CNT5 3+ t 2.09, rank 1-10 t 1.58, B12 agrees
t 1.21 against DB16 −0.95): the bigger and more two-sided the recent history, the more the name leans to its LAST
side. These rows overlap heavily (the same busy names), none reaches the bar, and the largest (CNT5 3+, +0.14R
before costs on 1,126 events) is about 4 events a session. A lead to note, not a finding.

## 6. Ordinary-move control and CAT95 (DB8, DB12)

| row | n / sessions | avg ATR | w/o best / w/o top 2 | day t |
|---|---|---|---|---|
| DB8 ordinary names (no list history, their own larger side on the event's lag session), excess 90m, weighted by the events' lags | 1,145,135 name-lag rows / 280 | +0.0000 | −0.0002 / −0.0003 | 0.01 |
| DB8 repeats − ordinary names (per-session difference) | 280 sessions | +0.0004 | −0.0000 / −0.0004 | 0.15 |
| DB8 beside: ordinary names, yesterday's larger side | 232,912 / 280 | −0.0004 | +0.0000 / +0.0004 | −0.24 |
| DB8 beside: lag-1 repeats − ordinary names' lag-1 side | 280 sessions | +0.0039 | +0.0028 / +0.0018 | 0.66 |
| DB12 B1 on CAT95 (side approximated, section 0) | 51,095 / 280 | +0.0006 | +0.0002 / −0.0001 | 0.26 |

An ordinary prior move carries no direction either (0.0000). A catalogue-size prior move does not beat it.

## 7. Trade forms on B1 (engine "KH-04 bar-return event study with costs"; 1R = 0.25 ATR14, 1R stop, 90-minute exit)

Mean cost per trade: LR8 0.041-0.043R (median 2.2-2.4 bp), LR8-strict 0.093-0.096R (median 5.5-6.1 bp). 40-44% of
trades stop out. Session-mean basis; the pooled per-trade averages are within 0.004R of these (CSV).

| form, side | n / sessions | before costs R (day t) | after LR8 R (day t) | **after LR8-strict R (day t)** | strict w/o best / w/o top 2 | best-day share (before costs) |
|---|---|---|---|---|---|---|
| T-CONT long (prior up) | 24,896 / 280 | +0.035 (1.42) | −0.026 (−1.06) | **−0.092 (−3.68)** | −0.089 / −0.086 | 24% |
| T-CONT short (prior down), easy to borrow, not restricted | 21,463 / 280 | −0.041 (−1.72) | −0.101 (−4.20) | **−0.165 (−6.78)** | −0.162 / −0.159 | 8% |
| T-CONT short, all names (beside) | 26,489 / 280 | −0.025 (−1.15) | −0.085 (−3.82) | −0.149 (−6.60) | −0.145 / −0.143 | 12% |
| T-REV long (prior down) | 26,489 / 280 | +0.038 (1.70) | −0.021 (−0.93) | **−0.083 (−3.70)** | −0.080 / −0.078 | 13% |
| T-REV short (prior up), easy to borrow, not restricted | 19,583 / 280 | −0.022 (−0.84) | −0.083 (−3.15) | **−0.147 (−5.57)** | −0.143 / −0.140 | 16% |
| T-REV short, all names (beside) | 24,896 / 280 | −0.015 (−0.61) | −0.077 (−3.10) | −0.144 (−5.72) | −0.140 / −0.137 | 24% |

For the negative rows "w/o best day" removes the day that hurts most; they stay negative. Longs make about +0.035R
before costs whichever way the prior move pointed; shorts lose either way. Pass condition 5 (tradable after
LR8-strict on at least one side) fails on DEV for both forms.

## 8. Post-hoc (labelled, counted, cannot be finalists)

| row | n / sessions | avg ATR | day t |
|---|---|---|---|
| POST-HOC 1: B1 without `hist_gap` rows | 51,114 / 280 | +0.0002 | 0.07 |
| POST-HOC 2: B1, first 100 DEV sessions | 17,686 / 100 | −0.0024 | −0.52 |
| POST-HOC 2: B1, last 175 DEV sessions | 32,794 / 175 | +0.0024 | 0.78 |

## 9. Configurations scored, and recommendation

**Configurations scored by Analyst B: 33** = 12 gated (B1-B12) + 16 descriptive (DB1-DB16) + 2 trade forms +
1 capture (C1) + 2 post-hoc. 115 table rows printed in all (`analyst_b/configs.json`); the 2 MDE placebo rows are
the registered power line, not cells. Nothing was re-windowed or re-thresholded. Holdout looks: 0.
Code sha256 (first 12) of `code/analyst_b_way.py`: `36c1731d10d6`.

**Cells that clear the pre-registered DEV bar: none (0 of 12).**

**Recommendation for the freeze (WHICH WAY).**
- Freeze **B1 = P0-WAY only** (it is always scored). Direction by the registered rule = the sign of its DEV mean:
  **continuation (+)**, on +0.0004 ATR. Trade form at the holdout: **T-CONT**. If Analyst C's independent B1 comes
  out with the other sign (possible at this size; tolerance is 0.002 ATR), the freezer should take the sign of the
  reconciled number; it makes no practical difference.
- **No additional WAY finalist**: no cell passed the DEV bar, and PREREG allows an extra cell only from DEV-passing
  ones. B11 (MIXED, t 2.11) must NOT be promoted.
- **Expected verdict: FAIL — "a repeat mover moves again, in no particular direction."** P0-WAY already misses
  pass condition 1 (DEV |t| >= 1.5) and condition 5 (tradable) on DEV.
- **Salvage / next step (optimistic, honest):** (a) the WHO side is where the value is: repeats are movers 1.65x
  as often as matched names, evenly on both sides, so the natural use is a "who is in play" feature for
  two-sided setups (Analyst A's cells decide that). (b) One lead for a future, separately pre-registered look:
  names with a heavy, two-sided recent history (3+ appearances in 5 sessions, or both sides) leaned +0.07R to
  +0.14R before costs toward their LAST side (t about 2.1, about 4-17 events a session). It is below the bar and
  found among 72 descriptive rows, so it is a note for the knowledge file, not a proposal.
