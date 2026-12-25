Educational only — not financial advice

# A10 addendum by the lead, written before any forward number (2026-12-25). Overrides AMENDMENTS.md where stated.

**A1. Rule 7 failed as written, and is changed openly.** On the 450 logged October top-50 specs, the 2026 block passes (n within 2% for 95.8%, avg R within 0.01R for
93.6%, both for 91.8%). The 2025 block does not (67.6%, 63.3%, both 49.6%; correlation 0.973). By the letter this is INFRA. Reason for going on: Track A does not use the
logged labels. It recomputes the gate and the later result on ONE panel with ONE engine, so it needs the engine to be right (the 2026 block shows that), not the 2025 rows to be
identical. The likely source is the warm-up after the locked gap (not proven). NOTES must state this deviation. Added sensitivity: G1a with labels that leave out 2025-03-03..03-21.
Consequence: results describe the generator's rules as rebuilt, not each logged pick.
**A2. Rule 8.** The builder recovered 100% of logged keys by moving thresholds a rounding step until the logged hash fits. This used every registry key, not results or
tier status, so it brings no leak back. Track A uses the recovered keys; plain-redraw keys only (67-77%) are a sensitivity.
**A3. Known counts, no forward data read:** 43,413 distinct rankable random specs; 28,450 trade 1-40 times a day; 284 of those are positive in both blocks (G1a kept).
**A4. Rule 16, gross gaps.** Gross R exists only from 2026-09 on, so the history-window SD is computed on the net gap. The gross SE = the larger gross bootstrap SE times the ratio
(final net SE / larger net bootstrap SE).
**A5. G5 cells:** the best fifth is taken inside each side x exit-type cell among rankable, active (1-40 a day) specs that meet the trade floor on H1 (>= 8 trades on >= 3 days) and on H2 (same).
G1a floor stays >= 15 trades on >= 5 days over the 49 days. H1 / H2 signs in G1a use the same specs.
**A6. "Gap" weights:** cell gap weighted by kept specs; cells with < 10 on either side dropped and counted.
**A7. T3 source files:** trades.csv.gz (Live, to 12-24) from the A7 folder, copies excluded.
**Configs counted:** 2 tested gates, 1 yardstick test. Everything else is description.
