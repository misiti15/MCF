# Hunch v2 ship bar (pre-registered before any HOLDOUT score)

Educational only — not financial advice. Research only: Hunch output never drives orders.

Written 2026-12-10 ~08:05 ET by the Ship agent, BEFORE any holdout prediction file was scored. No holdout label has
been read by any agent so far (only the label file size / up share was reported by the pack builder).

## What is scored (once each, pack/evaluate.py --split HOLDOUT --ship)
HOLDOUT = 2026-11-11..2026-12-09, 20 sessions, 200 symbols, M1 label (next 3-min close > this close; tie = 0).
Source: "2-year cache replay" (SIP 1-min cache to 12-03 + Alpaca SIP fetch 12-04..12-09).

1. NEW = skeptic's CMB2 = sigmoid(mean(logit p13, logit C5)), equal weights.
   - p13 = features-micro frozen final/gbt_final.npz + lr_final.npz (fitted on the 240 sessions to 2026-11-10).
   - C5 = features-context logistic, fitted ONCE on the 250 sessions before 2026-11-11 (<= 1.0M-row subsample,
     seed 0), frozen for the 20 holdout sessions (matches its every-20-session refit protocol).
   - Pre-chosen abstention coverage: top-K per bar by |p_up - 0.5|, K = 40 (~20%); K = 20 (~10%) reported too.
2. CURRENT Hunch = pack/baseline_current.py online walk-forward continued straight through the holdout
   (live p_pooled = pooled:logreg and live p_own = ticker:logreg; pooled:gbt reported for reference only).
   Same top-K-per-bar subsets scored for the current learners.

## Ship bar (ALL must hold; else no ship)
- A. HOLDOUT 100%-coverage edge (hit − ex-post majority base rate) of NEW > the edge of the BETTER of live
  p_pooled and live p_own (stricter than comparing with p_pooled alone).
- B. Edge of NEW > 0 at 100% coverage, OR > 0 vs the covered subset's own majority at the pre-chosen
  abstention coverage (top-40 per bar).
- C. HOLDOUT log loss of NEW <= the log loss of the better (lower) of live p_pooled / p_own (not worse).
- D. Day-clustered t of NEW's daily edge (evaluate.py `day_t`) >= 1.0 at 100% coverage (or at top-40 per bar,
  if B is met only there).

No other model, weight or coverage will be scored on the holdout. Every number will be reported, pass or fail.
If the bar is not met: no PR; report what came closest and what to try next.
