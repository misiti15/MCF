Educational only — not financial advice

# A14 binding amendments (critic, 2026-12-27, written before any pair was scored)

These override PREREG.md where they differ. All are stricter or clarifying. No Live pair correlation was computed and no feature was related to a Live result;
only 2-year-screen features, rule text, and counts of Live days and pairs were read.

**What the design check found (counts and random-number simulation only)**
- P1 has 6,269 pairs (186 setups). P2 has 231 pairs (12 new setups, all Generator); 136 of them have only 5 common days and 10 have 8 or more.
- No P2 pair has screen overlap above 0.60; the highest is 0.28. P2 therefore cannot test the 60% rule or true repeats, only weak links.
- In simulated P2 data with no pair links at all except a shared "longs up, shorts down" market move, an illustrative overlap forecast clears the 2.5% noise line
  39% of the time when that move is 10% of a setup's daily variance, and 82% when it is 25%. B1 as written can pass on side alone.
- With illustrative true links as strong as that forecast, it clears the line about 69% of the time, before the extra conditions below. (Not the official power figure.)
- Screen code: cached indicators gave the same signals as fresh ones for all runnable lab setups on a 54-stock sample of 2026-03. No frame was altered. Two input faults were found (items 1 and 2).

## Inputs
1. **Missing is not zero.** The three `RW6G1-ns2-up3-vwap2sd-short*` setups show 0 screen signals because their guard blocks everything when the frame has no volume column.
   Drop every setup with fewer than 30 screen signals (`n_a` or `n_b` < 30; 14 setups) from all models and from D2-D4. Cost: 229 of 6,269 P1 pairs, 0 of 231 P2 pairs. List them.
2. **Repair x3 before scoring** (same text-only idea; the builder reads nothing for 22 CWT setups, so CWT twins get x3 = 0). For each setup:
   remove the raw columns {open, close, high, low, volume, atr_d, adv20} from `cols`. For ids starting CWT or LIQ, then add two tokens, taken from the id:
   `T1` = the text before the first "-" (CWT14), and `T2` = `T1` + ":" + the next two "-" parts (CWT14:failbrk-orl). Rebuild
   x3 = same_side x |A and B| / |A or B| x window_jac, with 0 if both sets are empty. Use this x3 everywhere. T1 writes it to its own folder; the shared `pairs.parquet` is not edited.
3. **x3 ignores direction and level** (RSI <= 22 and RSI >= 96 count as the same rule). Say so. No replacement may be tried.

## Fit and score
4. **Exact fit.** w = n - 3, rescaled to mean 1 on the fit rows. Standardise inputs by the fit rows' weighted mean and SD. Minimise sum w (z - a - Xb)^2 + 1 x sum b^2, `a` not penalised.
   Score = correlation of predicted and observed z with weights n - 3. "Predicted correlation" = tanh(predicted z).
5. **Folds by cluster, not by setup (P1).** Twins and copies in different folds leak. Cluster = connected setups linked by (same id after removing `-WB<n>`, `-FD`, `-RQ...`) or x1 > 0.60.
   Assign whole clusters at random to the 5 groups (seed 1427). A pair is predicted only by a fit that contains no setup from either setup's group.
6. **Side-only baseline (added model, count it):** z on same_side alone, same fit and folds.
   Side-adjusted score = the same score after subtracting from both predicted and observed z their weighted mean within same-side pairs and within opposite-side pairs separately.

## Bars
7. **B1** must hold for both the raw score and the side-adjusted score (each > 0, 95% lower end > 0, p < 0.05).
   Shuffle: permute new setups among new setups of the same side and old among old of the same side, then look up the full prediction matrix at the real P2 pairs. p = (1 + count >= observed) / 2,001, one-sided.
8. **B2** must also hold against unflagged **same-side** pairs (gap >= 0.15 there too), with the setup-bootstrap 95% lower end of that gap > 0. Means are of raw r, weighted n - 3.
   If fewer than 15 pairs or 5 new setups are flagged, B2 is "not met (too few flagged)"; the 0.20 line may not be moved.
9. **B3** "Both" must beat **both** the Label and the Side-only baseline by >= 0.05, each with lower end > 0.
10. **B4** as written, on predicted and observed z with weights n - 3; also give its 95% range.

## Uncertainty and power
11. **Bootstraps, 2,000 draws, percentile ranges.** Setups: independent Exp(1) weight per cluster of item 5, pair weight = (n - 3) x product of its two clusters' weights (squared if one cluster).
    Sessions: independent Exp(1) weight per date, recompute each r as a weighted correlation, clip +-0.95, keep n - 3. Do not resample dates with replacement: with 5 common days that creates false r = +-1.
    P1 differences keep the predictions fixed. Lower end = the lower of the two methods.
12. **Power** (before P2 is scored): draw daily values per setup from a normal with correlation tanh(predicted z), made valid by clipping negative eigenvalues and rescaling to unit diagonal,
    on the real P2 active days; apply all of item 7. At least 300 simulated sets; inner shuffles and bootstraps may be cut to 200. Report three cases: (a) P1 coefficients true, (b) no links, (c) side-only market factor
    with 10% of variance. If (b) or (c) passes B1 more than 5% of the time (beyond simulation error), B1 is invalid and cannot be counted as met. State B2's power under (a) too.

## Reading the result
13. **Clip check:** repeat the P2 score with n >= 6 pairs only and report it beside B1 (count it as added). If its sign flips, a B1 pass is written as "fragile" and does not count as met.
14. **Scope.** P2 speaks only for Generator arrivals with low overlap. No sentence may say P2 confirmed or refuted the 60% rule; D2 rests on the older setups. In D2, give the number of clusters behind each band
    and split pairs that ever shared an account on the same day from those that did not (in one account the first setup blocks the second, which hides duplication). D3 uses only days both setups traded.
15. **D4** highest overlap is a lower bound: 35 seated setups could not be run and the item 1 setups are dropped. Name any seated on the arrival date. Four arrival dates are a description, not a test.
16. **Say plainly:** P1 is not a pre-seat test (features use today's rule files; the clone is shallow, so later edits to older setups cannot be ruled out, and Workbench copies were built after their parents had traded Live).
    P2 is not fully blind: A1's 0.25 / 0.00, which set the 0.20 and 0.15 lines, included 12-07..12-22. Seat dates include the Graveyard, so no "new" setup traded there earlier.
    The screen has a $20M volume floor and no earnings blackout, and ignores time stops, partial exits and refires.

Planned configurations are now 12: the original 10, the Side-only baseline and the item 13 check. Anything else is [added] and counted.
