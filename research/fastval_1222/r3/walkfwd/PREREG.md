# FASTVAL round 3 / WALKFWD — pre-registration

*Educational only — not financial advice. Research only: no orders, no config / setup / exit changes, no PRs, nothing
written in /home/user/MCF (read-only git show / ls-tree / archive only). The locked block 2024-11-01..2025-02-28 is
never read. Written 2026-12-22 BEFORE any forward score was computed.*

Question: does fast evaluation (Session replay / FASTSIG, corrections frozen from rounds 1-2) give CORRECT LIVE
VERDICTS SOONER than waiting for live, and would a fast pre-filter on the generator's real stream have freed testing
slots without killing winners? Judged on LATER live sessions only (forward), never on the same sessions.

Cost basis: LR8 everywhere (live = baseline/_all_live.parquet, run 1, all 10 accounts incl. Graveyard; replay /
FASTSIG lots built with mcf.costs LR8 as in rounds 1-2). Every number is labelled Live / Session replay / FASTSIG.

## Step 1 — walk-forward decision value (Session replay, files on disk, no new runs)
Decision dates D in {2026-11-26, 2026-12-03, 2026-12-10}; secondary D0 = 2026-11-16 using the livecal replay
11-02..11-16 (per-setup aggregates only, research/replay_cal/heldout; row reported separately, not in the pass test).
Outcome window: live D+1..2026-12-21.

Rows = (setup, D) with >= 5 live lots on or before D, >= 5 replay lots in 11-17..D, >= 10 live lots and >= 3 live
sessions after D.

Predictors (each gives an estimate m of the setup's true avg R and a standard error s):
- (a) LIVE: live lots up to D (all accounts). m = avg R; s = day-clustered SE (floor 0.05R).
- (b) REPLAY: Session replay lots (r1/livepath/replay_all_lots.parquet, cover-restricted) 11-17..D, corrected with the
  frozen VA (r - 0.036R). s = sqrt(tau^2 + day-clustered SE^2), tau = round-2 per-family tau (VERDICT random effects;
  GEN 0.075R, other families the WIDE value 0.029R when a family has none).
  Secondary (b-Q): frozen NBBO touch re-pricing (VERDICT VQ, d_e 30 s, flatten 15:55:57, k_x 0.5 bps, 3% guard),
  no constant. Reported, not in the pass test.
- (c) POOLED: inverse-variance (random-effects) combination of (a) and (b): m = (m_a/s_a^2 + m_b/s_b^2)/(1/s_a^2+1/s_b^2).
  (c1) as written; (c2) = the same but replay sessions that are ALSO live sessions of the setup are dropped from (b)
  (no double counting of the same market days). Both reported; which one enters the pass test is selected below.

Targets (live, forward):
- T1 SIGN_WO: avg R w/o best day over D+1..12-21 > 0 (PRIMARY target for the pass test).
- T2 FOOTRACE keep on the full live record to 12-21 (>= 15 active days, >= 30 trades, avg <= 0, w/o best <= 0,
  day t <= -1.5 -> exit).
- T3 C3-BAR2 shrunk n/(n+150)*avg + 150/(n+150)*(-0.10) > 0 on the full live record to 12-21.
- T4 rank: Spearman of m with live avg R over D+1..12-21.
Probabilities: p = Phi(kappa * m / s). False PASS = p > 0.5 and live bad (T1 false), as a share of live-bad rows.

Selection (GEN-family calibration setups only): S_sel = GEN-family setups (name starts "GEN") that are NOT in the
round-2 hold-out lists (VERDICT WIDE, baseline OLD8). On S_sel rows only, choose per predictor kappa in
{0.25, 0.5, 1, 2} by min Brier on T1, and choose c1 vs c2 by min Brier on T1. Everything else (all other setups) is
the SCORED set, scored once with the frozen choices.

Pass test (step 1): on the SCORED set, stacked over the 3 dates, (c) beats (a) on Brier (lower) AND AUC (higher) for
T1, each with a day-clustered bootstrap 95% CI (B = 500 draws of sessions 10-06..12-21 with replacement, applied to
every setup and date at once) excluding 0, AND false-PASS rate of (c) <= that of (a). If not: "fast replay does not
speed verdicts" is stated plainly.

Live sessions saved: predictor (a_m) = live using only the last m live sessions before D, m in {1,2,3,5,8,12,all};
(c_m) = (a_m) pooled with (b). Sessions saved at m = (live sessions (a) needs to reach the T1 AUC of (c_m), linear
interpolation on the a_m curve) - m. Reported for m = 3 and 5 (and all).
Noise ceiling: split-half (odd / even sessions) reliability of the post-D live outcome itself, and (a) as is.

## Step 2 — funnel economics on the generator stream (FASTSIG, frozen)
Population: every setup whose FIRST live lot is in 2026-11-17..2026-12-17 (GEN / WB / RQa / ULT / other derived),
that FASTSIG can run (a lab module the pruned path supports; others listed as not run).
Engine: FASTSIG v1.1 (r2/fastsig fs_lib.run_one, livecal params_v2 calibrated live path, lone setup, O2 frozen live
book of the other setups in that account), P1 pricing (P0 - 0.036R), no refit. Sessions: the 23 faithful sessions
11-17..12-18 (live priors on disk). Config per session: the account + frozen setup block of that day when the setup
was enabled there; otherwise (pre-live days) the block and account of its first live day (labelled "pre-live,
first-live config").
Screen: mode PRE = the last k sessions before the first live day (k = 5, 10, 15; only if all k exist);
mode EARLY = no PRE window -> FASTSIG over its first k live sessions, judged after them. Comparator for EARLY: the
live-only screen on the same first k live sessions (the plain early-kill).
Judge: the setup's live lots AFTER the screen window (all accounts), to 12-21. Live winner = avg R w/o best day > 0
(>= 3 later sessions; fewer = "too short", counted separately); also C3-BAR2 shrunk > 0.
Kill rule: screen FASTSIG avg R <= thr, thr in {-0.05, -0.10, -0.15}, needs >= 5 screen trades (fewer = no verdict,
kept). Report: live R and live slot-sessions (setup x account x session with a live lot) the kills would have freed,
winners wrongly killed (with best-day share and day-clustered t), precision / recall, by family (GEN vs rest).
Fast track: screen avg R >= +0.05 / +0.10 / +0.15 -> false-PASS share (later live w/o best day <= 0).
3 modes x 3 k x 3 thresholds x 2 sides = all reported; no selection (no "best" threshold claimed).
Same-session fidelity of FASTSIG on this never-calibrated population (B2 / B3 context): FASTSIG vs live on the
sessions where the setup was live, all-trade level bias (trade-weighted and setup-level), Pearson / Spearman / sign.
Speed: measured wall / CPU seconds per setup-session, frame store build included.

All of step 2 is a rule-26 guardrail item (early-kill / replay verdicts): needs the owner's yes before any use.

## Bars reported
B1 restated = forward-verdict agreement of (c) vs the live-only (a) baseline (and of the screen vs later live);
B2 = all-trade level bias of FASTSIG on the generator stream (same sessions) and of (b) forward;
B3 = forward Spearman / sign of (b), (c) vs (a); B4 = measured FASTSIG minutes for one new setup over 60 sessions.
Every configuration tried is counted and reported.

## Addendum A (engineering, before any step-2 score)
- "First live" = the first session the setup was enabled outside the Graveyard (or its first live lot, if earlier);
  PRE screens use only sessions before that.
- Runs limited to what the screens need: the last 15 pre-live sessions and the first live-enabled sessions (one
  account per session: the one with most live lots that day).
- Modules outside research/generator (workbench / bdi / ultimate_1119) added to the read-only code snapshot.
- 11 setups without a lab module (BEG, IDX, SR, orb20_a) are not run (listed in population.csv).

## Addendum B (compute, before any step-2 score; step 1 already scored)
The frame store + FASTSIG on 4 shared cores runs at ~3.5 tasks/min, so the full 1,588 tasks would take ~7 h. The
EARLY mode is cut to k = 5 (first 5 live-enabled sessions only); EARLY k = 10 / 15 are NOT run and reported as not
run. PRE mode keeps k = 5 / 10 / 15. Fidelity (same-session) uses the first 5 live-enabled sessions only.

## Addendum C (compute, before any step-2 score)
The machine is shared with other agents (load ~15 on 4 cores; ~2.9 tasks/min). Live-enabled FASTSIG runs are kept
only for setups with < 5 pre-live sessions (the EARLY-mode setups); same-session fidelity (B2/B3 context) is
therefore measured on those setups only (plus any live-enabled runs finished before this addendum).
