Educational only — not financial advice
# Verifier of T3 (own code from the raw tables; `python3 verify.py`, then `python3 stress.py`, about 10 min)
Counts are Live 12-02..12-24; classes and ceilings are FORECAST if the setup stays seated (T2 verdict: FAIL).

| Claim | Verdict | Mine |
|---|---|---|
| Slow set equals T1's status.csv | HOLDS | 0 of 182 classes differ, but both use the same function and seed. My own draws: 54 or 55 setups |
| No signal / all blocked / traded | HOLDS | 77.3 / 11.0 / 11.7% on 797 days, exact |
| 438 blocked signals: 430 / 5 / 3 / 0 | HOLDS | exact |
| Slow mainly for lack of signals | WEAKER | true for most days, but 75% of the signals they did get were blocked |
| "Upper bound: 12 of 55" | WEAKER | 12 reproduces (10-12 by seed); it is not an upper bound |
| Account blocks alone free none | WEAKER | 0 or 1: one setup sits on the line |
| Without 12-24 | HOLDS | split exact; 2 in / 2 out with my draws, against 3 / 3 |

**The one setup on the line:** GEN-261202-05 (P50 23 or 24 sessions; SLOW starts at 24). It explains every class difference in the slow set.
**Why 12 is not a ceiling:** blocks are only recorded from 12-02, yet the pace also uses earlier days, 55% of the slow set's own days.
Those stay unlifted. With the pace taken from days since 12-02 only: 5 of the 55 leave with no lift at all, 19 with their own blocks lifted
(1 of them STUCK), 35 with other setups' blocks lifted too (2 STUCK; inflated by the pool's own-daily-stop blocks).
The track followed amendment 11 as written; the wording is the problem, not the count.
Configurations here: 8 (base, 5 ceilings as in the track, pace since 12-02 with own blocks, same with pools), plus seeds and a rerun without 12-24.
