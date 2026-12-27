Educational only — not financial advice

# Check of A15 T3 (B3): does the kind of day explain our daily results?

**The claim holds.** My own code, written before opening the track's, gives the same numbers: larger p = 0.919 (needed < 0.05). B3 is missed, registered reading "could not tell".
Data: Live (paper, LR8 costs in), 2026-10-06..12-24.

## Problems found (none changes the answer)
1. **The 29% power figure is the cautious end.** With the two sides moving against each other as they did (-0.74), a true share of about 26% is seen 80% of the time (my simulation: 78% at 25%). The claimed 29.1% (one side) and 19.8% (independent) reproduce.
2. **"A medium effect would usually be missed" is true of the test, but the result says a bit more.** Raw share came out at half the luck level (7.6% v 15.3%). If the true share were 10%, a raw share this low would turn up in 0.5% of simulations (2% one side); at 5%, 2% (5%). So a true share of 10% or more looks unlikely; under 5% can't be told. After the fact, normal noise and independent sessions assumed: context, not a pass.
3. **The hindsight control proves less than it sounds.** It has 2 groups, not 9, and 2 groups are much easier to see (12-15% is enough for 80%, against about 26%). With 9 equal groups of the same hindsight number the test also sees it: adjusted 55%, p 0.019. So the test can see a very large driver; that says nothing about small ones.
4. **The statistic mostly measures long against short.** Long plus short together gives adjusted +8.2%, p 0.21: also nothing, but it is the only version above zero.

## Numbers matched
| Version | Sessions | Raw / luck | Adjusted | Larger p (mine) | Claimed |
|---|---|---|---|---|---|
| Nine tags (decides) | 53 | 7.6% / 15.3% | -9.1% | 0.919 | 0.919 |
| Gap only | 53 | 0.9% / 3.8% | -3.0% | 0.887 | 0.887 |
| Early move only | 53 | 2.0% / 3.8% | -1.9% | 0.660 | 0.660 |
| Own mean split at 12-02 | 53 | 7.1% / 15.3% | -9.8% | 0.941 | 0.941 |
| 20+ traded days | 52 | 8.1% / 15.6% | -8.9% | 0.904 | 0.904 |
| Dividend-adjusted tags | 53 | 11.7% / 15.3% | -4.3% | 0.736 | 0.736 |
| No half days | 51 | 6.9% / 16.0% | -10.8% | 0.954 | 0.954 |
| No 10-30 cluster | 46 | 7.4% / 17.8% | -12.6% | 0.969 | 0.969 |
| Hindsight, SPY after 09:50 | 53 | 30.8% / 1.9% | +29.5% | 0.019 | 0.019 |

Also matched: 47,822 trades, 55 doubles, 124 + 125 series, four dropped dates, medians 39 / 44, session SD 0.21R / 0.27R, 194 clocks (43 on 10-30), 12 thin-edge tags; 30+ day version can't run.
Not redone: the "median 91% of tag variance kept" figure; I only read its code, which looks right.

## Tried to break it (all [added], larger p)
- **One date:** dropping each of the 53 sessions in turn, lowest p 0.79 (12-18).
- **Copies:** one series per family and side 0.947. **Doubles left in:** 0.920. **No Graveyard:** 0.849.
- **Outliers:** trades capped at +/-2R 0.920. **Own mean not removed:** 0.884. **All 57 sessions:** 0.965. **From 10-28:** 0.763. **Long minus short:** 0.981.
- **Look-ahead:** the tag ends at the 09:49 close, before any entry. Own means use the whole window, fine for a description. Power was saved at 14:32, results at 14:33, and power.py blanks the results first.

**Configurations:** 9 of the track's rerun + 11 of mine [added], one of them the leave-one-date loop = 20. Power and `bound.py` are simulations. The track's own count of 8 (study total 15) is right.
Window mixes rule changes: lineups 11-16, 11-20, 12-07, 12-09, 12-10, 12-15, 12-17, 12-21; ARENA 12-02; halt scaling 12-03.
Files: `verify.py`, `power.py`, `bound.py` and their `.json`, `sessions.csv`.
