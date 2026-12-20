# Synthesis pre-registration — 2 ensembles (fixed 2026-12-20, before any ensemble is scored on TRAIN or TEST)

*Educational only - not financial advice.*

Members: only approaches that passed the leak check AND have out-of-group TRAIN predictions to check them on:
b1_shrink (backtest prior + shrunk live), b3_trend (ridge on the live level), b5_peer (3 nearest TRAIN peers).
b2_replay_anchor and b4_ml are leak-free but have no saved per-setup out-of-group TRAIN predictions; b6_bands was
worse than "call everything REMOVE" in nested CV. They are left out (decided before scoring).

- **E1 "majority + blended avg"**: tier = majority vote of b1/b3/b5 (no majority -> REMOVE);
  predicted avg R = plain mean of the three predicted avg R.
- **E2 "any dissent keeps it"**: tier = CONTINUE if b1 OR b5 calls a non-REMOVE tier (LEVERAGE only if both say
  LEVERAGE), else REMOVE; predicted avg R = same mean as E1. This is the one ensemble that tries to catch good setups.

Both are fixed rules (no fitted weights), so configurations tried = 2. Both are reported on TRAIN out-of-group
predictions (10-setup >= 33 panel, plus the 28 / 35 panels) and then scored ONCE on TEST with
`shared/scripts/score.py --labels LOCKED/labels_test.csv`, at k = 15 and 20, W = 28 / 33 / 35.
Headline: TEST, k = 15, W = 33 (k = 20 beside it). Useful only if it beats B2 ("call everything REMOVE").
