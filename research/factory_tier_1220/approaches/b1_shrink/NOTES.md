# FT2 approach b1_shrink — shrink the first 15/20 live sessions toward a backtest prior

*Educational only - not financial advice. Research only: no config / rule / setup change, no orders, no PRs.
LOCKED/ never opened; locked 2024-11..2025-02 block never read. R = LR8 R per trade after costs; session = active day.*

## What it does (plain words)
Guess a setup's average R per trade over its next sessions (k+1..33) like this:
1. **Starting guess (prior):** for a short with a 2-year backtest rerun: about 0.052 + 2.15 x backtest avg R, capped at
   +0.05R. For longs (the fitted backtest slope came out negative, so clipped to 0): a flat -0.135R. No backtest: the side's
   average future (-0.09 short, -0.12 long). Fitted on TRAIN setups only.
2. **Nudge by its own live record:** the first-k record with its best AND worst session left out ("trimmed"), weighted
   days / (days + 233): **about 6% at 15 sessions, 8% at 20.** (tau = 0.04R, chosen by cross-validation.)
3. **Call:** expected "w/o best day" = guess - 0.089 (TRAIN median gap). REMOVE if <= -0.05; LEVERAGE if > +0.03 and guess > 0;
   else CONTINUE. p_remove / p_leverage use the CV error spread (0.16R at k15, 0.21R at k20).

## How it was chosen
- Training data: every TRAIN setup with >= k + 8 live sessions, future = sessions k+1..min(33, last) (k15: 54 setups,
  29 groups; k20: 21 setups, 13 groups). The 10 TRAIN setups with >= 33 sessions match labels_train exactly.
- Leave-one-group-out CV (twins/copies held out together). **Configurations tried: 304** = 5 priors (constant, side,
  composite_1219 fixed backtest map, fitted short-backtest line, fitted both-side line) x 5 live stats (avg, w/o best day,
  w/o top 2, trimmed, avg/wo mix) x 6 tau (0.02..1.0 = live only) x 2 k, + 4 k20 checks with the prior fitted on the
  k15 rows. Picked: both-side backtest line, trimmed live, tau 0.04 (top CV hit rate at k15; the top ~10 are within one
  setup of each other). For k20 the prior is fitted on the k15 rows (k20 had only 21 rows; fold-fitted priors overfit:
  MAE 0.237 vs 0.180 pooled).

## CV results inside TRAIN (not TEST; same scorer as everyone)
| call | setups | right calls | right when truly REMOVE | right when truly CONTINUE / LEVERAGE | avg R error | rank corr |
|---|---|---|---|---|---|---|
| k15, all 54 rows | 54 | **83%** (45) | 44/44 | 1/8 CONTINUE, 0/2 LEVERAGE | 0.134 | +0.10 |
| comparison: "call everything REMOVE" | 54 | 81% | 44/44 | 0/10 | 0.135 | n/a |
| comparison: record so far (B1) | 54 | 72% | | | 0.198 | -0.13 |
| k15 -> 33 panel | 10 | 70% (7) | 7/7 | 0/3 | 0.111 | +0.31 |
| k20 -> 33 panel | 10 | 80% (8) | 8/8 | 0/1, 0/1 | 0.127 | +0.01 |
| k20, all 21 rows | 21 | 76% | 16/16 | 0/5 | 0.180 | +0.24 |
(B2 on the scorer uses the in-sample TRAIN median, so its 0.098 / 0.111 avg R error on the 33 panel is slightly flattering.)

## Honest read
- **It ties "call everything REMOVE", it does not beat it.** On the 33 panel every call is REMOVE (= B2). The one extra
  right CONTINUE call in 54 rows is one setup. Telling CONTINUE apart from REMOVE: AUC 0.54 at k15, 0.46 at k20 (0.5 = coin).
- **The first 15-20 live sessions carry almost no information about the next 13-18** in this window: the CV picked a
  6-8% live weight; live-only (tau 1.0) and today's C3-BAR2 score both rank the future backwards (rho -0.13 / -0.14).
  What it does improve over the record so far: avg R error (0.13 vs 0.20) and rank order (slightly positive vs negative).
- Every non-REMOVE call (9 at k15, 2 at k20, all shorts) comes only from the backtest cap (+0.05R), with p_remove ~0.46-0.49:
  genuine coin flips, not confident CONTINUE calls. Nothing is called LEVERAGE.
- 96% is not reachable on this panel with this approach; 6 TEST setups could not confirm it anyway (6/6 CI 54-100%).
- Short-backtest slope (2.15) is fitted on ~30 shorts and is noisy; future windows straddle ARENA-U2 (12-02, -2R stop).

## Files
predict.py (frozen; reads inputs_k15/k20.csv, split.csv, live_lots_open_k15/k20.parquet) -> predictions_k15.csv,
predictions_k20.csv (setup, pred_tier, pred_avg_r, p_remove, p_leverage + diagnostics) and preds_score_k15/k20.csv
(scorer format, same call for W = 28 / 33 / 35). research.py / research_k20pool.py = CV grid (cv_grid.csv, cv_k20_pooled.csv),
cv_preds_train_score.csv = CV predictions scored with shared/scripts/score.py on labels_train.
