# FASTVAL r1 "pairlearn" — pre-registration (written 2026-12-22, before any score of the correction layer)

*Educational only — not financial advice. Research only: no orders, config, setup or exit changes, no PRs. Locked
block 2024-11-01..2025-02-28 never read. Nothing written in /home/user/MCF.*

## Idea
Paired-error learning: the fast engine (Session replay, as-traded, calibrated, `rruns/aslive`, 9 accounts, 23 sessions
11-17..12-17) differs from live in learnable, mostly systematic ways (fill +0.03R optimism, ETB lookup, account-book
divergence, extras). Learn those differences on the 16 CALIBRATION setups' paired trades and apply them as a
correction layer to the replay output of any setup. Nothing is re-simulated from bars; the correction layer is pure
post-processing (seconds), so its speed = replay speed + correction.

Inputs (all already on disk): replay trades of ALL setups per account-session (16,117 lots, 244 setups), the replay's
what-if outcomes for signals it skipped (31,917; R re-costed LR8 per share), replay signals, live journals
(`scratchpad/prim`, run 1) for market-state lookups, the baseline live trades/signals.

## Leakage rules
- Every learned piece (gap model, extra classifier, thresholds) is fit on CALIBRATION setups only.
- Market-state lookups from the live journal (symbol-day ETB status, account halt time) use journal rows of every
  setup EXCEPT the 8 hold-out setups. Account halt time is an account-level fact (it includes the hold-out setups'
  R in that account; labelled "journal halt" and reported separately — config H1).
- Hold-out scored ONCE, with the single configuration selected on calibration, both scopes.

## Configuration grid (all counted and reported, calibration scores)
- **A. Per-trade R correction** r' = r_replay − ĝ(x) − m, m = 0.005R fixed (deliberately conservative, owner
  "underestimate"). ĝ fit on calibration matched pairs (scorer matching rule). A0 none (m=0 too), A1 constant mean gap,
  A2 cell means by pred exit_reason × side × source, A3 ridge on features, A4 gradient boosting on features.
  Features (pred side only, known without live): exit_reason, side, source (trade / what-if), spread_bps, stop distance
  bps, log price, minute of day, hold minutes, mfe_r, mae_r, account, same-account entries in the same minute
  (crowding). Choice: lowest leave-one-setup-out (LOSO) mean |per-setup matched bias| on calibration; a simpler model
  wins ties within 0.002R.
- **B. Shortability lookup**: B0 none; B1 drop replay short lots where the journal logged an ETB / split-tape skip for
  that symbol that day and no non-hold-out live short entry in that symbol that day; B2 = B1 + re-admit replay
  ETB-skipped short signals (what-if outcome, A-corrected) where a non-hold-out live short entry in that symbol occurred
  within ±30 min.
- **C. Account book re-simulation** (per-setup −2R latch on corrected R, active in Primary from 10-20 and every account
  from 12-02): C0 replay's own book; C1 re-run the latch on closed corrected R over replay lots + latch-skipped what-ifs
  in time order; C2 = C1 with open marks (linear path from entry to exit R).
- **H. Account halt**: H0 replay's own; H1 journal halt time per account-day (drop lots after it, re-admit
  halt-skipped what-ifs before it).
- **D. Extra-lot filter**: logistic P(pred lot has no live match) on calibration (LOSO probabilities for selection);
  D0 none, drop when p > τ for τ ∈ {0.5, 0.6, 0.7}.
Grid = 5 A × 3 B × 3 C × 2 H × 4 D = 360 configurations max; A is chosen first on its own criterion (5 configs), then
B×C×H×D (72) are compared at the chosen A. Selection objective on calibration / scope all: maximise
match − extra − 2·|R bias| ... specifically J = match − extra (B1 discordance), tie (within 0.5 pt) → lower |R bias|,
then fewer components.

## Viability bar (as given, scorer `baseline/score_method.py`)
B1 match ≥ 95% and extra ≤ 2%; B2 |R bias| ≤ 0.01R and CI lower ≤ 0; B3 setup Pearson ≥ 0.9 and sign ≥ 90%;
B4 60 sessions ≤ 1 h. Reported for hold-out/all and hold-out/clean (plus calibration for context).

## Speed
Correction-layer wall time measured here; engine time from `baseline/tools/replay_aslive_seconds.csv`
(fit 643 s + 27 s × setups per account-session). Reported per setup over 60 sessions at batch sizes 1, 20, 40.

## Sessions needed for a NEW setup (pre-registered formula)
σ_day = per-session SD of a setup's live day-mean R; σ_d = per-session SD of the paired day difference
(corrected replay day mean − live day mean); τ = SD across setups of the corrected setup-level bias (unexplained
setup-specific bias). 20 live sessions give Var = σ_day²/20. Corrected replay over K sessions, with the setup's bias
learned from m live paired sessions: Var = σ_day²/K + min(τ², σ_d²/m). m needed for K = 60 and K = 120, and the K
where replay alone (m = 0, Var = σ_day²/K + τ²) matches 20 live sessions (if any). Medians over calibration setups
(τ, σ_d), checked on hold-out.

## Addendum — deviations, disclosed (the selection below was fixed in scripts/final.py before the hold-out was scored; this text was written up just after that single hold-out score)
- A chosen by the LOSO rule: **A1 constant** (LOSO mean |setup bias| 0.0282 vs A0 0.0373, A2 0.0323, A3 0.0298,
  A4 0.0310). Gap constant fit on all calibration pairs = 0.0309R, plus the fixed 0.005R margin.
- C1/C2 (re-admitting latch-skipped what-ifs) raised extras to 24-32%: live DID latch those (mostly the open-mark
  latch, which a linear mark path misses). Two one-way variants were added post hoc and counted: **C3** keep the
  replay's own latch, only add latching from corrected closed R; **H2** drop lots after the journal halt time, no
  re-admission. Grid run: B{0,1,2} × C{0,3} × H{0,2} × D{none,0.5,0.6,0.7} = 48 (plus the first 18-config B×C×H grid).
- Configurations evaluated on calibration: 5 (A) + 18 + 48 = 71 (68 distinct).
- Selected by J = match − extra (calibration / all): **A1-B2-C3-H0-D0.6** (J 0.779 vs 0.764 for A1-B1-C0-H0 and
  0.708 for A1 alone). The D classifier for the hold-out is refit on all calibration lots, τ = 0.6.
- Hold-out scored once with that configuration (`out_holdout_scores.json`). Component ablations on the hold-out
  (`out_holdout_ablation_posthoc.json`) were run AFTER, as diagnostics only, and select nothing.
