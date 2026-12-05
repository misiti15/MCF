# Live-pocket miner — addendum 1 (written before any LR8-basis or bench number was looked at)

Educational only — not financial advice.

## Bug found and fixed before any use of results
The journals mix ET (`-05:00`) and UTC (`+00:00`) timestamps. The first scoring pass parsed the clock text only, so
~49% of trades got an entry minute 5 h late (clamped to 16:00) -> features from the WHOLE session (lookahead). That
pass showed 349 "survivors" (e.g. range position .8+, minutes-since-extreme 16-60), all artifacts. Fixed
(`pd.to_datetime(utc=True).tz_convert(ET)`), features rebuilt, grid re-scored: 3,691 cells, **0 survivors**,
3 near-misses (spy30 <−0.2 × dayal >2 / × mopp 180+ / × rpos .6-.8, all with avg w/o best day < 0 in D). Per the
PREREG fill rule the 3 near-misses go to the bench, labelled NEAR-MISS. Both passes count as configurations.

## A1 — LR8-basis discovery (bench still decided by LIVE-L)
Same grid, same rules 1-4, with LR8 R instead of LIVE-L R for the live selection only. Up to 12 survivors (ranked by
min day t of the halves, sprd excluded) go to the bench; BENCH PASS bar unchanged (LIVE-L).

## A2 — bench-first discovery (round 5 next step 2: mine one clean window, check on the other, then 2024-26, then live)
Same grid minus sprd, 1-way and 2-way cells, on the walked roster trades of T3 (after the per-setup testing book on
LIVE-L R). Discovery survivors on T3: n ≥ 300, ≥ 50 traded sessions, LIVE-L avg > 0, w/o best day > 0, day t ≥ 2.0,
≥ 5 setups with positive avg (≥ 10 trades), avg w/o largest-contributing setup > 0. Ranked by T3 day t; top 12 go to
the full BENCH PASS bar (T3 and T2 and pooled and 2024-26 and trades/session). Additional live check for any pass:
LIVE-L avg > 0 in live half C (reported; a pass with C ≤ 0 is labelled LIVE-CONFLICT and not stubbed).

## Accounting
A1 cells and A2 cells count as configurations next to the 7,382 cells of the two PREREG passes.
