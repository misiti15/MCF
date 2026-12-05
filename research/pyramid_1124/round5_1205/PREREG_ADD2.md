Educational only — not financial advice

# Pyramid round 5 — addendum 2 (written and pushed BEFORE any of these numbers exists)

Already scored (PREREG.md, PREREG_ADD1.md): lane T 0/5 hold T2; lane 1 W2 fails T3 (-0.265, t -2.77) -> "T2-only, likely
noise"; NM-RWN4 restructure fails T3 (-0.142); lane 3 0/6; lane 4 WASH1 0/2.

## Lane 6 — the whole WB-TOP30 roster, AS-IS, on BOTH clean windows (T2 2023-01..2024-09-13 and T3 2021-2022)
Why: path-to-live step 4 asks for a positive out-of-sample bench; T2 + T3 (~930 sessions, a bull, a bear and a mixed
year) are the only windows no generator, swarm or Workbench round ever saw. No tuning: each of the 58 parents in
research/workbench wb_top30_1204 blocks_live.json exactly as its live module + YAML block, the same 1-minute pipeline and
testing book, LIVE-L decides (LR8 shown). Lane-T setups, the book trio and NM-RWN4 are re-reported, not re-counted.
**Rule (fixed now): HOLDS-BOTH** = on T2 AND on T3 separately: LIVE-L avg R > 0, avg R w/o best day > 0, best-day share
< 50%, >= 30 trades; AND pooled T2+T3 day-clustered t >= 2.0. A HOLDS-BOTH setup is TIER A if also LR8 > 0 in both and
its random-entry control (same 1-minute walk, 50 draws) is >= 95th pct on the pooled windows; else TIER B. Anything
else FAIL. With 50 new configs the expected number of false HOLDS-BOTH by chance is reported next to the result
(each window is ~a coin flip for a zero-edge setup on avg R; the both-window + t >= 2 bar is the guard).
Caveats fixed now: breadth / breadth_open context on T2 / T3 comes from the 472 / 465-name universes (T1 ~1,200); ETB
uses today's list applied backward (survivorship); ETF setups only see the ETFs in the 488-name list.
Counting: 58 - 8 already counted = **50 new configs** -> round 5 total 76; Pyramid lineage ~536.
