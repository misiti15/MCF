# PREREG — accel r1 / wild (written 2026-12-22 BEFORE any scoring)

Educational only — not financial advice. Source: Live (run 1) trades from accel/truth (LR8 R after costs).
Only data shapes (columns, mfe coverage, family counts) were looked at before writing this.

## Two measured ideas
**M1 NEIGHBOUR POOL (empirical-Bayes prior from parameter neighbours).** Early estimate after k active sessions =
 w*own + (1-w)*prior, w = n_trades/(n_trades + tau). prior = trade-weighted avg R of FIT-part setups in the same
 neighbourhood, hierarchy: (family, side, GEN first-feature token for GEN) -> (family, side) -> side -> global, first
 level with >= 3 fit setups. For a fit-part setup its own parent group is left out. tau chosen on fit part by
 grid {25, 50, 100, 200, 400} maximising Spearman(est, forward avg R) (5 configs).
**M2 COMMON-DAY CONTROL VARIATE.** f(d, side) = mean over all OTHER setups (other parent groups) of the same side
 active on day d of their per-session mean R. Setup early estimate = mean_k(x_d) - beta_side*(mean_k(f) - Fbar),
 Fbar = mean f over all sessions from 10-06 to the setup's k-th active day (causal). beta_side = pooled
 within-setup OLS slope fitted on FIT-part setups' early windows only (1 config).
**M1+M2 combo** = M1 applied to the M2-adjusted own estimate, own measured in day-mean units (1 config, tau reused from M1).
Baselines: raw early avg R per trade; raw mean of daily means; naive rule (avg<=0 AND w/o best<=0).

## Evaluation
- By-setup hold-out: score only TEST-part setups (split.json); everything fitted on FIT part.
- k in {3, 5, 8} active sessions (setup's all-account daily record). Units: setups with >= k + 8 active sessions in
  total; early = first k active sessions, forward = all later sessions (no overlap).
- Labels: forward avg R per trade (continuous); fwd_BAD = forward avg <= 0 AND forward avg w/o best day <= 0.
- Metrics: Spearman(est, forward avg R); AUC(est -> fwd_BAD); matched-error kill: threshold set on FIT part so the
  share of fwd-not-BAD setups flagged equals the naive rule's share on FIT; report BAD caught / not-BAD wrongly
  killed on TEST. Bootstrap (2,000, by setup) CI of the Spearman / AUC difference vs raw.
- Out-of-time check: early window inside < 12-02 (all parameters fitted on < 12-02 data of FIT-part setups only),
  forward = 12-02..12-21 record (>= 5 active there), scored on TEST-part setups; also on ALL setups (labelled, since
  fit-part setups then share the fit period - by-time hold-out only).
- FIRM only if the improvement over raw holds on the by-setup hold-out with CI excluding 0 or at matched error the
  catch count is higher, AND the OOT check does not reverse it. Error stated as wrongly killed not-BAD.
- Configs counted: tau grid 5 + M2 1 + combo 1 + 3 k values.
