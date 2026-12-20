# FT2 approach b3_trend — does the SHAPE of the first 15 / 20 sessions predict the next ones?

*Educational only - not financial advice.* Research only: no config / rule / setup change, no orders, no PRs.
LOCKED/ was never opened. R = per trade after LR8 costs (live, run 1, record follows the setup across all accounts incl.
Graveyard, session = active day). Engine: none (live lots only; no simulator number).

## Short answer (plain words)
No. The shape of a setup's first 15 or 20 live sessions — whether it is trending up or down at the end, how deep its
drawdown went, how many green days it had, its worst day, how steady its trades per session were, whether its costs
were drifting — does **not** tell us how its next sessions (up to 33 / 35) will go, on the data we have.
None of these shape measures had a consistent link with the future: every one had a rank correlation with the future
"avg R w/o best day" between about -0.25 and +0.25, and the sign flipped between the session-15 and session-20 calls.
Once the model was cross-validated by family, the shape features were dropped (they made the error worse), and what
is left is essentially "call it REMOVE and predict about -0.07 to -0.23R per trade".

So this approach ties the simple bar "call everything REMOVE" on how often the call is right, and is **worse** than
that bar on how close the predicted avg R is. It never gets a CONTINUE or LEVERAGE setup right. It does NOT meet 96%
and does NOT beat B2.

## How often the call was right / how close the avg R was (TRAIN, leave-one-family-out CV; TEST is scored by synthesis)

| call at | window | setups | this model right | "record so far" (B1) | "call all REMOVE" (B2) | avg R error: model / B1 / B2 | rank corr model / B1 |
|---|---|---|---|---|---|---|---|
| 15 | 16..33 | 10 | 7/10 (70%) | 6/10 | 7/10 | 0.147 / 0.200 / 0.098 | +0.10 / -0.20 |
| 20 | 21..33 | 10 | 8/10 (80%) | 6/10 | 8/10 | 0.150 / 0.245 / 0.111 | -0.15 / -0.44 |
| 15 | 16..35 | 7 | 5/7 | 4/7 | 5/7 | 0.163 / 0.224 / 0.102 | |
| 20 | 21..35 | 7 | 6/7 | 4/7 | 6/7 | 0.130 / 0.257 / 0.091 | |
| 15 | 16..28 | 21 | 17/21 (81%) | 15/21 | 17/21 | 0.170 / 0.246 / 0.162 | 0.00 / -0.25 |
| 20 | 21..28 | 21 | 15/21 (71%) | 13/21 | 15/21 | 0.219 / 0.280 / 0.205 | +0.10 / -0.31 |

Right when truly CONTINUE / LEVERAGE: 0 in every row (like B2). The model is right on every truly-REMOVE setup because it
calls everything REMOVE. Exact 95% CI on 7/10 = 35-93%. On the wider CV set (61 TRAIN setups with >= 21 sessions, future
16..min(33, sessions)) it is right 82% (50/61) — again exactly the share of REMOVE futures.

In plain words: right now, after 15-20 live sessions, about 3 in 4 setups go on to a REMOVE-level future, and nothing in
the shape of the early record separates the 1 in 4 that don't.

## What was tried (128 configurations, all on TRAIN only)
- Training rows: each TRAIN setup with >= k+6 (or k+8) live sessions, features from its first k sessions, target = its
  own future record k+1..min(33, sessions) (61 rows at k15, 39 at k20); also a pooled version using k-3 / k / k+3 as
  extra rows (189 / 112). Labels reproduce labels_train.csv exactly for the panel setups.
- Features: LEVEL (avg R, avg R w/o best day, side); SHAPE (last-5 vs first-10/15 avg R, slope of daily mean R,
  max drawdown per trade, still-under-water at day k, green share, green share last 5, worst day in "typical days",
  day SD, day t, best-day share, log trades/session, trades/session CV, trades/session drift, cost, cost drift).
- Models: weighted ridge (alpha 3 / 10 / 30 / 100, features standardised and clipped, targets clipped at +-0.6) for
  future avg R and avg R w/o best day; intercept-only; a median-shifted variant; a lowered CONTINUE cut (-0.10..-0.06).
  102 + 10 + 16 = 128 configurations.
- CV: leave-one-family-out (group = twins/copies), predictions scored on the 33 / 35 / 28 panels and on all rows.
- Frozen choice (best all-row hit rate, then lowest avg R error): LEVEL-only ridge, alpha 100, exact-k rows,
  median-shifted intercept. Shape features did not survive.

## Files
- `predict.py` — frozen predictor; reads inputs_k15.csv / inputs_k20.csv and the matching open live lots; fits on TRAIN
  setups only; writes `predictions_k15.csv`, `predictions_k20.csv` (setup, split, pred_tier, pred_avg_r, p_remove,
  p_leverage, pred_wo_best, shape_* reference columns) and `preds_score_k15.csv` / `preds_score_k20.csv` in the
  scripts/score.py format (same call for W = 28 / 33 / 35). TRAIN rows in the prediction files are in-sample fits; the
  honest TRAIN numbers are the CV ones above (`cv_preds_train.csv`).
- `feats.py` (shape features, label check), `cv.py` (102-config grid -> cv_results.csv), `med.py` (median variant ->
  cv_results_median.csv), `tau.py` (cut variant), `uni.py` (one-feature correlations), `check.py` (label reproduction).
- Every TEST setup is predicted from its own cut lots plus TRAIN rows only; no TEST row is used for fitting.

## Honest limits
- Tiny panel: 10 TRAIN setups with 33 sessions; CIs span most of 0-100%.
- Survivor effect: setups that last 33 sessions have better futures (TRAIN 33-panel median future avg R about -0.04)
  than the wider set the model learns from (about -0.2), which is why its avg R error is worse than B2's.
- Future windows straddle ARENA-U2 (12-02, -2R per-setup stop), so later sessions run under a tighter stop than the
  early ones; a trend in the early record may simply not carry across that change.
- Replay / shadow were not used here (almost no coverage inside the first 15 sessions for the 33-panel).
