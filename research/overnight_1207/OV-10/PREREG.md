Educational only — not financial advice.

# OV-10 "Where do costs eat the edge?" — pre-registration (written 2026-12-08 ~04:00 ET, before any outcome was scored)

Research only (analysis; latency / limit-entry projects are GUARDED in CLAUDE.md rule 26 — nothing here proposes an
execution change). No config / setup / ledger change. Live journals only (2026-10-06..12-07; locked block not touched).

## Data
Closed live lots run_id=1, all 10 accounts, identical signals once (c20.read_journals rule), joined to orders.entry_ref
(the decision price when the signal fired). LR8 R = mcf.costs.cost_r_lr8 (one basis across 11-12).

## Per-lot decomposition (exact identity, no config)
risk_d = |entry_ref − stop| (decision risk).
- gross_dec R = side·(exit_ideal − entry_ref)/risk_d, exit_ideal = stop price on stop exits, else the actual exit fill
  (target limit, market flatten / time stop).
- entry slip R = side·(entry_fill − entry_ref)/risk_d; stop slip R = side·(stop − exit_fill)/risk_d on stop exits.
- LR8 cost R = (pnl − r_lr8·|entry−stop|·shares)/(risk_d·shares) (modelled real-book costs on top of paper fills).
- all-in R = (pnl − LR8 cost $)/(risk_d·shares) = gross_dec − entry slip − stop slip − LR8 cost.
Also shown: fill R (r_multiple, paper fills, fill risk) and LR8 R (the house number, fill risk).

## Pre-declared configs (13)
1. Cost-eaten rule (1): setups with >= 30 lots, gross_dec avg R > 0 and LR8 avg R <= 0 (and the all-in variant).
2. Feature buckets (6, descriptive, on all lots; cost-eaten setups vs the rest): price (<10, 10-30, 30-100, >=100),
   quoted spread bps from meta (quartiles), shares (<10, 10-49, 50-199, >=200), entry hour ET, side, stop distance in bps
   of price (quartiles). Metric: total friction R = gross_dec − all-in, per lot.
3. Picker (6): the walk-forward Monday pick of mcf/report/primary_candidates.py (_wf_proven: >= 20 lots before the week,
   avg R w/o best day > 0, ranked by C20), non-Graveyard lots, re-run with the ranking R swapped:
   P0 = LR8 R (today's picker), P1 = gross_dec R (cost-blind), P2 = all-in R (LR8 + entry/stop slip vs decision);
   N ∈ {5, 10}. Every book is then SCORED on the same yardstick (LR8 R; all-in R shown too) with the account_sim engine
   (primary_candidates.account_sim / _sim_book, 1% risk, $100k) and weekly R. Baseline: 200 random draws of N from the
   same week's eligible P0 pool. Reported: weekly membership overlap vs P0, book R, trades, avg R, w/o best day,
   best-day share, day t, w/o top 2 days.
Pass for "re-ranking matters": P2 book beats P0 book by > 0.03R/trade on LR8 R with day t of the paired daily
difference >= 1.5 at both N. Otherwise informational.
Rule changes inside the window: cost filter 0.15R in Testing 10-30, LR8 11-12 (re-costed), TSZ1 half-size testing lots
11-17, ARENA-U2 12-02 (cost filter everywhere, 1R = 0.125%), HALT-SCALE-1202 12-03.
