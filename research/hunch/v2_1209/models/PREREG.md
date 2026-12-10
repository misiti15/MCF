# Hunch swarm - track MODELS (model families, cadence, window) - PRE-REGISTRATION

Written 2026-12-10 BEFORE any DEV scoring by this track. Educational only - not financial advice. Research only:
nothing here drives orders. Source label for every number: "2-year cache replay" (pack labels/features/bars3).
HOLDOUT never read.

## Target / scoring
M1 exactly as the pack (next 3-min bar close > bar b close; ties = 0). Scored only with pack/evaluate.py --split DEV.
No other horizon in this track.

## Inputs
- F26 = the 26 current Hunch inputs (features_hunch.parquet), unchanged. Model-level additions only:
  tod dummies (logistic), symbol id (per-ticker intercept in logistic / categorical in LightGBM).
- PX (extension, one config, flagged as a feature change): log close of bar b and tick_atr = $0.01 / ATR$
  (ATR$ = atr_pct/100 x close), from pack bars3 at bar b (known at decision time). Addresses known weakness #1 (ties).

## Walk-forward protocol (all configs unless stated)
Refit at the first DEV session and every K sessions after, on the last W sessions strictly before the refit session
(TRAIN + earlier DEV; locked block absent from the data), uniform random subsample of at most 2.0M rows (seed 0);
model frozen until the next refit; predict every DEV row. Default K = 20, W = 250.

## Configurations (every one scored on DEV and reported; count = 18)
Logistic (batch, sklearn, z-scored with training-window stats, clip +-5, NaN -> 0, + 5 tod dummies + symbol one-hot):
- L1  linear F26, L2 C=1.0
- L2  "GAM-lite": each F26 input as 10 training-quantile bins one-hot (plus NaN bin), + tod + symbol, L2 C=0.1
- L3  L2 refit every 5 sessions
LightGBM (binary, lr 0.05, 300 trees, num_leaves 31, min_data_in_leaf 2000, feature_fraction 0.8, bagging 0.8/1,
lambda_l2 1.0, seed 0):
- G1  F26
- G2  F26 + symbol categorical
- G3  G2 + PX
- G4  best of G2/G3 (by DEV edge) with K = 5 (weekly)
- G5  best of G2/G3 with K = 1 (daily)  [run if compute allows; reported either way]
- G6  best of G2/G3 with W = 60
- G7  best of G2/G3 with W = 120
- G8  best of G2/G3 with W = all prior sessions (expanding)
- G9  best of G2/G3, more regularized: num_leaves 15, min_data_in_leaf 10000, 500 trees, lr 0.03
Online (step-by-step as live: update on the previous 3-min step, then predict; started at TRAIN start):
- O1  pooled online logistic on F26 + tod + per-ticker intercept, AdaGrad (lr 0.05) with exponentially forgetting
      scaler (half-life 20 sessions)
- O2  online logistic on 10-quantile binned F26 (bin edges from the first 20 TRAIN sessions) + tod + per-ticker
      intercept, AdaGrad lr 0.05
Ensembles / recalibration (built on the chosen G* = best G config by DEV edge):
- E1  mean of logits of G* and the best L/O model
- E2  G* + per-symbol intercept shift re-estimated daily from the prior 20 sessions (delta_s = logit(ybar_s) -
      logit(mean p_s) on those rows; past rows only)
- E3  G* + global Platt recalibration refit daily on the prior 20 sessions' predictions and outcomes

## Selection rule (fixed now)
Chosen model = highest DEV edge (hit - base) among configs with DEV log-loss skill > 0 and day-t > 2; ties within
0.03 pp broken by log-loss skill. Also reported: DEV-a (2025-09..2026-03) and DEV-b (2026-04..2026-11-10) edges,
coverage curve 100/50/20/10%, ECE, fit time and per-cycle predict time. Live-cadence check: a 3-min cycle predicts
~200 rows; retraining happens offline after the close.

## ADDENDUM 1 (written 2026-12-10 ~08:45 UTC, AFTER scoring L1, L2, O1, O2, G2 and reference R1 on DEV; before scoring
anything below). Disclosed as post-hoc: L1 (batch linear logistic) leads, so cadence / window are also tested on it.
Counted in the total (new total = 18 + 4 = 22 model configs, + 1 reference R1 = per-symbol trailing up-rate, no features).
- L4  L1 with K = 5 (weekly refit)
- L5  L1 with W = 60
- L6  L1 with W = all prior sessions
- E4  mean of logits of L1 and O1
Compute note: under the shared-CPU load a G2-sized refit took ~170 s (23 s unloaded); G5 (daily, 301 refits) runs only
if load allows. The selection rule is unchanged.

## ADDENDUM 2 (written ~10:20 UTC, AFTER scoring E1 = G2+L6 (+0.646 pp) and E4 = L1+O1; before scoring E5).
Post-hoc, disclosed: E1 used L6 as "best L/O model" (L6 +0.590 > L1 +0.584 > L4 +0.566 > O1; L3 still running).
- E5  mean of logits of G2, L6 and O1 (three families: trees, batch linear, online linear)
Total = 23 model configs + 1 reference (R1). Selection rule unchanged (E5 competes under it).

## ADDENDUM 3 (written ~11:00 UTC, AFTER scoring G9 (+0.562 pp, better than G2 +0.508) and E5 (+0.672); before scoring E6).
Post-hoc, disclosed: G2 looks over-fitted relative to the more regularized G9, so the 3-family ensemble is re-built on G9.
- E6  mean of logits of G9, L6 and O1
Total = 24 model configs + 1 reference (R1). Selection rule unchanged.
