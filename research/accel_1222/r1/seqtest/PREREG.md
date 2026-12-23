# PREREG — seqtest: sequential early verdicts (2026-12-22)
Educational only — not financial advice. Written BEFORE any rule was scored. Source: Live (run 1) only, LR8 R after
costs, from accel/truth (trades.csv, setup_sessions.csv, verdicts.csv, split.json; read-only).

## Clock and data
- Per setup, the timeline = distinct session dates it was seated in any account (incl. Graveyard) or traded
  ("seat-days", same unit as truth's seat_sessions). Each seat-day gives (trades n_d, R sum S_d) on the setup's
  all-account total; silent days give n_d = 0. Decisions are taken at the END of each seat-day using only days <= d.
- Burn-in for every model rule: no call before 3 active sessions AND 8 trades.

## Rules (16 configurations, all listed; nothing else will be tried without being labelled "added after scoring")
- R0  current bar: verdict at reps (15 active & 30 trades), BAD = avg<=0 & w/o best<=0 (truth rule).
- R1a/R1b naive: at k = 5 / 8 active, kill if avg<=0 & w/o best<=0 (checked once at k, then the R0 rule).
- B3/B5/B8 no-information benchmarks: kill EVERY setup at k = 3 / 5 / 8 active (what a pure prior does).
- R2 SPRT (Wald) on session sums, Gaussian with per-trade variance s2 x design effect D (both estimated on the fit
  data): LLR_d = [(S-n mu0)^2 - (S-n mu1)^2]/(2 s2 D n). H0 "good" mu0, H1 "bad" mu1; kill when LLR >= log((1-b)/a),
  clear (stop testing, keep) when LLR <= log(b/(1-a)), b = 0.20.
  R2a (mu0 +0.05, mu1 -0.10, a 0.05) R2b (same, a 0.10) R2c (mu0 0.00, mu1 -0.15, a 0.05) R2d (same, a 0.10).
- R3 empirical-Bayes normal-normal: true avg R mu ~ N(m, tau2); observed avg ~ N(mu, s2 D / n). Kill when
  P(mu > 0 | data) < p. m, tau2 by method of moments on fit setups (with >= 30 trades).
  R3a global prior, p 0.10; R3b global, p 0.20; R3c hierarchical family x side prior (family mean shrunk to the side
  mean, family mean computed online from fit-part setups' trades BEFORE the decision date), p 0.10; R3d same, p 0.20.
- R4 always-valid confidence sequence (Robbins normal mixture, rho tuned for n = 100 trades) on per-trade R with
  variance s2 D: kill when the upper bound < 0. R4a alpha 0.05, R4b alpha 0.10.
Total 16 = R0 1 + R1 2 + B 3 + R2 4 + R3 4 + R4 2.

## Hold-outs
1. By setup: hyperparameters (s2, D, m, tau2, family means) from fit-part setups only; score on the 103 test-part
   setups (split.json, as is). Finalist chosen on the FIT part only by: maximise % eventual-BAD killed before their
   reps date subject to <= 10% of eventual non-BAD (UNDECIDED+GOOD) killed and forward avg R of killed < kept. Test
   part scored once; all 16 configurations are reported on test too.
2. Out of time: hyperparameters from trades < 2026-12-02 only (all setups); replay every setup to 12-01; score kills
   made by 12-01 against what the setup did 12-02..12-21 (truth.record on the test slice; label BAD-ish =
   avg<=0 & w/o best<=0 with >= 10 trades), and forward R per trade killed vs kept. Mixes drift with ARENA (warning).

## Metrics (per rule, per hold-out)
- Eventual-verdict agreement (verdicted setups only): % BAD killed, % BAD killed before reps date, % non-BAD killed
  (any time; = wrong kills), GOOD killed (of 1 in test). Survivorship + overlap caveat: eventual verdicts reuse the
  early data, so agreement is optimistic; forward R is the clean test.
- Forward R (all setups with a kill, incl. NO_REPS): Live R after the kill date, per trade, killed vs not-killed
  (not-killed measured after the median kill seat-day index), cluster bootstrap by setup (1,000).
- Seat-days saved = seat-days in the record after the kill; vs R0: seat-days before the reps date.
- Median seat-days / active sessions to the kill.
## Firm only if: measured on hold-out, error stated, kill set's forward R < kept set's forward R (CI excludes 0 on
at least one hold-out), and it beats the no-information benchmark of the same speed on forward R.
