# a5_ml_classifier: regularised ML vetting (F96 swarm, 2026-12-20)

*Educational only - not financial advice. Research only: no config / rule / setup change, no orders, no commits.*

## What I tried
I tried three model families, each predicting whether a setup ends up GOOD, meaning its avg R without the best day is above 0 after costs (LR8):
- **L2 logistic regression and Ridge.** C was picked from {0.03, 0.1, 0.3, 1}; alpha from {3, 10, 30, 100}.
- **Shallow gradient-boosted trees.** Depth 1-2, 50 or 150 trees, learning rate 0.05, subsample 0.7, at least 8 setups per leaf.
- **kNN on standardised features.** k was picked from {7, 15, 25}.

**Training label.** The official W30 TRAIN panel has only 17 setups, 2 of them GOOD, which is too few to fit anything. So every model was trained on an auxiliary label built from TRAIN lots only:
- It covers 104 TRAIN setups with at least 15 active days.
- The window is their first min(N, 30) active days, with the same wo_best definition as the official label.
- The base rate is 6.7% GOOD, so "always BAD" scores 93.3%.
- I also had a regression target: avg R on days 6..30.
- The models were checked against the official w25/w30 TRAIN labels as well.

**Feature sets.** All features are point-in-time, and all sets are small:
- **P0, zero live sessions:**
  - side and the -FD flag
  - the 2-year backtest (bt18 avg, day t, the "have" flag, and side x bt avg)
  - the 2-year replay sample avg and its "have" flag
  - the parent's pre-live avg
  - a deflation feature (below)
- **E3:** P0 plus early-live features from the first 3 sessions. These are avg, wo_best, gross avg, cost R, win rate, log trades/session and day t.
- **E5:** the same as E3, but over the first 5 sessions.
- **E5only:** side plus the early-live features, with no priors.

**Deflation feature.** For GEN setups, I took the 2-year screen t and subtracted the expected maximum t across the run's trials: sqrt(2 ln N), where N = pl_scr_ntried. Non-GEN setups have no trial count, so the value is imputed.

**CV and selection.**
- Outer loop: leave-one-family-out, where a family is the split.csv group.
- Inner loop: a 4-fold grouped CV that picks the hyperparameter.
- A spread figure: a 300-draw bootstrap over families for the rank correlation.
- **Configurations tried: 88** (4 feature sets x 22 hyperparameter / model / task cells), plus 4 single-feature baselines and 1 threshold read-out for the final model.
- I fixed the selection rule before looking at the results: take the model with the best outer-CV AUC on the auxiliary label.
- Caveat: picking the best of 24 cells is itself optimistic.

## CV results (TRAIN only, outer leave-family-out, n = 104)
| model | AUC aux | rho with avg R days 6-30 [95% CI] | AUC w30 (17) | AUC w25 (44) |
|---|---|---|---|---|
| **E3 logistic (chosen)** | **0.80** | **0.23 [0.02, 0.39]** | 0.87 | 0.89 |
| P0 logistic (0 live) | 0.70 | 0.14 [-0.06, 0.31] | 0.83 | 0.84 |
| P0 GBT regression | 0.72 | 0.17 [-0.04, 0.37] | 0.93 | 0.88 |
| P0 kNN regression | 0.79 | 0.11 [-0.10, 0.33] | 0.87 | 0.88 |
| E5 logistic | 0.66 | 0.08 [-0.11, 0.28] | 0.77 | 0.79 |
| E5only (no priors) logistic | 0.54 | 0.04 [-0.14, 0.25] | 0.57 | 0.50 |
| GBT classifiers (all sets) | 0.34-0.65 | about 0 | unstable | |

The full table is in cv_results.csv.

**What the table says:**
- **The priors help a little.** Without them, the early-live features alone are near chance (E5only).
- **E3 beating E5 is probably noise.** Two extra live sessions should not hurt, so E3's lead is most likely selection luck. I'd treat the true skill as somewhere between the P0 and E3 rows.
- **The tree classifiers overfit or fail**, even at depth 1. With so few GOOD setups, boosting has almost nothing to learn from.
- **The W30 AUCs rest on only 2 GOOD setups.** Read them as anecdotes.

**Hard-call accuracy (E3 logistic, OOF, auxiliary label, "always BAD" = 93.3%):**

| GOOD call when | accuracy | balanced accuracy | GOOD recall | reject precision |
|---|---|---|---|---|
| p >= 0.44 (top ~20%) - chosen | **82.7%** | 0.775 | 5 of 7 | 97.6% |
| p >= 0.53 (top 10%) | 84.6% | 0.52 | 1 of 7 | 93.5% |

On the official TRAIN labels, the chosen threshold scores 88.2% on W30 (17 setups, where "always BAD" = 88.2%) and 84.1% on W25 (44 setups, where "always BAD" = 93.2%).

## Verdict
**96% is not reached, and no regularised model beats the trivial "always BAD" call on raw accuracy.**
- **What the model is good for: a reject screen.**
  - About 97-98% of the setups it calls BAD are truly not GOOD. "Always BAD" gets 93% on this, so the model adds about 4 points.
  - It still catches about 70% of the rare GOOD setups (balanced accuracy about 0.77).
  - The cost is many false GOOD calls: about 20% of setups get flagged.
- **Rank power is weak.** rho is about 0.2 against later live avg R, and the CI nearly touches 0. That fits factory_1218, composite_1219 and rookie_1219.
- **The panel can't test 96% yet.** A 96% claim at 40 sessions would need about 6 more weeks of live data, and the GOOD rate there is 0-12%.

## Final frozen model (predict.py)
- **Features:** the E3 set, using e1..e3, so `uses_live_sessions` is up to 3. It is 0 where there is no early-live data.
- **p_good:** median impute, standardise, then L2 logistic regression with C = 1.0 and balanced class weights, fitted on the 104 auxiliary-labelled TRAIN setups.
- **pred_avg_r:** Ridge (alpha = 3) on the auxiliary-window avg R.
- **Labels:** GOOD if p >= 0.44, BAD if p < 0.20, MIXED in between. The thresholds come from TRAIN OOF.
- **TEST calls:** 6 GOOD, 3 MIXED, 23 BAD across the 32 TEST setups.
- **Expect poor TEST accuracy.** "Always BAD" is 100% on W25 TEST, and every false GOOD call costs accuracy there.

## Caveats
- **The auxiliary label overlaps the early-live inputs.** The window starts on day 1, so the e1..e3 features sit inside it. That mechanically helps the E-sets on AUC aux. The days-6..30 rho column is free of this overlap.
- **The auxiliary label pools windows of 15 to 30 days**, not the official 40.
- **Rule changes inside the label windows:** LR8 basis 11-12, BRAKE-BURST 11-23, ARENA-U2 12-02 (-2R per-setup daily stop everywhere), HALT-SCALE 12-03, account moves 12-15 and 12-17.
- **Possible family leak:** mechanism families that run under different name prefixes can sit on both sides of the split (MF*, RW*).
- **Never read:** LOCKED/ and the locked 2024-11-01..2025-02-28 block. No worktrees were needed.

Files: common.py, cv.py, cv_results.csv, oofs.pkl (OOF predictions), predict.py, predictions.csv.
