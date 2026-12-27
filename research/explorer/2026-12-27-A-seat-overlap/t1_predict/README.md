Educational only — not financial advice

# A14 T1: can a pre-seat forecast tell which setups will move together Live?

**Verdict: FAIL (no bar met). For P2 bar B1 the wording is "could not tell" (power 33%).** Knowing only whether two setups are on the same side does about as well as the full forecast.

Sources: forecast inputs = 2-year screen + rule text; outcomes = Live (paper), after LR8 costs, Graveyard left out. Score = correlation of forecast and actual pair correlation.
Range = lowest and highest end of the two bootstraps (setup clusters, sessions).

**P1, older setups (6,040 pairs, 180 setups, 102 clusters, Live 10-06..12-04; not a pre-seat test)**

| Model | Score | Range | Side-adjusted score |
|---|---|---|---|
| Both (primary) | 0.334 | 0.227 to 0.493 | 0.190 (0.098 to 0.375) |
| Screen | 0.332 | 0.223 to 0.489 | 0.189 |
| Side only | 0.317 | 0.187 to 0.425 | - |
| Text | 0.231 | 0.152 to 0.403 | 0.110 |
| Rule-60 | 0.205 | 0.139 to 0.400 | 0.168 |
| Label | 0.117 | 0.065 to 0.327 | 0.090 |

Both minus Label +0.217 (from +0.097); Both minus Side only +0.017 (-0.050 to +0.157).

**P2, new arrivals (231 pairs, 12 new Generator setups, Live 12-07..12-24; 136 pairs have only 5 common days)**

| Bar | Result | Detail |
|---|---|---|
| B1 | not met: could not tell | raw 0.467 (0.206 to 0.608), p 0.017: ok. Side-adjusted 0.178 (-0.013 to 0.361), p 0.079: not ok. Power 33% |
| B2 | not met (too few flagged) | 11 pairs from 6 new setups (needs 15 / 5). Mean Live r 0.49 flagged, 0.30 unflagged same-side; gap 0.19 (-0.02 to 0.39) |
| B3 | missed | does not beat Side only by 0.05 |
| B4 | missed | slope 2.49 (1.11 to 3.92): forecasts far too timid |

- Clip check (n >= 6, 95 pairs): raw 0.579, side-adjusted 0.203; same sign, but neither shuffle p passes (0.27, 0.44).
- Average Live correlation in P2: same side +0.32, opposite sides -0.23. In P1: +0.17 and -0.11.
- [added] Side only on the P2 pairs scores 0.537, higher than Both. Computed after scoring, no range, description only.
- Power, 1,000 simulated sets a case: B1 passes 33% if P1's link is true, 0.2% with no links, 0.5% with a side-only market move. So B1 was a valid but weak test. B2 could never pass: the flag count is fixed by the forecast.

**Limits.** P2 covers low-overlap Generator arrivals only (highest screen overlap 0.32, side ignored) and says nothing on the 60% rule. Shared rules (x3) ignore direction and level: RSI <= 22 and RSI >= 96 count as the same rule.
The session bootstrap adds noise, so its ranges sit low. The fit and scoring order was p1 -> frozen.json -> power.json -> P2 once. P1 uses today's rule files, and P2 is not fully blind (see AMENDMENTS item 16).
The screen has a $20M volume floor, no earnings blackout, and ignores time stops, partial exits and refires.
Rule changes in the windows: ARENA 12-02 (0.125% size, -2R stop) falls inside P1, so sizing and stop rules differ between most of P1 and P2; halt scaling 12-03; lineup changes 11-16, 11-20, 12-07 to 12-21; 12-24 half day.

14 setups dropped for < 30 screen signals (229 P1 pairs, 0 P2 pairs), listed in p1.json. Configurations: 8 of the 12 planned are T1's (6 models on P1, P2, clip check) + 1 added. D1-D4 are not scored here.

Run: `python t1.py p1|power|p2 <work dir>`, then `python chart.py`.
