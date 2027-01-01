Educational only — not financial advice

# AMENDMENTS to PREREG — A22 backtest cost refresh (critic, 2027-01-01, before any scoring)

Binding, on top of PREREG.md. Verdict thresholds are unchanged. Seen by the critic: code, schemas, row counts per window /
account / exit reason, FIT-window cleaning counts, stored calib_live.json. No cost, slip or error number of GAP or TEST was computed.
Facts found (Live, paper, run 1): raw trades FIT 34,868 / GAP 2,053 / TEST 12,468. FIT cleaning with prep() gives 32,111 used
(stored fit 32,131; 20 short). bar_time is missing for all of 10-06..10-13 (1,846 trades), so the real fit window is 10-14..11-25.
Raw mix moved a lot FIT -> TEST: target exits 36% -> 19%, flatten 26% -> 46%, Graveyard 32% -> 36%, Testing G 15% -> 5%,
Testing A 20% -> 7%, median shares 11 -> 6.

**A1. Winsor bounds are frozen, not per window.** PREREG clips realised cost at the scored window's own 1st / 99th percentile
(and tab() does it per group). A fatter TEST tail then gets a looser clip in one cell and a tighter one in another; the yardstick
moves with the thing measured. Binding: primary E uses ONE pair of bounds = the pooled 1st / 99th percentile of real_R on the
cleaned FIT set (what fit() trained on), applied unchanged to every window, cell, subgroup and bootstrap draw. Own-window
clipping (PREREG's original) and no clipping stay as sensitivities. Report the share of trades clipped at each bound, FIT vs TEST.

**A2. Parity gate, tightened.** Add: (a) used-trade count within 0.5% of 32,131 and the start date stated as 10-14 (bar_time);
(b) with A1 bounds the frozen cells' FIT in-sample E must be 0 +/- 0.001R in every cell (OLS with intercept guarantees it);
if not, INFRA. This makes TEST E a pure drift number; the -0.013R odd-day figure is context only.

**A3. Bootstrap, fully specified.** Cluster = session date (all accounts of a date move together; not date x account). Resample
the 21 TEST dates with replacement, seed 20270101, 2,000 draws, percentile 5 / 95; the same draws for pooled, every cell, every
sensitivity and every paired comparison (refit vs frozen, Testing vs Graveyard). With 21 clusters the range is somewhat too
narrow: say so beside every range, and show the t of the per-session mean E next to it.

**A4. Primary cell list frozen by count before scoring.** Write the list of cells with >= 200 cleaned TEST trades (counts only)
to cells_primary.json before any E is computed. Cells below 200 are shown as information, never dropped silently.

**A5. Cell MISS cannot hide behind a wide range or one day.** (a) A cell with |E| > 0.03R whose range includes zero is labelled
UNRESOLVED (not "ok"); a PASS with any UNRESOLVED cell is written "PASS, n cells unresolved". (b) Every MISS shows E without its
most extreme session and that session's share; a MISS that falls to |E| <= 0.03R without it carries a "1 day" tag (verdict
unchanged, tag mandatory). (c) State once that 17 cells at 90% give about 1-2 range exclusions by chance.

**A6. Mix shift vs true cell drift.** Pooled E mixes cell drift with the large mix change above. Binding, beside the pooled E
(which still sets the verdict): (a) pooled E re-weighted to the FIT cell shares (15 price x kind cells); (b) each primary
cell's E re-weighted to its FIT stop-width mix (4 width buckets), because a/width + b misfit turns a width shift into fake
drift; (c) per cell, FIT vs TEST median price, median width, number of setups, largest setup's trade share, and E without
that setup. A MISS that disappears under (b) is reported as "mix, not drift". If pooled and (a) fall in different verdict
classes the headline says "split: mix-driven".

**A7. Graveyard and the Testing accounts.** Graveyard is about 36% of TEST and is not under the ARENA rulebook. The pooled number
keeps the verdict (parity with the fit), but the verdict line must show Testing-only E and Graveyard-only E with ranges next
to it; if Testing-only lands in a different class, headline = "split by account group". Never average the two silently.

**A8. ARENA share halving: what it can and cannot do.** Every charge in the realised cost is per share (LR8 stop
max($0.02, 4 bp), market max($0.01, 1 bp), entry 1 bp, SEC / CAT; TAF capped per sale only) and R = per-share cost / per-share
risk, so halving shares cannot move cost_R by arithmetic. Any before / after 12-02 gap is fill quality or mix; do not attribute
it to "fixed minimums x smaller size". The $0.02 / $0.01 minimums are fixed dollars, so they bite with price and width inside a
bucket: the A6(c) medians are required for the 5-10, 10-20 and 20-50 cells. The share-count cut is information only.

**A9. Cleaning survivorship: drop-rates the builder must report** (table: FIT / GAP / TEST x Testing / Graveyard, count and %
of the previous step): no ref_price; no bar_time; multi-part; unmapped exit reason (list the reasons); |fill - ref| > 2%;
price < $5; no exit-minute bar (stop / market only); risk <= 0; bad exit bar (> 10%); moved stop; duplicate k. FIT reference:
bar_time 5.3% (all 10-06..10-13), multi-part 380, 2% filter 3, missing bar 113, bad bar 103, moved stop 314 (2.5% of stops).
The 2%, bad-bar, missing-bar and moved-stop filters depend on the outcome. If any of them drops a TEST share more than
0.5 points or 2x away from FIT, add one bound run: those trades kept wherever a cost can be computed (clipped by A1), shown
beside the primary E. If bar_time is missing for any TEST session, name the session and its trade count.

**A10. Half-day and holiday weeks.** 12-24 stays in (sensitivity without it, as planned). Add a week table that marks
12-21..12-31 as holiday weeks; no verdict from it. GAP includes the 11-27 half day: information only, as planned.

**A11. Refit split.** (a) Write the primary verdict to verdict.json before any refit code runs. (b) Both models are scored
on 12-17..12-31 with the A1 bounds; the refit's own fit clips at its fit window's percentiles as fit() does. (c) "mean |E| over
the primary cells" = trade-weighted, over cells with >= 100 trades in the scoring half; cells below the 50-trade fit floor use
the kind fallback as in fit() and are listed. (d) The scoring half is all holiday weeks: say so. (e) An all-TEST candidate
is named cells_candidate_UNVALIDATED.json, stays in this folder, and the report says it has no out-of-sample score.

**A12. "How far 2-year results move" made well-defined.** PREREG defines movement only through candidate cells, which exist
only if the refit is "better". Binding: the main movement number is always -E (realised minus frozen prediction) per primary
cell on TEST, with its range; candidate-minus-frozen is secondary and only if A11 passes. Weighting: Live mixes use each
trade's own price and width; the even grid = 5 price buckets x widths 35 / 75 / 150 / 300 bp x 3 kinds, equal weight. Report
the three results as a range, never one number, and note that TEST's exit mix (19% targets) is unlike a typical backtest.
Folder count: margin = the published avg R after LIVE-L minus zero; count only where added cost (movement > 0) exceeds it;
show n folders read, n with a usable published number, n below; no folder is named as overturned.

**A13. Configuration count is now 8:** frozen LIVE-L with A1 bounds (primary); LR8-research; the one refit; sensitivities
own-window clip, no clip, without 12-24, Testing only, A9 filters-kept bound (run only if triggered). The A6 / A7 re-weighted
views are reporting cuts of the primary run, not new configurations. Anything else is [added] with no verdict.
