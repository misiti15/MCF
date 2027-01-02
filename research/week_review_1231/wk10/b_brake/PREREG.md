Educational only — not financial advice.

# WK-10 B — burst-brake K6 priority, paired test: pre-registration
Written 2027-01-02 ~07:15 ET, before any lot R of a brake event was joined to a K6 score. Backlog item
`mh-1128-brake-queue-k6-priority`. Research only; BRAKE-BURST keys (30 entries / 10 minutes) are PROT-23 and are not
touched. ONE configuration.

## Expectation, stated up front
Likely FAIL. KM-01 (12-28: the feature set ranks move SIZE, not signed move; per-session Spearman +0.027, day t 1.24)
and KM-03 (12-31: within-setup rank skill +0.018, day t 1.40) say such features rank size and friction, not R. REVIEW
12-31: across the 59 events skipped and taken lots have the same sign 85% of the time (the brake cuts size on one-bet
bursts, it does not select). movehunt_1127: K6 lifts mover capture 4–5× but direction is a coin flip.

## Events (structure only was read: the signals table, no R)
Event = (account, setup, session) with ≥ 1 run-1 signal skipped "burst brake", sessions 2026-11-23..2026-12-30, all 10
journals (mcf-data* state branches as of 2026-12-31): **59 events**, 4,430 skip rows, 20 sessions, 9 accounts.
Rule changes inside the window (for context): BRAKE-BURST itself from 11-23; ARENA one-rulebook (1R = 0.125%, −2R
per-setup stop everywhere) from 12-02.

## Pool, picks and R
- Burst window of an event = [first brake skip − 10 min, last brake skip].
- TAKEN = the setup's Live lots (run 1) in that account whose signal/entry falls in the burst window = the first-come
  lots. k = number of TAKEN lots.
- SKIPPED = the event's brake-skipped signals that have a what-if row (run 2, `why=burst brake`), first signal per
  symbol, symbols already in TAKEN removed.
- Pool = TAKEN ∪ SKIPPED. **K6 pick = the k pool names with the highest K6 score of that session** (ties and names
  without a score: arrival order, unscored last). Baseline = TAKEN. Same lot count by construction.
- An event with k = 0 or no usable SKIPPED lot cannot differ and is dropped (counted and listed).
- R: TAKEN lots = Live R on the LR8 basis (`mcf.costs.with_cost_r`). SKIPPED lots = the what-if row's R (engine costs)
  minus its spread in R and the 0.05R haircut, exactly as `mcf.report.c3score.whatif_corrected` does per lot (never a
  raw what-if sum). This handicaps the K6 side by the haircut — deliberately ("underestimate potential"). One
  sensitivity is shown, labelled, not scored: haircut off.
- K6 score = the frozen MOVEHUNT_1127 logit (research/movehunt_1127/results.json `logit_coef`; 8 features at 09:50:
  gap, rvol, rng, mv, idio, pdr, dv, atrp; log1p transforms; standardised with FIT means / SDs recomputed from the
  same 1-minute history cache, FIT = 2024-10 + 2025-03..2025-09, locked block never read). Live-window features come
  from Alpaca SIP 1-minute and daily bars (GET only) for the pool names and SPY. No refit, no new feature.

## Metric and pass bar (all must hold)
Per event d = sum R(K6 picks) − sum R(TAKEN). Per-lot improvement = Σ d / Σ k over events.
1. Per-lot improvement ≥ **+0.03R**.
2. Day-clustered t ≥ **2** (t of the per-session per-lot difference, Σ d / Σ k within the session, over sessions).
3. Per-lot improvement **> 0 without the best session** and **> 0 without 2026-11-25**.
4. **≥ 60% of setups improved** (setup-level Σ d > 0; a setup whose K6 pick equals its TAKEN set counts as not improved).
Reported as well: per setup and per account table (k, swapped lots, d, per lot), share of picks that differ from TAKEN,
events dropped, the Testing D 11-25 GEN-261027-10 case.

## Verdict
PASS → a record-only shadow proposal card for the owner (no live change). FAIL → `mh-1128-brake-queue-k6-priority`
is closed. Configurations: 1.
