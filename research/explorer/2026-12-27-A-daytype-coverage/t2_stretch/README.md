Educational only — not financial advice

# A15 / T2: does one 5-session stretch supply most of a setup's trades? (Live, 57 sessions 10-06..12-24)

**B2 is missed, by a lot: 128 of 194 setups (66%) got at least half of their verdict trades from one 5-session run. The bar was 10%.**
Why: **too few trading days, not a special stretch**, plus a few very big days per setup. The bar was close to unreachable by construction: 19 setups traded over 10 sessions or fewer, which
forces 50%, and the bar allows 19. All 19 did reach it. So an overall PASS was close to unreachable before anything was scored.

## Numbers (trade counts up to each setup's clock day)
| | setups | share >= 50% | same after shuffling own days (95% range) | above own shuffle's 95th pct (luck: about 3%) | positive R >= 50% |
|---|---|---|---|---|---|
| All | 194 | 128 (66%) | 121 (111-132) | 5 (2.6%) | 139 (72%) |
| Without half days 11-27, 12-24 | 193 | 130 (67%) | 124 (113-133) | 7 (3.6%) | 142 (74%) |
| Without the 10-30 cluster | 151 | 106 (70%) | 103 (95-112) | 3 (2.0%) | 114 (75%) |
| READY on 12-24 | 68 | 45 (66%) | 44 (39-50) | 0 | 44 (65%) |

Median stretch share 55% (an even spread over 15 days gives 33%). The bar is missed in every check; none flips. The worst reading is 70%.

## Real bunching or just few days?
- [added] About half and half. With the same traded days but equal trades each day, 68 setups would be at 50% or more. So 64 of the 128 are there from few days alone,
  and the other 64 only because some days were much bigger than others.
- Setups with 1-5 / 6-10 / 11-14 / 15+ traded days: 33 of 34, 55 of 68, 30 of 56 and 10 of 36 are at 50% or more. Half of all setups traded on 10 days or fewer.
- 44 setups got half or more of their trades on a single day. One setup finished its 30 trades in one day (11-27). Ten setups sit exactly at 50%; without them it is still 61%.
- [added] Average share 59.2% against 58.4% shuffled (p 0.19). The order of the days adds nothing we can see.
- With 15+ traded days it is 10 against 6.7 expected from shuffling. Too few to call.
- **Limit:** with 5 or fewer traded days a setup can rarely beat its own shuffle, so "no special stretch" is weak for those 34. The shuffle also keeps the big days;
  it only asks whether they sit close together.

## Which weeks?
No single one. Busiest calendar week of the 128: 11-23 (25 setups), 11-02 (24), 11-09 (18), 11-16 (17), 10-19 (15), 10-26 (11), 10-12 (10), all others 8.
November is 84 of 128 (66%), but also 107 of all 194 (55%); 87 clocks finished that month. In the week of 11-23, five setups made half of the trades.

## Who (D2, stretch part)
45 of the 68 READY setups are at 50% or more. This is a count, not a quality claim; names, runs and shares are in `stretch.csv` (`ready_1224` = 1).

## What this means
"15 active days" counts days in a seat, not days with trades. For two setups in three, half the evidence comes from about a week. This is a description only:
no filter, cap, sizing, day-type switch or change to rule 24 is proposed. No setup results are cited here.

Rule changes in the window: lineups 11-16, 11-20; ARENA 12-02 (0.125% size, -2R per-setup stop), later halt-scaling and lineup changes. The -2R stop can cut busy days short.
Method: PREREG T2 and AMENDMENTS 7-10, 22. 1,000 shuffles, seed 20261227; each draw uses one session order for all setups, so setups that move together stay together.
Doubles across accounts are kept. Without half days one setup has no trades left. Configurations: 2 planned + 3 [added: 14 average share, 15 clock-day overlap, 16 equal days].
[added 15] The best run contains the clock day for 41 of the 128 and 12 of the other 66: some clocks stop right after a busy spell.
Run: `python stretch.py` (about 3 seconds) -> `stretch.csv`, `results.json`.
