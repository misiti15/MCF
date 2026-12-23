# FASTVAL round 4 / MECHPLATEAU — pre-registration

*Educational only — not financial advice. Research only: no orders, no config / setup / exit changes, no PRs, nothing
written in /home/user/MCF (read-only `git archive` / `git show` only). The locked block 2024-11-01..2025-02-28 is never
read. LR8 cost basis everywhere. Written 2026-12-23 BEFORE any forward score, plateau run or posterior was computed.
Every number is labelled by source: Live (run 1), Shadow (run 3), FASTSIG (v1.1 lone-setup live-path replay).*

Question: can a NEW generator setup be judged by evidence pooled beyond itself — (a) the live record of its mechanism /
family / parent (a hierarchical empirical-Bayes posterior) and (b) the robustness of its parameter neighbourhood
(FASTSIG runs of +/-1-step variants) — better than by its own short record, judged FORWARD on its later live sessions?

## Populations and decision points
- POP-M (mechanism panel): every setup whose FIRST live lot (run 1, any account incl. Graveyard) is in
  2026-10-27..2026-12-17. Decision points k in {0, 1, 3, 5}: D(s,k) = date of the setup's k-th live session
  (k = 0: the last trading session before its first live session). A row (s, k) is JUDGED when the setup has >= 3 live
  sessions and >= 5 live lots in D+1..2026-12-21.
- POP-P (plateau panel): the 44 setups of the round-3 WALKFWD PRE k=5 screen (43 GEN + RW6-ns2-up3-short-FD-WB2;
  r3/walkfwd/step2_screens.csv). Plateau window = the same last 5 pre-live faithful sessions as WALKFWD.
  POP-P rows use the same k and D(s,k) as POP-M (POP-P setups whose first live lot is before 10-27 are none).
- SELECTION rows: GEN setups (name starts "GEN") with D(s,k) <= 2026-12-03. SCORED rows: every other row. Selection
  only sets kappa (probability scale, per predictor, in {0.25, 0.5, 1, 2}, min Brier on T1) — kappa does not change any
  rank, AUC or false-PASS. Nothing else is tuned. Scored rows are scored once.

## Targets (Live, forward: lots in D+1..2026-12-21, all accounts)
- T1 (PRIMARY): avg R w/o best day > 0 on the later lots.
- T2: C3-BAR2 shrunk n/(n+150)*avg + 150/(n+150)*(-0.10) > 0 on the later lots.
- T3: FOOTRACE keep on the full live record to 12-21 (exit = >= 15 active days AND >= 30 trades AND avg <= 0 AND
  w/o best <= 0 AND day t <= -1.5). Expected near-degenerate (few new setups reach 15 days); reported.

## Predictors (each gives m and s; p = Phi(kappa * m / s))
- (i) LIVE-OWN: own live lots <= D. m = avg R, s = max(day-clustered SE, 0.05). k = 0: no record -> constant
  p = the selection-row T1 base rate (AUC 0.5 by construction).
- (ii) FASTSIG-OWN: WALKFWD FASTSIG v1.1 runs (P1 = P0 - 0.036R, O2 live book) of the setup on its sessions <= D
  (pre-live + live-enabled). s = sqrt(SE^2 + tau_rep^2), tau_rep = 0.075R (GEN; round-2 VERDICT), 0.029R otherwise.
  Only where WALKFWD ran the setup.
- (iii) MECH (PRIMARY mechanism arm): nested empirical-Bayes normal hierarchy global > side > family > mechanism >
  parent > setup, fitted on live lots dated <= D of every setup except s (its twins / parent included: they are
  pre-D information).
  * side: majority lot side. family: r2/verdict lib fam(). parent: name with trailing -WB<n> / -FD removed
    repeatedly. mechanism: GEN = side + sorted set of indicator codes with direction (thresholds, window, context,
    geometry stripped: e.g. "RangeExp:ge|Slope6:le"); others = the first two dash tokens of the parent.
  * setup summary y_j = avg R, v_j = max(day-clustered SE, 0.05)^2. DerSimonian-Laird tau^2 per level, bottom-up
    (child summary at a higher level = random-effects mean of its children); prediction top-down (normal-normal at
    each node on the path; a node with no data other than s inherits its parent's posterior). Predictive for s:
    mean theta_parent, var V + tau_setup^2; for k >= 1 combined with s's own (y_s, v_s).
  * Shadow (run 3, r3/anchor/data/shadow_lots.parquet, 11-17..12-17) enters as a SEPARATE source: shadow lots on
    setup-days with no live lot of that setup, r + 0.034R (round-3 measured shadow-live gap), weight 0.35 per lot.
    Primary = with shadow; secondary (iii-L) = live only.
  * Secondary (iii-T) TOKEN: ridge-EB additive model on name tokens (side, family, indicator:direction codes, window,
    context code, geometry) fitted on setup summaries <= D (inverse-variance weights, ridge lambda fixed = 1 / 0.05^2
    in R units, i.e. each token effect ~ N(0, 0.05^2)), predictive var = residual tau^2 + coefficient var. Reported.
- (iv) PLATEAU (POP-P only, pre-trade): FASTSIG v1.1 (as WALKFWD: lone setup, O2 frozen live book of the reference
  account, config of the first live day, P1 pricing) run on the centre and each pre-registered neighbour over the 5
  plateau sessions. Quote setting: LEAVE-OWN-QUOTES-OUT — recorded live decision quotes at (symbol, decision second)
  keys where ANY setup of the target's parent family (same parent root) had a live signal that day are removed;
  those decisions fall back to livecal's modelled spread (deviation from the KNOWNANSWER SIP-NBBO fallback: disclosed).
  Neighbour grid (exits / geometry / side unchanged; each neighbour changes ONE thing):
  * each numeric stock condition (<=, >=, <, >): threshold moved to the value at its empirical quantile q0 +/- 0.025,
    +/- 0.05, +/- 0.10 (q0 = the threshold's quantile among in-window 5-minute bars of ADV-qualified symbols in the
    frame store of the plateau sessions; clipped to [0.01, 0.99]) -> 6 per condition;
  * the context condition: the adjacent value(s) in the generator grammar list (spec.CONTEXT) with the same direction
    -> up to 2;
  * the window: lo -/+ 30 min, hi -/+ 30 min (inside 09:50..15:00, lo < hi) -> up to 4;
  * the ADV floor: adjacent value(s) in spec.ADV_FLOORS -> up to 2.
  Binary / categorical conditions (== 1 / -1) are not perturbed. Non-GEN modules: the same rules on their CONDS when
  present; otherwise no neighbours (centre only, plateau = centre).
  Neighbourhood statistics (all reported): per neighbour avg R (P1) over the 5 sessions (neighbours with >= 3 trades
  count); NB_MED = median over counted neighbours incl. the centre (the score); NB_POS = share > 0; NB_SLOPE / NB_CURV
  = mean first / second difference of avg R along each perturbed axis (per unit step); NB_RANK = the centre's rank
  percentile in its neighbourhood; NB_ISO = centre avg R - NB_MED (isolated-peak index). (iv): m = NB_MED,
  s = sqrt(SE_boot^2 + tau_rep^2), SE_boot = bootstrap over plateau days (B = 200).
- (v) COMBO (pre-registered, no free parameter): inverse-variance combination of (iii) at that k and (iv).
  No other combination is reported as a "result".

## Scores (per predictor, per target, per population)
AUC, Brier (after kappa), Spearman of m with later live avg R, false-PASS (p > 0.5 and later live bad, share of live-bad
rows), lift over the base rate (precision of "predicted loser" vs the loser base rate; the "kill everything" row),
winners lost (with best-day share and day-clustered t).

## Pass test (pre-registered)
PRIMARY: on SCORED POP-P rows, stacked over k in {0, 1, 3, 5}, target T1: AUC(v) - AUC(i) with a day-clustered bootstrap
95% CI (B = 1000; session dates 10-06..12-21 resampled with replacement as one draw for every row: later-lot targets and
the own-live predictor (i) recomputed under the draw; (iii)/(iv)/(v) held at their point values — disclosed) whose
lower bound is > 0, AND false-PASS(v) <= false-PASS(i). A setup-cluster bootstrap is reported beside it.
SECONDARY (reported, not the pass test): the same test for (iii) vs (i) on SCORED POP-M rows (bigger sample), and
k = 0 alone (the true "before it trades" case, where (i) has no information).

## Funnel (step 4) — rule-26 guardrail + testing-admission item: needs the owner's yes before ANY use
Admission screen at k = 0 on POP-P (and (iii) alone on POP-M): do not admit when m(v) <= thr, thr in {-0.05, -0.10,
-0.15} (also m(iii)). Report: later live R and slot-sessions (setup x account x session with a live lot) freed,
winners missed (T1) with best-day share and day t, precision vs the base rate, and the "kill everything" row.

## Speed
Measured wall / CPU seconds per neighbour-session and per candidate (neighbourhood of ~20-30 variants x sessions),
frame store build included as a shared per-session cost; projected to 60 sessions.

## Configurations
Counted and reported: predictors x kappa (selection), hierarchy with/without shadow, token secondary, every neighbour run,
funnel thresholds. Disk cap 1.5 GB; frame stores and the code snapshot deleted at the end.

## Addendum A (2026-12-23, before any plateau run, posterior or score)
- Compute: plateau runs are restricted to the 33 POP-P setups that can be JUDGED at k = 0 (>= 3 live sessions and
  >= 5 live lots to 12-21 — a count-only criterion, no outcome used). The other 11 cannot enter any scored row.
- Memoization of the indicator frame / lab context per (symbol, session) inside a process (identical outputs; speed only).
- Quote fallback for removed own-family quotes = livecal's modelled spread (as stated above).

## Addendum B (2026-12-23, before any score)
- Missing predictor values: (i) at k = 0, (ii) with < 3 FASTSIG lots, (iv) when no neighbour (centre included) has >= 3
  trades -> p = the selection-row T1 base rate and m = NaN (ranked at the base rate; ties count half in AUC). (v) = (iii)
  when (iv) is missing. NB_SE undefined -> 0.10R. These rules apply to every predictor alike.
- Day-clustered bootstrap draws apply to all session dates 10-06..12-21 at once; T1 / T2 and (i) are recomputed with
  the drawn day weights (a duplicated best day is removed once).

## Addendum C (2026-12-23, before any forward score; prompted by a fitting diagnostic only)
A test fit at D = 11-10 gave tau^2(setup within parent) = 0.18 and 0 at every higher level: the day-clustered SE of
setups with 1-3 sessions is far too small (a 2-day setup can get SE 0.05R). Every SE in every predictor (own record in
(i) and in (iii), setup summaries in the hierarchy and token model, FASTSIG in (ii)) becomes
max(day-clustered SE, 0.05, 1.0R / sqrt(n_eff)) (n_eff = weighted lot count; 1.0R = a typical per-lot SD). Reported
secondary: (i) with the original SE rule (i0). BLAS threads pinned to 1 (speed only).

## Addendum D (2026-12-23, compute only, before any plateau statistic or score)
The box is shared (load 15-19 on 4 cores). For setups whose grid was not yet built, the quantile reference for the
threshold steps uses the first 2 of the 5 plateau sessions (market data only) instead of all 5; the first 2 setups
gridded used all 5 (listed in grids/*.json `info`). Runs on all 5 plateau sessions are unchanged. A fast path computes
every neighbour's candidate symbols in one pass per (setup, session) with the module's own mask per symbol and skips
the runner when no symbol qualifies (exactness check: exactness_fastpath.txt, identical trades).

## Addendum E (2026-12-23 01:06 UTC, compute only, before any plateau statistic or score)
Measured throughput on the shared box (~1 (setup, session) group per minute with 6 workers) would need ~2.5 h for 5
sessions. The plateau window is cut to the FIRST 3 of the 5 WALKFWD plateau sessions for every setup (chosen because the
task queue had already processed those days; no run output was inspected beyond run counts and timings). Everything
else unchanged; SE_boot resamples the 3 days.
