Educational only — not financial advice

# A14 T3: same stocks Live (D3) and freshness of the December arrivals (D4)

Run: `python3 t3.py <work dir>` then `python3 chart.py`. Files: `results.json`, `d3_pairs.csv.gz`, `d4_arrivals.csv`, `../charts/t3_stocks.png`. Described items, no pass bar.
Live = paper trades, testing accounts, Graveyard out. Screen = 2-year screen, Jan-Mar, Aug, Sep 1-15 2026. Same-side pairs only (opposite sides share 0 by definition).

## D3: yes for stock overlap, mostly because of near-copies
| | older pairs (cross-fit) | December arrivals (older fit, unchanged) |
|---|---|---|
| pairs / setups | 4,133 / 199 | 464 / 97 (26 new) |
| score (95% range) | 0.82 (0.77 to 0.91) | 0.78 (0.55 to 0.95) |
| without near-copy pairs [added] | 0.45 (0.30 to 0.59) | 0.63 (0.36 to 0.80) |
| mean overlap, screen / Live | 8.2% / 6.6% | 5.3% / 4.6% |

Older pairs, Live overlap by screen band: 0-5% -> 2%, 5-20% -> 7%, 20-40% -> 16%, 40-60% -> 32%, 60%+ -> 71% (116 pairs but only 20 groups of related setups). Fitted line: Live = 0.7% + 0.72 x screen.
It beats same-family by 0.49 and shared-rules by 0.35 in score on older pairs [added].

**Why Live is lower: skipped trades.** From 12-02, for the 52 older pairs with 40%+ screen overlap: screen 73%, Live *signals* 73%, Live *trades* 60%. Only 35% of signalled stock-days were sent as orders
(per-setup daily stop, spread, cost filter, not shortable). 13% of Live stock-days are in names the screen never signalled. Counting only days both traded pushes the Live figure up a little.

## D4: right direction, too few arrivals to rely on
44 arrivals, 38 traded, 127 active days; only 19 have 3+ active days and 10 have 5+. Highest same-side screen overlap vs fresh share: -0.65 (-0.81 to -0.39).
The 8 near-copies (over 60%) had 6 fresh of 21 active days; the other 30 had 90 of 106. Inside those 30 the link is -0.35 (-0.65 to +0.03): could not tell.

## Read with care
- Dates used are days BOTH setups traded (AMENDMENTS 14). On all dates both were seated, scores are 0.87 / 0.77 [added].
- Sharing stocks is not the same as sharing results; that is T1/T2. The older pairs are not a pre-seat test (AMENDMENTS 16).
- D4 is partly true by construction (more shared names = fewer fresh days), counts gross freshness (A7's net figure is lower: 5, against 12 gross, for the 20 newest), and highest overlap is a lower bound: 24-25 seated setups per date could not be measured.
- Arrival pairs have a median of 3 common days. Session ranges are pulled down slightly by the reweighting noise, so an upper end can sit at or below the score.
- Window spans ARENA 12-02 (size, -2R stop) and the lineup changes of 11-16, 11-20 and 12-07 to 12-21; 12-24 was a half day.
- Configurations: 2 planned, 22 added. One added check ("older pairs in the arrivals' range") turned out empty, since arrivals reach 100%.
