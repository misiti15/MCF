Educational only — not financial advice

# A14 T2: how good can a repeat forecast be, and does the 60% overlap rule hold up Live?

Older setups only (first seated before 12-07), Graveyard excluded. "Overlap" = shared stock-days in the 2-year screen / the smaller setup's.
"Live" = paper trades, LR8 costs in. Ranges are 95%, the wider of resampling setup clusters or days. Described only: no bars, no rule change proposed.

## D1: one pair's correlation from a few days is mostly noise (Live)
| Read | Pairs | Link between first and second reading | After removing the long/short effect |
|---|---|---|---|
| Earlier (to 12-04) vs later (12-07..12-24), 5+ days each | 572 (44 clusters) | 0.28 [0.07, 0.52] | 0.15 [-0.00, 0.42] |
| Odd vs even shared days, 10+ days, to 12-04 | 1,372 (58 clusters) | 0.18 [0.07, 0.35] | 0.10 [0.02, 0.26] |
- With 5 shared days about 11% of the spread in pair correlations is real; 14 days 37%; 40 days 66% (estimate; assumes normal daily results).
- So even a perfect forecast would score only about 0.33 on 5-day pairs. That caps what P2 can show. It is an estimate, not a hard limit.
- Pairs at 0.5 or higher early (average 0.68) averaged 0.22 later.

## D2: the 60% rule (screen overlap against Live), same side
| Overlap | Pairs / clusters | Live correlation 10-06..12-04 | Live stock-days shared | ARENA 12-02..12-24 correlation (pairs) | ARENA shared |
|---|---|---|---|---|---|
| 0-20% | 2,682 / 102 | 0.14 [0.09, 0.20] | 4% | 0.14 (613) | 4% |
| 20-40% | 185 / 52 | 0.23 [0.08, 0.37] | 19% | 0.21 (39) | 24% |
| 40-60% | 48 / 18 | 0.37 [0.14, 0.57] | 35% | 0.51 (13) | 33% |
| 60%+ | 104 / 18 | 0.55 [0.28, 0.69] | 66% [50, 80] | 0.62 (19) | 86% [69, 97] |

- **Correlation climbs gradually; no step is proven at 60%.** 40-60% to 60%+: +0.18 [-0.02, 0.35].
- **Shared stocks do jump there:** +32 points [20, 45]; ARENA +53 [36, 80].
- **Opposite sides:** main-window correlation -0.11 / -0.11 / -0.17 (ARENA -0.13 / -0.40, the last on 11 pairs), stock-days shared 4% / 8% / 10%; the 60%+ band has no pair with 5+ shared days, so ignoring side is untested above 60%.
- Not just copies: without -FD/-WB/-RQ copies 60%+ is 0.52 [0.19, 0.67]; without the biggest cluster 0.56 [0.23, 0.71].
- Account split, 60%+: never in one account 0.66 [0.55, 0.79], shared one 0.50 [0.19, 0.67].
- [added] Of 58 same-side pairs sharing 60%+ of Live stock-days, the rule flags 56, with 27 extra flags. Cut-offs of 40, 50 and 70% catch 57, 56 and 55, with 66, 43 and 19 extra.

## Blocked entries
- ARENA: 0 "already in symbol", 0 "twin", 71 "opposite side" of 20,948 signals. Of the 43 traced to a pair: 36 at 0-20%, 7 at 20-40%.
  Per 1,000 pair-days seated together: 5 against 65, but the second rests on 7 events. Same-side repeats no longer block each other this way.
- Before ARENA only per-setup counts exist, so the band is the highest overlap with a setup in the same account that day:
  already in symbol (10-06..10-13) 1% / 6% / 32% / 18% of signals; twin (10-20..11-10) 0 / 0 / 0 / 2.5%; opposite side (10-13..12-04) 0.9% / 1.7% / 4.0% / 18% (last: 3 setups).

## Read with care
- **No 60%+ pair has a Generator setup in it** (the rule already removed them) and only 3 at 40-60% do. The rule is checked on hand-built setups, not on what it guards.
- Not a pre-seat test: today's rule files, and copies built after their parents traded. Overlap here uses 5 screen months; the Generator uses 2.
- Each 60%+ pair sits inside one cluster by construction; the windows share 12-02..12-04. ARENA rules changed 12-02 (size, -2R stop) and 12-03; lineups changed often; 12-24 was a half day.
- 35 setups could not be run on the screen; 14 with under 30 screen signals dropped from D2 (listed in results.json).
- `lot cap` blocks ([added]): 98 of 108 had no other setup holding the stock, so not read as repeats.

Configurations: 2 planned (D1, D2, incl. the requested windows and account split) + 11 [added]. Chart: `../charts/t2_rule60.png`.
Run: `python t2_rule60.py <work>`, `python t2_conc.py <work>`, `python chart.py`.
