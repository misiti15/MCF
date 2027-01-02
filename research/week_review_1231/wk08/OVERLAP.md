Educational only — not financial advice

# WK-08 item 2 — parent / Workbench-copy overlap (Live, 2026-12-28..2026-12-31)

**Source.** Live only: journal run 1 on the 10 state branches (heads of 12-31). An entry is a submitted signal.
"Identical" = same session, symbol, side and 5-minute decision bar. R is after LR8 costs (`mcf.costs.with_cost_r`).
Rules in effect in the window: ARENA rulebook (12-02), HALT-SCALE-1202 (12-03), ROT-B8 / GY-MOVE-1228 (12-28).
Four sessions, so this is a description of one week, not a verdict on any setup.

15 Workbench copies took at least one entry this week; 9 had their parent live somewhere too.

| Parent (account) | Copy (account) | Copy's one change | Parent entries | Copy entries | Identical | % of copy | % of parent | % of all entries of either |
|---|---|---|---|---|---|---|---|---|
| GEN-261022-05 …holdtr-short (B) | -WB2 (C) | exit: trailing hold → plain hold | 35 | 33 | 33 | 100% | 94% | **94%** |
| RW6-ns2-up3-short-FD (C) | -WB2 (F) | new layer: day range ≤ 1.2 ATR | 8 | 7 | 7 | 100% | 88% | **88%** (one session) |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD (H) | -WB4 (D) | WB3 + SPY exit +0.40% | 43 | 28 | 28 | 100% | 65% | 65% |
| ST7-rsi50dn-long-pm-t1s1-FD (GY) | -WB1 (G) | — | 3 | 2 | 2 | 100% | 67% | 67% |
| RW3-gapdn-rsi5pop-flowsell-short-FD (H) | -WB4 (GY) | SPY exit + intake floor | 41 | 33 | 26 | 79% | 63% | 54% |
| GEN-261028-04 ORBfailUp …long (A) | -WB3 (E) | — | 3 | 3 | 2 | 67% | 67% | 50% |
| NM-ETF-late-dip-di-long (H) | -WB4 (GY) | — | 2 | 4 | 2 | 50% | 100% | 50% |
| RW7-gapdn-bounce-early-short-FD (F) | -WB3 (GY) | entries to 13:00 only | 162 | 20 | 20 | 100% | 12% | 12% |
| RW6G1-ns2-up3-vwap2sd-short-FD (GY) | -WB3 (A) | later start + filters | 10 | 1 | 1 | 100% | 10% | 10% |

## Pairs above 80% (both ways)

1. **GEN-261022-05 (Testing B) and its -WB2 copy (Testing C).** All 33 copy entries were also parent entries; the parent
   took 2 more. On the 33 shared lots the parent made −20.2R and the copy −20.0R, lot-by-lot correlation 1.00: same
   exits too (13 stops, 20 flattened at the close on both sides). The copy's only change is the exit (no trailing
   stop), and this week the trail never came into play. Week total: parent 35 lots −21.6R, copy 33 lots −20.0R, so
   the one idea cost −41.6R across two accounts. The copy has 3 active days: below reps, no verdict.
2. **RW6-ns2-up3-short-FD (Testing C) and its -WB2 copy (Testing F).** 7 of the parent's 8 entries on 12-28, the only
   session either traded this week; −1.3R vs −1.5R on the shared lots. Small, one day.

A copy that only adds a filter is a subset of its parent by design, so "% of copy" is 100% for six of the nine pairs.
The column that shows a doubled bet is the last one: how much of everything the two did was the same trade.
Since 12-02 (file `overlap_pairs_since_1202.csv`, 44 pairs; GEN-261022-05-WB2 first traded 12-29, so its row there
is diluted by the parent's earlier weeks) the only other pair above 80% both ways is NM-RWN5-ns3-mon-weakrs-short (D)
and -WB3 (G), on 2 entries each (a Monday-only setup; too few to mean anything). Next: ST7-rsi50dn-long-pm-t1s1-FD
(while in A) and -WB1 (G) 69% (18 identical of 24 / 20), RW5-…-FD (H) and -WB4 (D) 58% (100 of 159 / 114).

## What this is for

Owner rule (2026-11-18): parent and copy are compared only when they compete or conflict, including "stacked
same-bet exposure". Nothing is moved or switched off here (class OWNER). Card: `../cards/WK-08-parent-copy.json`.

Files: `overlap_pairs_1228_1231.csv`, `overlap_pairs_since_1202.csv`, `code/overlap.py`.
