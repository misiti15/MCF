# activerate — PRE-REGISTRATION (written 2026-12-22 before any label was joined to a feature)

Educational only — not financial advice. Research only: nothing is applied; any seating / rotation use is an owner decision.

## What I had seen before writing this
- Counts of setups by first-seat date (verdicts.csv first_seat), family names, and the generator run files (screen
  stats per pick, collected by collect_gen.py into gen_screen.csv: 160 picks, 154 of 157 GEN setups covered via base
  name; the 3 GEN-POD1022 setups have no screen stats). I had NOT computed any setup's active rate or trades per active
  day, nor any correlation with a feature. Round-1 truth baseline: 0.29-0.38 active per seat-session, 58% silent.

## Labels (Live, run 1; source truth/setup_sessions.csv)
- seat-session = a (setup, date) with seated == 1 in ANY account (Graveyard included; it is live paper too).
- active = that setup traded (any account) that date.
- RATE = active dates / seated dates. Scored only for setups with >= 5 seated dates in the label window.
- TPAD = trades / active dates (all accounts). Scored only for setups with >= 3 active dates in the label window.
- Thresholds (fixed now): RARE = rate < 0.15; FREQUENT = rate >= 0.40.

## Features (frozen as of the setup's first-seat date d0; nothing after d0)
1. Screen trigger frequency (GEN only; from the generator run file written at generation, <= d0):
   screen_day_rate = screen days-with-signal / screen sessions (sessions = all.n / per_day); screen_tpd = all.n / all.days.
   -WBn copies inherit the parent's screen stats (flag is_copy). Screen R is NOT used. FAC1218 backtests NOT used.
2. Sibling live activity strictly before d0, hierarchy with shrinkage (k = 10 seat-sessions):
   level 3 = global rate over all seat-sessions before d0 (if none: the fit-set global mean);
   level 2 = "sibling family": truth family for non-GEN; for GEN = GEN:<window>:<side> (window from the spec);
   level 1 = same parent group (verdicts.group), other members.
   est2 = (A2 + k*est3)/(S2 + k); est1 = (A1 + k*est2)/(S1 + k). Same hierarchy for TPAD with k = 5 active days
   on log(trades/active).
3. Definition: side, window (GEN spec; non-GEN from name tokens open/am/early/945/0955/mid/noon/lunch/pm/late -> else
   'other'), index gate type (spy / qqq / breadth / breadth_open / none; GEN only), n_conds, exit geometry (GEN), is_GEN,
   is_copy (-FD, -WBn, -RQa-*, NM- prefix of an existing parent).

## Models (logistic on RATE, binomial weights = seated dates; ridge lambda = 1 on standardized features)
- B0 global mean (seat-weighted, fit labels).          - B1 family mean (truth family, shrunk to B0 with k = 20 seat-sessions).
- M1 sibling prior only (no fitting).                   - M2 screen only: logit(rate) ~ logit(screen_day_rate) on fit GEN; others -> B1.
- **M3 PRIMARY**: logit(M1), logit(screen_day_rate) (0 if missing), has_screen, short, is_copy, has_group_prior.
- M4 definition-only ridge (side, window dummies, gate dummies, n_conds, geometry dummies, is_GEN, is_copy).
- M5 = M3 + M4 features.
- TPAD (OLS on log TPAD): T0 global mean, T1 family mean, **T3 primary**: log sibling TPAD prior, log screen_tpd
  (0 if missing), has_screen, short, is_copy.
- Sensitivity only (not candidates): M1 with k = 5 and k = 20.
Configs: 7 rate + 3 TPAD + 2 sensitivity = 12, each scored on 2 hold-outs.

## Hold-outs
- H-A by setup: split.json fit part trains (labels on full record), test part scored (>= 5 seated dates).
- H-B out of time: train = setups first seated before 2026-11-15 with labels from dates < 11-15 only; test = setups
  first seated on/after 11-15, labels on their full record to 12-21. Features as of each d0. Era warning: the test
  setups live mostly in the ARENA period (12-02 rule change), so H-B mixes model error with an era shift; I report
  the mean shift.

## Metrics (CIs: 2,000 bootstrap resamples of parent groups)
Spearman(pred, actual); MAE; paired MAE difference vs B0 and B1; calibration = 5 quantile bins of pred (mean pred vs
mean actual), mean bias (pred - actual), OLS slope of actual on pred; error = share of RARE predicted >= 0.40 and share
of FREQUENT predicted < 0.15 (plus the same with predicted bottom/top quintile). TPAD: Spearman and MAE on log scale.

## Firm bar (M3 only; no finalist swapping)
1. Spearman 95% CI lower bound > 0 on BOTH H-A and H-B.
2. H-B MAE better than B0 AND B1 with paired CIs excluding 0.
3. H-B calibration: |mean bias| <= 0.05 and slope 95% CI contains 1 with lower bound > 0.5.
All three -> firm. Otherwise not firm, reported plainly.

## Projection (after scoring, labelled PROJECTION, not a measurement)
Reps-gate arrivals per week (baseline 19.3, Live active days only, shadow counts 0 under SRCV1) under (i) filling
unused slots with predicted-most-active waiting candidates and (ii) routing predicted-rare setups additionally to the
shadow lane; with a per-poll CPU budget (~1.1 s per live setup per poll, weak 6-point fit; shadow-only scan ~0.8-1.0 s
per setup per scanned poll, verifier-corrected). Playing-time rule kept: nobody benched to make room.
