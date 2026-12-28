Educational only — not financial advice

# KH-02 SKEPTIC — statistics lens (separate pass; where numbers differ, these win)

Written 2026-12-28 ~04:00 ET (market closed; no Alpaca request made). Nothing committed.
Source of every number: **bar study** — DEV on **2-year history bars** (2026-05-14..09-30, 93 scored sessions),
HOLDOUT on **Live session bars** (2026-10-06..12-23, 53 scored sessions); headlines from the Alpaca news API.
Not Live trades. Costed numbers aggregate the builder's columns only (engine "KH-02 bar-return event study with
costs"); no simulator written. Costs: LR8 3.1 bp = 0.040R; LR8-strict 6.5 bp (DEV) / 6.6 bp (HOLDOUT) = 0.084R =
0.021 ATR; 1R = 0.25 x ATR14.

Code: `code/skeptic_stats.py` (stages `dev`, `who`, `holdout`; shares no code with the analysts' scripts).
Output: `skeptic_stats/dev_results.json`, `who_results.json`, `holdout_recheck.json`.
The holdout files were opened once, by stage `holdout`, to recompute the frozen P0 (and its section-10 conditions)
exactly as FROZEN.md states. No new holdout cut, re-match or shuffle was run there.

**In plain words.**
1. The "no lift" result holds. I rebuilt the control matching with my own code (all 1,842 control sets came out
   identical), recomputed every headline number and got the same figures.
2. The test was sharp enough: an extra carry as big as one plain LR8 round trip (0.010 ATR) would have been seen;
   the data rule it out. Both blocks together put the headline's extra carry between -0.005 and +0.005 ATR.
3. Making the controls stricter (size, liquidity, price, turnover, timing of the move) does not uncover an effect.
   Shuffling the news label 40 times gives the same spread as the real result.
4. Two "leads" in the analyst reports do not survive: the analyst-headline fade (it exists only when every session
   gets equal weight) and the single class cells. One survives as a lead only: headline names are a little more
   likely to be among the next 90 minutes' biggest movers, in no particular direction.
5. With about 310 numbers looked at in this run, a t needs to be about 3.4 to count. Nothing positive reaches it.

## 1. Claims checked

| # | claim (who) | verdict | detail |
|---|---|---|---|
| 1 | DEV P0: n 1,842, 93 sessions, 727 symbols; excess -0.0003 ATR (+0.44 bp), day t -0.08; avg per event +0.0003, w/o best day -0.0011, w/o top 2 -0.0023, best-day share 425% (A, B, C) | CONFIRMED | identical to 4 decimals; 53.8% of sessions positive; event carry +0.0048, control carry +0.0051 |
| 2 | Builder's control sets follow PREREG section 5 | CONFIRMED | my matcher on `pool_dev` reproduces 1,842 of 1,842 control sets; 6.4% unmatched |
| 3 | All 24 DEV grid cells below the bar 2.52; highest day t +1.41 (HARD, >= 0.20, 15 min), lowest -2.15 (ANALYST, >= 0.10, 15 min) (A) | CONFIRMED | all 24 recomputed, same values; 0 pass |
| 4 | DEV raw carry of events +1.6 bp before costs (t +1.01), -1.5 bp after LR8, -4.9 bp after LR8-strict (t -3.04; w/o best -5.4, w/o top 2 -5.9) (A, C) | CONFIRMED | +1.63 / -1.45 (t -0.90) / -4.88 (t -3.04) |
| 5 | DEV T1 after costs -0.079R (avg per trade -0.076, w/o best -0.086, w/o top 2 -0.090, day t -4.60); before costs +0.014R (t +0.82, best-day share 60%); controls -0.080R (t -6.18); events minus controls +0.001R (t +0.08); stop rate 13.2% (A, B, C) | CONFIRMED | same to 3 decimals |
| 6 | MDE at P0 0.0104 ATR = 3.2 bp = 0.041R (A, B); "4.2 bp" (C) | CORRECTED | realised sd of the day mean 0.0373 -> MDE 0.0096 ATR = **3.4 bp** = 0.039R (C's 4.2 bp -> 3.4 bp; A's 3.2 bp -> 3.4 bp). Placebo MDE 0.0105 ATR confirmed (my placebo: 1,678 pairs against A's 1,672, t +0.33). Conclusion unchanged: not underpowered |
| 7 | "Not underpowered" (A, B, C, holdout) | CONFIRMED and sharpened | see section 4: an excess equal to plain LR8 cost is excluded, not only LR8-strict |
| 8 | ANALYST moves fade at 15 / 30 minutes, day t -2.15 / -2.08 (A, "post-hoc lead") | REFUTED as a lead | with events pooled and errors clustered by session the t is **-1.06 / -1.07** (by symbol -1.12 / -1.01; two-way -1.03 / -1.04). The effect comes from giving thin sessions the same weight as full ones. Bar for one of ~310 looks is 3.4 |
| 9 | HARD >= 0.20, 15 min is the best cell, day t +1.41 (A) | CORRECTED | pooled, session-clustered t **+0.49**; avg w/o top 2 days -0.0008; best-day share 71%. Noise |
| 10 | LEGAL class +0.044 (t +1.56, 45 events) (A); HARD / short / 11:00 +0.153R (C); EARN-word headlines 8.8% vs 3.8% (t 2.58) (B) | REFUTED as leads | none is near 3.4; holdout class signs flipped in 6 of 8 classes |
| 11 | Events and controls are equal on size, time, volatility, liquidity (A: "same tercile", |X| 0.183 vs 0.180) | CORRECTED | time is identical by construction; but events are **27% lower-priced** (log gap -0.32, standardised -0.31, day t -10.5), have 7% more turnover (day t +5.6), slightly lower ATR% (0.0362 vs 0.0375, t -4.5) and 5% more dollar volume (t +2.7). None of it matters for the result (section 3) |
| 12 | Cost is not higher on news names (C) | CONFIRMED | LR8-strict 6.52 vs 6.56 bp; 1-minute range proxy 9.5 vs 9.3 bp on my mean-of-controls basis (day t +1.6) |
| 13 | Stale stamps: median 94% of the move is made before the stamp (A, C) | CONFIRMED | 93.9% for events, 93.7% for their controls (the controls are measured on the same clock) |
| 14 | 73% of events in the 14:00 batch (all reports) | CORRECTED for P0 | 73% is for all events; **59.5%** of the 1,842 P0 events (A's own text says 60%). 14:00 batch excess +0.0015 (t +0.26, n 1,096); other batches -0.0018 (t -0.24, n 746) |
| 15 | No symbol concentration (A) | CONFIRMED | top symbol +1.54 of 140.8 absolute. Without best symbol -0.0011 (t -0.28); without top 5 -0.0026 (t -0.66); without the worst 5 +0.0022 (t +0.60) |
| 16 | T1 before costs leans on 5 symbols (C) | CONFIRMED | without COIN, OMC, PNFP, CRL, CFG: +0.006R per trade (day mean +0.0064, t +0.41, w/o top 2 days -0.002) |
| 17 | Every month negative after costs (C) | CONFIRMED | -0.162, -0.028, -0.086, -0.095, -0.051 R (May..September) |
| 18 | D13 -0.0006 (t -0.19, n 2,997); D14 -0.0011 (t -0.24, n 1,479); D16 +0.0005 (t +0.11, n 1,939); "no item up to the decision" controls -0.0001 (t -0.03) (A) | CONFIRMED | same values |
| 19 | Same-time movers: headline names 4.66% vs 3.50% for matched controls, t 2.98 (B, exploratory) | CORRECTED, survives as a lead only | mine: 4.69% vs 3.57%, +0.0123 (n 4,610, 93 sessions, avg +0.0111, w/o best +0.0101, w/o top 2 +0.0092, best-day share 10%, day t **2.86**). Section 6 |
| 20 | HOLDOUT P0: n 1,032, 53 sessions, 584 symbols; excess +0.0017 ATR (+0.58 bp), day t +0.36; avg per event -0.0011, w/o best -0.0030, w/o top 2 -0.0044; raw carry +0.9 bp, -2.2 bp after LR8 (t -0.92), -5.7 bp after LR8-strict (t -2.37); T1 -0.085R (t -3.51; avg -0.095, w/o best -0.104, w/o top 2 -0.112), before costs +0.006R, controls -0.089R, difference +0.004R (t +0.21); D16 +0.0079 (t +1.76) | CONFIRMED | every figure identical from my own code |
| 21 | Verdict FAIL; conditions 1-3 fail on their own (holdout) | CONFIRMED | |
| 22 | Condition 4 "same sign": DEV -0.0003 vs HOLDOUT +0.0017 = different sign (A's reading in FROZEN.md) | CONFIRMED as written, but statistically empty | both are zero within error: difference +0.0021, Welch t +0.34. The verdict must not lean on it and does not |
| 23 | Configurations: 44 + 10 (A), 100 (B), 157 (C); "news family 147 + 54 = 201" (A) | CORRECTED | section 5: the run looked at about 311 numbers by the analysts' own counts (about 480 rows on disk), plus 61 here. Family count after the run is about 147 + 373 = **520**, not 201 |

## 2. Clustering (DEV P0, 60 min, ATR units)

| method | estimate | standard error | t |
|---|---|---|---|
| mean of session means (PREREG) | -0.0003 | 0.0039 | -0.08 |
| events pooled, no clustering | +0.0003 | 0.0040 | +0.08 |
| events pooled, clustered by session | +0.0003 | 0.0040 | +0.08 |
| events pooled, clustered by symbol (727) | +0.0003 | 0.0039 | +0.08 |
| two-way (session and symbol) | +0.0003 | 0.0040 | +0.08 |
| session bootstrap (20,000 draws), 90% interval | -0.0068 .. +0.0059 | | |

- The four standard errors agree: at P0 there is no day or symbol clustering to correct for. Lag-1 autocorrelation
  of the session means is +0.03.
- Heavy tails do not hide anything: winsorised at 1% / 99% -0.0005 (t -0.12); share of own controls beaten minus
  one half +0.001 (t +0.12); per-session median -0.0011 (t -1.12); 50 of 93 sessions positive.
- Size of what follows (not direction): |60-minute move| of events 0.1218 vs controls 0.1191 ATR, difference
  +0.0019 (n 1,842, 93 sessions, avg +0.0027, w/o best +0.0018, w/o top 2 +0.0011, best-day share 33%, t +0.66).
- HOLDOUT P0, same check on the frozen configuration: pooled -0.0011, t by session -0.19, by symbol -0.19,
  two-way -0.20; mean of session means +0.0017, t +0.36.
- In the grid the two weightings differ where sessions are thin (claims 8, 9). ANALYST >= 0.10 to the close is the
  reverse case: day t -1.58, pooled session-clustered t -2.21 (n 456, 89 sessions, w/o top 2 -0.040). Still far
  below 3.4 and not a pre-registered direction.

## 3. Matching quality and stricter re-matching (DEV, 60 min, excess in ATR; my matcher on `pool_dev`)

Balance, event minus mean of own controls: |X| +0.003 (0.183 vs 0.180); ATR% -0.0013; log dollar volume +0.047;
log price **-0.32**; log turnover +0.066; share of the move in the last 10 minutes -0.007 (t -0.12); move since the
prior close in the direction of X -0.0014; beta -0.02.

| control rule | n | sessions | excess | avg per event | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| PREREG (reproduced) | 1,842 | 93 | -0.0003 | +0.0003 | -0.0011 | -0.0023 | 425% | -0.08 |
| S-A: size ratio 0.9-1.11 (was 0.8-1.25) | 1,644 | 93 | +0.0001 | +0.0010 | -0.0006 | -0.0018 | 159% | +0.03 |
| S-B: S-A + dollar volume within 2x, ATR% within 1.25x | 1,257 | 93 | -0.0032 | +0.0003 | -0.0015 | -0.0030 | 528% | -0.55 |
| S-C: S-B + turnover within 2x, day move so far within 2 points | 809 | 92 | +0.0096 | +0.0120 | +0.0088 | +0.0071 | 28% | +1.18 |
| S-D: S-B + share of the move in the last 10 minutes within 0.25 | 736 | 93 | -0.0056 | +0.0023 | -0.0001 | -0.0020 | 106% | -0.74 |
| S-E: S-B + share price within 1.5x | 514 | 93 | +0.0043 | +0.0051 | +0.0027 | +0.0003 | 48% | +0.39 |
| L-A: looser, size ratio 0.5-2.0 | 1,952 | 93 | -0.0037 | -0.0025 | -0.0037 | -0.0047 | n/a | -0.87 |
| volume-matched D14 (builder) | 1,479 | 93 | -0.0011 | -0.0033 | -0.0047 | -0.0057 | n/a | -0.24 |

- Regression instead of matching, all 1,968 P0-size events against all 162,490 eligible no-news rows with
  |X| >= 0.10 in the same window and direction (window x direction fixed effects, clustered by session): news
  coefficient +0.0017 alone (t +0.36); +0.0011 (t +0.24) with |X|, dollar volume, ATR%, turnover, fresh share, day
  move and price added. This also covers the 126 events that found no matched control.
- Matched excess adjusted for the remaining covariate gaps (including price): +0.0013, t +0.30.
- Read: seven control definitions give -0.006 to +0.010, all inside one to two standard errors and with no order
  (stricter is not steadily higher). S-C is the largest and is 1 of 7; its t of 1.18 is nothing after counting.
  A bad control is not hiding an effect.

## 4. What the interval rules out

| block | sessions | excess, ATR | 90% interval, ATR | in bp | upper limit in R | MDE (80% power) |
|---|---|---|---|---|---|---|
| DEV | 93 | -0.0003 | -0.0068 .. +0.0061 | -1.9 .. +2.7 | +0.024R | 0.0096 ATR = 3.4 bp |
| HOLDOUT | 53 | +0.0017 | -0.0063 .. +0.0098 | | +0.039R | 0.0120 ATR |
| both (146 session means; a summary of the frozen P0, not a new test) | 146 | +0.0004 | -0.0046 .. +0.0054 | | +0.022R | 0.0075 ATR |

- Excluded at one-sided 95%: an extra carry above 0.006 ATR (DEV) or 0.0054 ATR (both blocks), about 2 bp or
  0.02R. One LR8-strict round trip (0.021 ATR) is 5.5 standard errors away on DEV and 6.9 on both blocks; one
  plain LR8 round trip (0.010 ATR) is 2.7 and 3.2 standard errors away.
- NOT excluded: an extra carry of 1-2 bp. If the headline effect is that small, this study cannot see it, and it
  would be a fraction of any cost basis.
- Sub-cells are much weaker (DEV, 60 min, 90% interval): HARD >= 0.10 -0.008 .. +0.016 (n 618); ANALYST >= 0.10
  -0.025 .. +0.010 (n 456); ALL >= 0.20 -0.011 .. +0.026 (n 498); HARD >= 0.20 -0.024 .. +0.039 (n 171). For
  hard news with a big move a cost-sized effect is NOT ruled out; the data simply cannot say (171 events).
- The event's own raw carry (the tradable number): DEV +1.6 bp, 95% interval -1.6 .. +4.8 bp. That is below
  LR8-strict (6.5 bp) with room to spare, but it does include plain LR8 (3.1 bp): after plain LR8 the result is
  -1.4 bp (t -0.90) on DEV and -2.2 bp (t -0.92) on the holdout, negative but not significantly so. "Loses after
  costs" is firm on LR8-strict and on T1 (t -4.6 / -3.5), soft on plain LR8. It does not change the verdict:
  the controls carry the same +1.6 bp, so the carry is not about the headline, and before any cost the excess is zero.

## 5. Multiple testing

| who | counted by the author | rows actually written |
|---|---|---|
| analyst A | 54 | 55 |
| analyst B | 100 | about 212 table rows |
| analyst C | 157 | 213 (the gross and control twins of costed rows were taken out of the count) |
| holdout | 1 test (+ ungated descriptive rows) | |
| this skeptic | 61 (53 DEV + 8 on B's lead) | |

- Bar sqrt(2 ln N): N = 311 (analysts' own counts) -> **3.39**; N = 373 with mine -> 3.44; N = 480 (rows) -> 3.51.
  The pre-registered bars (2.52 for the 24 gated cells, 1.50 for the single holdout test) stay valid for those
  tests; 3.4 is the bar for anything picked out of the exploratory rows.
- Above 3.4 in absolute value: only the losses after costs (T1 events t -4.60, controls -6.18, raw carry after
  LR8-strict -3.04 is just under) and B's lift measured against names NOT matched on the move (t 3.6-3.9), which
  B already attributes to the move.
- Highest positive t on a news-versus-equal-move comparison: 2.98 (B) / 2.86 (mine), section 6. Below the bar.
- The analysts overlap heavily (P0 was computed four times), so 311 overstates independent looks; the bar would
  still be about 3.0 at 100.

## 6. The one lead that is left: "who", not "which way" (DEV, exploratory, B's label)

Label: the name is among the 25 biggest up-moves or 25 biggest down-moves of the next 90 minutes, among all
catalogue-universe names at the same decision minute (base about 3.6%). Events of any size, non-earnings.

| comparison | n | sessions | events | controls | difference | avg per event | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|---|---|
| PREREG matched controls (my matcher) | 4,610 | 93 | 4.69% | 3.57% | +0.0123 | +0.0111 | +0.0101 | +0.0092 | 10% | 2.86 |
| controls from the catalogue universe only | 4,570 | 93 | 4.66% | 3.53% | +0.0126 | +0.0113 | +0.0105 | +0.0096 | 9% | 2.92 |
| + dollar volume and turnover within 2x, ATR% within 1.25x | 3,373 | 93 | 4.27% | 3.59% | +0.0088 | +0.0068 | +0.0054 | +0.0044 | 21% | 1.63 |
| \|X\| >= 0.10 only | 1,763 | 93 | 6.01% | 4.53% | +0.0145 | +0.0149 | +0.0128 | +0.0111 | 14% | 1.76 |
| \|X\| < 0.10 only | 2,847 | 93 | 3.86% | 2.98% | +0.0102 | +0.0088 | +0.0074 | +0.0064 | 17% | 1.97 |

- Clustered by session 2.84, by symbol 3.08, two-way 2.74.
- Regression with window fixed effects (466,374 rows): news +0.0106 alone (t 3.38); +0.0085 (t 2.82) after |X|,
  dollar volume, ATR%, turnover and price. Turnover is by far the strongest predictor of the label (t 26), and
  headline names have more of it.
- Shuffled label, 400 seeds, flag permuted within session x window, controls re-matched each time: null mean
  -0.0007, sd 0.0033, largest +0.0107; the real +0.0123 is above all 400 (p <= 0.0025; 4.0 null sd). On the
  t statistic the null has sd 1.02 and a largest value of 3.23, so at least one shuffle beats 2.86.
- Reading: real-looking but small (1.2-1.3x from a 3.6% base, about 1 extra mover per 90 headline names), partly
  a turnover effect, no direction, DEV only, below the 3.4 bar on t, and 1 of about 311 numbers looked at. It was
  not frozen, so it was NOT scored on the holdout and must not be. It is a lead for a new pre-registration at
  most (a "who is in play" input, not a trade).

## 7. Shuffled-label null on the main result (DEV)

- Full PREREG re-match, 40 seeds, flag permuted within session x window among names with |X| >= 0.10: null mean
  -0.0003, sd 0.0044, 5%-95% range -0.0057 .. +0.0067; null day t has sd 0.96 (5%-95% -1.29 .. +1.52). Real
  -0.0003, t -0.08: at the 44th percentile from the top. The day-clustered t is well calibrated here (sd near 1).
- Same-window, same-direction mean difference (no size matching), 1,000 seeds: real +0.0013 (t +0.28); null mean
  -0.0001, sd 0.0040, 95% range -0.0082 .. +0.0074; p = 0.37 one-sided.
- A random no-news name "does" as well as a headline name.

## 8. One-day / one-symbol / one-month carry (DEV P0 excess)

- By month (n; excess; day t): May 216, -0.0231, -1.68; June 414, +0.0041, +0.60; July 410, +0.0059, +0.97;
  August 376, +0.0031, +0.43; September 426, -0.0031, -0.29. Leaving one month out: -0.0020 .. +0.0024, |t| <= 0.62.
  May (the first 10 scored sessions after the feed warm-up) is the only month away from zero, and it is negative.
- Earnings-season weeks 07-14..08-14: -0.0008 (n 456, 23 sessions, t -0.15, w/o top 2 -0.0097); outside: -0.0002
  (n 1,386, 70 sessions, t -0.03).
- Best day, top 2 days, best symbol, top 5 symbols: claims 1, 15, 16. The total is so close to zero that "best-day
  share" (425%) has no meaning; the w/o-best and w/o-top-2 figures are both slightly negative.

## 9. Trying to break "no lift"

| attack | result | verdict |
|---|---|---|
| Bad control (too loose, wrong liquidity, wrong price) | section 3: 7 control rules and 2 regressions, all inside noise | no hidden effect |
| Control contaminated by news from other feeds | cannot be fixed with this feed; it would shrink a real effect toward zero. The interval in section 4 is for "headline in THIS feed" only | open caveat |
| Stale stamps hide a real post-stamp carry | events with at least half of the move made AFTER the stamp: -0.036 (n 79, 46 sessions, avg -0.024, w/o best -0.029, w/o top 2 -0.034, t -1.54); post-stamp reaction >= 0.05 ATR in the direction of X: 0.000 (n 265, 82 sessions, avg -0.005, w/o best -0.011, w/o top 2 -0.014, t 0.00); slope of excess on the post-stamp share -0.011 (t -0.57) | no. But only 79 events are truly "fresh after the stamp": the mechanism is barely tested, as the holdout report says |
| Wrong decision time | 5-minute delay: DEV +0.0005 (t +0.11), HOLDOUT +0.0079 (t +1.76, 1 of 18 ungated rows; both blocks would average about +0.003) | no |
| Classes too coarse | single classes have 30-456 events; none above t 1.6 on DEV, 6 of 8 flip sign on the holdout; HARD outside the 14:00 batch -0.0029 (n 272, 86 sessions, t -0.22) | cannot be resolved with this sample; no sign of a strong class |
| Costs overstated | the before-cost excess is zero, so the cost level does not decide the main verdict; on plain LR8 the raw carry is only weakly negative (section 4) | no |
| Equal weighting of sessions hides it | pooled estimates +0.0003 (DEV), -0.0011 (HOLDOUT) | no |
| A few outliers hide it | winsorised, rank and median statistics all near zero | no |
| Larger moves (dose) | slope of excess on \|X\| +0.117 per ATR (t +1.92); ALL >= 0.20 at 60 min +0.0077 (day t +0.68; pooled t +1.25; n 498) on DEV. The holdout pass did not score this cell (not frozen) | weak hint, far below any bar; would need about 4x the events |

## 10. DEV versus HOLDOUT

- P0: -0.0003 (se 0.0039) vs +0.0017 (se 0.0048); difference +0.0021, Welch t +0.34; sd of the session mean
  0.0373 vs 0.0351. The two blocks agree, and agree on zero, across the bar-tier change.
- Raw carry +1.6 vs +0.9 bp; T1 after costs -0.079R vs -0.085R; controls -0.080R vs -0.089R; stop rate 13.2% vs
  13.4%; unmatched 6.4% vs 7.3%. Stable.
- Nothing that looked interesting on DEV repeated on the holdout rows already reported by the holdout scorer
  (class signs, C2 lift 2.1 -> 0.91, direction-matched C1 lift 1.66 -> 0.74).

## 11. What survives

1. **FAIL stands: a headline in this feed adds nothing to an equal-size move.** Excess carry at 60 minutes:
   DEV -0.0003 ATR (t -0.08), HOLDOUT +0.0017 (t +0.36), both blocks +0.0004 with a 90% interval of
   -0.0046 .. +0.0054 ATR. Robust to clustering, weighting, outliers, seven control rules, two regressions and a
   shuffled-label null.
2. **The trade form loses after LR8-strict costs in both blocks** (T1 -0.079R / -0.085R, t -4.6 / -3.5), the same
   as the no-news controls. On plain LR8 the raw carry is about -1.4 / -2.2 bp and not significant: the honest
   statement is "no edge before costs, a clear loss after LR8-strict".
3. **What the study cannot say:** an effect of 1-2 bp; hard news with a big move (171 DEV events); headlines that
   arrive before the move (only 79 events have most of the move after the stamp). The feed's batch stamps, not
   the statistics, are the limit.
4. **Leads withdrawn:** analyst-headline fade at 15 / 30 minutes (t -2.15 -> -1.06 with events pooled); LEGAL,
   HARD / short / 11:00, EARN-word cells.
5. **Lead kept, as a lead only:** headline names are about 1.3x as likely as equal-move names to be a top-50
   mover of the next 90 minutes (+1.1 points, day t 2.86, shuffle p <= 0.0025, drops to t 1.63 when turnover and
   liquidity are matched tightly; no direction; DEV only). Below the 3.4 bar for about 311 looks. Needs its own
   pre-registration before anything is built on it.
6. **Count to carry forward:** about 373 configurations this run (311 analysts, 1 holdout test, 61 skeptic);
   news family about 520.

## 12. Problems

- The freeze and the holdout script were not committed before the holdout run (already logged in HOLDOUT.md); the
  frozen P0 recomputes exactly, so the result itself is not affected.
- My placebo uses 1,678 pairs against the analysts' 1,672 (a slightly different filter); both give about zero.
- The matched shuffle on the main result uses 40 seeds (the fast version 1,000); the lead's shuffle uses 400.
- No 1-minute bars, journals or API were touched; the 1- and 2-minute entry delays stay uncomputed (C's gap).
