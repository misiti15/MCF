# PREREG — predledger: forward prediction ledger (2026-12-22)

Educational only — not financial advice. Written BEFORE any prediction was scored against forward data.
Source: **Live** (run 1) from accel/truth (trades.csv, setup_sessions.csv), R = LR8 R after costs. No What-if,
no Shadow, no 2-year numbers enter any score. Locked block never read (no bar data used at all).

## What this track is (and is not)
Infrastructure that records frozen predictions per as-of date and scores them later on NON-overlapping forward
blocks. It records and scores PREDICTIONS ONLY. It does not design, tune or recommend any kill / bench / rotation
rule (rule 26 guardrail: early-kill verdicts below 15 active / 30 trades need the owner asked first). Nothing here
is tuned: every predictor below is fixed in advance, with no thresholds fitted on outcomes.

## Writer (writer.py) — as-of date D
- Universe: every setup seated (setup_sessions.seated = 1) on session D in any non-Graveyard account
  (pre-ARENA: Primary + testing accounts + gen; post-ARENA: all arena accounts). Tag `era` = pre_arena if D < 12-02
  forward start, else arena; a block whose forward window crosses 12-02 does not occur by construction.
- Uses ONLY rows with date <= D (trades from every account incl. Graveyard = the setup's full live record, same as truth).
- Every row gets sha256 of its canonical JSON; the file gets a manifest hash over row hashes (frozen).
- Predictors (fixed):
  - P_avg      = avg R to date (trade-weighted)                      expected sign + (higher -> better forward R)
  - P_wo1      = avg R w/o best day                                   +
  - P_dayt     = day-clustered t (truth.day_t)                        +
  - P_crt      = cluster-robust t: avg R / sqrt(s2/n * DE), DE = 1 + (mbar-1)*rho, s2 = trade variance of the setup,
                 mbar = its trades per active day, rho = intra-session correlation estimated pooled on all setups with
                 data <= D (ANOVA estimator, clipped to [0, 0.5]). NOT a flat design effect of 8.   +
  - P_shrunk   = C3-BAR2 shrunk estimate n/(n+150)avg + 150/(n+150)(-0.10)   +
  - P_flag     = descriptive early-read flag (avg <= 0 AND w/o best <= 0) coded 1 = flagged.  expected sign - 
  - P_short    = short-side prior (1 = short, 0 = long).                       +
  - P_deflated = hook for the deflatedscreen track (generator deflated / PBO score). Null until that track ships a
                 per-setup file; null rows are not scored.
  - P_rate     = predicted active rate (active sessions per seated session) for the forward block. Hook for the
                 activerate track; placeholder = the setup's own active rate to date, shrunk to its family x side mean
                 (data <= D) with prior strength 5 seat-sessions; family-side then global mean when unseen.
- Record predictors (P_avg .. P_flag) are null when the setup has < 3 active sessions to date (not scored there).

## Scorer (score.py)
- Forward block = the next 7 sessions after D (non-overlapping blocks, listed below).
- Forward outcome per setup: Live trades in the block (all accounts). Scored set for R predictors: >= 3 active
  sessions AND >= 5 trades in the block. fwd_avg = trade-weighted avg R; fwd_BAD = fwd_avg <= 0 AND fwd avg w/o best
  day <= 0. Active-rate outcome: forward active sessions / forward seated sessions (setup seated in any non-GY
  account; active = traded anywhere), for setups seated >= 3 forward sessions.
- Metrics per predictor x block: Spearman(predictor, fwd_avg) with sign as expected (reported raw); AUC for
  fwd_BAD (oriented so 0.5 = no skill, > 0.5 = predictor ranks forward-BAD setups worse); wrong-flag rate on
  forward not-BAD = share of forward-not-BAD setups that sit in the predictor's worst tercile (P_flag: flagged);
  plus catch rate on forward-BAD by the same cut. This is a descriptive statistic, not a rule.
- CIs: setup bootstrap (1,000 draws, seed 20261222) and day bootstrap (resample the block's 7 sessions, recompute
  every setup's forward outcome; 1,000 draws). Report both; the firm bar uses the WIDER of the two.
- P_rate: calibration by quintile bins (pred vs realised), MAE vs the global-mean baseline and vs family-side mean,
  Spearman with CIs as above.
- Pooled across blocks of one era: weighted mean of block Spearmans (weights n-3) and pooled AUC; CI by cluster
  bootstrap over setups (resample setup ids, keep all their block rows) and by day bootstrap within each block.

## Backfill blocks (as-of -> forward 7 sessions), fixed now
- pre_arena: 10-12 -> 10-13..10-21; 10-21 -> 10-22..10-30; 10-30 -> 11-02..11-10; 11-10 -> 11-11..11-19;
  11-19 -> 11-20..12-01 (contains Thanksgiving week).
- arena: 12-01 -> 12-02..12-10; 12-10 -> 12-11..12-21.
- Only 2 post-ARENA blocks exist today, so NO predictor can meet the firm bar yet; the backfill is a pilot reading.

## Firm bar (fixed now, applies to all future ledger reads)
A predictor counts only after >= 3 NON-overlapping post-12-02 (arena-era) blocks whose Spearman (or AUC - 0.5)
have the SAME sign, AND the pooled arena-era estimate has a 95% CI (wider of setup-cluster and day bootstrap)
excluding 0, AND its wrong-flag rate on forward-not-BAD (worst-tercile cut) is stated with a Wilson CI.
Even then it is evidence for an owner question, never an applied rule.

## Checks
- Leak test: re-run the writer for every as-of date after randomly shuffling / perturbing all rows dated > D;
  manifests must be byte-identical.
- Hash test: re-reading a ledger and re-hashing must reproduce every row hash.

## Configurations
9 predictors (P_deflated null) x 7 blocks, 1 block length (7), 1 scored-set rule, 1 forward-BAD rule, 1 tercile cut.
Anything added after the first scoring run is marked [added] in NOTES.md.
