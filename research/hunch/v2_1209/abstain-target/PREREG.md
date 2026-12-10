# ABSTAIN-TARGET track - pre-registration (written 2026-12-10, before any DEV scoring)

*Educational only - not financial advice. Research only; Hunch output must not drive orders. Source: 2-year cache replay
(pack labels/features/bars3 + load1m 1-min SIP, TRAIN+DEV only). HOLDOUT never read by this track.*

## Fixed model engine (all configs)
LightGBM 4.7 binary, fixed params: num_leaves 31, learning_rate 0.05, min_data_in_leaf 2000, feature_fraction 0.8,
bagging_fraction 0.5 (freq 1), lambda_l2 10, num_threads 3, seed 7. Rounds R chosen ONCE on TRAIN only
(fit on TRAIN sessions 1..128, validate on the last 30 TRAIN sessions, R in {150, 300, 600}, pick min val logloss on
the M1 direct target) -> 3 TRAIN-only configs.
Features F (all from bars closed <= decision bar b): the 26 live Hunch inputs + tod bucket (0..4) + logpx (log close_b)
+ tick_atr (0.01 / (close_b * atr_pct/100), i.e. one cent in ATR units) + tie20 (share of the last up-to-20 same-day
3-min bars whose close equalled the prior close) + rng_ticks (bar b high-low in cents, capped 200).
Walk-forward: refit at DEV session 0, 30, 60, ..., 300 (11 fits); each fit uses ALL earlier sessions (TRAIN + DEV so
far, locked block absent), uniformly subsampled to <= 2.5M rows (seed 7); predicts the next 30 sessions. No K-fold.

## Target / model configs (scored on DEV with pack/evaluate.py on the M1 label; each = 1 config)
- C1 M1-direct: y = M1 (next 3-min close > close; tie = 0).
- C2 DECOMP: P(tie) model x P(up | not tie) model (direction model trained on non-tie rows, label next_ret > 0);
  p_up = (1 - p_tie) * p_dir.
- C3 COST: as C2 but the direction model is trained only on rows with |next_ret_bp| >= 5 bp (cost-sized move);
  p_up = (1 - p_tie) * p_dir_cost. Also reports direction accuracy on rows with |next_ret| >= 5 bp ("move hit").
- C4 DECOMP-CAL: C2 with Platt recalibration of logit(p_up) fitted on the last 20 sessions of each training window
  (models for that calibration fitted without those 20 sessions).
## Horizon configs (same DECOMP engine; label = close at decision + h minutes > close_b, ties = 0; 1-min SIP via
load1m, carried flat over empty minutes; same guess slots as M1; scored with evaluate.py --labels <my horizon labels>)
- H1 h = 1 min (first minute of the next 3-min bar)
- H5 h = 5 min
- H6 h = 6 min (two 3-min bars, b+2 close)
(M1 = h 3 min is C2.)
## Abstention policies (applied post hoc to the chosen M1 model; each = 1 config; scored on covered rows via evaluate.py)
- A1 global rank by |p_up - 0.5| (evaluate.py coverage curve, 100/50/20/10/5/1%).
- A2 top-K per bar: at each decision timestamp guess only the K symbols with the largest |p_up - 0.5|,
  K = 100 / 40 / 20 / 10 (~50/20/10/5% coverage).
- A3 rank by direction confidence |p_dir - 0.5| (tie-neutral; avoids picking tie-heavy cheap names).
- A4 causal threshold: confidence cut = quantile of |p_up - 0.5| on the last 20 sessions of the training window,
  targets 50/20/10% coverage; realized coverage reported.
- A5 rank by (1 - p_tie) * |p_dir - 0.5| (expected directional edge per guess).
## Selection rule (DEV)
Primary: hit and edge vs subset-own-majority at 100% and 20% coverage, day-clustered t; tie-breaker log-loss skill.
Total pre-registered configs: 3 (TRAIN rounds) + 4 (C) + 3 (H) + 5 abstention policies (x their coverage points) = 15.
Any extra config is added below with a timestamp and counted.
## Addenda
- 07:47 (before any DEV scoring): A4 implemented as threshold = quantile of |p_up - 0.5| over the model's own
  out-of-sample predictions of the previous <= 20 DEV sessions (strictly earlier days; the first DEV day abstains) -
  in-sample training-window predictions would be over-confident. C4 calibration models: the DEV block is predicted by
  the same models used for the calibration fit (fitted on sessions < refit - 20). No change to the config count.
- 07:55 TRAIN rounds check (pred/rounds_check.json): val logloss 150: 0.69086, 300: 0.69102, 600: 0.69178 -> R = 150.
- 08:02 (runtime only, no DEV score seen): CPU is shared (load ~7 on 4 cores; 170 s per fit). Changed for ALL configs:
  refit every 60 DEV sessions (6 refits: DEV session 0, 60, ..., 300), training subsample <= 2.0M rows, 2 threads.
  C4 redefined (no extra fits): Platt recalibration of C2's p_up fitted on C2's own out-of-sample DEV predictions of
  the previous <= 20 sessions (strictly earlier days; the first DEV day is left uncalibrated). Config count unchanged.
- 09:20 POST-HOC addition (after seeing A1-A3/A5 on C2; flagged as post-hoc, counted): A6 = top-K per bar ranked by
  direction confidence |p_dir - 0.5| (combines the per-bar spread of A2 with the tie-neutral ranking of A3),
  K = 100/40/20/10. Running abstention policies on C2 before C3 finished was done to save wall time; if C3 is chosen,
  the policies are re-run on C3 and counted again.
