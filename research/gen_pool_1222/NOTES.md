Educational only — not financial advice

# GEN-POOL-1222 — research-only Setup Generator batch (owner task 2026-12-22)

**Result: pool of 200 tier-1 candidates, 66,000 configurations scored** (22 batches × 3,000 random specs, seeds
2026122201..2026122222; 0 Setup-lab seed specs, all 144 already in the registry). Stopped on the ~200 target, not on
quality: batches kept giving 7-20 tier-1 specs each (319 tier 1 in all; 113 skipped by the 0.60 overlap rule; batch 22
was cut at 3 picks when the pool hit 200). **Nothing seated or enabled**; no config, assignments, ledger, registry,
module, decisions or inbox writes. Seating stays with the nightly seat fill and the owner.

Source label: **2-year screen** (the generator quick screen). Costs in (production-cost R), first qualifying 5-min
bar per symbol-day, day-clustered t; train ≤ 2025-12, valid 2026-01..2026-12-21; locked block 2024-11..2025-02 never
read. Weight 0 toward any On Deck / Primary minimum (SRCV1); not live, not a tested edge.

Files: `pool.csv` (one row per candidate: definition, family, side, window, exit, screen stats, up/flat/down split,
valid-period split, w/o best day / w/o top 2 days / best-day share, overlap, mechanism class + quality + text,
spec JSON), `SUMMARY.md` (counts, mechanism classes, batches, top 25), `pool_meta.json` (configs scored, per-batch
counts, panel, args), `spy_daytypes.csv` (the day labels), `run.log`, `code/`.

## Headline (read this before using the pool)
1. **Most of the pool is a market-direction bet.** By SPY 09:50→close (up > +0.3%, down < −0.3%; 138 up / 225 flat /
   115 down sessions): shorts' median avg R is −0.30 on up days and +0.26 on down days; longs' is the mirror image
   (+0.25 up / −0.36 down). The context filter (SPY / QQQ / breadth) does most of the work.
2. **Shorts that make money on up days (the owner's condition): 6 of 111** (≥ 30 up-day trades, avg R > 0):
   POOL1222-006, -117, -128, -144, -166, -188. Only **POOL1222-006** (AM short, holdtr, 1.7/day) also stays
   positive without its top 2 days and on all three day types (valid avg +0.136R, t 2.33): the pool's standout.
   91 shorts are negative on up days.
3. **Down-day-only: 84 (83 short / 1 long)** = positive on down days, up and flat days negative or < 30 trades.
4. **Big days carry most records**: best-day share ≥ 50% in 179 of 200; avg R w/o best day ≤ 0 in 111; w/o top 2 days
   ≤ 0 in 168. Only 32 stay positive without their top 2 days (24 of those coherent, 16 short).
5. **Weak statistics**: tier 1 only needs train AND valid avg R > 0. Valid day-clustered t ≥ 1 in 23, ≥ 2 in 2. With
   66,000 configurations scored, expect many tier-1 picks to be luck.
6. A robust core (w/o top 2 days > 0, coherent mechanism, valid t ≥ 1): **9** — POOL1222-001, -006, -039, -064, -067,
   -081, -096, -107, -191 (6 short, 4 of them down-day-only).

Counts: **111 short / 89 long**. Mechanism: 145 coherent / 55 weak (weak = layers point opposite ways; flagged, kept).
Classes: mean reversion 56, continuation 37, pullback in trend 34, turn/reversal 24, drift with the day 20,
volatility/flow event 18, fade of an extended day 11. Overlap: median 0.42, max 0.60.

## Process (same as GEN-WEEKLY-1220 / GEN-FILL-1221)
The generator's own code, unchanged (trunk decafa46d in a detached worktree, so the registry, account_gen.yaml with
the GEN-FILL-1221 picks, and every account's config were current): `quantile_table` per batch seed, `generate`
(3,000 specs; 66,493 registry keys + earlier batches never repeated; 166 prior families avoided), `screen`, `rank`,
tier/score rules, and `_pick_pass` overlap (> 0.60 vs 60 enabled non-GEN lab setups on 2025-06 / 2026-03, 13 non-lab
setups not checkable as in the real runs; vs all 143 GEN specs in account_gen.yaml and earlier pool picks on the full
history). Pool differences: keep every tier-1 candidate that passes overlap (not the top --n); no --min-long pass
(owner: default mix, shorts fine); one pick per family, with picked families avoided in later batches.

Data: no Alpaca calls. The 1-minute cache was rebuilt from the repo's release packs (`bars2y-*` 2024-09..2026-10-05,
`bars-2026-10/11/12` live-session bars to 2026-12-21), lab universe (1,226 symbols), RTH (code/fetch_packs.py). Then
the standard research/history2y/build_frames.py --context, research/bdi/cwt/test_b/prep.one head/tail rows
(code/headtail.py) and earnings_yf.parquet from research-data. The packs contain no locked months, so indicator and
adv20 look-backs in early 2025-03 bridge the gap from 2024-10 instead of using locked bars (the earlier rebuilds read
those bars for warm-up only). Minor; it affects the first weeks of 2025-03 only.

Day types: docs/live/spy_daytypes.json is on neither this branch, trunk nor mcf-data, so the owner's stated rule was
applied to the SPY 1-minute cache (09:49 bar close → last RTH close, ±0.3%). Day-type verdicts need ≥ 30 trades on
that day type ("thin" otherwise), because the context filter bunches each setup's trades on one day type.

Mechanisms: code/mechanism.py reads each layer's direction (fast trigger vs slow state) against the side and the
market context. That is a rule-based reading of the conditions, not proof of cause.

Rule context: the screen spans 2024-10..2026-12-21 and is a backtest (no live rules apply). Any seat taken from this
pool will trade under ARENA (12-02) / HALT-SCALE-1202 rules, which the screen does not model (fills, slots, borrow,
−2R per-setup stop).
