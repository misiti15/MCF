# GEN RE-MINE 1205 — addendum 1 (written after the base screen, before any ADD1 scoring)

Educational only — not financial advice. Same rules as PREREG.md (sha256 in PREREG.sha256); locked block never read.

## What the base screen showed (stage A, T3 only, 8,000 configs)
- 13 of 8,000 configs met the T3 fitness gate; best T3 day t 1.92 (none >= 2, none near t* 3.82).
- Across the 6,306 configs with >= 50 trades: gross avg R ≈ -0.002, LIVE-L cost ≈ 0.127R per trade, LIVE-L avg R ≈ -0.129
  (2% of configs positive after LIVE-L; 14% after LR8). The fixed part of LIVE-L (≈ 0.04-0.10R per trade whatever the
  stop width) means a small-target geometry needs a gross edge >= ~0.13R per trade, which random specs do not have.
- The 13 gate passers still go to stage B exactly as pre-registered (reported, no change).

## ADD1 search space (declared now)
Mechanism: cost per trade is roughly fixed in R, so the geometry that lets a correct direction call run (no target,
flat at 15:55) gives the largest gross R per correct call. ADD1 = the base grammar with ONLY these changes:
1. Geometry ∈ {hold (stop 1R, no target, flat 15:55), holdtr (stop 1R, 1R trailing stop once +1R, flat 15:55)},
   R = 0.25 x daily ATR (the existing generator geometries; screen R from the generator's own 5-minute path
   simulation mcf/research/generator/data.py `sim` with zero cost, on T3 frames + the 15:05-15:55 tail rows of
   bench_cache/t3/head.parquet; then LIVE-L cost by exit kind: stop when the exit was not the 15:55 close, else market;
   + 1.2 bp borrow on shorts). No new simulator.
2. Side 60/40 short/long, cost floor element, ADV floors, windows, context, triggers, states: unchanged.
3. Seed 20261206; registry keys and base-run keys skipped.

## Draws and threshold
**N_ADD1 = 6,000.** Combined trial count N = 14,000 → **t* = 3.95** (same formula). Every verdict in the final report
(base finalists included) uses t* = 3.95; the base-only value 3.82 is shown beside it.

## Selection, check order, pass bar
Unchanged from PREREG.md: T3 gate (n >= 50, >= 0.1 trades/session, avg > 0, w/o best day > 0, best day < 50%), top 40 by
T3 day t with overlap < 0.60 (T3 picks, roster on 2024-26), exact engine T3 → T2 → 2024-26, same BENCH PASS bar.
