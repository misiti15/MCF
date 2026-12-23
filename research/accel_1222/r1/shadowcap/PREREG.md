# PREREG — accel r1 / shadowcap ("shadow everything") — 2026-12-22

Educational only — not financial advice.

Written BEFORE any metric below was computed. Looked at so far (schemas only): truth/README+PREREG, shadow_trades.csv /
shadow_sessions.csv headers and per-account row counts, journal table schemas, one status.json health block
(testing2, 12-22: live_avg_ms 48,899, shadow avg_ms 12,511, share 0.256, 29 only-setups, extras every 2nd poll),
one poll-log line. No R comparison, match rate or verdict agreement has been looked at.

Question: if every candidate setup ran in shadow (mcf/execution/shadow.py, no orders/slots), (1) how many extra setups
fit per session, (2) how close is shadow R to live R for the same setups, (3) what throughput gain in setups evaluated
per week and at what accuracy cost, (4) what effective-session weight would shadow earn under the owner's rules
(config/effective_sessions.json: >=98% match & <=2% extra & |bias|<=0.01R & not optimistic -> 0.35; >=95% -> 0.2; else 0).

## Sources (labelled everywhere)
- Live = run 1 (paper), Shadow = run 3 (fills B). Shadow window 2026-11-17 .. 2026-12-21 (24 sessions).
- Journals read-only from scratchpad/prim. Poll logs (polls/<date>/*.jsonl.gz) and status.json health from the local
  git objects of the mcf-data-* branches (no download). status.json history only covers 12-21/12-22 (shallow clone).

## S1 Trust check (accuracy of shadow-of-live) — the repo's own definition, unchanged
- Code: mcf/research/shadow_calib.py (code branch) `journal_rows` on every account journal, verbatim; tier via
  mcf/research/effective.py and config/effective_sessions.json verbatim. Match = matched/live entries; extra =
  unmatched shadow entries not explained by an account-resource skip / comparable shadow entries; bias = mean(shadow R
  - live R) over matched closed pairs; one-sided optimism t >= 1.645.
- Hold-outs: (a) by setup: split.json `test` setups only (fit setups reported beside, used for nothing);
  (b) out of time: calibration_fit_until = 2026-12-01, held-out = 12-02..12-21 (also ARENA rule change; said so).
- Reported overall, per account, per family. 1 configuration (the repo's).

## S2 Verdict agreement (would a shadow-only record call the setup the same?)
- Per setup, window 11-17..12-21, Live record vs Shadow-of-live record (ALL its shadow trades: what a shadow-only run
  of the setup would have produced, incl. resource-blocked ones) in the SAME account-sessions.
- Eligibility: >= 20 live trades AND >= 8 live active sessions in the window (fixed now).
- Labels on each record: BAD = avg R <= 0 AND avg R w/o best day <= 0; else not-BAD. Metrics: agreement %, BAD
  recall / false-BAD rate of the shadow label vs the live label, Spearman of avg R, mean (shadow - live) avg R.
- Primary hold-out = by-setup test part; fit part shown beside.
- S2-OOT (prediction): fit 11-17..12-01 record -> predicts the live 12-02..12-21 avg R. Compare Spearman(shadow-fit
  avg R, live-test avg R) with Spearman(live-fit avg R, live-test avg R) on the same setups (>= 10 live trades in each
  period). Shadow "as good as live" if its rho is within 0.05 of live's. 1 configuration.

## S3 Capacity (how many more setups fit)
- Poll cadence: from poll logs, per account-session: inter-poll gap (s), fetch ms; share of polls with gap > 75 s.
- Shadow cost: status.json health.shadow (12-21, 12-22 snapshots): avg_ms, live_avg_ms, only_setups,
  extras_deferred/cut, quote_calls per entered lot. Marginal ms per `only` setup per poll = avg_ms / max(only_setups +
  enabled live setups x c, 1) is NOT assumed; estimate as (shadow avg_ms in accounts with only-setups minus accounts
  without) / only_setups, reported with the raw points.
- Headroom = 60 s cadence - live_avg_ms (median of the session). Extra shadow-only setups per account =
  headroom / marginal ms. Also with the existing 200 s extras_deadline.
- API: quote_calls per shadow entry; Alpaca data limit read from docs only (no test calls).

## S4 Throughput gain and cost
- Shadow-only setups' activity: active sessions per shadow session (shadow_sessions.csv mode only) vs the same
  setups' live activity where they also ran live.
- Setups reaching 15 active / 30 trades per week = extra seats x 5 sessions x active rate / 15, compared with the
  truth baseline 19.3/week (Live, arena period).
- Effective-session weight from S1's held-out tier. If shadow's weight is 0 (by owner rule), the gain counts only as
  a triage/queue signal, never toward reps — stated as such.

## Firm criterion
firm = true only if S1/S2 are measured on the by-setup and out-of-time hold-outs with the error stated. Every config
tried is counted in NOTES/results. Nothing here changes config, seats, weights or rules; anything of that kind is a
PROPOSAL for the owner.

## [added after scoring started — not pre-registered]
- S1-extras breakdown (which live skip explains each "extra" shadow entry): added after S1 showed extra 13-20%.
- S1b `only`-mode fidelity: found that all 753 fast-lane shadow-only setup-sessions (testing2) were ALSO seated live
  in another account the same day, so shadow-only trades can be matched to the same setup's live trades (+-2 min,
  setup/symbol/side). Added after S1; same hold-outs (by-setup test part, OOT 12-02+).
- S2 offset variant: BAD threshold shifted by the fit-part mean (shadow - live) avg R (-0.0368), scored on test part.
- S3 health: status.json history scan abandoned (partial clone, slow); used each branch's tip snapshot (12-22 ~12:10 ET).
Configurations tried in total: 8 (S1 repo check, S1 extras, S1b, S2 raw, S2 offset, S2-OOT, S3 polls, S3 health tip).
