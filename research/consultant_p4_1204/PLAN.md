Educational only — not financial advice

# Consultant Part 4 — overnight 2026-12-04 → 12-05 (plan, pre-registered before results)

Research + housekeeping only. No setup / exit / risk / config change applied. Data: Live journals (runs.kind='paper') of all
10 `mcf-data*` branches pulled 12-04 ~17:30 ET via gh api, LR8 R after costs (`mcf.costs.cost_r_lr8`), identical signals
once (strategy|symbol|date|entry minute), 2026-10-06..2026-12-04. Rules in window: ARENA-1201 (from 12-02: −2R per-setup
stop in A–H), HALT-SCALE-1202 (from 12-03: no fixed −20R halt in A–H, LATCH-OPEN, 2.5R × setups backstop); before 12-02
Testing accounts ran without the per-setup latch (ST-A, 10-23..12-01).

## W1. Walk-forward test of the candidate-group picking rule (reporting only)
Each session d, members are picked from non-Graveyard lots dated < d only; their lots on d are scored (all non-GY accounts).
"Live now" is approximated by "had a non-GY lot within the 5 sessions before d" (assignments history not reconstructed);
the Graveyard-origin filter is not applied back in time. Rules (N = 10 and N = 5 → 8 configurations, plus 2 baselines):
- R0 current: >= 20 trades, avg R w/o best day > 0, rank by C20.
- R1: R0 + best-day share < 50%.
- R2: R1 ranked by the C3-BAR2 shrunk estimate n/(n+150)·avg + 150/(n+150)·(−0.10) (full record, not the non-overlap
  record — simplification, stated).
- R3: R0 ranked by shrunk estimate (isolates the rank change).
- Baselines: every non-GY setup; vetted_book.json (PR #298) weekly 30/15 and 20/8 books for comparison.
Metrics per config: sessions, trades, total R, avg R/lot, median day, green %, worst day, total w/o best day, best-day
share, day-clustered t; split: before ARENA (to 12-01) / ARENA (12-02..12-04) and with/without 11-25. Per-setup in/out
effects of R1/R2 vs R0 (setups added/removed and their R on the days they differed). First scored session = first d with
>= 5 eligible setups under R0.

## W2. Live-funds readiness audit vs research/arena_1130/PLAN.md section 5 (4 steps) + operations (10 sessions):
flatten failures, phantom / leftover positions, stale data, dropped cron runs (GitHub Actions run history), cost model
(live entry slip vs model), risk rules firing as designed (−2R stop, HALT-SCALE backstop, SHOCK-V, burst brake).

## W3. Leaks by category (setup / day type / time-of-day / family / side), remedies with per-setup effects; guardrail
items (rule 26) flagged with the prior result, not pursued without the owner.

## W4. Skeptic review of the Mechanic (research/workbench/wb_night_1204/) and Pyramid PM (round4_1204) at ~04:30 ET.

## W5. MONDAY_PLAN.md: ranked changes, owner-yes vs housekeeping.

## Added 12-04 ~18:45 ET, before running it (post-hoc to W3 leak 1, 1 configuration)
W3b: open-risk budget B = 4 applied ONLY to setups whose pile-up days (c20 definition) are net negative (`pile_r` < 0) on
the non-GY Live record before that day (walk-forward); all others unchanged. Same windows and per-setup report as W3.
