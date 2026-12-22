Educational only — not financial advice.

# DECAY-1222 — how much of a live record holds up afterwards? (pre-registration)

Owner approval: chat 2026-12-22 ("Yes do both"). Report only: no change to C3-BAR2, the C20 rank, config or any rule.
Written and pushed BEFORE any scoring.

## Question
How much of a setup's live avg R (after costs) carries into the next 15-20 sessions, and how hard should young records
be shrunk? Prompt: the old Primary six were about +0.22R/trade by 11-16 and about -0.09R from 11-17 to 12-21 (journal R).

## Data
- Live journals (journal.db, run_id 1, kind 'paper', closed rows) of all 10 data branches: mcf-data, -testing,
  -testing2, -explore1, -livelab, -testingd, -testinge, -testingf, -gen, -graveyard (copies fetched 2026-12-22 15:46).
- Sessions 2026-10-06 .. 2026-12-21 (12-22 in progress, never used).
- R = LR8 basis (`mcf.costs.cost_r_lr8`), every row.
- Identical signals counted once: strategy|symbol|date|entry minute (the footrace / C20 dedupe), keeping the first
  account in shadow_calib.BRANCHES order.
- Setup = strategy id (a WB / FD copy is its own setup, owner 2026-11-18).
- Day type = `bucket` (SPY 09:50 state up / flat / down) from research/bdi/upshort_1222/live_daytypes.csv.
- Rule changes in the window (from research/ledger.jsonl) are marked; the big one is ARENA (12-02: -2R per-setup
  daily stop everywhere, uniform 1R = 0.125%). LR8 cost model effective 11-12 (pre-11-12 rows re-costed, one basis).

## Cutoffs and samples
- Cutoffs = every Friday close 10-30, 11-06, 11-13, 11-20, 11-27 (5 cutoffs). Each has >= 15 later sessions.
- Eligible at a cutoff: setup with >= 20 live trades on or before the cutoff (N = 20, the candidate minimum).
- Outcome window (primary) = the next 15 sessions after the cutoff (same length for every cutoff).
  Secondary: the next 20 sessions (cutoffs 10-30 .. 11-20 only).
- A setup-cutoff enters the fit only if it has >= 5 trades in the outcome window; the count that went quiet
  (< 5 trades: archived, benched, rare) is reported with its past stats (survivor check).

## Past measures (at the cutoff, all trades to date)
avg R; avg R w/o best day (best session's trades dropped); day-clustered t (t of the per-session mean R); best-day
share (best session R / total R, only when total > 0, else 1.0); trades n; traded sessions; C3-BAR2 shrunk score
n/(n+150)*avg + 150/(n+150)*(-0.10); C20 score (first 20 lots per setup-day, avg x m/(m+20)).

## Outcome
(a) future avg R per trade (all trades in the window); (b) session-equal-weighted: mean over the window's traded
sessions of that session's avg R per trade.

## Fits
1. OLS future = a + b * past avg, each setup-cutoff weight 1, all rows and by bins of past trades (20-40, 40-80, 80-150,
   150+) and past sessions (<10, 10-15, 15-25, 25+). b = share of the past edge that survives. Errors: cluster-robust
   (CR1) by setup, plus a 2,000-draw block bootstrap by setup for the all-rows slope.
2. Best predictor: for each past measure, the slope, R^2 and Spearman rho vs future avg (a) and (b).
3. Shrink fit: pred = n/(n+k)*avg + k/(n+k)*prior; grid k in {0, 5, 10, ..., 2000} and prior in [-0.30, +0.20] step
   0.005; minimise mean squared error vs future avg (a), each row weight 1. Bootstrap by setup (500 draws) for k and
   prior intervals. Compared with the current k = 150, prior = -0.10 (MSE and rank correlation).
   Secondary shrink variants (reported, not chosen between by hindsight): n = sessions instead of trades; avg w/o
   best day in place of avg; MSE weighted by future trades.
4. Day-type mix check: per setup-cutoff, mix-expected future = sum over day types of the setup's past avg R in that day
   type x the future window's share of the setup's trades in that day type (a day type with < 5 past trades uses the
   overall past avg). Decay = past - future splits into mix part (past - mix-expected) and within-type part
   (mix-expected - future). Averaged over rows.
5. ARENA split: slope and decay per cutoff, and future R split into trades before / from 12-02.

## Config count (reported in NOTES)
5 cutoffs x 2 windows x 2 outcomes; 8 past measures; 9 bins (all + 4 trade + 4 session); 4 shrink variants.
Primary result = window 15, outcome (a), all rows, shrink on trades. No other variants are added after scoring
without being labelled "added after scoring".

## Apply to today
Re-score the top-10 Primary candidates in docs/live/primary_candidates.json (branch
claude/intraday-trading-system-witis4, asof 12-21) with the fitted shrink and the current one, using their listed trades
and avg R.

## Decision rule
If the fitted (k, prior) beats (150, -0.10) out of sample in the bootstrap (current pair outside the 80% bootstrap
region for k or prior, and lower MSE), add an OPEN decision DECAY-SHRINK (owner's yes needed; rule-23 / protected-type
change). Otherwise report only.
