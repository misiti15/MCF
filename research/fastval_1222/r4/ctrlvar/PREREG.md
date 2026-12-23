# FASTVAL round 4 / CTRLVAR — pre-registration

*Educational only — not financial advice. Research only: no orders, no config / setup / exit changes, no PRs, nothing
written in /home/user/MCF. The locked block 2024-11-01..2025-02-28 is never read (the factor fetch skips it).
Written 2026-12-23 BEFORE any adjusted score, SE or forward metric was computed (only the raw factor data fetch ran).*

Question: does removing the common, observable part of each session's R (market day + what the owner's top-traded
baseline panel did that day) shrink the noise in a setup's avg R enough that verdicts need fewer sessions, and does the
adjusted score predict a setup's LATER live verdict better than the raw score? Noise, not replay bias.

Data sources (owner glossary): **Live** = journal run 1, all 10 accounts incl. Graveyard, baseline/_all_live.parquet,
2026-10-06..12-21, LR8 via with_cost_r. **Session replay** = r1/livepath/replay_all_lots.parquet (calibrated as-traded,
11-17..12-17), frozen VA r - 0.036R. **FASTSIG** = r3/walkfwd/runs (v1.1, P1, O2; 779 lone setup-sessions on 23 faithful
sessions). Factor data = Alpaca daily bars (800 most-traded live symbols + SPY/QQQ/IWM + 11 sector SPDRs) and SPY 5-minute
bars, GET only, ranges 2024-01-02..2024-10-31 and 2025-03-03..2026-12-21.

## Step 1 — factors (per session d)
- F1 SPY open gap % vs prior close; F2 SPY drift 09:30-09:50 % (open of 09:30 5-min bar -> close of 09:45 bar);
  together = the c3score 09:50 day-type tag in continuous form.
- F3 SPY return 09:50 -> close %.
- F4 gap breadth = share of universe gapping > +1% minus share < -1%.
- F5 up/down breadth = share closing up minus share closing down (close vs prior close).
- F6 sector dispersion = cross-sectional SD of the 11 sector SPDRs' open->close returns.
- F7 PANEL = trade-weighted same-day mean live R of the BASELINE PANEL (the 24 top-traded setups in baseline/setups.csv,
  good and bad) on the target's SIDE, leaving out the target's own family (VERDICT lib.fam) and the target itself.
  Days with no such panel lot -> F7 at its centre (no information).
- Centres / scales: F1-F6 from the history 2024-01-02..2024-10-31 + 2025-03-03..2026-10-05 (factors only, NO setup R
  from the 2-year history). F7 centre/scale = panel mean/SD over live sessions up to the decision date (in-sample step 2:
  10-06..12-21). Factors are standardised by those scales.
- Factor sets (all reported): MP = F1-F7 (PRIMARY); M = F1-F6; P = F7 only; DT = MP with F1/F2 replaced by the 09:50
  day-type dummies (gap-up, gap-down, drift-up, drift-down; bands +-0.30% / +-0.20% as c3score.day_type).

## Step 2 — adjusted score and SE cut
Per setup, on its active days: y_d = mean R of its lots that day, weight n_d = lots. Ridge regression
y_d = a + b'x_d with penalty lambda * mean(n_d) * ||b - b_fam||^2; b_fam = the same pooled over the setup's family
(within-setup demeaned), shrunk to the side-level pooled beta with fixed lambda_f = 20; side beta ridge 1.
**Adjusted avg R = raw avg R - b' * xbar_w** (xbar_w = lot-weighted mean of the centred factors over its days).
lambda in {2, 5, 10, 20, 50, inf (= family beta)} selected ONCE on the selection set (below), days <= 12-03, by the
lowest pooled leave-one-day-out weighted residual MSE. Frozen for everything after.
SE: day-clustered bootstrap (B = 200, resample active days, refit b with b_fam held) of raw and adjusted avg R.
SE cut = 1 - SE_adj / SE_raw, per setup with >= 10 active days; report median and pooled (sum-of-variance) cut, per
family, for Live, Session replay and FASTSIG. Sessions needed for the same SE = G * (SE_adj/SE_raw)^2, shown for the
15- and 20-session C3 standards.

## Step 3 — forward test
D in {2026-11-26, 2026-12-03, 2026-12-10}. Rows = (setup, D) with >= 5 live lots <= D, >= 10 live lots and >= 3 live
sessions after D (to 12-21). All betas, family betas and the F7 centre use data <= D only.
Predictors: (a) raw live <= D: m, s = day-clustered SE (floor 0.05R). (a*) adjusted live <= D: m_adj,
s = day-clustered SE of the residual terms (floor 0.05R). Secondary (c*) = walkfwd c2 pooling with ADJUSTED Session
replay (replay betas fit on replay <= D, frozen VA, tau per family from round 2) vs (c) the same with raw replay.
Targets (live, forward, raw): T1 avg R w/o best day over D+1..12-21 > 0 (PRIMARY); T2 FOOTRACE keep on the full record;
T3 C3-BAR2 shrunk > 0 on the full record; T4 Spearman with post-D avg R. Secondary target: T1 on ADJUSTED post-D R.
p = Phi(kappa*m/s), kappa per predictor in {0.25, 0.5, 1, 2} by min T1 Brier on selection rows. False PASS = p > 0.5 and
T1 false, share of live-bad rows.
Selection set (all tuning): GEN-family setups not in round-2 WIDE / baseline OLD8, data <= 12-03 for lambda and the
stopping rule; their rows are the selection rows in step 3. Everything else is scored once. OLD8 hold-out reported as a
subset row and scored with baseline/score_method.score_setup_level.
Day-clustered bootstrap: B = 500 resamples of sessions 10-06..12-21 (betas refit each draw).

**PASS TEST:** pooled live SE cut (step 2, scored setups) >= 30% AND dAUC(a* - a) on T1 with 95% CI lower bound > 0
AND false-PASS(a*) <= false-PASS(a). Otherwise stated plainly as a fail.

## Step 4 — sequential stopping (simulated on real live session paths)
Every setup with >= 3 active live sessions. After each active session t: adjusted m_t (betas <= t), s_t =
sqrt(max(se_t^2, 0.25^2 / G_t)). Family prior (empirical Bayes, OTHER setups' adjusted records with >= 5 active days,
data <= t): mu_f, tau_f^2 = max(var - mean se^2, 0.02^2); family with < 4 such setups -> same-side pool; none ->
N(-0.05, 0.10^2). P_t = posterior P(true avg > 0).
Rule: after >= n_min sessions kill if P_t < p_k; advance if P_t > p_a; else continue. Grid n_min {3,5,8} x p_k
{0.05,0.10,0.20} x p_a {0.80,0.90,0.95} = 27, for three scores: adjusted+prior (PRIMARY), raw+prior, adjusted flat.
Selection: GEN selection setups, paths and truth truncated at 12-03; maximise correct - 2*falsePASS - 2*winners_killed,
ties -> fewer slot-sessions. Then scored once on all other setups to 12-21.
Truth of a verdict at t: later live (after t) avg R w/o best day > 0, needs >= 3 later sessions and >= 10 later lots;
else unjudged. Compare with fixed rules: FOOTRACE-EXIT (first t meeting it); C3-BAR2 advance (n >= 30, G >= 15, w/o best
> 0, green >= 50%, shrunk > 0, best-day share < 50%; non-overlap NOT modelled); fixed verdict at 15 days / 30 trades
(sign of w/o best); KILL-EVERYTHING at session 1. Report: live slot-sessions (setup x account x date) per correct
verdict, false-PASS rate, winners lost (best-day share, day t), R freed (minus later live R of killed setups).
Every kill / advance use is a rule-24 / 26 guardrail item (early-kill / replay verdicts) needing the owner's yes.

All configurations are counted and reported. Bars restated: B1 = forward-verdict agreement (T1 AUC/Brier vs raw live),
B2 = level shift of the adjusted score (adj - raw) and its sign vs later live, B3 = forward Spearman / sign, B4 =
sessions-to-verdict and compute per new setup.
