Educational only — not financial advice

# KH-04 Repeat movers — SKEPTIC (statistics)

Written 2026-12-30 by the adversarial statistics skeptic, after the single holdout run. **Source of every number: a
bar study.** DEV = 2-year history bars, 2025-04-07..2026-05-21, 280 sessions. HOLDOUT = 2026-06-01..2026-12-23, 141
sessions (88 on 2-year history bars + 53 on Live session bars). Not Live trades, not a 2-year backtest. R rows: engine
"KH-04 bar-return event study with costs" (1R = 0.25 x ATR14, stop 1R, 90-minute exit, 09:51 entry), costs LR8 and
LR8-strict. Alpaca requests: 0. No data dated 2024-11-01..2025-02-28 was read. Nothing was committed or pushed.

Code: `code/skeptic_stats_1_rebuild.py`, `code/skeptic_stats_2_baseline.py`, `code/skeptic_stats_3_way_and_carry.py`.
Tables: `skeptic_stats/`. Every row that is not a plain rebuild of a frozen cell is **post-hoc**: labelled, counted
(section 7), not a finalist, and it changes no gated cell.

## In plain words

1. **Both verdicts stand: WHO = FAIL, WHICH WAY = FAIL.** I rebuilt every primary number with my own code and got
   the same figures, to the last digit.
2. **One word in the WHO verdict is too strong: "absorbed".** The 09:50 facts carry about two thirds of the repeat
   lift on DEV and about half on the HOLDOUT, not all of it. What is left is real (HOLDOUT: repeats move 6.52% of
   the time where the baseline expects 5.29%, day t 5.8) but it sits in names the ranker puts far down the list, so
   a 50-name list gains nothing.
3. **The repeat rate itself is solid.** Its day t falls from 13.7 to about 9-10 once I allow for runs of similar
   days and for the same names coming back, and it does not depend on 20 names.
4. **The "A4 turned positive on the holdout" lead is not real.** It comes from a weak baseline on the % label and
   disappears with a stronger one.
5. **No direction anywhere.** I scored the 11 other registered direction cells on the holdout as post-hoc looks:
   the largest |day t| is 1.02. The test could have seen a lean of 0.033R; costs are about 0.11R.

## 1. Rebuild with own code (`skeptic_stats/rebuild_rows.csv`, `rebuild_checks.json`)

What I rebuilt from lower-level columns, without the builder's derived columns:
- **Target:** top 25 up + top 25 down from today's move sizes, ties A-Z: 0 of 461,119 rows differ.
- **Repeat flags** from the catalogue lists of all blocks (warm-up 2 and purge included, so the HOLDOUT flags are
  covered too, which the freeze stage could not do): CNT5 0 differ, lag 0 differ, side 9 rows differ (the same 9
  near-ties on both-side days the freeze stage found).
- **Percentile ranks and matching bins** of the nine facts: 0 differ.
- **Rankers:** own fit. **B1:** own adjusted move from prices (largest gap 0.0), own pick of the 5 matched controls
  (the 5 nearest by opening range inside the same cell, ties A-Z): 9 of 78,025 events differ, the same 9 rows.
- **Trade form:** own stop walk on the stored 1-minute open / high / low windows and own LR8-strict cost: 0 rows
  differ in R before costs, largest gap after LR8-strict 2e-15 R. LR8 itself is the builder's column (checked by
  the builder against `mcf.costs`); I did not re-derive it.

| cell | block | frozen | mine |
|---|---|---|---|
| A1 recall@50 B+R − B, points | DEV / HOLDOUT | −0.03 (t −0.13) / −0.19 (t −0.74) | −0.029 (t −0.13) / −0.190 (t −0.74) |
| A5 repeat rate − base, points | DEV / HOLDOUT | +2.16 (t 13.68) / +2.54 (t 11.57) | +2.162 (t 13.68) / +2.537 (t 11.57) |
| A6 matched rate, points | DEV / HOLDOUT | +1.36 (t 7.24) / +1.83 (t 6.79) | +1.358 (t 7.24) / +1.830 (t 6.79) |
| A4 % label, points | DEV / HOLDOUT | +0.29 (t 1.21) / +1.17 (t 4.39) | +0.289 (t 1.21) / +1.169 (t 4.39) |
| B1 excess, ATR | DEV / HOLDOUT | +0.0004 (t 0.14) / −0.0019 (t −0.57) | +0.0003 (t 0.14) / −0.0019 (t −0.57) |
| T-CONT long after LR8-strict, R | DEV / HOLDOUT | −0.092 / −0.169 | −0.092 (t −3.69) / −0.169 (t −5.99) |
| T-CONT short (easy to borrow, not restricted), LR8-strict, R | DEV / HOLDOUT | −0.165 / −0.112 | −0.165 (t −6.78) / −0.112 (t −3.38) |

**Nothing broke in the rebuild.** What I did not do: a rebuild from the raw minute packs (PREREG section 8). The
packs are not kept in scratch; the builder's 14-row / 12-session check is still the only raw-pack check. That
caveat stays open.

## 2. What I tried to break, and what happened

### 2.1 The day t of the repeat rate (A5, A6): too high, still large

Per-session values are not independent (a hot stretch lasts days) and the same names return.

| cell | block | day t (frozen) | serial correlation, lag 1 | t allowing 5 / 10 sessions of carry | t of weekly means | t clustered by session AND symbol (pooled rows) | w/o best week |
|---|---|---|---|---|---|---|---|
| A5 | DEV | 13.68 | 0.37 | 9.3 / 8.6 | 9.5 | 10.5 | +2.08 points |
| A5 | HOLDOUT | 11.57 | 0.12 | 9.4 / 8.5 | 8.5 | 10.4 | +2.45 |
| A6 | DEV | 7.24 | 0.22 | 5.4 / 5.3 | 5.6 | 6.0 | +1.29 |
| A6 | HOLDOUT | 6.79 | 0.04 | 5.8 / 5.5 | 5.3 | 6.4 | +1.71 |

- **Corrected:** A5 day t 13.68 -> about 9-10 (DEV), 11.57 -> about 8.5-10 (HOLDOUT). A6 7.24 -> about 5.4-6.0,
  6.79 -> about 5.5-6.4. All far above any bar. Positive in 14 of 14 DEV months and 7 of 7 HOLDOUT months (A5).
- **Not a handful of names.** The 20 names with most repeat rows are 3.9% of repeat rows and 7.9% of repeat hits
  on DEV (4.3% / 8.6% on the HOLDOUT). They are led by volatility and inverse index funds (VXX, UVXY, UVIX, SPXU,
  SDS). Without the 20 names that add most to the lift: A5 +1.79 points (t 12.6) DEV, +2.14 (t 11.1) HOLDOUT
  (post-hoc; with them +2.16 / +2.54). 20 names hold 25% / 23% of the summed excess.
- **Not an eligibility effect.** Among names eligible on all 5 prior sessions: +2.20 (ratio 1.53) DEV, +2.50
  (ratio 1.66) HOLDOUT (post-hoc).

### 2.2 Thin sessions (`skeptic_stats/weighting.csv`)

- **Three or more appearances (CNT5 3+)** is a thin group: median 4 names a session on DEV (3 on the HOLDOUT), and
  155 of 253 DEV sessions (90 of 131 HOLDOUT) have fewer than 5. The equal-session average understates it a
  little: 17.0% by session against 19.1% pooled on DEV; 15.0% against 15.5% on the HOLDOUT. Two-way-clustered t
  6.7 / 4.2 (frozen 7.5 / 4.7). The "15-17%" line stands as "15-19%".
- **Analyst B's lead "CNT5 3+ continues" (DB6) was never strong:** DEV +0.0348 ATR at day t 2.09 becomes t 1.66
  with session-and-symbol clustering; HOLDOUT −0.0078 (t −0.35), pooled −0.0039. Dead.
- The large groups (all repeats, lag 1) give the same rate by session and pooled (6.50% / 6.45%; 10.89% / 10.91%).

### 2.3 Is the repeat flag a noisy copy of volatility clustering? (`baseline_rows.csv`, `carried_share.csv`)

This is the main test of "absorbed". Recall@50 only sees the top 50 names, so I also measured it in probability
terms: fit the baseline, make it agree with each session's mover count, and compare how often repeat names
actually moved with how often the baseline said they would. Baselines: **L_B** = the registered logistic on the
nine 09:50 facts; **G_B** = boosted trees on the same nine facts (a stronger learner: recall@50 30.5% against
27.9% on DEV-score, 25.0% against 23.7% on the HOLDOUT); **G_S** = G_B plus the SIZE of the name's best
90-minute moves over the last 5 sessions (yesterday's, the largest, the mean), as continuous features.

| block (fit) | group | actual rate | all names | baseline L_B expects | left over (points) | w/o best / top 2 days | best-day share | day t (5-session carry) | ratio raw -> left over | share carried |
|---|---|---|---|---|---|---|---|---|---|---|
| DEV, 280 sessions (cross-fit, 5 purged folds) | all repeats | 6.50% | 4.34% | 5.77% | +0.73 | +0.69 / +0.66 | 5% | 4.8 (3.3) | 1.50 -> 1.13 | 66% |
| DEV | yesterday's list | 10.89% | 4.34% | 8.90% | +1.99 | +1.82 / +1.69 | 9% | 4.5 (3.4) | 2.51 -> 1.22 | 70% |
| DEV | 2+ appearances | 10.31% | 4.34% | 7.10% | +3.21 | +3.04 / +2.90 | 6% | 6.0 (4.5) | 2.38 -> 1.45 | 46% |
| HOLDOUT, 141 (fit on all DEV) | all repeats | 6.52% | 3.98% | 5.29% | +1.23 | +1.15 / +1.08 | 6% | 5.8 (5.0) | 1.64 -> 1.23 | 52% |
| HOLDOUT | yesterday's list | 11.05% | 3.98% | 7.88% | +3.17 | +2.96 / +2.82 | 7% | 5.6 (5.0) | 2.78 -> 1.40 | 55% |
| HOLDOUT | 2+ appearances | 9.13% | 3.98% | 6.17% | +2.96 | +2.69 / +2.48 | 10% | 4.2 (3.7) | 2.29 -> 1.48 | 42% |
| HOLDOUT, 2-year history bars (88) | all repeats | 6.16% | 4.00% | 5.33% | +0.84 | +0.72 / +0.66 | 15% | 3.7 (3.5) | 1.54 -> 1.16 | 61% |
| HOLDOUT, Live session bars (53) | all repeats | 7.11% | 3.95% | 5.24% | +1.87 | +1.69 / +1.53 | 11% | 4.7 (4.2) | 1.80 -> 1.36 | 41% |

(n: 51,414 / 12,232 / 7,128 DEV rows; 26,658 / 6,338 / 3,831 HOLDOUT rows; 16,858 and 9,800 by tier.)

- **Same picture with the stronger learner G_B:** left over +0.75 points DEV (t 5.3), +1.16 HOLDOUT (t 5.7);
  share carried 66% / 54%.
- **With continuous move sizes added (G_S), HOLDOUT:** left over +0.92 points (t 4.5, ratio 1.16); yesterday's
  list +2.09 (t 3.9). On DEV-score (fit on the first 100 sessions, 175 scored) it shrinks to +0.26 (t 1.5).
- **The DEV arrangement the analysts used looked more "absorbed" than it is:** on DEV-score with the 100-session
  fit the left-over lift is +0.23 points (t 1.3, ratio 1.04). With the cross-fit on all 280 sessions it is +0.73
  (t 4.8). On the last 140 DEV sessions alone: +0.54 (t 2.8; 1.9 with carry).
- **Finer matching than A6** (deciles instead of quintiles and other cells; post-hoc): DEV ratio 1.18 / 1.11 /
  1.31 / 1.21 (t 4.0 / 2.5 / 6.0 / 5.7); HOLDOUT 1.33 / 1.23 / 1.36 / 1.42 (t 5.0 / 3.8 / 5.6 / 7.2). **A6's DEV
  ratio of 1.27 against the 1.25 floor is fragile** (three of four finer versions fall below it; the decile
  version keeps only 21,551 of 51,414 repeats in a matchable cell). On the HOLDOUT it holds.
- **The flag is not just a threshold on move size.** Names with yesterday's move in the 95-98th percentile:
  on yesterday's list 9.4% (DEV, 5,213 rows) / 9.8% (HOLDOUT, 2,671), not on it 6.6% / 6.4% (3,291 / 2,081 rows).
  Membership is a rank within one side, so on a one-sided day it marks names that moved against the tape.
  (`dose_response.csv`; the member group inside a band still has slightly larger moves, so read it as a lean.)

**Why a real left-over lift adds nothing to the top 50** (`residual_by_baseline_rank.csv`, post-hoc): repeat
names ranked 401 or lower by the baseline (91 names a session on DEV, 101 on the HOLDOUT) move 2.9% / 3.5% of the
time against 1.9% / 2.0% for other names there. That is where the extra movers are: +0.9 a session on DEV, +1.6
on the HOLDOUT, spread over about 100 names. Inside the baseline's own top 50, repeats are 24.2% against 27.5% for
the other names on DEV and 24.5% against 20.5% on the HOLDOUT: no stable edge. (The logistic is too low at the
top and bottom of its range and too high in the middle, so read these bands as repeat against non-repeat.)

### 2.4 Could A1 be a false FAIL? (metric, learner, training size)

| look (all post-hoc) | DEV | HOLDOUT |
|---|---|---|
| A1 as registered | −0.03 points (t −0.13) | −0.19 (w/o best −0.25, w/o top 2 −0.31; t −0.74) |
| A1 with ~220 training sessions (DEV cross-fit) | +0.11 (t 0.54) | n/a |
| A1 on the stronger learner (trees, flags added) | −0.14 (t −0.81) | +0.48 (w/o best +0.40, w/o top 2 +0.34, share 18%; t 2.28, 2.04 with carry) |
| — by tier | | +0.28 (t 1.0) on 2-year history bars; +0.80 (t 2.5) on Live session bars |
| flags on top of continuous sizes (trees) | +0.11 (t 0.60) | +0.55 (t 2.87, 2.04 with carry) |
| continuous sizes instead of flags (trees) | −0.16 (t −0.93) | +0.33 (t 1.88) |
| recall@25 / @100 / @200, registered rankers | −0.37 / +0.23 / +0.09 (t −1.6 / 0.9 / 0.4) | +0.20 / +0.26 / +0.55 (t 0.8 / 1.0 / 2.4) |
| whole-list ranking quality (AUC x 100), flags added | +0.13 (t 2.3; 1.5 with carry) | +0.31 (t 3.8; 2.8 with carry) |
| fit of the probabilities (log-loss gain per session) | +0.26 (t 2.2; 1.5) | +0.63 (t 4.4; 3.3) |

- **No version reaches the registered +1.0 point** on either block. The best is +0.80 on 53 Live sessions.
- The flags do improve the ranking of the whole list a little (AUC, log-loss), more on the HOLDOUT than on DEV.
  That is the left-over lift of 2.3 again. It does not reach the top 50.
- **A1 = FAIL stands.**

### 2.5 The holdout-only positives (A4, A3): not leads

- **A4 (% label) HOLDOUT +1.17 points, t 4.39 (3.5 with carry)** against DEV +0.29 (t 1.21). The two blocks
  disagree (difference t 2.46). Three checks, all post-hoc:
  - More training data does not produce it on DEV: cross-fit +0.14 (t 0.67).
  - A stronger learner removes it: trees, flags added, +0.26 (t 1.4) DEV, +0.18 (t 0.9) HOLDOUT.
  - Continuous move sizes beat the flags by far on this label: +3.38 points (t 9.5) DEV, +3.00 (t 8.3) HOLDOUT
    for the logistic; the flags on top of them add −0.70 (t −3.0) DEV and +0.10 (t 0.4) HOLDOUT.
  - Reading: on the % label the registered logistic is a weak baseline (trees on the same nine facts find 62.1%
    / 60.1% against 54.9% / 53.9%), and the flag stands in for "recently made a large % move".
  - **Consequence for WHO rule 5:** "A4 > 0" is met by the letter on the HOLDOUT, but it is not evidence that the
    repeat effect survives a change of units.
- **A3 HOLDOUT +0.53, t 2.23:** below the bar for the number of rows scored (section 7: 3.2). Not rechecked. Noise
  until shown otherwise.

### 2.6 WHICH WAY: a false FAIL? (`way_and_carry_rows.csv`)

- **B1 with session-and-symbol clustering:** +0.0002 ATR pooled (t 0.08) DEV; −0.0020 (t −0.59) HOLDOUT.
- **Power:** the smallest lean B1 could detect (80% power) is 0.0063 ATR = 0.025R on DEV and 0.0083 ATR = 0.033R
  on the HOLDOUT. Costs are about 0.06R (LR8) and 0.11R (LR8-strict). A lean big enough to pay costs would have
  been seen several times over.
- **The 11 registered cells not taken to the holdout, scored there post-hoc:**

| cell | DEV avg ATR (day t) | HOLDOUT avg ATR (w/o best / w/o top 2; day t; two-way t) | n HOLDOUT | same sign |
|---|---|---|---|---|
| B2 all, to the close | −0.0066 (−1.52) | −0.0013 (−0.0026 / −0.0038; −0.27; −0.29) | 26,648 | yes |
| B3 lag 1 | +0.0035 (0.56) | −0.0027 (−0.0053 / −0.0069; −0.40; −0.47) | 6,334 | no |
| B4 lag 1, to the close | −0.0139 (−1.01) | −0.0038 (−0.0073 / −0.0094; −0.38; −0.37) | 6,335 | yes |
| B5 lag 2-5 | −0.0008 (−0.31) | −0.0014 (−0.0022 / −0.0029; −0.39; −0.44) | 20,306 | yes |
| B6 prior up | +0.0037 (0.99) | +0.0004 (−0.0008 / −0.0019; 0.09; −0.06) | 13,027 | yes |
| B7 prior down | −0.0024 (−0.60) | −0.0037 (−0.0049 / −0.0059; −0.74; −0.73) | 13,613 | yes |
| B8 lag-1 up | +0.0006 (0.07) | +0.0041 (+0.0016 / −0.0006; 0.49; 0.38) | 3,161 | yes |
| B9 lag-1 down | +0.0063 (0.74) | −0.0102 (−0.0129 / −0.0150; −1.02; −0.95) | 3,173 | no |
| B10 same side each time | −0.0076 (−0.81) | +0.0006 (−0.0036 / −0.0076; 0.05; 0.08) | 1,511 | no |
| B11 both sides (closest on DEV) | +0.0163 (2.11) | −0.0033 (−0.0053 / −0.0070; −0.38; −0.76) | 2,317 | no |
| B12 early move agrees | +0.0042 (1.21) | +0.0039 (+0.0024 / +0.0012; 0.81; 0.76) | 13,183 | yes |

  All 141 sessions each; best-day share is not meaningful at totals this close to zero. Largest |day t| on the
  HOLDOUT: 1.02. B11, the closest DEV cell, flipped sign.
- **Trade form:** reproduced exactly. T-CONT long after LR8-strict: DEV −0.092R, HOLDOUT −0.169R (difference
  t −2.0): the long / short gap is the tape of each block, as the freeze stage said.
- **WHICH WAY = FAIL stands, with good power.**

### 2.7 DEV against HOLDOUT (`dev_vs_holdout.csv`)

| cell | DEV | HOLDOUT | t of the difference |
|---|---|---|---|
| A1 | −0.03 | −0.19 | −0.47 |
| A4 | +0.29 | +1.17 | **2.46** |
| A5 | +2.16 | +2.54 | 1.39 |
| A6 | +1.36 | +1.83 | 1.44 |
| B1 | +0.0003 | −0.0019 | −0.53 |
| T-CONT long, LR8-strict | −0.092R | −0.169R | **−2.03** |
| T-CONT short, LR8-strict | −0.165R | −0.112R | 1.30 |

The gated cells agree across blocks. The repeat effect is, if anything, somewhat larger late in the sample, and
largest on Live session bars (ratio 1.80 raw, 1.36 left over, 53 sessions). That tier has no survivor bias, so the
2-year tier is not flattering the result.

## 3. Corrected numbers (old -> new)

| item | old | new |
|---|---|---|
| A5 day t, DEV / HOLDOUT | 13.68 / 11.57 | about 9-10 / 8.5-10 (carry across sessions, same names) |
| A6 day t, DEV / HOLDOUT | 7.24 / 6.79 | about 5.4-6.0 / 5.5-6.4 |
| A6 ratio on DEV "meets the 1.25 floor" | 1.27 | 1.11-1.31 with finer cells; fragile on DEV, holds on HOLDOUT (1.23-1.42) |
| "the 09:50 facts already carry them" | all of it (A1 = 0) | about 66% on DEV, 52% on HOLDOUT (41% on Live session bars); left-over ratio 1.13 / 1.23 |
| Left-over lift on the analysts' DEV split | not measured | +0.23 points (t 1.3) with the 100-session fit; +0.73 (t 4.8) cross-fit on 280 |
| A4 HOLDOUT as a lead | +1.17, t 4.39 | weak-baseline artefact: +0.18 (t 0.9) with trees; +0.10 (t 0.4) after continuous sizes |
| CNT5 3+ repeat rate, DEV / HOLDOUT | 17.0% / 15.0% | 17.0-19.1% / 15.0-15.5% (by session / pooled); t 6.7 / 4.2 |
| DB6 CNT5 3+ continuation, DEV | +0.0348 ATR, t 2.09 | t 1.66 two-way clustered; HOLDOUT −0.0078 (t −0.35) |
| B1 t, DEV / HOLDOUT | 0.14 / −0.57 | 0.08 / −0.59 two-way clustered |
| Multiple-testing bar for holdout-only surprises | 1.67 (k = 3 gated cells) | 3.2 for any of the 151 holdout rows printed so far |

## 4. What stands

- **WHO = FAIL.** A1 is zero as registered on both blocks and stays below +1.0 point with a stronger learner, a
  larger training set, other list sizes and continuous history sizes.
- **Ruling on the PASS reading of A5:** rejected. PREREG's own line for exactly this case (A5 and A6 pass DEV, A1
  does not) is "FAIL — absorbed", and it is the more specific rule. Two of A5's five conditions are also weaker
  than they look: rule 5's "A4 > 0" is a weak-baseline artefact (2.5), and A6's DEV ratio is fragile (2.3).
- **Wording change I ask for:** "FAIL — mostly carried: repeats are real; the 09:50 facts carry half to two
  thirds of the lift; the rest does not reach a 50-name list." Not "absorbed" without qualification.
- **The measurement stands:** repeat names 6.5% against 4.0-4.3% (ratio 1.50 DEV, 1.64 HOLDOUT); yesterday's list
  10.9-11.1% (ratio 2.5-2.8, about 45 names); 26% of the day's movers come from the 185-190-name repeat list.
- **WHICH WAY = FAIL**, with power to see a lean a third the size of costs.
- **Salvage line stands** as a pre-open watchlist fact, not a ranker feature and not a side signal.
- **Open caveats:** no raw-pack rebuild by anyone; 2-year history bars are survivor-biased (the Live tier agrees,
  and is stronger); borrow flag and fund class are a December 2026 snapshot; no spread data.

## 5. Leads worth their own pre-registered test

1. **Forward re-score of the flags on Live session bars, stronger learner.** Evidence (post-hoc): trees with the
   flags against trees without, recall@50 +0.80 points on the 53 Live sessions (w/o best day +0.66, w/o top 2
   +0.54, best-day share 19%, day t 2.5), +0.28 on the 88 sessions of 2-year history bars (t 1.0), −0.14 on
   DEV-score (t −0.8). Left-over rate ratio 1.36 on Live against 1.16 on 2-year bars. Why new: the registered test
   used one logistic form and one pooled holdout; the tier split was descriptive only. Test: frozen weights,
   sessions from 2026-12-28, bar +1.0 point at day t 1.67, one run. Honest prior: it has failed on two of three
   blocks.
2. **A stronger learner for the 09:50 Move Hunt ranker (not a repeat-mover result).** Trees on the same nine
   facts against the registered logistic, recall@50: +2.62 points DEV-score (w/o best +2.42, w/o top 2 +2.34,
   share 8%, t 6.4, 175 sessions), +1.25 HOLDOUT (+1.13 / +1.04, share 11%, t 3.4, 141 sessions). On the % label
   +7.1 / +6.2 points (t 13 / 12). One fixed configuration, no search. Why new: KNOWLEDGE has no learner
   comparison for the mover ranker; check MOVEHUNT_1127 K6 first. It belongs to lane M (KM-14 neighbourhood).
3. **Counter-tape members.** A name that made yesterday's list with an ordinary-size move (90-95th percentile
   of size, so it was listed because its side was the quiet one that day) repeats 10.5% on DEV (1,121 rows, 200
   sessions) and 12.0% on the HOLDOUT (425 rows, 85 sessions), against 6.5% for non-members with the same size.
   Thin, and the group has slightly larger moves inside the band. Why new: side-relative rank on a one-sided day
   has not been a feature in OV-06, round 9 or this run.
4. **Quiet-open repeats.** Repeat names the 09:50 ranker puts at rank 401 or lower still move 2.9-3.5% against
   1.9-2.0%. A 3% hit rate is no list. It may matter for a later decision time (their move starts after a quiet
   open). Weak; only worth a row inside another lane-H test.

Not leads: A4 on the % label, A3, CNT5 3+ continuation, the long / short gap in T-CONT.

## 6. Limits of this pass

- No raw-pack rebuild; my rebuild starts from the builder's per-name daily facts, move sizes, prices and minute
  windows.
- LR8 costs are the builder's column; LR8-strict is my own.
- The tree baseline is one fixed setting. A tuned one could carry more of the lift; none was tried.
- The left-over-lift test needs a baseline whose probabilities are right on average. I fixed that per session
  only; the logistic is still off by score band (2.3), the tree model less so, and both give the same answer.
- Look-ahead, survivorship and cost realism belong to the other skeptic lenses and were not re-audited here.

## 7. Configurations and looks, counted

| stage | rows |
|---|---|
| Registered | 62 (18 gated + 40 descriptive + 2 trade forms + 2 capture) |
| Analysts on DEV | 36 / 33 / 17, overlapping: 60 distinct registered + 14 post-hoc |
| Freeze + holdout stage | 59 rows on DEV, 72 on the HOLDOUT (3 gated, 3 post-hoc). Holdout runs: 1 |
| This pass, plain rebuilds of frozen cells | 22 rows (no new configuration) |
| This pass, post-hoc looks | 147 rows, 79 of them on the HOLDOUT: 4 name-concentration, 84 baseline / metric / matching / % label, 2 dose-response tables, 57 direction cells, carried-share and rank-band rows |
| Re-statistics of existing cells (not new configurations) | 14 two-way-clustered rows, 12 weighting rows, 7 DEV-against-HOLDOUT tests |

- **Holdout rows printed by all stages: 72 + 79 = 151.** A surprise among them needs |t| >= sqrt(2 ln 151) = 3.2.
- **What clears 3.2 on the HOLDOUT with session carry allowed:** the left-over lift of repeats (5.0), of
  yesterday's list (5.0) and of 2+ appearances (3.7); the finer matched rates (3.6-7.2); the log-loss gain from
  the flags (3.3); the tree learner against the logistic (3.5; 8.1 on the % label); continuous sizes on the %
  label (8.8).
- **What does not:** A1 on the stronger learner (2.0), flags on top of continuous sizes (2.0), recall@200 (2.2),
  the whole-list ranking gain (2.8), A3 (2.2), every direction cell (at most 1.0).
- None of my looks was chosen, re-windowed or re-run to cross a bar. Each model has one fixed setting.
