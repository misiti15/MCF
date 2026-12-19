# Shadow + early live as predictors (factory study, 2026-12-18 data)

*Educational only - not financial advice.* Sources: **Live** (journal run 1, all 10 accounts, identical signals once) and
**Shadow** (run kind "shadow", mode of_live / only, fills B), 2026-10-06..2026-12-18. R = LR8 after costs
(`cost_r_lr8`). No simulator written; no locked-block data read. Rule changes inside the window that affect R:
LR8 cost basis 11-12 (re-costed here, one basis), ARENA U2 rulebook 12-02 (-2R per-setup latch everywhere truncates
some later days), shadow started 11-17. Scripts: load.py, a_shadow.py, b_seq.py, b_eval.py, c_kill.py, d_rel.py.
Configs tried: 5 estimators x 18 (mode,k,H) cells; 8 kill rules x 15 cells; 6 split-half sizes.

## (a) Shadow vs live (same accounts, same days, 11-17..12-18)
- 21,844 live lots vs 27,180 shadow of_live lots. 78.8% of live lots matched by a shadow lot (same account/setup/
  symbol/side/day, decision minute +-1); 36.8% of shadow lots are extra (mostly trades live could not take: slots,
  buying power, caps).
- Matched pairs (17,184): shadow - live = **-0.047R mean** (median -0.027, day-clustered t -10.9), trade corr 0.973.
  Shadow is pessimistic, as fills B intended (expected -0.02..-0.03; actual a bit more).
- Extra shadow lots average -0.187R vs matched -0.183R: the reps live could not take look like the ones it took.
- Per setup (229 setups, >= 10 lots in both): shadow avg R vs live avg R Pearson **0.966**, Spearman 0.959, same
  sign 94%. Over the SAME window shadow is close to a substitute for live, after a +0.047R correction.
- But neither predicts the NEXT window: 11-17..12-03 record vs live 12-04..12-18 (88 setups, >= 20 later lots):
  Spearman live -0.02, shadow -0.03, pooled -0.02; sign right 49-51%. (a_predict_window2.csv)
- Shadow-only ("only") setups: 36 setups, 494 lots, -0.38R; 11 later went live, results mixed (too few to score).

## (b) Sequential learning from early live trades
Estimators: simple avg, C3-BAR2 shrunk (n/(n+150)*avg + 150/(n+150)*(-0.10)), family/side prior (time-honest: other
setups' trades before the cutoff), empirical-Bayes (iid and day-clustered SE; tau = 0.111R day-clustered).
Targets: next 50/100 lots starting the day after the k-th lot; or next 10 active days after the first k days.
- Rank correlation with the future is **~0 at every k** (k = 5..100 lots, 1..10 days): Spearman -0.25..+0.20,
  mostly -0.1..+0.05 (b_predict_accuracy.csv). Shrinkage cuts MAE (0.47 -> 0.20R) only by pulling toward the
  (negative) average, not by ranking.
- 4-class accuracy (amazing >= +0.10 / viable 0..0.10 / weak -0.10..0 / kill < -0.10): best 0.47-0.56 (family prior or
  EB-clustered) vs **0.56-0.64 for "always say kill"**. Sign accuracy 0.70-0.80 = the base rate (70-80% of setups
  are negative over the next 50-100 lots).
- Why: split-half reliability of a setup's avg R is ~0 even inside the same period (odd vs even days, Spearman
  -0.23..-0.04 for 3-15 days per half; d_reliability.csv). Day-clustered SE of avg R ~= 0.61/sqrt(active days)
  (1.7x the iid SE), against a true between-setup spread tau <= 0.11R. Sign accuracy vs truth reaches ~80% only near
  60 active days (tau 0.11), ~90 days for 78% if tau is 0.08. **80-90% accuracy on 4 classes is not reachable from
  live trades within a quarter; trade counts barely help because lots cluster by day.**

## (c) Early kill rules (c_kill.py, c_kill_rules.csv)
- Avg-based kills (avg < 0, < -0.10, < -0.25, C3 shrunk < -0.10, EB < -0.10) at any k: "right" 62-85%, i.e. no
  better than the base rate, and they kill **40-87% of later winners** (e.g. 5 days, avg < -0.10: 26 of 37 winners).
- Day-clustered t kills are the only ones that beat the base rate:
  - 8 active days, day t <= -1.5 (= FOOTRACE core): fires 23%, right 87% (base 75%), kills 3 of 25 winners (12%), 2 of 13 amazing.
  - 10 active days, day t <= -1.5: fires 27%, right 91% (base 75%), 2 of 21 winners, 0 of 9 amazing.
  - 10 days, avg < -0.10 AND day t <= -2: fires 14%, right 92%, 1 of 21 winners.
  - At 3-5 days: right 74-79% (barely above base), 8-23% of winners killed.

## What this means for the factory
1. Shadow is a faithful (slightly pessimistic) mirror of live on the same days: a source-weight case for shadow lots
   (bias-corrected +0.047R) is supported. It multiplies lots, not independent days, so it speeds things modestly.
2. The binding limit is independent DAYS, not trades or source. Only many-day sources (2-year replay/backtest,
   if calibrated) can approach "live-equivalent"; early live cannot classify winners.
3. Asymmetric gate: kill fast on day-clustered evidence (>= 8-10 active days, day t <= -1.5/-2, ~90% right, ~10%
   false kills); never kill or promote on avg R alone before ~15+ days; promotion needs long records.
