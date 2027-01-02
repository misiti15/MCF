Educational only — not financial advice

# GW11 whatworks — pre-registration (written 2027-01-02 before any scoring)

## Question
Which setups have a robust positive Live record over the whole Live history, and can we give them more reps /
seed derived copies from them?

## Data (pre-registered)
- Source: **Live** only. Journals run 1 (kind paper), every account except the Graveyard (primary, testing, testing2,
  gen, livelab, explore1, testingd, testinge, testingf), closed lots, entry dates 2026-10-06..2026-12-31.
- R = after LR8 costs (`mcf.costs.cost_r_lr8`). Identical signals booked in two accounts (same setup, symbol, date,
  entry minute) count once (first account in BRANCHES order).
- Unit = setup id exactly as journaled (a `-WB<n>` / `-FD` copy is its own setup).
- Graveyard trades excluded; a setup's lots in other accounts before/after a Graveyard stint count.
- Locked block 2024-11-01..2025-02-28 not read.

## Census bars (pre-registered, all must hold)
1. active days ≥ 15 (distinct sessions with ≥ 1 closed lot)
2. lots ≥ 30
3. avg R w/o top 2 days > 0 (`mcf.analytics.robust.wo_top_days`, k=2)
4. day-clustered t ≥ 1.5 (`mcf.analytics.robust.day_t`, per-session mean R)
Also reported (not gates): avg R, avg R w/o best day, best-day share, total R, first/second half (by active-day
order) avg R, ARENA-window (12-02..) avg R. One configuration (the census) — the multiple-testing base is the
number of setups meeting bars 1-2; the expected number passing bar 4 by chance (one-sided t ≥ 1.5 ≈ 7%) is reported.

## Survivor profile (descriptive, pre-registered)
- Mechanism (plain English, from the setup definition), side, entry window (median / IQR entry time).
- Day-type: R on SPY-up vs SPY-down afternoons, SPY return 09:50 → 15:55 (direction anchor after 09:50).
- Correlation of daily R among survivors (pairwise, sessions where both traded; and on the full calendar with 0 for
  no trade) and with the "short book" = all Live short lots of non-survivor setups (non-Graveyard) per day.
- Current seat/account (config on claude/intraday-trading-system-witis4), footrace bench status, arena_priority.

## Questions
1. Reps: which survivors are not getting full reps (benched share in footrace plan, lots/active day vs its own early
   rate, account, enabled?). Proposals only, tagged with the rule that covers them.
2. Derived copies: at most 3 ideas, each ≤ 2 changes from a survivor parent, pre-registered in AMEND (below) BEFORE
   their 2-year backtest is run; C3-WB check (no copies of a losing parent with 100+ live trades); WB2 hold noted.
   Pass bar for a derived idea (2-year backtest, costs in, locked block excluded): avg R > 0 after costs, avg R w/o
   best day > 0, day t ≥ 1.5, and not worse than the parent's 2-year backtest avg R by > 0.02R on the same engine.
3. SIMULATED survivor book: daily sum of survivors' Live R (1 lot each as journaled): green-day rate, mean, median,
   worst day, w/o best day. Labelled SIMULATED (hindsight selection) — a feasibility read, NOT a book pick
   (C3-BAR2 guardrail). Also shown: the same book built walk-forward (survivors picked on 10-06..11-30 only, scored
   12-01..12-31) to show the hindsight gap.

## AMEND-1 (written after the census, BEFORE any 2-year backtest is run)
Census result known at this point: 1 survivor of 81 eligible setups (ST3-rsi5up-short-pm-t1s1-FD). No backtest of the
ideas below has been run. Parent: ST3-rsi5up-short-pm-t1s1-FD (Live avg R > 0 and w/o best day > 0 → not a losing
parent; C3-WB's "no copies of a losing parent with 100+ trades" does not apply). Its Live problem is REPS (52 lots in
20 active days over 61 sessions), so the derived ideas widen the same mechanism (failed gap-up, short the dead-cat
bounce above VWAP) rather than tune its exit (exit rules: 0 of 3,836 helped, KNOWLEDGE §3).
- D1: gap up > 0.5% (parent 1.0%) — 1 change.
- D2: down > 2.0% from the open (parent 3.0%) — 1 change.
- D3: D1 + D2 — 2 changes.
Engine: the 2-year backtest (research/history2y frames, mcf.research.gates.lab_trades, production costs incl.
time-of-day entry costs; note: production cost model, not LR8, which needs live fills), window bar close 09:50-15:00,
adv20 ≥ 95M, first qualifying bar per symbol-day, t1s1. Months 2024-10, 2025-03..2026-12 as stored; locked months
never loaded. Parent re-scored on the identical pipeline. Configs = 4 (parent + 3).
Pass bar per idea (all): avg R > 0; avg R w/o best day > 0; day t ≥ 1.5; avg R ≥ parent avg R − 0.02R; and
positive on BOTH halves (sessions before 2026-03-10 = 'unseen', and from 2026-03-10). Reported also: n/day (the point
is reps), best-day share, w/o top 2 days, up/down afternoon split. The overlap with the parent (share of parent
symbol-days also in the idea) is reported; ideas add reps only through NEW symbol-days.
