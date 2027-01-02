Educational only — not financial advice

# GW4 grossedge — gross edge vs cost, per setup (PREREG, written before any per-setup number was computed)

BDI green-week wave 2027-01-02. Research only; no config / setup / rule change. Locked block never read.

## Data (Live only)
- Journal run 1, closed trades, accounts A–H = every account except the Graveyard (9 state branches, heads of 12-31 close),
  dates 2026-12-02 .. 2026-12-31 (ARENA window, 21 sessions). One row per lot (dedupe strategy|symbol|date|entry|account).
- gross R = journal `r_multiple` (raw paper broker R, pnl / risk). net R = `mcf.costs.cost_r_lr8` (LR8 basis).
  cost per lot = gross − net. Parity check: pooled gross / cost must reproduce the week review's −55R / 211R (±10%) or the
  study stops as INFRA.
- Setup = `strategy` pooled across accounts (promotion = move). Eligible: ≥ 30 Live lots in the window.
- Pre-trade cost proxy = the signal's `stop_cost_r` (the live cost filter's own number, signals.info) where logged.

## Per-setup columns
lots, days, gross avg R, cost/lot, net avg R, net avg R w/o best day, best-day share, day-clustered t (net), net avg R
w/o top 2 days (mcf/analytics/robust.py where it fits), gross w/o best day, gross day t, share of lots with cost > 0.10R.

## Classes (fixed)
- C1 COST-FLIPPED: gross avg > 0 AND net avg ≤ 0. Sub-flag "robust gross" = gross avg w/o best day > 0.
- C2 GROSS-NEGATIVE (drag): gross avg ≤ 0. Listed against FOOTRACE-EXIT (≥15 active days, ≥30 trades, avg R ≤ 0,
  avg R w/o best day ≤ 0, day t ≤ −1.5) and RETIRE-R3 (≥20 active sessions, ≥150 trades, w/o best day ≤ −0.10,
  last-10-session R ≤ 0) using the ARENA-window record only — flagged, not decided.
- C3 NET-POSITIVE: net avg > 0.

## WHERE cost eats the edge (C1 setups, and pooled for context) — 5 bucket dimensions, fixed edges
- price: <10, 10–20, 20–50, 50–100, ≥100 $
- decision spread_bps: <5, 5–10, 10–20, ≥20
- stop width (|entry−stop|/entry, bps): <50, 50–100, 100–200, ≥200
- hold minutes: <15, 15–60, ≥60
- pre-trade stop_cost_r: <0.05, 0.05–0.10, 0.10–0.15, ≥0.15 (should be ~empty above 0.15: filter)
Per bucket: lots, gross avg, cost avg, net avg. "Cost eats the edge" in a bucket = gross > 0 and net < 0 there.

## Targeted-fix screen (analysis only)
Only pre-trade-knowable dimensions (price, spread, stop width, stop_cost_r) count. A bucket is a fix candidate if, on the C1
set, it holds the net loss in BOTH halves (H1 = 12-02..12-15, H2 = 12-16..12-31) with gross ≥ 0 there. Any resulting
idea = per-setup Workbench copy (≤ 2 changes; Workbench hold WB2 / C3-WB) or a cost-filter threshold change (PROT-22 —
owner + guard evidence). Not applied here.

## Green-day estimate (SIMULATED; never "the rule cost us R")
- In-sample (hindsight): A–H daily net R with and without all C2 setups; green days (daily net > 0) out of 21.
- Walk-forward (the headline): classify C2 on H1 only (setups with ≥ 15 H1 lots, gross avg ≤ 0), remove them in H2;
  report H2 green days, H2 net R change, removed lots' H2 net R with day t, per removed setup (how many improve the book /
  worsen it, by how much).
- Pass bar: PASS if walk-forward removed-set H2 net R < 0 with day t ≤ −2.0 AND H2 green days +≥1; PROMISING if day t ≤ −1.0;
  else FAIL. Part (1) PROMISING if a fix-candidate bucket exists per the rule above.
- Caveat pre-stated: guardrail "books by green %" — this is a measurement, not a book choice; any removal runs through
  FOOTRACE-EXIT / RETIRE-R3 (Friday review), not this study.

## Configurations
1 class rule, 5 bucket dimensions (19 buckets), 1 walk-forward split, 1 in-sample. Total 27 cells; all reported.
