# PREREG — accel r1 / bandit: seat allocation as a bandit (written 2026-12-22 BEFORE any policy was scored)

Educational only — not financial advice. Research only: nothing here changes rotation, seats, weights or rules.
Every result is a PROPOSAL for the owner. Early kills (< 15 active / 30 trades) conflict with the C3-ROT / FOOTRACE
reps rule and the rule-26 guardrail "early-kill verdicts (< 15 active days / 30 trades)": that is flagged, not applied.

## Data (shared ground truth, accel/truth, Live run 1 only, LR8 R after costs)
- Unit = setup x session (accounts summed). A setup is "available" on a date only if it was actually seated that
  date (any account). arena seat = seated in a non-Graveyard account.
- COUNTERFACTUAL-SAFE SIM ("same-day subset replay"): a policy may only PLAY a subset of the setups actually seated
  that date; a played setup reveals its actual Live result that date; a benched one reveals nothing; a killed one
  leaves for good (all accounts). No setup is ever played on a date it was not seated, no outcome is invented,
  no time-shifting. Consequence: a policy can not make any setup reach the reps gate sooner in calendar time; it
  can only (a) kill early (verdict sooner) and (b) free seats (throughput, counted as freed arena seat-sessions).
- Labels: eventual verdict (verdicts.csv, full record) BAD vs not-BAD (UNDECIDED+GOOD), plus the forward realized
  Live R after each kill (actual history continues, so the R a kill forgoes/saves is known).

## Policies (configs counted; one seed 20261222 for random draws)
- P0 ACTUAL: every seated setup plays (the record as it happened). Verdict at the reps gate.
- P1 FOOTRACE-EXIT (current arena rule as the incumbent kill): kill when >= 15 active AND >= 30 trades AND
  avg <= 0 AND w/o best <= 0 AND day t <= -1.5.
- SH successive halving (kill rungs): at k active sessions (k in {5, 8}), kill if rule holds; rules:
  naive (avg <= 0 AND w/o best <= 0) | post (P(mu>0) < 0.20). 4 configs.
- TS Thompson benching + kill: posterior on per-trade mean R mu ~ N(m, s^2) with m = n/(n+30)*avg + 30/(n+30)*(-0.10)
  (C3-BAR2 prior mean, fixed prior weight 30 trades, not tuned), s = max(day-clustered SE, 1/sqrt(n))*sqrt(n/(n+30)).
  Each session draw theta; bench if theta < 0. Kill when P(mu>0) < q after >= a active, q in {0.05, 0.10}, a in {5, 8}.
  4 configs.
- APT thresholding bandit (Locatelli et al. 2016, threshold tau = 0, eps = 0.05): index sqrt(n)*(|m| + eps)/sd;
  each session bench the eligible setups with the LARGEST index (most confidently classified) up to a bench budget
  f of eligible seats, f in {0.15, 0.30}; kill at index-confident-negative (m < 0 AND P(mu>0) < 0.05 after >= 8 active).
  2 configs.
- Total configs = 10 (+ P0, P1 baselines, + random-kill control).
- Owner playing-time constraints in every policy: decisions are whole sessions only (no in-session throttling);
  never benched > 2 sessions in a row; low-rep setups (< 10 observed trades) and new setups always play; kills only
  after the stated minimum. Graveyard seats count as seats but headline savings are ARENA seat-sessions.
- RANDOM-KILL CONTROL (mandatory): same number of kills at the same active-session counts as the policy, but the
  setups chosen at random among those eligible at that count (200 seeded draws). Base rate of BAD is ~85%, so a kill
  rule is only worth anything if it beats this control.

## Tuning (out-of-time AND by-setup, one pass)
- Choose the single config using ONLY fit-part setups, ONLY sessions < 2026-12-02, labels = truth.verdict_of on the
  pre-12-02 record (BAD vs not-BAD among verdicted fit setups) and forward pre-12-02 R after the kill.
- Objective: maximise eventual-BAD arena seat-sessions saved, subject to (i) wrongly killed not-BAD <= 10% of
  not-BAD labelled fit setups, (ii) mean forward R/trade after kill <= 0 (killed setups were really losing).
  Ties -> fewer configs' complexity (SH > TS > APT).

## Scoring (scored ONCE)
- (1) by-setup hold-out: TEST-part setups, full window, labels = eventual verdict.
- (2) out-of-time: decisions made on/after 2026-12-02, all setups, scored by forward realized Live R (12-02..12-21)
  after the kill and vs the random-kill control. 12-02 is also the ARENA rule change: say so.
- Metrics: sessions-to-verdict (calendar seat-sessions from first seat to kill or reps-gate verdict), arena
  seat-sessions used / freed / held by eventual BAD, wrong calls (killed not-BAD; killed NO_REPS with positive
  full-record avg R and w/o best day reported separately), lost verdicts (eventual-verdict setups that no longer
  reach the reps gate by 12-21 because of benching), R forgone/saved after kills, vs random control.
- Firm = only if the hold-out gain beats the random-kill control and the error is stated.

## Tuning result (recorded before the hold-out scoring)
- tune_results.json. Configs with 0 wrongly killed not-BAD on the fit/pre-12-02 labels (only 4 not-BAD labelled, so
  the 10% bound = 0): P1, SH-k8-post, TS-q0.05-a8, TS-q0.1-a8, APT-f0.15, APT-f0.3. Max BAD arena seats freed ->
  **SH-k8-post (223)** is the pre-registered pick. Warning recorded now: on the fit tuning its killed setups' forward
  R/trade (-0.163) is INSIDE the matched random-kill band (-0.207..-0.147), i.e. no selection skill shown yet.
- Added before scoring (not tuned): unweighted per-setup forward avg R (setups with >= 5 forward trades) next to the
  trade-weighted one, for both the policy and the random control.
