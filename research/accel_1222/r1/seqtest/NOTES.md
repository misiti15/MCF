# seqtest: sequential early verdicts (2026-12-22)
Educational only — not financial advice. Source: Live paper (run 1), LR8 R after costs, 54 sessions 10-06..12-21.
Rule change inside the window: ARENA 12-02 (1R = 0.125%, -2R per-setup stop everywhere). The out-of-time split sits on it.
PREREG.md was written before scoring. seq.py and score.py are the pre-registered rules and scoring (results.json).
extra.py and extra2.py were ADDED AFTER SCORING (extra.json, extra2.json).
Configurations: 16 pre-registered, plus 4 post-hoc checks: A1 flag at k = 3/5/8/12, A2 noise, A3 SPRT clears,
and A4 six rolling cutoffs at k = 5/8.

## Verdict: no viable early-verdict accelerator (firm negative)
- Pre-registered finalist, picked on the fit part: **R2b**, an SPRT with mu0 +0.05, mu1 -0.10, a 0.10, b 0.20.
  - By-setup test part (103 setups): killed 2 of 35 BAD before their reps date and wrongly killed 1 of 8 non-BAD.
    The killed setups' forward R was +0.08 per trade against -0.04 for the kept ones, so the sign is wrong.
  - Out-of-time: killed 7 of 92 bad-ish and 5 of 71 ok. Diff -0.06, 95% CI -0.14 to +0.05.
  - **It fails.**
- **Why.**
  - Trades on the same session move together: the design effect is D ≈ 8 (fit and pre-12-02 alike).
  - The median SD of a setup's session-mean R is 0.59R. Separating a 0R setup from a -0.10R setup
    (a 0.10, power 0.8) therefore needs about **155 active sessions**.
  - The honest sequential tests rarely fire. The SPRT kills 2-8 of 103 test setups; the confidence sequence kills 2-3.
- **Empirical Bayes.** The between-setup true spread (tau²) fit at the floor (0.0001) and the prior mean is -0.14R.
  The posterior is therefore just the prior: it kills about everything at burn-in (3 active sessions).
  - R3a/b on test: wrongly kills 8 of 8 non-BAD, including the 1 GOOD. This is the decay study's k = ∞ result again.
  - Family x side pooling (R3c) keeps a few setups from good families, but it still wrongly kills 7 of 8 non-BAD.
- **Naive "avg ≤ 0 and w/o best ≤ 0 at 5 active" (R1a)**, by-setup test:
  - Killed 27 of 35 BAD early and saved 434 seat-sessions against the reps date.
  - **Wrongly killed 5 of 8 non-BAD (63%), including the 1 GOOD.**
  - Its killed set's forward R (-0.085) equals killing everyone at 5 active (B5: -0.084), so the setup's own record added nothing.
- **Discrimination check (A1, post-hoc).** Among setups reaching k active, flagged vs passed forward R per trade:
  - By-setup test: k3 +0.00, k5 +0.03, k8 +0.05, k12 +0.03. All CIs span 0.
  - Out-of-time (decided 12-01, forward 12-02..12-21): -0.18 to -0.21, CI excludes 0.
  - Rolling cutoffs (A4, 10-session forward, k5): 10-27 +0.02, 11-04 +0.07, 11-11 -0.13, 11-18 **+0.17**
    (flagged did better), 12-02 -0.23, 12-08 -0.09.
  - The sign flips across cutoffs, so the signal is regime-dependent. It is not a stable kill rule.
  - This matches decay_1222: a flat slope before ARENA and a first post-ARENA sign of the record mattering.

## What is firm and usable (proposals only, for the owner)
1. Count evidence in **active sessions, not trades**. With D ≈ 8, 30 trades on 3 sessions is about 4 trades' worth of information.
2. The setup's own record cannot shorten the 15-active bar without large error: 63% of non-BAD were wrongly
   killed at 5 active. Real speed has to come from the **prior** (the generator, family, mechanism),
   or from more active sessions per calendar day (shadow capacity, seat fill), not from sequential testing.
3. Re-test the post-ARENA signal once there are ≥ 3 more non-overlapping post-12-02 cutoffs. Pre-register it
   now: flag at 8 active, forward 10 sessions, success = diff < 0 with CI excluding 0 on ≥ 3 of 4 cutoffs.

## Limits
- Only 20 non-BAD and 2 GOOD exist (8 non-BAD and 1 GOOD in the test part), so wrong-kill rates are very noisy:
  5 of 8 has a 95% CI of about 25-91%.
- The eventual verdicts reuse the early data, so agreement with them is optimistic. Forward R is the clean test.
- The OOT window is 14 sessions on one cutoff, and it coincides with the ARENA rule change.
