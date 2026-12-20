# a4_hier_bayes: a hierarchical Bayes vetting score (F96 swarm, 2026-12-20)

*Educational only - not financial advice. Research only: no config, rule or setup change, no orders, no commits, no PRs.
Data: the F96 shared TRAIN data only (features.csv, labels_train.csv, and live_lots_open.parquet limited to TRAIN setups).
LOCKED/ was never opened. The locked block 2024-11-01..2025-02-28 was never read. R is LR8 R after costs (Live, run 1,
identical signals counted once). Rule changes inside the label windows: LR8 basis 11-12, BRAKE-BURST 11-23, ARENA-U2
12-02 (-2R per-setup daily stop everywhere), HALT-SCALE 12-03, account moves 12-15 and 12-17.*

## Plain answer
- **The approach does not deliver 96% accuracy in any honest sense.** Calling everything BAD already scores 88-100% on
  these panels. My score beats that baseline only when it is allowed to call some setups GOOD, and then raw accuracy
  drops to about 82%. When it is tuned for raw accuracy (GOOD only when p >= 0.5), it reaches 92-95% in TRAIN-CV against
  a base of 88-93%. That gain rests on 2-5 GOOD setups per panel.
- **The useful part is that it ranks setups with 0 live sessions.** In grouped CV, the model's chance of GOOD separates
  later-GOOD from not-GOOD setups at:
  - AUC 0.74 at 20 sessions (63 setups, 5 GOOD);
  - AUC 0.91 at 25 sessions (44 setups, 3 GOOD);
  - AUC 0.93 at 30 sessions (17 setups, 2 GOOD).
  Rejects are reliable: of the setups it calls BAD, 96-100% were truly not GOOD at the 0.10 cut-off. That precision is
  the realistic 96% target, the same finding as a1_ceiling.
- **Early live sessions did not improve the calibrated forecast.** Adding the first 1-5 live days, at their estimated
  weight (about 5% on the setup's own mean, plus those days counted directly inside the window), raised the rank
  correlation with the window's average R at 20-25 sessions. That rise is mostly mechanical, because those days are part
  of the label window. The same additions made the GOOD/not-GOOD probabilities worse: mean log loss across W20/25/30 was
  0.213 at k = 0 and 0.24-0.32 at k = 1-5. So the main call uses **0 live sessions**. A 5-live-session version is included
  as extra columns (`p_good_k5`, `pred_avg_r_k5`).

## The model
1. **Hierarchy (shrinkage).** It starts from the side mean of TRAIN setups' full live records, each weighted by
   1/(se² + 0.10²), with a day-clustered se. On top of that it adds a shrunk family-group effect within side (CWT, RW,
   MF, NS, GEN, ...; tau 0.06) and a crossed mechanism effect within side (flow / fail / gap / vwap / revert / mom tag;
   tau 0.03). The family and copy-group levels were tried (tau 0, 0.03, 0.06 and 0, 0.05). CV set both to 0.
2. **Sources (measured biases and reliabilities).** A weighted ridge (lambda 20) fits the hierarchy residual on these
   sources, each with its own short and long slope and centred within side: the 2-year backtest rerun (bt18 avg),
   bt_lab1104 avg, the 2-year replay sample avg, and the parent's live avg from before the setup's start. A missing
   source adds 0. The slopes are the source reliabilities. Short and long slopes differ, which repeats the known finding
   that the backtest ranks shorts, not longs.
3. **Live (optional).** The early-live mean enters with precision 1/(0.6²/k + 0.4²), where 0.4 is the regime-drift
   variance that more live days cannot average away. That gives B ≈ 0.05 at k = 5. The k known days are counted exactly
   in the window, and the rest are predicted at the trade rate seen so far.
4. **p_good** = Phi(0.040 + 15.02 × predicted window avg R). This probit was fitted on out-of-fold predictions pooled over
   the W20/25/30 TRAIN windows. In CV the calibration itself was nested by fold.
5. **Labels.** GOOD if p >= 0.10; MIXED if 0.09 <= p < 0.10 (a tiny band, from maximising 3-class accuracy in CV); BAD
   otherwise. The 0.10 cut-off maximised the pre-declared mean of (accuracy + balanced accuracy)/2 over W20/25/30.
   `pred_label_t50` is the accuracy-oriented alternative (GOOD only if p >= 0.5).

## CV results (TRAIN only; 10 folds grouped by copy group; TEST setups never used)
Extended TRAIN windows were rebuilt from the lots: W20 has 63 setups, W25 44 and W30 17. The W25 and W30 rows match
labels_train.csv exactly.

| panel (k = 0 live) | GOOD | AUC | Brier (base) | log loss (base) | acc@0.10 | bal@0.10 | reject precision@0.10 | acc@0.50 | bal@0.50 |
|---|---|---|---|---|---|---|---|---|---|
| W20, 63 setups | 5 | 0.74 | 0.068 (0.073) | 0.293 (0.276) | 81% | 0.71 | 96% | 92% | 0.59 |
| W25, 44 setups | 3 | 0.91 | 0.048 (0.064) | 0.153 (0.249) | 82% | 0.90 | 100% | 95% | 0.67 |
| W30, 17 setups | 2 | 0.93 | 0.064 (0.104) | 0.193 (0.362) | 82% | 0.90 | 100% | 94% | 0.75 |

The accuracy of always-BAD on the same CV panels is 92% at W20, 93% at W25 and 88% at W30.

**Live sessions, k = 0..5** (calibrated, mean log loss over W20/25/30): 0.213, 0.242, 0.235, 0.318, 0.254 and 0.250.
k = 0 was chosen. Rank correlation with window avg R rose with k (W20: +0.03 at k = 0, +0.44 at k = 5), but that rise is
mostly the known days sitting inside the window.

**Robustness checks:**
- **Family-out folds** (whole family groups such as MF, RW or CWT held out): the chosen configuration's AUC was 0.77,
  0.85 and 0.90 at W20/25/30, and its rank correlation with avg R w/o best day was +0.07, +0.23 and +0.52. Most of the
  edge survives. The hierarchy-only version did not survive this check (rank correlation about +0.04). So the
  family-group effect partly works through families that sit on both sides of the split. This is the MF and RW caveat
  in the shared README: the TEST setups share family groups with TRAIN, and so does this model.
- **Time-honest variant (fails).** Here the hierarchy uses only lots dated before each setup's first live day. It was
  anti-predictive: AUC 0.16 at W20 and 0.25 at W25, rank correlation about -0.23. The side and family means at an early
  start date (October) pointed the wrong way about what came next.
- **Caveat on the pooled reference.** The chosen pooled version uses other setups' records from the same calendar
  months as the label windows, so part of its edge is knowing that shorts did better than longs over October to
  December. All 10 GOOD windows at W20 and above in TRAIN are shorts. A vetting rule used on a future setup would carry
  this side and family knowledge forward from the past. Whether that edge persists is untested.

## Counts and caveats
- **Configurations tried: 358.** That is 164 in group-fold CV (72 hierarchy, 51 source, 41 live), 27 for calibration
  and thresholds, 164 repeated in family-fold CV, 1 family-fold check of the chosen configuration, and 2 exploratory
  calibration runs. The best of many was picked, so expect TEST to look worse than CV.
- **The positives are very few.** There are 2-5 GOOD setups per CV panel, and the TEST W25 panel has 0 GOOD. An AUC of
  0.91 on 3 positives has a very wide range of uncertainty.
- **TRAIN rows in predictions.csv are partly in-sample.** The hierarchy leaves the setup's own group out, but the source
  slopes and the probit were fitted on all of TRAIN. Score TEST only.
- **Point-in-time inputs only.** features_concurrent.csv was not used. Pre-live replay, shadow and the 2-year screen
  have no coverage on the 25+ panels, so they could not be weighted. They get weight only through the replay sample, the
  backtest and bt_lab1104.
- **TEST output.** 3 of the 32 TEST setups are called GOOD, all shorts: NS3-failed-vwap-reclaim-short (p 0.46),
  MF2-open-rsimidhi-flowsell-FD (0.27) and NS3-failed-vwap-reclaim-short-FD (0.19). Every TEST setup has a predicted avg
  R below 0. The model never expects a positive average, only a chance of a positive record w/o best day.

## Files
predict.py (self-contained; reads shared/features.csv and TRAIN lots, writes predictions.csv), hb.py (model library),
params.json (frozen settings), build_train.py (extended TRAIN windows), cv.py and cv2.py (grouped CV, stages 1-3),
calib.py and calib2.py (calibration, k sweep, thresholds), freeze.py, cv_all_group.csv, cv_all_fg.csv, calib_cv.csv,
calib2_group.json, fg_check.json, oof_*.csv.

Educational only - not financial advice.
