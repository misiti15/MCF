# accel r1 / wild — results (2026-12-22). Educational only — not financial advice.
All numbers Live (run 1), LR8 R after costs, window 10-06..12-21; ARENA rule change 12-02 sits inside the window.
Files: PREREG.md (written before scoring), measure.py, results.json, rows_*.csv, explore_k.py (exploratory, added after).

## Measured (pre-registered), hold-out = by-setup TEST part, forward = sessions after the first k active (no overlap)
| k | test setups (fwdBAD/notBAD) | raw early avg R: rho / AUC | M1 pool rho / AUC | M2 control-variate rho / AUC | naive kill: BAD caught / not-BAD wrongly killed |
|---|---|---|---|---|---|
| 3 | 54 (38/16) | -0.03 / 0.48 | 0.12 / 0.56 | 0.10 / 0.45 | 28/38 , 12/16 |
| 5 | 47 (31/16) | -0.14 / 0.48 | -0.05 / 0.55 | 0.04 / 0.48 | 23/31 , 11/16 |
| 8 | 41 (31/10) | -0.17 / 0.37 | -0.21 / 0.39 | 0.02 / 0.40 | 22/31 , 8/10 |
All bootstrap CIs of the difference vs raw include 0 (one exception: plain day-mean at k=5, dRho CI 0.003..0.46 —
not a pre-registered accelerator, one of 18 comparisons, OOT does not confirm). Out-of-time (early < 12-02, forward
12-02..12-21): raw AUC 0.61/0.65/0.67; M1 0.61/0.70/0.67; M2 0.52/0.55/0.63 — no consistent gain. Family prior alone:
by-setup rho 0.29/0.26/0.12 but OOT -0.12/-0.13/-0.17 (reverses). Verdict: NEITHER M1 NOR M2 IS FIRM. Configs: tau
grid 5 (tau=25 chosen every time, i.e. little pooling), M2 1, combo 1, prior-only 1, x 3 k x 2 hold-outs.

## The bigger finding (exploratory, raw only, all setups): own early live record does not predict forward avg R
k = 3/5/8/10/15 active sessions -> Spearman with forward avg R = 0.03 / -0.02 / -0.04 / 0.03 / -0.08 (n 169..74).
Forward-BAD base rate 74-81%. So at matched error the naive "avg<=0 & w/o best<=0" early kill is a coin flip
(k=3 TEST: kills 74% of forward-BAD and 75% of forward-not-BAD). The truth baseline's 81/109 vs 8/20 table is
in-sample with overlapping windows and overstates early-read skill. Implication: accelerating the verdict from a
setup's OWN trades is capped by noise; most of the information is the base rate (~3 in 4 new setups lose forward).

## Brainstorm (10+), status
1. Neighbour pooling (empirical-Bayes prior over parameter neighbours) — MEASURED, not firm (prior reverses OOT).
2. Common-day control variate (strip the market-day factor from early R) — MEASURED, not firm.
3. Base-rate triage: treat every new setup as ~75% likely bad and spend seats only where a pre-seat signal (gen
   screen / 2-year backtest) beats that base rate. Needs the gen screen score per setup joined to live forward R
   — not in truth tables; next swarm.
4. Many setups on one signal stream (shadow-everything): run all candidates shadow-only in one account; shadow is
   free capacity (no seats). Fill-model B already calibrated; limit = shadow SRCV1 weight 0 (owner rule) -> PROPOSAL.
5. What-if reps (run 2, 84,663 skipped signals) as extra evidence — no costs in the rows and skip-biased; worth a
   track that cost-adjusts and tests vs forward Live.
6. Paired twins across accounts (same setup, two accounts) to measure execution noise vs edge — little data (dedupe
   drops copies); low priority.
7. Synthetic stress days (replay a setup on the worst/best SPY day types first) — overlaps fastval simulator track.
8. MarcoFlow history as a prior for families it shared — mechanism families only; MarcoFlow family overlap small.
9. Successive halving / bandit seat allocation (Hyperband-style: give seats in rounds, cut the bottom half) — but
   finding 2 says early rounds rank at chance, so halving on own R would cut at random. Do NOT build until a
   predictive early signal exists.
10. Trade-path statistics (MFE/MAE ratio, stop-hit rate) as lower-variance edge proxies — mfe 97% covered; next test.
11. Deflated Sharpe / PBO (Bailey & Lopez de Prado) at the generator stage: haircut by number of specs screened
   (~3,000 per run) so the base rate of seated losers drops — addresses the 75% base rate directly.
12. Stop seating silent setups: 58% of seat-sessions have no trade; predicting activity (not edge) is easy and
   measurable — throughput gain, not verdict gain -> PROPOSAL to owner, playing-time rule applies.
